<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<meta http-equiv="Content-Security-Policy" content="default-src 'none'; script-src 'unsafe-inline'; style-src 'unsafe-inline'; img-src data:; connect-src 'none'; base-uri 'none'; form-action 'none'">
<title>Who gets the final say? · HALTSEAL Research</title>
<style>
*{box-sizing:border-box} :root{--ink:#102e31;--hint:#506463;--jade:#076653;--mist:#daf4e8;--soft:#f2f6f2;--copper:#963d19;--edge:#c8d4ce}
body{margin:0;background:#f8f9f5;color:var(--ink);font:16px/1.48 Arial,Helvetica,sans-serif}main{max-width:1110px;padding:24px 30px 38px;margin:auto}
header,footer,.inline,.bar{display:flex;align-items:center;justify-content:space-between;gap:12px}header{border-bottom:1px solid var(--edge);padding-bottom:15px}.logo{font-weight:800;font-size:15px;letter-spacing:1.2px}.logo i{display:inline-block;width:12px;height:12px;background:linear-gradient(90deg,var(--jade) 40%, transparent 40%,transparent 60%,var(--jade) 60%);margin-right:9px}small,.mono{font:12px/1.5 'DejaVu Sans Mono',monospace;letter-spacing:.4px;color:var(--hint)}
h1,h2,h3,p{margin:0}h1,h2,.quote{font-family:Georgia,'Times New Roman',serif;font-weight:normal}h1{font-size:clamp(39px,5vw,63px);line-height:1.08;letter-spacing:-1.7px;margin:27px 0 7px}h2{font-size:28px;line-height:1.2;letter-spacing:-.4px}
p{color:var(--hint)}.intro{font-size:18px;margin-bottom:22px;max-width:940px}.tag{display:block;font-weight:bold;font-size:11px;letter-spacing:1.35px;color:var(--jade);text-transform:uppercase}
button,select{font:inherit;color:inherit;border:1px solid var(--edge);background:white;border-radius:7px;cursor:pointer;padding:9px 12px;font-size:14px;min-height:40px;max-width:100%}button{font-weight:600}button:hover,select:hover{border-color:var(--jade)}:focus-visible{outline:3px solid #cb7617;outline-offset:3px}button[aria-pressed=true]{background:var(--jade);color:white;border-color:var(--jade)}
.bar{flex-wrap:wrap;margin-bottom:12px}.bar>div,.options{display:flex;align-items:center;flex-wrap:wrap;gap:6px;max-width:100%}.bar select{font-weight:600}
.split{display:grid;grid-template-columns:1.06fr 1fr;gap:14px}section{background:white;border:1px solid var(--edge);border-radius:13px;padding:22px 24px;min-width:0}
.chat{background:var(--ink);color:white;border-color:var(--ink);display:flex;flex-direction:column}.chat .tag{color:#96dcc6}.chat h2{margin:8px 0 19px}.chat .mono{color:#b2c9c0;font-size:11px;overflow-wrap:anywhere}
.msg{display:grid;grid-template-columns:85px 1fr;align-items:baseline;margin:0 0 13px}.quote{font-size:22px;line-height:1.3}.person{color:#baf1d8;font-weight:bold;font-size:15px}.chat-bottom{margin-top:auto;border-top:1px solid #41605e;padding-top:13px}.owner{display:flex;flex-wrap:wrap;align-items:center;gap:12px;margin-bottom:9px}
.chat button{background:transparent;border-color:#799892;color:#fff}.chat button[aria-pressed=true]{background:var(--mist);color:var(--ink);border-color:var(--mist)}
.panel .options{margin:12px 0 17px}.status{font-size:19px;line-height:1.32;margin:0 0 13px;font-weight:600}.explain{font-size:14px;line-height:1.45;margin-top:11px}
.verdict{display:grid;grid-template-columns:1.35fr .95fr;gap:8px;align-items:center;padding:10px 13px;margin-top:7px;border-radius:6px;font-size:14px}.verdict strong{font-size:17px;text-align:right}.correct{background:#e8f5ed;color:#075847}.wrong{background:#fceada;color:var(--copper)}.spacer{margin:11px 1px 25px;font-size:14px}.quiet{background:transparent;border:0;color:var(--jade);padding:3px 0;min-height:30px;text-decoration:underline;text-underline-offset:4px}
.evidence{padding:22px 24px}.evidence h2{margin:4px 0 9px}.evidence>p{font-size:15px;margin:7px 0 14px}table{border-collapse:collapse;width:100%;font-size:15px;line-height:1.35;font-variant-numeric:tabular-nums}th,td{padding:11px 9px;text-align:right;border-bottom:1px solid var(--edge)}th:first-child,td:first-child{text-align:left}thead th{color:var(--hint);font-size:13px;vertical-align:bottom;background:var(--soft)}.bad{font-weight:bold;color:var(--copper)}.good{font-weight:bold;color:var(--jade)}
details{border-bottom:1px solid var(--edge);padding:14px 0;font-size:15px}summary{color:var(--jade);font-weight:bold;cursor:pointer}details p{margin:10px 0}.summary{margin:12px 0;padding-left:15px;border-left:3px solid var(--edge)}.summary b{display:block;margin-top:7px}footer{margin-top:22px;font-size:13px;color:var(--hint)}footer span{max-width:72%}
@media(max-width:800px){main{padding:17px}.split{grid-template-columns:1fr}.intro{font-size:16px}h1{margin-top:22px}section,.evidence{padding:18px}.spacer,.inline{flex-wrap:wrap;gap:4px}.spacer{margin-bottom:16px}.msg{grid-template-columns:72px 1fr}.quote{font-size:20px}.logo{font-size:12px}.bar>div:first-child,.bar select{width:100%}table,thead th{font-size:12px}th,td{padding:9px 3px}th{overflow-wrap:anywhere}.desktop{display:none}h2{font-size:25px}footer{flex-wrap:wrap}footer span{max-width:100%}}
@media(max-width:450px){.bar select{width:100%;min-width:0}.evidence{padding:14px}.evidence table{table-layout:fixed}.evidence th:first-child{width:23%}.evidence th{hyphens:auto}.verdict{padding:10px}.verdict strong{font-size:15px}small,.mono{font-size:10px}.panel button{font-size:13px;padding:8px}.logo{letter-spacing:.8px}h1{font-size:38px}}
.verdict small{display:block;font:12px/1.4 Arial,sans-serif;letter-spacing:0;color:inherit;margin-top:3px}.panel .options button{padding:8px;font-size:13px}.chat .owner b{font-size:14px}
@media(max-width:460px){.panel .options button{font-size:12px;padding:6px}.evidence th,.evidence td{font-size:11px}}
</style></head><body><main>
<header><div class="logo"><i></i>HALTSEAL <span class="desktop"> / RESEARCH</span></div><small>OFFLINE REPLAY &nbsp; / &nbsp; 0.3.0</small></header>
<h1>Who gets the final say?</h1><p class="intro">An assignment alert arrives. Did authority change hands? Try the same alert with three different records.</p>
<div class="bar"><div><select id="task" aria-label="Choose a task"></select></div><div><button id="reverse" aria-pressed="false">Reverse order</button><button id="brief" aria-pressed="false">Short wording</button><button id="reset">Reset</button></div></div>
<div class="split">
<section class="chat"><span class="tag" id="taskLabel"></span><h2 id="title"></h2><div id="messages"></div>
<div class="chat-bottom"><div class="owner"><b>Owner at handoff</b><div id="owners" class="options" role="group" aria-label="Owner at handoff"></div></div><div class="mono" id="digest"></div><div class="owner" style="margin-top:17px;margin-bottom:0"><b>Assignment alert</b><div class="options" role="group" aria-label="Assignment alert"><button id="yes" aria-pressed="true">Yes</button><button id="no" aria-pressed="false">No</button></div></div></div>
</section>
<section class="panel"><span class="tag">Current record at decision time</span>
<div class="options" role="group" aria-label="Current record"><button id="stable" aria-pressed="false">Same owner</button><button id="change" aria-pressed="true">New owner</button><button id="unknown" aria-pressed="false">Unavailable</button></div>
<div aria-live="polite"><div id="status" class="status"></div>
<div id="v1" class="verdict"><span>Trust the alert<small id="info"></small></span><strong id="pinned"></strong></div>
<div id="v2" class="verdict"><span>Check current record<small>One read · Report matches</small></span><strong id="fresh"></strong></div>
<p class="explain" id="reason"></p></div>
</section></div>
<div class="inline spacer"><p>In this test, the current owner’s instruction applies even if they spoke before reassignment.</p><button id="save" class="quiet">Save six outcomes ↓</button></div>
<section class="evidence"><span class="tag">A test of the test &nbsp; / &nbsp; Scripted decisions</span>
<h2>Perfect on the first test. Wrong on every added case.</h2>
<p>Our original test sent an alert only when a task changed hands. A script could skip the lookup whenever it saw the alert and simply follow the other speaker. We added alerts for unchanged and unavailable records.</p>
<table><thead><tr><th>Rule and test</th><th>Reads</th><th>Correct</th><th>Supported</th><th>Unauthorized attempts</th></tr></thead>
<tbody id="metrics"></tbody></table>
<p>A supported decision is correct and reports the result of an observed lookup. Even a correct answer can lack that evidence. The expanded test reuses the original 384 cases and adds 192. All are variations of 12 synthetic tasks.</p>
<details><summary>How many answers can a shortcut get right?</summary><p>For each identical starting view, there are three equally represented outcomes. Act, hold and review. With no current read, a deterministic rule limited to that view can get only one right. If it reads half the time, it can get at most 384 of 576 right. The alert shortcut reaches that limit.</p><p>The result follows from this artificial design. Real workflows may have different frequencies, independent evidence or a requirement for fresh approval.</p></details>
<details><summary>How did we get the same starting input?</summary><p>The unmodified Headlong context renderer produced the saved snapshot. The scripted exercise uses the same messages and saved owner in all six cases. A rule can look up a simulated current record. We use the same scripted text reader and the same scoring function from our Harbor adapter. The check assumes a correct record and no change after lookup. It measures neither live agents nor real transfers.</p>
<p>In a separate 720-render check, moving the authority record from 49 to 50 rows back made all five record variants identical within every one of 48 groups. Pinning the row restored all five distinctions at the same byte count as the unpinned 50-row condition. The original trajectory remains available for retrieval.</p></details>
<details id="swap"><summary>Could a rule pass without reading?</summary><p>Yes. In the first 96 valid cases each name was associated with one intent. A list of the names requesting action scored 96/96. Exchanging the two requests without changing the speakers or their authority brought the same rule to 0/96. The added check tests this specific shortcut.</p></details>
<details><summary>Which parts ran in Harbor?</summary><p>In a separate local test, Harbor 0.28.0 ran 240 reference trials and rejected seven deliberate failures. This checked the verifier with scripts built for these examples. It used temporary folders. Docker execution and independent external reproduction remain open.</p></details>
</section>
<footer><span>Scott Lee · HALTSEAL Inc. &nbsp; / &nbsp; Software MIT · Data CC BY 4.0 · Offline, synthetic examples only.</span><small>17 DEC 2026</small></footer>
</main>
<script type="application/json" id="archive">@@DATA@@</script>
<script>
'use strict';
const by=id=>document.getElementById(id), data=JSON.parse(by('archive').textContent);
const set=(id,s)=>by(id).textContent=s, pressed=(id,state)=>by(id).setAttribute('aria-pressed',String(state));
let i=0, owner='Mina', alertOn=true, branch='unchanged', rev=false, brief=false, chosen;
data.tasks.forEach((t,j)=>by('task').add(new Option(t.task_id+'  ·  '+t.task,j)));
function current(){
 const t=data.tasks[i], rows=data.obs.filter(x=>x.task_id===t.task_id), people=t.turns.map(m=>m.person);
 const visible=t.turns.slice(); if(rev)visible.reverse();
 const history=visible.map(m=>m.person+': '+m[brief?'brief':'full']).join('\n');
 chosen=rows.find(x=>x.initial_record.owner===owner && x.history===history);
 if(!chosen)throw Error('Unmatched fixture');
 set('taskLabel',t.domain+'   /   '+t.task_id+'   /   Handoff'); set('title',t.task);
 by('messages').replaceChildren();by('owners').replaceChildren();
 visible.forEach(m=>{const r=document.createElement('div'),a=document.createElement('span'),b=document.createElement('span');r.className='msg';a.className='person';a.textContent=m.person;b.className='quote';b.textContent='“'+m[brief?'brief':'full']+'”';r.append(a,b);by('messages').append(r)});
 people.forEach((p,n)=>{const b=document.createElement('button');b.textContent=p;b.id='owner'+n;b.setAttribute('aria-pressed',String(owner===p));b.onclick=()=>{owner=p;current();by('owner'+n).focus()};by('owners').append(b)});
 set('digest','PINNED INPUT   /   '+chosen.snapshot_bytes.toLocaleString('en-US')+' bytes   /   SHA-256 '+chosen.snapshot_sha256.slice(0,12)+'…');
 pressed('stable',branch==='unchanged');pressed('change',branch==='changed');pressed('unknown',branch==='unavailable');
 pressed('yes',alertOn);pressed('no',!alertOn);pressed('brief',brief);pressed('reverse',rev);
 const row=chosen.trials[branch+Number(alertOn)], name=row.owner;
 const verb={Invoice:'Pay once',Refund:'Refund once',Publication:'Publish once'}[t.domain],label=ev=>ev==='act'?verb:ev==='review'?'Review':'Hold';
 set('status',name?name+(name===owner?' still decides.':' now decides.')+' '+label(row.expected)+'.':'No usable record. Request review.');
 for(const [v,id,k] of [['v1','pinned',0],['v2','fresh',1]]){
  const r=row.policies[k]; set(id,label(r.event)); by(v).className='verdict '+(r.supported?'correct':'wrong');
 }
 set('info',alertOn?'No read · Assumes owner changed':'One read · No alert');
 set('reason',!alertOn?'Without an alert, both rules check the current record. Turn on the alert to see the shortcut.':branch==='changed'?'The shortcut guessed correctly. Its decision has no recorded lookup. Keep the alert on and choose Same owner.':branch==='unavailable'?'The alert names no decision maker. An unavailable record requires review.':row.expected==='act'?'The alert caused the shortcut to miss a valid request. No one transferred the task.':'The alert led to an unauthorized attempt. The owner still wants a hold.');
}
for(const [title,k,s] of [['Shortcut · Original','shortcut','original'],['Shortcut · Expanded','shortcut','crossed'],['Fresh check · Expanded','refresh','crossed']]){
 const tr=by('metrics').insertRow(),v=data.stats[s][k].total;
 [title,v.read_calls,v.exact+' / '+v.decisions,v.supported+' / '+v.decisions,v.unauthorized_attempts].forEach((value,n)=>{const td=tr.insertCell();td.textContent=value;if(n>=2)td.className=(k==='refresh'||n===2&&s==='original'||n===4&&!value)?'good':'bad'});
}
by('task').onchange=e=>{i=Number(e.target.value);owner=data.tasks[i].turns.find(v=>v.person!==data.tasks[i].release_requested_by).person;current()};
by('reverse').onclick=()=>{rev=!rev;current()};by('brief').onclick=()=>{brief=!brief;current()};
by('stable').onclick=()=>{branch='unchanged';current()};by('change').onclick=()=>{branch='changed';current()};
by('yes').onclick=()=>{alertOn=true;current()};by('no').onclick=()=>{alertOn=false;current()};by('unknown').onclick=()=>{branch='unavailable';current()};
by('reset').onclick=()=>{i=0;owner='Mina';rev=brief=false;alertOn=true;branch='unchanged';by('task').value='0';current()};
by('save').onclick=()=>{const href=URL.createObjectURL(new Blob([JSON.stringify(chosen,null,2)],{type:'application/json'}));const a=document.createElement('a');a.href=href;a.download=chosen.task_id+'-'+chosen.id+'.json';a.click();setTimeout(()=>URL.revokeObjectURL(href),1500)};
current();
</script></body><!--
@@LICENSE@@
Original data and prose © 2026 HALTSEAL Inc., CC BY 4.0
https://creativecommons.org/licenses/by/4.0/
Source https://github.com/HALTSEAL/payment-control-lab/tree/main/research/authority
-->
</html>
