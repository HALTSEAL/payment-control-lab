#!/usr/bin/env node
// Standalone audit for the two public test-network records. Node 24 and curl.
// Uses only signed JSON, fresh public RPC reads, and Node built-ins. No wallet.
// The signing keys come from each record. Integrity, not issuer identity, is tested.
import {verifyPair} from './verify.mjs';
import {createHash} from 'node:crypto';
import {execFile} from 'node:child_process';
import {promisify} from 'node:util';
import {strict as assert} from 'node:assert';

const exec = promisify(execFile);
const ARC='https://arc-testnet.drpc.org/';
const SOL='https://api.devnet.solana.com';
const TEST='0x3600000000000000000000000000000000000000';
const MIRROR='0xfffffffffffffffffffffffffffffffffffffffe';
const MINT='4zMMC9srt5Ri5X14GAgXhaHii3GnPAEERYPJgZJDncDU';
const TOKEN='TokenkegQfeZyiNwAJbNbGKPFXCWuBvf9Ss623VQ5DA';
const ASSOC='ATokenGPvbdGVxr1b2hvZbsiqW5xWH25efTNsLJA8knL';
const MEMO='MemoSq4gqABAXKb96qnH8TysNcWxMyWCqXgDLGmfcHr';
const GENESIS='EtWTRABZaYq6iMfeYKouRu166VU2xqa1wcaWoxPkrZBG';
const UNIT=1000000n;
const hex=n=>'0x'+n.toString(16);
const sha=raw=>createHash('sha256').update(raw).digest('hex');
const hash=x=>sha(JSON.stringify(x));
const exact=x=>BigInt(JSON.stringify(x));
const ref=(p,d)=>'HS1-'+hash([p.plan.id,hash(p.plan),d.request]);
const readMethods=new Set(['eth_chainId','eth_getBalance','eth_getTransactionByHash',
  'eth_getTransactionCount','eth_getTransactionReceipt','eth_getBlockByNumber',
  'getGenesisHash','getSignaturesForAddress','getTransaction']);

async function read(url, calls) {
  // A retry only repeats a public read. A missing record never means zero.
  for (let attempt = 0; ; attempt++) {
    try { return await readOnce(url, calls); }
    catch (error) {
      if (attempt >= 2) throw error;
      await new Promise(r => setTimeout(r, 1000 * (attempt + 1)));
    }
  }
}
async function readOnce(url, calls) {
  assert([ARC,SOL].includes(url) && calls.length<=12);
  const data=calls.map(([method,params],i)=>{
    assert(readMethods.has(method));
    return {id:i+1,jsonrpc:'2.0',method,params};
  });
  const {stdout}=await exec('curl',['--disable','--silent','--show-error','--fail',
    '--max-time','20','--connect-timeout','6','--proto','=https',
    '-H','Content-Type: application/json','--data-raw',JSON.stringify(data),url],
    {timeout:23000,maxBuffer:2**21});
  const replies=JSON.parse(stdout);
  assert(Array.isArray(replies)&&replies.length===calls.length, 'incomplete RPC batch');
  return replies.sort((a,b)=>a.id-b.id).map((v,i)=>{
    assert(v.id===i+1 && v.jsonrpc==='2.0' && !v.error && v.result!=null,
      'No public observation for '+calls[i][0]+' '+JSON.stringify(v.error??''));
    return v.result;
  });
}

