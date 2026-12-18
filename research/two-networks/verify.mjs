// Offline consistency check for two specific recorded experiments. Node 24.
// No network, wallet or signing capability. Every key is supplied by the experiment.
import assert from 'node:assert/strict'
import { createHash, createPublicKey, verify } from 'node:crypto'
import { readFileSync } from 'node:fs'
import { fileURLToPath } from 'node:url'
import { resolve } from 'node:path'

export const PAIR_SHA256 = 'c525082ec307414f54aded33bb7d8164b6d98872361b52e09750dcae096dc4e7'
const UNIT = 1_000_000
const ARC = '0x3600000000000000000000000000000000000000'
const MIRROR = '0xfffffffffffffffffffffffffffffffffffffffe'
const MINT = '4zMMC9srt5Ri5X14GAgXhaHii3GnPAEERYPJgZJDncDU'
const GENESIS = 'EtWTRABZaYq6iMfeYKouRu166VU2xqa1wcaWoxPkrZBG'
const TOKEN = 'TokenkegQfeZyiNwAJbNbGKPFXCWuBvf9Ss623VQ5DA'
const MEMO = 'MemoSq4gqABAXKb96qnH8TysNcWxMyWCqXgDLGmfcHr'
const ASSOC = 'ATokenGPvbdGVxr1b2hvZbsiqW5xWH25efTNsLJA8knL'
const HISTORIES = ['payer_ata_signatures', 'recipient_ata_signatures', 'fee_payer_signatures']
const sha = bytes => createHash('sha256').update(bytes).digest('hex')
const hash = data => sha(JSON.stringify(data))
const exact = n => BigInt(JSON.stringify(n))

// Preserve nanoseconds, 18-decimal native balances and original spellings like 1.0.
// Re-encoding also rejects duplicate keys and ambiguous input in this compact format.
function decode(text) {
  const raw = text.trim()
  const doc = JSON.parse(raw, (_, value, context) =>
    typeof value === 'number' && (!Number.isSafeInteger(value) || String(value) !== context.source)
      ? JSON.rawJSON(context.source) : value)
  assert(JSON.stringify(doc) === raw, 'expected compact, unambiguous JSON')
  return doc
}

function ed25519(bytes, signature, pub) {
  assert(pub.length === 32 && signature.length === 64, 'Ed25519 field length')
  const key = createPublicKey({
    key: Buffer.concat([Buffer.from('302a300506032b6570032100', 'hex'), pub]),
    format: 'der', type: 'spki'
  })
  assert(verify(null, bytes, key, signature), 'Ed25519 signature mismatch')
}

function signed(doc, pub) {
  assert.match(pub, /^[0-9a-f]{64}$/)
  assert.match(doc.signature, /^[0-9a-f]{128}$/)
  ed25519(Buffer.from(JSON.stringify(doc.payload)), Buffer.from(doc.signature, 'hex'), Buffer.from(pub, 'hex'))
  return doc.payload
}

