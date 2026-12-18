import { test } from 'node:test'
import assert from 'node:assert/strict'
import { readFileSync } from 'node:fs'
import { verifyPair, checkRecordedFacts } from './verify.mjs'

const inputs = ['original', 'replacement'].map(name =>
  readFileSync(new URL('./evidence/' + name + '.json', import.meta.url), 'utf8'))

test('fixed pair preserves exact recorded numbers and the opposite principal outcomes', () => {
  const pair = verifyPair()
  assert.equal(JSON.stringify(pair[0].after.arc.payer_wei), '18998138300000000000')
  assert.equal(JSON.stringify(pair[1].fresh.payload.at), '1797619684583222231')
  assert.deepEqual(pair.map(p => [p.arc.after - p.arc.before, p.after.sol.recipient.amount -
    p.plan.before.sol.recipient.amount]), [[1_000_000, 0], [0, 1_000_000]])
})

test('a one-nanosecond change fails the pinned digest', () => {
  const changed = inputs[1].replace('1797619684583222231', '1797619684583222232')
  assert.throws(() => verifyPair([inputs[0], changed]), /pair SHA-256 mismatch/)
})

test('reordered, duplicated and missing records fail closed', () => {
  assert.throws(() => verifyPair(inputs.toReversed()), /pair SHA-256 mismatch/)
  assert.throws(() => verifyPair([inputs[0], inputs[0]]), /pair SHA-256 mismatch/)
  assert.throws(() => verifyPair([inputs[0]]), /expected two records/)
})

test('duplicate JSON keys fail even if the parser would keep the original value', () => {
  const duplicate = '{"payload":null,' + inputs[0].slice(1)
  assert.throws(() => verifyPair([duplicate, inputs[1]]), /unambiguous/)
})

// Exercise the inner checks separately. Mutate an in-memory copy only after the
// complete verifier has accepted both original envelopes and their fixed digest.
const mutations = [
  ['revoked control relabeled active', (a, b) => { b.plan.registry.control.active = true }, /registry observation/],
  ['unverified caller labeled authenticated', a => { a.plan.registry.A.owner_authenticated = true }, /registry observation/],
  ['lost process exit', a => { a.crash.exit = 0 }, /process handoff/],
  ['second winner', (a, b) => { b.history.decisions[4].verdict = 'ACCEPT' }, /decision sequence/],
  ['reused request signature', a => {
    a.history.decisions[1].request.signature = a.history.decisions[0].request.signature
  }, /Ed25519/],
  ['failure digest changed after reapproval', (a, b) => { b.arc.receipt.status = '0x1' }, /failure-bound/],
  ['invented replacement approval', (a, b) => { b.fresh.payload.route = 'arc' }, /Ed25519/],
  ['stale dispatch reference', a => { a.arc_intent.ref += '1' }, /accepted request reference/],
  ['extra dispatch', a => { a.history.sends.push(a.history.sends[0]) }, /dispatch accounting/],
  ['missing reservation', (a, b) => { b.history.reservations.pop() }, /reservation accounting/],
  ['Arc receipt from another block', a => { a.arc.receipt.blockHash = '0x00' }, /Arc block link/],
  ['Arc intent tag removed', a => { a.arc.transaction.input = a.arc.transaction.input.slice(0, -64) }, /Arc transfer/],
  ['Arc mirror counted as another event', a => { a.arc.receipt.logs.push(a.arc.receipt.logs[0]) }, /Arc log count/],
  ['Arc log amount changed', a => { a.arc.receipt.logs[0].data = '0x0' }, /Arc transfer log/],
  ['Arc fee understated', a => { a.after.arc.observed.fee_wei-- }, /Arc fee/],
  ['Arc principal overstated', a => { a.arc.after++ }, /Arc principal/],
  ['Solana finality missing', (a, b) => { b.sol.status.confirmationStatus = 'confirmed' }, /finalized status/],
  ['wrong Solana mint', (a, b) => { b.sol.receipt.meta.postTokenBalances[0].mint = 'other' }, /token balance/],
  ['Solana amount changed', (a, b) => { b.sol.receipt.meta.postTokenBalances[1].uiTokenAmount.amount = '1' }, /token balance/],
  ['Solana memo changed in both wire copies', (a, b) => {
    const bytes = Buffer.from(b.sol_intent.payment_b64, 'base64')
    bytes[bytes.length - 1] ^= 1
    b.sol.receipt.transaction[0] = b.sol_intent.payment_b64 = bytes.toString('base64')
  }, /Ed25519/],
  ['Solana window excludes transfer', (a, b) => { b.after.sol.payer.slot = b.sol.receipt.slot - 1 }, /Solana interval/],
  ['new signature during no-payment interval', a => {
    a.after.sol.recipient_ata_signatures.push(['unexpected', a.after.sol.payer.slot])
  }, /signature coverage/],
  ['missing fee payer history', (a, b) => { b.after.sol.fee_payer_signatures.shift() }, /signature coverage/],
  ['missing source account history', (a, b) => { b.after.sol.payer_ata_signatures.shift() }, /signature coverage/],
  ['overlapping Arc windows', (a, b) => { a.after.arc.height = b.plan.before.arc.height + 1 }, /overlapping windows/]
]
for (const [name, mutate, message] of mutations) {
  test('reject ' + name, () => {
    const pair = verifyPair()
    mutate(...pair)
    assert.throws(() => checkRecordedFacts(pair), message)
  })
}