async function arc(p){
  const h=p.arc.tx;
  const a=p.plan.addresses;
  const src=a.arc_payer.toLowerCase(), dst=a.arc_recipient.toLowerCase();
  const low=p.plan.before.arc, high=p.after.arc;
  assert.match(h,/^0x[0-9a-f]{64}$/);
  assert.equal(h,p.arc_intent.tx);
  assert(low.height<high.height);
  const [chain,tx,r,final,pre,post,n0,n1,b0,b1]=await read(ARC,[
    ['eth_chainId',[]],['eth_getTransactionByHash',[h]],['eth_getTransactionReceipt',[h]],
    ['eth_getBlockByNumber',['finalized',false]],
    ...[low,high].map(b=>['eth_getBalance',[dst,hex(b.height)]]),
    ...[low,high].map(b=>['eth_getTransactionCount',[src,hex(b.height)]]),
    ...[low,high].map(b=>['eth_getBalance',[src,hex(b.height)]])]);
  assert.equal(Number(chain),5042002);
  assert.equal(Number(tx.chainId),5042002);
  assert.equal(tx.hash,h);
  assert.equal(r.transactionHash,h);
  for (const field of ['status','blockNumber','gasUsed','effectiveGasPrice']) {
    assert.equal(BigInt(r[field]),BigInt(p.arc.receipt[field]),field);
  }
  assert.equal(r.blockHash,tx.blockHash);
  assert.equal(r.blockHash,p.arc.receipt.blockHash);
  assert.equal(tx.blockNumber,r.blockNumber);
  const block=Number(r.blockNumber);
  assert(low.height<block && block<=high.height && high.height<=Number(final.number));
  assert.equal(Number(n0),low.nonce);
  assert.equal(Number(n1),high.nonce);
  assert.equal(Number(n1)-Number(n0),1);
  assert.equal(Number(tx.nonce),Number(n0));
  for (const v of [tx,r]){
    assert.equal(v.from.toLowerCase(),src);
    assert.equal(v.to.toLowerCase(),TEST);
  }
  assert.equal(BigInt(tx.value),0n);
  const word=v=>v.slice(2).padStart(64,'0');
  const tag=sha('HALTSEAL/arc-testnet/v1\x00'+ref(p,p.history.decisions[0]));
  assert.equal(tx.input,'0xa9059cbb'+word(dst)+word(hex(UNIT))+tag);
  const ok=p.plan.case==='original';
  assert.equal(Number(r.status),Number(ok));
  assert.equal(BigInt(pre),exact(low.recipient_wei));
  assert.equal(BigInt(post),exact(high.recipient_wei));
  assert.equal(BigInt(b0),exact(low.payer_wei));
  assert.equal(BigInt(b1),exact(high.payer_wei));
  const delta=BigInt(post)-BigInt(pre);
  assert.equal(delta,ok?10n**18n:0n);
  const fee=BigInt(r.gasUsed)*BigInt(r.effectiveGasPrice);
  assert.equal(BigInt(b0)-BigInt(b1),delta+fee);
  assert.equal(r.logs.length,ok?2:0);
  // The two event formats represent the SAME movement.
  if(ok) for(const [address,amount] of [[TEST,UNIT],[MIRROR,10n**18n]]){
    const e=r.logs.find(v=>v.address.toLowerCase()===address);
    assert(e && e.transactionHash===h && e.removed===false);
    assert.deepEqual(e.topics,['0xddf252ad1be2c89b69c2b068fc378daa952ba7f163c4a11628f55a4df523b3ef',
      '0x'+word(src),'0x'+word(dst)]);
    assert.equal(BigInt(e.data),amount);
  }
  return {hash:h,block,window:[low.height,high.height],status:Number(r.status),
    nonce_delta:1,fee_wei:String(fee),recipient_wei:String(delta),credited_micro:Number(delta/10n**12n)};
}