function checkHost(p, replaced) {
  const { plan, history, crash } = p
  const keys = plan.keys
  assert.equal(new Set([keys.A, keys.B, keys.issuer]).size, 3, 'distinct test keys required')
  assert.equal(plan.case, replaced ? 'replacement' : 'original')
  assert(plan.mode === 'testnets' && plan.asset === 'test-USDC' && plan.amount === UNIT, 'scope')
  assert(plan.beneficiary === 'test-supplier-01' && history.phase === 'PAID', 'recorded completion')
  assert.deepEqual(plan.addresses, plan.before.addresses)
  assert.deepEqual(plan.addresses, p.after.addresses)
  for (const [role, id] of [['A', 2306], ['B', 2314], ['control', 2304]]) {
    const r = plan.registry[role]
    const active = role !== 'control'
    assert(r.id === id && r.network === 'testnet' && r.source === 'live' &&
           r.active === active && r.badge_valid === active && r.owner_authenticated === false &&
           r.status === (active ? 'Active' : 'Revoked'), 'registry observation scope')
  }

  const pin = hash(plan)
  const first = signed(p.initial, keys.issuer)
  assert(first.plan === pin && first.amount === UNIT && first.revision === 1 &&
         first.route === 'arc' && first.closure === null, 'first approval')
  const actions = history.decisions
  const expected = [
    ['A', 'original', 'ACCEPT'],
    ['B', 'handoff', 'HOLD'],
    ['B', 'after_lookup', replaced ? 'HOLD' : 'REFUSE']
  ]
  if (replaced) {
    const fresh = signed(p.fresh, keys.issuer)
    assert(fresh.plan === pin && fresh.amount === UNIT && fresh.revision === 2 &&
           fresh.route === 'sol' && fresh.closure === hash(p.arc), 'failure-bound approval')
    // A won the observed race. This checks that record, not the order of all future races.
    expected.push(['A', 'race', 'ACCEPT'], ['B', 'race', 'HOLD'], ['B', 'repeat', 'REFUSE'])
  } else {
    assert(!p.fresh && !p.race && !p.sol && !p.sol_intent, 'unexpected replacement')
  }
  assert.equal(actions.length, expected.length, 'decision count')
  const times = []
  const pids = []
  const sends = []
  const reservations = []
  for (const [i, [actor, label, verdict]] of expected.entries()) {
    const d = actions[i]
    assert(d.seq === i + 1 && d.verdict === verdict, 'decision sequence')
    const q = signed(d.request, keys[actor])
    assert(q.plan === pin && q.actor === actor && q.label === label && q.amount === UNIT &&
           q.token === plan.registry[actor].id && q.route === (i === 0 ? 'arc' : 'sol') &&
           q.auth === hash(i < 3 ? p.initial : p.fresh), 'request binding')
    times.push(exact(q.at))
    pids.push(q.pid)
    if (verdict === 'ACCEPT') {
      const ref = 'HS1-' + hash([plan.id, pin, d.request])
      const revision = i === 0 ? 1 : 2
      const intent = i === 0 ? p.arc_intent : p.sol_intent
      assert(i === 0 ? intent.ref === ref : intent.ref_sha256 === sha(ref), 'accepted request reference')
      reservations.push([plan.id, revision, actor, hash(d.request)])
      sends.push([plan.id, revision, ref, intent.tx])
    }
  }
  assert.deepEqual(history.reservations, reservations, 'reservation accounting')
  assert.deepEqual(history.sends, sends, 'dispatch accounting')
  assert(crash.exit === -9 && crash.pid === pids[0] && pids[0] !== pids[1], 'recorded process handoff')
  assert(exact(plan.created) <= exact(first.at) && exact(first.at) <= times[0] &&
         times[0] <= exact(crash.observed) && exact(crash.observed) <= times[1] &&
         times[1] <= times[2] && times.at(-1) <= exact(p.finished), 'host event order')
  if (replaced) {
    assert.deepEqual(p.race, pids.slice(3, 5))
    const at = exact(p.fresh.payload.at)
    assert(pids[3] !== pids[4] && times[2] < at &&
           times.slice(3, 5).every(t => at <= t && t <= times[5]), 'replacement order')
  }
}

function checkArc(p, success) {
  const { arc: a, arc_intent: intent, plan } = p
  const { transaction: tx, receipt, block } = a
  const low = plan.before.arc, high = p.after.arc, seen = high.observed
  const sender = plan.addresses.arc_payer.toLowerCase()
  const recipient = plan.addresses.arc_recipient.toLowerCase()
  const word = hex => hex.slice(2).padStart(64, '0')
  const tag = sha('HALTSEAL/arc-testnet/v1\x00' + intent.ref)
  const input = '0xa9059cbb' + word(recipient) + word('0x' + UNIT.toString(16)) + tag
  assert([a.chain, intent.chain, low.chain, high.chain, seen.chain, Number(tx.chainId)]
         .every(n => n === 5042002), 'Arc chain')
  assert(intent.amount === UNIT && a.amount === UNIT && intent.mint === ARC &&
         intent.payer === sender && intent.recipient === recipient && sender !== recipient, 'Arc intent')
  assert([tx, receipt].every(r => r.from === sender && r.to === ARC) &&
         tx.input === input && seen.data === input && BigInt(tx.value) === 0n, 'Arc transfer and tag')
  assert([intent.tx, tx.hash, receipt.transactionHash, seen.tx, block.transactions[Number(receipt.transactionIndex)]]
         .every(h => h === a.tx), 'Arc transaction link')
  assert([tx.blockHash, receipt.blockHash, seen.block_hash].every(h => h === block.hash), 'Arc block link')
  const height = Number(block.number)
  assert(tx.blockNumber === block.number && receipt.blockNumber === block.number &&
         seen.height === height && low.height < height && height <= Number(a.finalized.number) &&
         Number(a.finalized.number) <= high.height, 'Arc observation interval')
  assert(high.nonce === low.nonce + 1 && Number(tx.nonce) === low.nonce &&
         low.pending === low.nonce && high.pending === high.nonce, 'Arc nonce interval')
  assert(Number(receipt.status) === Number(success) && seen.status === Number(success) &&
         intent.success === success && a.success === success, 'Arc outcome')
  // Arc exposes two unit representations of a single transfer. Count the balance delta once.
  assert.equal(receipt.logs.length, success ? 2 : 0, 'Arc log count')
  if (success) {
    for (const [address, units] of [[ARC, BigInt(UNIT)], [MIRROR, 10n ** 18n]]) {
      const e = receipt.logs.find(log => log.address === address)
      assert(e && !e.removed && e.transactionHash === a.tx && e.blockHash === block.hash &&
             BigInt(e.data) === units, 'Arc transfer log')
      assert.deepEqual(e.topics, ['0xddf252ad1be2c89b69c2b068fc378daa952ba7f163c4a11628f55a4df523b3ef',
        '0x' + word(sender), '0x' + word(recipient)], 'Arc transfer parties')
    }
  } else {
    assert.equal(BigInt(receipt.gasUsed), 25_000n)
    assert.equal(receipt.gasUsed, tx.gas)
  }
  const fee = BigInt(receipt.gasUsed) * BigInt(receipt.effectiveGasPrice)
  const delta = exact(high.recipient_wei) - exact(low.recipient_wei)
  assert(exact(low.payer_wei) - exact(high.payer_wei) === fee + delta && exact(seen.fee_wei) === fee, 'Arc fee')
  assert(delta === (success ? 10n ** 18n : 0n) && exact(a.before_wei) === exact(low.recipient_wei) &&
         exact(a.after_wei) === exact(high.recipient_wei) && exact(a.before_wei) === BigInt(a.before) * 10n ** 12n &&
         exact(a.after_wei) === BigInt(a.after) * 10n ** 12n, 'Arc principal')
  return a.after - a.before
}