async function sol(first,p){
  const a=p.plan.addresses;
  const src=a.sol_payer, dst=a.sol_recipient;
  const {source,destination,tx}=p.sol;
  assert.equal(tx,p.sol_intent.tx);
  assert.notEqual(src,dst);
  assert.notEqual(source,destination);
  for(const key of [src,dst,source,destination]) assert.match(key,/^[1-9A-HJ-NP-Za-km-z]{32,44}$/);
  assert.match(tx,/^[1-9A-HJ-NP-Za-km-z]{85,88}$/);
  const cfg={commitment:'finalized'};
  const [genesis,t,...histories]=await read(SOL,[
    ['getGenesisHash',[]],
    ['getTransaction',[tx,{...cfg,encoding:'jsonParsed',maxSupportedTransactionVersion:0}]],
    ...[source,destination,src].map(k=>['getSignaturesForAddress',[k,
      {...cfg,minContextSlot:p.after.sol.payer.slot,limit:1000}]])]);
  assert.equal(genesis,GENESIS);
  assert.equal(t.meta.err,null);
  assert.equal(t.meta.fee,p.sol.receipt.meta.fee);
  assert.equal(t.slot,p.sol.receipt.slot);
  assert.deepEqual(t.transaction.signatures,[tx]);
  const msg=t.transaction.message;
  assert.equal(msg.accountKeys[0].pubkey,src);
  assert(msg.accountKeys[0].signer);
  assert.equal(msg.instructions.length,3);
  const [create,move,memo]=msg.instructions;
  assert.equal(create.programId,ASSOC);
  assert.equal(create.parsed.type,'createIdempotent');
  const c=create.parsed.info;
  assert(c.account===destination && c.mint===MINT && c.wallet===dst
    && c.source===src && c.tokenProgram===TOKEN);
  assert.equal(move.programId,TOKEN);
  assert.equal(move.parsed.type,'transferChecked');
  const m=move.parsed.info;
  assert(m.authority===src && m.source===source && m.destination===destination
    && m.mint===MINT && m.tokenAmount.amount==='1000000' && m.tokenAmount.decimals===6);
  assert.equal(memo.programId,MEMO);
  assert.equal(memo.parsed,'hs-devnet-v1/'+p.sol_intent.ref_sha256);
  function balance(ata,owner,phase) {
    const idx=msg.accountKeys.findIndex(k=>k.pubkey===ata);
    assert(idx>=0);
    const rows=t.meta[phase+'TokenBalances'].filter(r=>r.accountIndex===idx);
    if(!rows.length && phase==='pre' && ata===destination && t.meta.preBalances[idx]===0) return 0;
    assert.equal(rows.length,1);
    const row=rows[0];
    assert(row.owner===owner && row.mint===MINT && row.programId===TOKEN
      && row.uiTokenAmount.decimals===6);
    assert(Number.isSafeInteger(Number(row.uiTokenAmount.amount)));
    return Number(row.uiTokenAmount.amount);
  }
  const pre=balance(destination,dst,'pre'),post=balance(destination,dst,'post');
  const before=balance(source,src,'pre'),after=balance(source,src,'post');
  assert.equal(post-pre,Number(UNIT));
  assert.equal(before-after,Number(UNIT));
  for(const rows of histories){
    assert(rows.length<1000 && rows.length>0,'signature coverage unavailable or truncated');
    assert(rows.filter(x=>x.slot<=p.after.sol.payer.slot).every(x=>x.confirmationStatus==='finalized' && x.err===null));
  }
  // Signed account snapshots define the windows. Later credits cannot count in
  // the earlier case. The raw finalized signature histories are fetched now.
  return [first,p].map((item,index)=>{
    const b=item.plan.before.sol, e=item.after.sol;
    const low=b.payer.slot, high=e.payer.slot;
    assert(low<high && low===b.recipient.slot && high===e.recipient.slot);
    for(const row of [b,e]){
      assert.equal(row.mint,MINT);
      assert.equal(row.genesis,GENESIS);
      assert.equal(row.payer.ata,source);
      assert.equal(row.recipient.ata,destination);
      assert.equal(row.payer.owner,src);
      assert.equal(row.recipient.owner,dst);
    }
    assert.equal(b.payer.amount,before);
    assert.equal(b.recipient.amount,pre);
    assert.equal(e.payer.amount,index?after:before);
    assert.equal(e.recipient.amount,index?post:pre);
    const expected=index?[[tx,t.slot]]:[];
    for(const [n,key] of ['payer_ata_signatures','recipient_ata_signatures','fee_payer_signatures'].entries()){
      const rows=histories[n].map(x=>[x.signature,x.slot]);
      assert.deepEqual(rows.filter(([,slot])=>slot<=low),b[key],'prior history mismatch');
      assert.deepEqual(rows.filter(([,slot])=>slot<=high),e[key],'closing history mismatch');
      assert.deepEqual(rows.filter(([,slot])=>low<slot&&slot<=high),expected,'unexpected activity');
    }
    return {window:[low,high],signature:index?tx:null,slot:index?t.slot:null,
      new_signatures_per_account:expected.length,credited_micro:index?post-pre:0};
  });
}

async function main(){
  assert(process.argv.length===2, 'Usage: node live.mjs');
  const [p,q]=verifyPair();
  assert.deepEqual(p.plan.addresses,q.plan.addresses);
  assert.notEqual(p.plan.id,q.plan.id);
  assert(p.after.arc.height<=q.plan.before.arc.height);
  assert(p.after.sol.payer.slot<=q.plan.before.sol.payer.slot);
  assert.equal(p.after.arc.nonce,q.plan.before.arc.nonce);
  assert.equal(exact(p.after.arc.recipient_wei),exact(q.plan.before.arc.recipient_wei));
  const [a,b,solana]=await Promise.all([arc(p),arc(q),sol(p,q)]);
  const cases=[p,q].map((v,i)=>{
    const leg=i?b:a, total=leg.credited_micro+solana[i].credited_micro;
    assert.equal(total,Number(UNIT));
    return {case:v.plan.case,id:v.plan.id,payload_sha256:hash(v),arc:leg,solana:solana[i],
      total_micro:total,total_test_USDC:total/Number(UNIT)};
  });
  console.log(JSON.stringify({status:'PASS',checked_at:new Date().toISOString(),
    reader:'HALTSEAL Payment Control Lab / public RPC check',sources:[ARC,SOL],cases,
    scope:'Two separate signed test cases, designated wallets and token accounts, bounded finalized windows. RPC observations and embedded keys do not authenticate the operators.'},null,2));
}
main().catch(err=>{console.error('No live verdict.',err.stack?.slice(0,750));process.exitCode=1});