function base58(bytes) {
  const alphabet = '123456789ABCDEFGHJKLMNPQRSTUVWXYZabcdefghijkmnopqrstuvwxyz'
  let n = BigInt('0x' + bytes.toString('hex'))
  let result = ''
  while (n > 0n) {
    result = alphabet[Number(n % 58n)] + result
    n /= 58n
  }
  for (const byte of bytes) {
    if (byte !== 0) break
    result = '1' + result
  }
  return result
}

// Inspect this fixed legacy transaction layout only. Lengths fit in one byte.
// Check the original signature over the recorded message without constructing a transaction.
function checkTransfer(p) {
  const { sol: s, sol_intent: intent } = p
  const { transaction, meta, slot, version } = s.receipt
  const { payer, recipient } = p.plan.before.sol
  assert(s.success === true && s.status.confirmationStatus === 'finalized' && s.status.err === null &&
         s.status.slot === slot && meta.err === null && version === 'legacy', 'Solana finalized status')
  assert(s.payer === payer.owner && s.recipient === recipient.owner && s.source === payer.ata &&
         s.destination === recipient.ata && s.amount === UNIT && s.mint === MINT &&
         s.genesis === GENESIS && s.decimals === 6, 'Solana parties and mint')
  for (const k of ['payer', 'recipient', 'mint', 'genesis', 'tx', 'amount', 'ref_sha256']) {
    assert.equal(s[k], intent[k], 'Solana intent ' + k)
  }
  assert.deepEqual(transaction, [intent.payment_b64, 'base64'], 'Solana wire record')
  const bytes = Buffer.from(transaction[0], 'base64')
  assert(bytes[0] === 1 && base58(bytes.subarray(1, 65)) === s.tx, 'Solana transaction link')
  const msg = bytes.subarray(65)
  assert.deepEqual([...msg.subarray(0, 4)], [1, 0, 6, 9], 'Solana legacy header')
  const accounts = Array.from({ length: 9 }, (_, i) => msg.subarray(4 + 32 * i, 36 + 32 * i))
  assert.deepEqual(accounts.map(base58), [s.payer, s.source, s.destination, '1'.repeat(32),
    MEMO, TOKEN, MINT, s.recipient, ASSOC], 'Solana account list')
  ed25519(msg, bytes.subarray(1, 65), accounts[0])
  assert.equal(base58(msg.subarray(292, 324)), intent.blockhash, 'Solana blockhash')
  const ix = msg.subarray(324)
  // Three instructions. Idempotent ATA creation, TransferChecked, then the experiment memo.
  assert.deepEqual([...ix.subarray(0, 19)], [3, 8, 6, 0, 2, 7, 6, 3, 5, 1, 1, 5, 4, 1, 6, 2, 0, 10, 12])
  assert(ix.readBigUInt64LE(19) === BigInt(UNIT) && ix[27] === 6, 'TransferChecked amount')
  assert.deepEqual([...ix.subarray(28, 31)], [4, 0, 77])
  assert.equal(ix.subarray(31).toString(), 'hs-devnet-v1/' + intent.ref_sha256, 'Solana memo')
  assert(meta.preBalances[2] === 0 && meta.postBalances[2] > 0, 'new token account')
  assert.equal(meta.preBalances[0] - meta.postBalances[0], meta.fee + meta.postBalances[2], 'fee and rent')
  assert(s.source_before === payer.amount && s.before === recipient.amount &&
         s.source_after === p.after.sol.payer.amount && s.after === p.after.sol.recipient.amount, 'Solana balances')
  for (const [rows, amounts] of [[meta.preTokenBalances, [s.source_before]],
                                  [meta.postTokenBalances, [s.source_after, s.after]]]) {
    assert.equal(rows.length, amounts.length, 'token balance count')
    for (const [i, amount] of amounts.entries()) {
      const row = rows.find(r => r.accountIndex === i + 1)
      assert(row && row.programId === TOKEN && row.mint === MINT && row.owner === (i ? s.recipient : s.payer) &&
             row.uiTokenAmount.decimals === 6 && row.uiTokenAmount.amount === String(amount), 'token balance')
    }
  }
}

function checkSolana(p, replaced) {
  const low = p.plan.before.sol, high = p.after.sol
  const first = low.payer.slot, last = high.payer.slot
  assert(first < last && (!replaced || (first < p.sol.receipt.slot && p.sol.receipt.slot <= last)), 'Solana interval')
  for (const snapshot of [low, high]) {
    assert(snapshot.genesis === GENESIS && snapshot.mint === MINT && snapshot.decimals === 6, 'Solana network')
    assert(snapshot.payer.slot === snapshot.recipient.slot && snapshot.payer.exists &&
           snapshot.payer.owner === p.plan.addresses.sol_payer &&
           snapshot.recipient.owner === p.plan.addresses.sol_recipient, 'Solana snapshot')
  }
  assert(low.payer.ata === high.payer.ata && low.recipient.ata === high.recipient.ata &&
         !low.recipient.exists && low.recipient.amount === 0 && high.recipient.exists === replaced, 'Solana accounts')
  for (const field of HISTORIES) {
    assert(low[field].every(([, slot]) => slot <= first), 'prior signature interval')
    const added = replaced ? [[p.sol.tx, p.sol.receipt.slot]] : []
    assert.deepEqual(high[field], [...added, ...low[field]], 'signature coverage ' + field)
  }
  const delta = high.recipient.amount - low.recipient.amount
  assert(delta === low.payer.amount - high.payer.amount && delta === (replaced ? UNIT : 0), 'Solana principal')
  if (replaced) checkTransfer(p)
  return delta
}

// A diagnostic layer for negative tests. Only verifyPair authenticates the pinned files.
export function checkRecordedFacts([first, second]) {
  assert(first.plan.id !== second.plan.id && exact(first.finished) < exact(second.plan.created), 'case separation')
  assert.deepEqual(first.plan.addresses, second.plan.addresses, 'dedicated addresses')
  for (const [i, payload] of [first, second].entries()) {
    checkHost(payload, i === 1)
    const total = checkArc(payload, i === 0) + checkSolana(payload, i === 1)
    assert.equal(total, UNIT, 'principal per case')
  }
  const x = first.after, y = second.plan.before
  assert(x.arc.height <= y.arc.height && x.sol.payer.slot <= y.sol.payer.slot, 'overlapping windows')
  for (const k of ['nonce', 'payer_wei', 'recipient_wei']) {
    assert.equal(exact(x.arc[k]), exact(y.arc[k]), 'intervening Arc change')
  }
  for (const role of ['payer', 'recipient']) {
    assert.deepEqual({ ...x.sol[role], slot: y.sol[role].slot }, y.sol[role], 'intervening Solana change')
  }
  for (const k of HISTORIES) assert.deepEqual(x.sol[k], y.sol[k], 'intervening signature')
}

export function verifyPair(texts = ['original', 'replacement'].map(name =>
  readFileSync(new URL('./evidence/' + name + '.json', import.meta.url), 'utf8'))) {
  assert.equal(texts.length, 2, 'expected two records')
  const docs = texts.map(decode)
  assert(hash(docs) === PAIR_SHA256, 'pair SHA-256 mismatch')
  const pair = docs.map(doc => signed(doc, doc.payload.plan.keys.issuer))
  checkRecordedFacts(pair)
  return pair
}

if (process.argv[1] && resolve(process.argv[1]) === fileURLToPath(import.meta.url)) {
  try {
    assert(process.argv.length === 2, 'Usage: node verify.mjs')
    const pair = verifyPair()
    console.log('PASS  Recorded evidence only · no live RPC calls')
    console.log('Pair SHA-256  ' + PAIR_SHA256)
    for (const p of pair) {
      const arc = p.arc.after - p.arc.before
      const sol = p.after.sol.recipient.amount - p.plan.before.sol.recipient.amount
      console.log(p.plan.case + '  ' + p.history.decisions.map(d => d.verdict).join(' → '))
      console.log('  Arc ' + arc / UNIT + ' + Solana ' + sol / UNIT + ' = ' + (arc + sol) / UNIT + ' test USDC')
    }
    console.log('Signed host observations and recorded ledger windows only. Operator identities are unverified.')
  } catch (error) {
    console.error('No offline verdict. ' + error.message.slice(0, 240))
    process.exitCode = 1
  }
}
