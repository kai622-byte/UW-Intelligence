'use strict';
const $ = selector => document.querySelector(selector);
const shapes = {
  book: '<path d="M12 6Q8 3 2 5v15q6-2 10 1 4-3 10-1V5q-6-2-10 1v15"/>',
  restart: '<path d="M3 4v6h6M3.5 10a9 9 0 1 1 .7 6"/>',
  check: '<path d="m4 12 5 5L20 6"/>',
  close: '<path d="m5 5 14 14M5 19 19 5"/>',
  right: '<path d="M3 12h18m-7-7 7 7-7 7"/>',
  left: '<path d="M21 12H3m7-7-7 7 7 7"/>',
  down: '<path d="m6 9 6 6 6-6"/>',
  next: '<path d="m9 6 6 6-6 6"/>',
  pin: '<path d="M20 10c0 6-8 12-8 12S4 16 4 10a8 8 0 1 1 16 0Z"/><circle cx="12" cy="10" r="2.6"/>',
  bed: '<path d="M2 4v16m20 0V11a3 3 0 0 0-3-3h-8v7M2 15h20"/><circle cx="6.5" cy="10.5" r="2.5"/>',
  hotel: '<path d="M2 21h20M5 21V3h14v18M10 21v-5h4v5M9 7h1m4 0h1m-6 4h1m4 0h1"/>',
  coin: '<circle cx="12" cy="12" r="10"/><path d="M15 8h-4a2 2 0 1 0 0 4h2a2 2 0 1 1 0 4H9m3-10v2m0 8v2"/>',
  phone:'<path d="m3 4 4-2 4 6-3 3q2 4 5 5l3-3 6 4-2 4C14 25-1 10 3 4Z"/>',
  search:'<circle cx="10" cy="10" r="7"/><path d="m15 15 6 6"/>',
  roof:'<path d="m2 12 10-9 10 9M5 10v11h14V10M15 5V3h3v5M10 21v-7h4v7"/>',
  drop:'<path d="M12 2C10 6 5 11 5 15a7 7 0 0 0 14 0c0-4-5-9-7-13ZM8.5 15a4 4 0 0 0 3 3"/>',
  storm:'<path d="M2 10h15a4 4 0 1 0-4-4M4 14h14a3 3 0 1 1-3 3M2 18h6"/>',
  people:'<circle cx="9" cy="8" r="4"/><path d="M2 21v-2a5 5 0 0 1 5-5h4a5 5 0 0 1 5 5v2M16 4a4 4 0 0 1 0 8m2 2q4 1 4 6"/>',
  van:'<rect x="4" y="3" width="16" height="16" rx="3"/><path d="M4 7h16M4 13h16M7 19v2m10-2v2M8 16h.5m7 0h.5"/>',
  cart:'<path d="M2 3h3l2 13h13l2-9H6M10 4h7"/> <circle cx="9" cy="20" r="1"/><circle cx="18" cy="20" r="1"/>',
  ledger:'<rect x="5" y="3" width="15" height="18" rx="2"/><path d="M3 7h4m-4 5h4m-4 5h4m1-14v18m3-14h5m-5 4h5"/>',
  folder:'<path d="M2 19V5a1 1 0 0 1 1-1h6l3 3h9a1 1 0 0 1 1 1v11a1 1 0 0 1-1 1H3a1 1 0 0 1-1-1Zm0-9h20"/>',
  mail:'<rect x="2" y="4.5" width="20" height="15" rx="2"/><path d="m3 6 9 7 9-7"/>',
  bulb:'<path d="M9 17c0-4-4-4-4-9a7 7 0 0 1 14 0c0 5-4 5-4 9H9Zm1 4h4"/>',
  award:'<circle cx="12" cy="9" r="7"/><path d="m8 15-2 7 6-3 6 3-2-7"/>',
  lock:'<rect x="4" y="10" width="16" height="11" rx="2"/><path d="M8 10V6a4 4 0 0 1 8 0v4"/>',
  file:'<path d="M5 2h9l5 5v15H5zM14 2v6h5M9 12h6m-6 5h6"/>'
};
function ico(name, size=18) {
  return `<svg width="${size}" height="${size}" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.85" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">${shapes[name]}</svg>`;
}
function btn(action, label, cls='', attrs='') {
  return `<button type="button" class="${cls}" data-act="${action}" ${attrs}>${label}</button>`;
}
function sprite(n, face=false) {
  return `<span aria-hidden="true" class="sprite ${face ? 'face' : ''}" style="background-position:${n%3*50}% ${Math.floor(n/3)*50}%"></span>`;
}
function esc(v) {
  return String(v).replaceAll('&','&amp;').replaceAll('"','&quot;').replaceAll('<','&lt;').replaceAll('>','&gt;');
}
const two = n => String(n).padStart(2,'0');
const money = n => '$' + n.toLocaleString('en-US', { maximumFractionDigits: 2 });
const mm = n => money(n) + 'M';
const phases = ['Investigate','Property','Casualty','Debrief'];
const labels = { calc:'Worksheet', scope:'Scope', offer:'Terms', guest:'Guest', worker:'Workers’ comp', auto:'Auto', excess:'Excess', cite1:'Evidence', cite2:'Evidence' };
const storageKey = 'night-audit-desk-v1';
let data = { current:0, files:CASES.map(Desk.fresh) }, saved=true;
try {
  const json = localStorage.getItem(storageKey);
  if (json) data = JSON.parse(json);
} catch { saved=false; }
function save() {
  try { localStorage.setItem(storageKey, JSON.stringify(data)); }
  catch { saved=false; }
}
let id, c, f;
function switchTo(i) {
  id = data.current = i;
  c = CASES[id];
  f = data.files[id];
}
switchTo(data.current);
let toastTimer;
function notice(msg) {
  clearTimeout(toastTimer);
  $('#notice').textContent = msg;
  toastTimer = setTimeout(() => $('#notice').textContent = '', 3300);
}
const modal = $('dialog');
let returnFocus, stack=[];
function openView(view, arg, push=true) {
  if (!modal.open) {
    returnFocus = document.activeElement?.dataset.act;
    stack = [];
  } else if (push) stack.push({ ...modalState, scroll: modal.scrollTop });
  modalState = {view, arg};
  const body = { exhibit, log:logView, guide, definition, cases:caseView, restart:restartView, review:reviewView }[view](arg);
  modal.innerHTML = `<div class="dialog-tools">${stack.length ? btn('back',ico('left',16)+'Back','link') : ''}${btn('close',ico('close',20),'circle','aria-label="Close"')}</div>${body}`;
  if (!modal.open) modal.showModal();
  modal.scrollTop = 0;
  $('#modalTitle').setAttribute('tabindex','-1');
  $('#modalTitle').focus({preventScroll:true});
}
let modalState;
function dismiss() {
  modal.close();
  stack = [];
  if (returnFocus) document.querySelector(`[data-act="${returnFocus}"]`)?.focus({preventScroll:true});
}
function back() {
  const prev = stack.pop();
  if (!prev) return dismiss();
  openView(prev.view, prev.arg, false);
  modal.scrollTop = prev.scroll;
}
function refs(ids) {
  return btn('refs:' + ids.join(','),ico('book',16)+'Coach’s guide','link');
}
function seal() {
  return `<svg class="seal" width="90" height="75" viewBox="0 0 105 80" fill="none" stroke="currentColor" stroke-width="1.4" aria-hidden="true">
    <path d="M1 31q7-5 16 0t16 0M1 37q7-5 16 0t16 0M1 43q7-5 16 0t16 0M1 49q7-5 16 0t16 0"/>
    <circle cx="67" cy="40" r="34"/><circle cx="67" cy="40" r="31"/><circle cx="67" cy="40" r="22" stroke-dasharray="1 2"/>
    <path d="M56 49h22m-18 0 4-19h6l4 19m-12-19h10l-5-5-5 5m3 0v5h4v-5m-6 6h8m-9 7 9-4m-10 9 11-5m-14-16-6-3m24 3 6-3M54 54q4-3 9 0t9 0 8 0"/>
    <path id="curve" d="M41 40a26 26 0 0 1 52 0" stroke="none"/><text fill="currentColor" stroke="none" font-size="7" font-weight="700" letter-spacing="2"><textPath href="#curve" startOffset="50%" text-anchor="middle">RECEIVED</textPath></text>
    <text x="67" y="69" text-anchor="middle" stroke="none" fill="currentColor" font-size="7" font-weight="700" letter-spacing="2">${c.year}</text></svg>`;
}
function render(scroll=true) {
  save();
  const stage=f.stage;
  document.title = c.name + ' · Night Audit';
  $('header').innerHTML = `<div class="wrap topline">
    <div class="brand"><img src="art/bell.svg" alt="" width="43" height="42">Night Audit</div>
    <nav aria-label="Case stages">${phases.map((name,i)=>{
      const done = i===0 ? f.seen.length===5 : i===3 ? f.filed : Desk.complete(id,f,i);
      const locked = f.filed ? i!==3 : (i===1 && !f.seen.length || i===2 && !Desk.complete(id,f,1) || i===3);
      return btn('stage:'+i,`<span>${done && i!==stage ? ico('check',14) : i+1}</span>${name}`,(stage===i?'current ':'')+(done?'done':''),(locked?'disabled ':'')+(i===stage?'aria-current="step"':''));
    }).join('')}</nav>
    <div class="tools">${btn('guide',ico('book')+'Guide','guide')}${btn('restart',ico('restart',19),'circle','title="Restart" aria-label="Restart"')}</div>
  </div>`;
  $('#desk').innerHTML = `<div class="wrap">
    <div class="case-head">
      <div><div class="eyebrow">${btn('cases','Case '+two(id+1)+' / 03 '+ico('down',14),'casebtn')}<i></i>${c.band}</div>
      <h1>${c.name}</h1></div>
      <div class="metrics"><span>${ico('pin')}${c.address}</span><span>${ico(id?'hotel':'bed')}${c.scale}</span><span>${ico('coin')}${c.sales} revenue</span></div>
    </div>
    ${stage===0?investigate():stage===3?debrief():underwrite()}
  </div>`;
  $('footer').innerHTML=`<div class="wrap"><span>Fictional underwriting exercise <b>·</b> No binding authority</span>
    <span>${saved?'Saved on this device':'Session only · storage unavailable'} <b>·</b> ${btn('restart','Restart','link')}</span></div>`;
  updateSandbox();
  if (scroll) {
    window.scrollTo(0,0);
    $('#desk').focus({preventScroll:true});
  }
}
function callCount() {
  const n=f.calls.length;
  return n<3 ? (2-n)+' call'+(n===1?'':'s')+' left' : (n-2)+' extra call'+(n===3?'':'s');
}
function investigate() {
  return `<div class="layout investigation">
    <section class="location">
      <div class="scenery ${c.image}">
        <img class="poster" src="art/${c.image}.webp" alt="Illustration of ${c.name}. Use the five markers to examine the file.">
        ${c.spots.map((s,i)=>btn('spot:'+i,ico(f.seen.includes(i)?'check':s.icon,22)+`<span>${s.name}</span>`,
          'marker '+(f.seen.includes(i)?'visited ':'')+(s.x<23?'west':s.x>75?'east':''),
          `style="left:${s.x}%;top:${s.y}%" aria-label="${s.name}${f.seen.includes(i)?', inspected':''}"`)).join('')}
        <div class="caption">${ico('search',17)}${f.seen.length===5?'All locations inspected':'Select a marker to investigate'}</div>
      </div>
      <div class="scene-bar">${btn('log',ico('folder',21)+'Evidence log <strong>'+f.seen.length+'/5</strong> '+ico('next',15),'open-log')}
      ${btn('calls',ico('phone',17)+callCount()+'<span class="pips" aria-hidden="true">'+[0,1].map(n=>`<i class="${f.calls.length>n?'used':''}"></i>`).join('')+'</span>','open-calls')}</div>
    </section>
    <aside class="paper dispatch">
      <div class="broker">${sprite(0,true)}<div><div class="kicker">Broker’s note</div><h2>Mara Ellis</h2></div>${seal()}</div>
      <blockquote>${c.broker}</blockquote>
      <div class="rule-title">${ico('file',16)} Submission</div>
      <dl>
        <dt>Applicant</dt><dd>${c.entity}</dd>
        <dt>Operator</dt><dd>${c.operator}</dd>
        <dt>Operations</dt><dd>${c.business}</dd>
        <dt>Requested</dt><dd>${['Property','guest liability','workers’ comp','commercial auto','excess'].map((word,i)=>(i===4?' & ':i?', ':'')+btn('definition:'+i,word,'definition')).join('')}</dd>
      </dl>
      <div class="dispatch-foot"><p>${c.mission}</p>
      ${btn('begin',f.seen.length?'Review property '+ico('right'):'Inspect the first lead '+ico('search'),'primary wide')}</div>
    </aside>
  </div>`;
}
function logView(calls) {
  return `<section class="pad"><div class="kicker">${c.name}</div><h2 id="modalTitle">${calls?'Make a call':'Evidence log'}</h2>
    <p>Read exhibits for free and pin one record per discipline. Two calls fit the deadline. Extra calls cost up to 4 points each. Favor new records that could change terms.</p>
    <div class="between log-head"><strong>${f.seen.length} of 5 inspected</strong><span>${ico('phone',15)} ${callCount()}</span></div>
    <div class="log-list">${c.spots.map((s,i)=>btn('spot:'+i,`
      ${sprite(calls?s.call.face:s.art,!!calls)}<span><b>${calls?s.call.role:s.name}</b><small>${calls?s.call.ask:s.sources.map(r=>r.title.split(' · ')[0]).join(' · ')}</small></span>
      ${f.calls.includes(i)?ico('phone'):f.seen.includes(i)?ico('check'):ico('next')}`,'record')).join('')}</div>
    ${refs([1,2,3,9,11,137])}
    </section>`;
}
function exhibitRecord(r,code) {
  const pinned = [1,2].filter(stage=>f.cite[stage]===code);
  const controls = f.filed?'':`<div class="record-choices">
    <span>Cite for</span>${[1,2].map(stage=>btn('pin:'+stage+','+code,(pinned.includes(stage)?ico('check',13):'')+phases[stage],'pin-choice',`aria-pressed="${pinned.includes(stage)}" aria-label="Cite ${r.title} for ${phases[stage]}"`)).join('')}
  </div>`;
  return `<article><h3>${r.title}</h3><p>${define(r.text)}</p>${controls}</article>`;
}
function exhibit(i) {
  const s=c.spots[i], asked=f.calls.includes(i), extra=f.calls.length>=2;
  return `<section class="pad exhibit">
    <div class="ex-head">${sprite(s.art)}<div><div class="kicker">Exhibit ${two(i+1)} · ${c.year}</div><h2 id="modalTitle">${s.name}</h2></div></div>
    ${s.sources.map((r,n)=>exhibitRecord(r,i+'-'+n)).join('')}
    <div class="interview">
      <div class="call-head">${sprite(s.call.face,true)}<div><div class="kicker">${s.call.role}</div><b>${s.call.ask}</b></div></div>
      ${asked?`<blockquote>“${s.call.reply}”</blockquote>${exhibitRecord(s.call.record,i+'-'+s.sources.length)}`:
      f.filed?'<small>Interview unavailable on a filed case.</small>':
      `<div class="between">${btn('call:'+i,ico('phone',16)+(extra?'Call overtime':'Make call'),'primary compact')}<small>${extra?'Over deadline · costs up to 4 points':callCount()+' · uses 1'}</small></div>`}
    </div>
    <div class="between">${refs(s.refs)}${btn('back',stack.length?'Back':'Return to file','outline')}</div>
  </section>`;
}
const glossary = {
  'Property & downtime':'Property concerns buildings, contents and income disrupted by covered damage. Replacement cost estimates rebuilding today. Business income depends on policy wording, continuing costs and lost earnings.',
  'Guest liability':'Reviews responsibility for third-party injuries or damage. An incident report is a lead. A claim is a request for recovery. A carrier loss run lists reported claims as of a date.',
  'Workers’ comp':'Insurance for work injuries. Check who hired, paid and supervised the worker. Employers liability is a separate coverage. An agency invoice or incident log alone cannot decide coverage.',
  'Commercial auto':'Check who drives, for whom and in whose vehicle. Non-owned use can include a personal car used for hotel errands. A contract or certificate does not replace the policy.',
  'Primary, excess & attachment':'Primary responds first. Excess is an additional layer. Attachment is the threshold for that layer. A form may require actual payment by specified insurance. A missing user or exclusion can still block recovery. A drop-down provision can let an upper layer respond below its usual threshold.',
  'Deductible, cap & retention':'A deductible is the part borne before insurance pays. A limit caps payment. A retained loss is an amount the insured bears. Collateral secures a payment obligation.',
  'Quote, bind & refer':'A conditional proposal requires specified evidence before commitment. Binding puts coverage into force. Referral seeks a decision from someone with appropriate expertise or authority. An endorsement changes a policy.',
  'Frequency, severity & reserve':'Frequency counts events per unit of exposure. Severity is cost per event. A reserve estimates an outstanding cost. Match dates, exposure and reporting rules before comparing managers.',
  'Portfolio & ownership':'A cohort groups sites by start date or another shared feature. Predecessor history comes from a prior owner. Runoff is the handling of old claims after a change. The obligor is the party that must pay.',
  'Revenue tiers':'Small is below $10M annual revenue. Middle is $10M through $1B. Large is above $1B. Apply portfolio checks above 100 hotels at any revenue. Escalate significant hazards in every tier.'
};
// Only wrap the first specialist term in a passage, to keep exhibits readable.
const terms = {
  'business income':0, 'replacement cost':0, 'claim numbers':1, 'workers’ comp':2,
  'non-owned':3, 'primary':4, 'excess':4, 'drop-down':4, 'deductible':5, 'collateral':5,
  'endorsement':6, 'binding':6, 'reserve':7, 'severity':7, 'obligor':8, 'runoff':8
};
const vocabulary=new RegExp('\\b('+Object.keys(terms).join('|')+')s?\\b','i');
function define(text) {
  return text.replace(vocabulary,(term,base)=>btn('definition:'+terms[base.toLowerCase()],term,'definition'));
}
function definition(i) {
  const [name,meaning]=Object.entries(glossary)[i];
  return `<section class="pad definition-view"><div class="kicker">Field guide</div><h2 id="modalTitle">${name}</h2><p>${meaning}</p>
    ${btn('back','Got it','primary compact')}</section>`;
}
function guide(ids) {
  const group=GUIDE[c.tier];
  const definitions=`<div class="definitions"><h3>Definitions</h3>${Object.entries(glossary).map(([k,v])=>`<details><summary>${k}</summary><p>${v}</p></details>`).join('')}</div>`;
  const all=[...new Set([1,2,3,9,11,...c.spots.flatMap(s=>s.refs),...Object.values(c.terms).flatMap(t=>t.refs),134,137])].sort((a,b)=>a-b);
  return `<section class="pad guide-view"><div class="kicker">Night Audit · ${c.band}</div><h2 id="modalTitle">${ids?'Coach’s guide':'Field guide'}</h2>
    ${ids?'':`<p>Underwrite one hotel, then follow it into a chain and a private equity portfolio. Each filed decision opens the next case.</p>
    <ol><li>Inspect five locations. Use two calls to test what the records leave open. Extra calls can cost points.</li>
    <li>Set terms for both disciplines and cite one record for each. Read the linked exhibits before choosing terms to earn full credit. You can change a citation any time before filing.</li>
    <li>Check the worksheet, try different assumptions, then file. Revise terms or restart the investigation after the debrief.</li></ol>
    <p>Earn 22 points for evidence, 8 for targeted calls, 20 for the calculation, 18 for property judgment and 32 for casualty. Multiple approaches can earn full marks.</p>`}
    ${ids?'':definitions}<h3>Workbook notes</h3>
    <p class="muted">Hotel Underwriting Guide · ${id===2?'Large schedules':c.band} sheet · ${c.sales} annual revenue</p>
    ${(ids||all).map((n,i)=>{
      const g=group[n];
      return `<details ${ids&&i===0?'open':''}><summary><span>${g.id} · Row ${g.row}</span>${g.title}</summary>
        <p>${g.firstAction}</p><h4>Evidence</h4><p>${g.evidence}</p><h4>Cross-check</h4><p>${g.verification}</p><p><em>${g.uncertainty}</em></p></details>`;
    }).join('')}
    <p class="muted">Reference codes point to the Source finder sheet in the project workbook. All people, operations, losses and coverage excerpts in this game are fictional. Training assumptions do not establish real rates, law, coverage or authority.</p>
    ${ids?definitions:''}</section>`;
}
function caseView() {
  return `<section class="pad"><div class="kicker">Your assignment</div><h2 id="modalTitle">Case files</h2><p>File a decision to open the next account. Revisit completed files any time.</p>
    ${CASES.map((item,i)=>{
      const locked = i && data.files[i-1].best===null;
      const file=data.files[i];
      return btn('case:'+i,`<img src="art/${item.image}.webp" alt=""><span><small>Case ${two(i+1)} · ${item.band}</small><b>${item.name}</b><small>${file.best===null?(locked?'Locked':phases[file.stage]):'Best '+file.best+'/100'} · ${item.scale}</small></span>${ico(locked?'lock':'next')}`,'record case-card',locked?'disabled':'');
    }).join('')}</section>`;
}
function restartView() {
  return `<section class="pad"><div class="kicker">Start again</div><h2 id="modalTitle">Restart this investigation?</h2><p>Clear the exhibits, calls and choices for ${c.name}. Your best result and unlocked cases stay available.</p>
    <div class="restart-actions">${btn('reset', 'Restart this case','primary')}${btn('close','Cancel','outline')}</div>
    <details><summary>Reset the entire game</summary><p>This clears all three files, scores and unlocks on this device.</p>${btn('resetAll','Clear all progress','danger')}</details></section>`;
}
const calcs = [
  {
    title:'The cost of closed rooms', refs:[29,30,31,32,33],
    text:'A leak closes 60 of 150 interchangeable rooms for 30 nights. Expect 70% occupancy every night. Each room sells for $180, with $30 of cost avoided for each lost sale.',
    ask:'How much room contribution is lost after saved costs?',
    fields:['Lost contribution · $'], hint:'Find normal demand and open capacity. Multiply only the nightly shortfall by 30 nights and by the room rate less the avoided cost.',
    work:'150 × 70% = 105 rooms in demand. 90 stay open. The 15 displaced bookings each night cost 450 room nights × $150 = $67,500. This estimate of room contribution does not determine an insurance payout. Check room mix, group cancellations, waiting periods and policy language.'
  },
  {
    title:'Two very different books', refs:[108,109,110,111,112],
    text:'Alder reports 24 guest claims over 600,000 occupied nights. Birch reports 12 over 150,000. Both runs cover the same year.',
    ask:'Find the reported claims per 10,000 occupied nights.',
    fields:['Alder · per 10,000','Birch · per 10,000'], hint:'Divide claims by occupied nights for that manager, then multiply by 10,000. Enter decimals, not percentages.',
    work:'Alder has 24 ÷ 600,000 × 10,000 = 0.40. Birch has 12 ÷ 150,000 × 10,000 = 0.80. Birch reports twice the frequency. Check reporting rules, hotel use and severity before assigning cause.'
  },
  {
    title:'One storm, eight hotels', refs:[114,118,119,127],
    text:'Each of eight hotels has $30M declared value and $6M eligible wind loss. Deduct 5% of value at each affected site. Then apply a single $25M storm limit.',
    ask:'Allocate the $48M loss. Enter millions of dollars.',
    fields:['Deductibles · $M','Insurer pays · $M','Above limit · $M'], hint:'Find one site’s deductible on $30M, then multiply by eight. Apply the cap once to all remaining loss. The excess over that cap stays with the owner.',
    work:'8 × $1.5M = $12M within deductibles. Of the remaining $36M, the insurer pays $25M and $11M exceeds the cap. The owner retains $23M. A 2% deductible alone still pays $25M. At 5% with a $50M cap, payment rises to $36M.'
  }
];
function worksheet() {
  const t=calcs[id], done=f.solved||f.shown;
  return `<div class="between"><span class="kicker">Calculation · 20 pts</span>${refs(t.refs)}</div>
    <h2>${t.title}</h2><p>${define(t.text)}</p>
    ${done?`<div class="solution"><h3>${f.shown?'Worked solution':'Correct'} · ${f.shown?8:f.attempts>1?16:20}/20</h3><p>${t.work}</p></div>
      <div class="between"><h3>Try another scenario</h3>${btn('baseline','Restore figures','link')}</div>${sandbox()}`:
      `<form id="math"><b>${t.ask}</b><div class="fields">${t.fields.map((label,i)=>`<label>${label}<input type="text" inputmode="decimal" autocomplete="off" maxlength="18" required name="field${i}" data-num="${i}" value="${esc(f.inputs[i]||'')}"></label>`).join('')}</div>
        <details><summary>${ico('bulb',17)} Get a hint</summary><p>${t.hint}</p></details>
        <p id="feedback" role="status"></p>
        <div class="between"><button class="primary">Check figures ${ico('check',17)}</button>
        ${btn('solution','Show solution · 8 pts','link')}</div></form>`}
    `;
}
function sandbox() {
  const presets=[
    [['Occupancy',20,100,70,'%'],['Closed rooms',0,150,60,'']],
    [['Alder claims',0,48,24,''],['Birch claims',0,24,12,'']],
    [['Deductible',1,10,5,'%'],['Event limit',5,60,25,'M']]
  ];
  return `<div class="sliders">${presets[id].map(([name,min,max,val,unit],i)=>`<label>${name}<output id="out${i}">${val}${unit}</output><input aria-label="${name}" type="range" id="slider${i}" min="${min}" max="${max}" value="${val}"></label>`).join('')}</div>
    <div id="sandbox" aria-live="polite"></div><small>Practice only. Filed figures stay at the original assumptions.</small>`;
}
function updateSandbox() {
  if (!$('#sandbox')) return;
  const a=+$('#slider0').value, b=+$('#slider1').value;
  $('#out0').textContent = a+(id===1?'':'%');
  $('#out1').textContent = id===2?mm(b):b;
  let result, bars;
  if (id===0) {
    const { demand,open,lost,contribution }=Desk.closure(a,b);
    bars=[['Demand',demand,demand/150],['Open',open,open/150]];
    result = lost.toLocaleString('en-US')+' lost room nights · '+money(contribution)+' lost';
  } else if (id===1) {
    const [x,y]=Desk.frequency(a,b);
    bars=[['Alder',x.toFixed(2),x/1.6],['Birch',y.toFixed(2),y/1.6]];
    result = (Math.abs(x-y)<1e-7?'Same frequency':(x>y?'Alder':'Birch')+' reports more per 10,000');
  } else {
    const w=Desk.wind(a,b);
    bars=[['Deductibles',mm(w.deductibles),w.deductibles/48],['Payment',mm(w.paid),w.paid/48],['Above cap',mm(w.over),w.over/48]];
    result=mm(w.retained)+' retained by owner';
  }
  $('#sandbox').innerHTML=bars.map(([name,value,width])=>`<div class="bar"><span>${name}</span><i><b style="width:${100*width}%"></b></i><strong>${value}</strong></div>`).join('')+`<b>${result}</b>`;
}
const pages = () => Desk.pages(id,f.stage);
const currentKey = () => pages()[f.page[f.stage]];
const citation = stage => Desk.records(c,f).find(r=>r.code===f.cite[stage]);
function underwrite() {
  const k=currentKey(), stage=f.stage, list=pages();
  const last = k.startsWith('cite'), next = !last?'Continue':!Desk.complete(id,f,stage)?'Finish open items':stage===1?'Review casualty':'Review decision';
  return `<div class="layout review">
    <section class="paper work">
      <div class="steps" aria-label="${phases[stage]} sections">${list.map((key,i)=>btn('page:'+i,
        (Desk.ready(f,key)?ico('check',14):'')+labels[key],key===k?'active':'',key===k?'aria-current="step"':'')).join('')}</div>
      <div class="workspace">${k==='calc'?worksheet():last?citeView():termView(k)}</div>
      <div class="work-foot between">${btn('prev',ico('left',16)+' Back','link')}
        ${k==='calc'&&!Desk.ready(f,k)?'':btn('next',next+' '+ico('right',17),'primary',!Desk.ready(f,k)?'disabled':'')}</div>
    </section>
    <aside class="field"><div class="field-header"><h2>${phases[stage]} file</h2>${btn('log',ico('folder',17)+' '+f.seen.length+'/5','outline','aria-label="Open evidence log"')}</div>
      <div class="shortcut-list">${c.spots.map((s,i)=>btn('spot:'+i,sprite(s.art)+'<span>'+s.name+'</span>'+ico(f.calls.includes(i)?'phone':f.seen.includes(i)?'check':'next',16),'shortcut')).join('')}</div>
      <div class="between side-foot">${btn('calls',ico('phone',16)+callCount(),'link')}${btn('stage:0','Hotel view '+ico('next',15),'link')}</div>
      <div class="notes">${fileSummary(stage)}</div>
      ${Desk.complete(id,f,1)&&Desk.complete(id,f,2)?btn('review','Review decision '+ico('right',16),'gold wide'):''}
    </aside>
  </div>`;
}
function termView(k) {
  const t=c.terms[k], s=c.spots[t.spot];
  return `<div class="between"><span class="kicker">${phases[f.stage]} · File decision</span>${refs(t.refs)}</div>
    <h2>${t.title}</h2><p>${define(t.brief)}</p>
    ${btn('spot:'+t.spot,ico('folder',17)+(f.seen.includes(t.spot)?'Reopen ':'Inspect ')+s.name+ico('next',14),'link evidence-link')}
    <div class="options">${t.options.map((o,i)=>btn('choose:'+i,`<i>${f.picks[k]===i?ico('check',15):''}</i><span><b>${o.label}</b>${o.detail}</span>`,'option',`aria-pressed="${f.picks[k]===i}"`)).join('')}</div>`;
}
function citeView() {
  const stage=f.stage, r=citation(stage);
  return `<div class="between"><span class="kicker">${phases[stage]} · File note</span>${refs([11,133,134])}</div>
    <h2>Cite a record</h2><p>Which source best supports your ${phases[stage].toLowerCase()} terms? Select one record from your investigation. You can still inspect locations and make calls.</p>
    ${btn('log',ico('folder',17)+'Evidence log '+ico('next',14),'link evidence-link')}
    <div class="cite-list">${Desk.records(c,f).map(rec=>btn('cite:'+rec.code,`<span>${rec.title}</span>${r?.code===rec.code?ico('check',17):''}`,'cite',`aria-pressed="${r?.code===rec.code}"`)).join('')}</div>
    <div id="source-text" aria-live="polite">${r?`<h3>${r.title}</h3><p>${r.text}</p>`:''}</div>`;
}
function fileSummary(stage,full=false) {
  return `<h3>${full?phases[stage]:'Draft note'}</h3>`+Desk.pages(id,stage).map((key,i)=>{
    const t=c.terms[key];
    const answer = !Desk.ready(f,key)?'Open':key==='calc'?['$67,500 lost','0.40 vs 0.80 per 10,000','$25M paid · $23M retained'][id]:
      t ? (full?t.options[f.picks[key]].detail:t.options[f.picks[key]].label):citation(stage).title;
    return btn('edit:'+stage+','+i,`<small>${labels[key]}</small><span>${answer}</span>${ico('next',14)}`,'summary-row');
  }).join('');
}
function reviewView() {
  return `<section class="pad final-review"><div class="kicker">${c.name}</div><h2 id="modalTitle">File your decision</h2><p>Select any line to revise it. Filing reveals the incident and opens your debrief.</p>
    ${fileSummary(1,true)}${fileSummary(2,true)}<div class="between review-foot">${btn('close','Keep editing','link')}${btn('file','File decision '+ico('right',17),'primary')}</div></section>`;
}
function propertyChart() {
  const { demand, open }=Desk.closure();
  const comparisons=[
    { title:'Demand during the closure', text:'On a sold-out night, all 60 closed rooms displace bookings. The baseline displaces only 15. Confirm the dates before setting an income limit.',
      rows:[['Open rooms',open],['Usual demand',demand],['Sold out',150]], format:String },
    { title:'Water incidents per hotel', text:'Ten of the eleven leaks came from the six older hotels. The sample is small. Compare materials and repairs before attributing the pattern to either manager.',
      rows:[['Alder · old',6/4],['Alder · new',1/12],['Birch · old',4/2],['Birch · new',0]], format:n=>n.toFixed(2) },
    { title:'Owner share of the storm', text:'Meridian has $15M before other obligations. Even the higher event limit leaves little room for collateral or debt. Test the actual borrower’s funds.',
      rows:[['5% · $25M',Desk.wind().retained],['2% · $25M',Desk.wind(2).retained],['5% · $50M',Desk.wind(5,50).retained],['Funds',15]], format:mm }
  ];
  const model=comparisons[id];
  const largest=Math.max(...model.rows.map(r=>r[1]));
  return `<article class="comparison"><div class="kicker">Stress test</div><h3>${model.title}</h3>
    ${model.rows.map(([name,value])=>`<div class="bar"><span>${name}</span><i><b style="width:${100*value/largest}%"></b></i><strong>${model.format(value)}</strong></div>`).join('')}
    <p>${model.text}</p></article>`;
}
function debrief() {
  const score=Desk.score(c,f);
  const rank=score.total>=90?'Lead underwriter':score.total>=75?'Sound judgment':score.total>=55?'Review requested':'Reopen the file';
  const end=data.files.every(x=>x.best!==null);
  return `<section class="results">
    <div class="outcome">
      <div class="paper incident"><div class="ex-head">${sprite([1,6,7][id])}<div><div class="kicker">After filing</div><h2>${['Water on three','The canceled block','The coastal test'][id]}</h2></div></div>
      <p>${c.story}</p><p class="impact">${impact()}</p>
      <p><b>What could change the decision?</b> ${c.turn}</p></div>
      <div class="field scoreboard">
        <div class="kicker">${ico('award',20)} ${rank}</div>
        <div class="total">${score.total}<small> / 100</small></div>
        ${[['Evidence',score.evidence,22],['Calls',score.time,8],['Calculation',score.math,20],['Property',score.property,18],['Casualty',score.casualty,32]].map(([name,n,max])=>
          `<div class="bar">${name}<i><b style="width:${100*n/max}%"></b></i><strong>${n}/${max}</strong></div>`).join('')}
        <div class="between">${btn('revise',ico('restart',16)+'Revise terms','link')}
        ${btn(id<2?'case:'+(id+1):'cases',id<2?'Next case '+ico('right',16):'All case files','gold')}</div>
      </div>
    </div>
    ${end?`<div class="campaign">${ico('award',24)} Three files complete · Personal best ${data.files.reduce((a,b)=>a+b.best,0)}/300 ${btn('cases','View cases','link')}</div>`:''}
    <div class="lessons">${[1,2].map(stage=>`<section class="paper">
      <div class="between"><h2>${phases[stage]}</h2>${btn('revise:'+stage,'Revise '+ico('right',16),'link')}</div>
      ${Desk.pages(id,stage).filter(k=>c.terms[k]).map(key=>{
        const o=Desk.outcome(c,f,key);
        return `<article><div class="between"><span class="kicker">${c.terms[key].title}</span><b class="${o.points?'good':'bad'}">${o.points}/${o.max}</b></div><h3>${o.label}</h3><p>${o.feedback}</p>${refs(c.terms[key].refs)}</article>`;
      }).join('')}
      <article><div class="between"><span class="kicker">Cited evidence</span><b>${stage===1?score.cited[0].p:score.cited[1].c}/6</b></div>
        <h3>${score.cited[stage-1].title}</h3><p>${score.cited[stage-1].reason}${(stage===1?score.cited[0].p:score.cited[1].c)===0?' Pick a direct record relevant to '+phases[stage].toLowerCase()+' to support those terms.':''}</p>
        ${btn('spot:'+score.cited[stage-1].i,'View exhibit '+ico('next',14),'link')}</article>
      ${stage===1?propertyChart():''}
      </section>`).join('')}</div>
    <section class="paper audit"><div class="between"><h2>Desk review</h2>${btn('log',ico('folder',16)+'Evidence log','link')}</div>
    <p>${f.seen.length}/5 exhibits inspected · ${f.seen.length*2}/10 points. ${f.calls.length===0?'No interviews. A targeted call could have tested an assumption.':'You called the '+f.calls.map(i=>c.spots[i].call.role.toLowerCase()).join(' and the ')+'.'}
    ${f.calls.some(i=>c.spots[i].call.repeat)?'The '+c.spots[f.calls.find(i=>c.spots[i].call.repeat)].call.role.toLowerCase()+' repeated evidence already in the file. Spend that call on an unresolved gap.':''}
    ${f.calls.length>2?'Overtime delayed the proposal. Extra calls used up to four time points each.':''}</p>
    <p><b>${score.math}/20 · ${f.shown?'Worked example':f.attempts>1?'Corrected calculation':'First pass'}</b> · ${calcs[id].work}</p>
    <div class="between">${btn('restart','Restart investigation','outline')}${btn('revise','Revise from file','primary')}</div></section>
  </section>`;
}
function impact() {
  const good=k=>{ const result=Desk.outcome(c,f,k); return result.points===result.max; };
  const property=[
    good('scope')&&good('offer')?'Your repair and value checks keep the leak in view. Sold-out nights can exceed the normal-month estimate.':'The repeat outage exposes the cost of relying on a refresh or an untested recovery period.',
    good('scope')&&good('offer')?'Your inspection plan targets the older pipe stock. Testing the convention contract captures the lost block.':'The age pattern or cancellation clause escaped your terms. Both matter to the loss.',
    f.picks.offer===1?'Your proposed higher cap would leave $12M with the owner, subject to approval.':'The selected cap leaves $23M with the owner, above the $15M on hand.'
  ][id];
  const casualty=[
    good('guest')&&good('worker')?'Your file keeps the guest notice and the cleaner’s employment review separate.':'The two reports need separate handling. Your note leaves at least one duty unresolved.',
    good('guest')?'Your comparison allows for a changed reporting basis at renewal.':'The new retained files change the count behind your manager comparison.',
    good('auto')&&good('excess')?'The third passenger is already in your event total. The user gap still requires written resolution.':'Reconcile all three passenger costs against one accident limit and check who borrowed the van.'
  ][id];
  return property+' '+casualty;
}
function goStage(stage, page) {
  if (stage!==f.stage || page!==f.page[stage]) $('#notice').textContent='';
  if (modal.open) dismiss();
  f.stage=stage;
  if (page!==undefined) f.page[stage]=page;
  render();
}
function doAction(action) {
  const [verb,arg]=action.split(':'), n=Number(arg);
  const update = () => {
    render(false);
    document.querySelector(`[data-act="${action}"]`)?.focus({preventScroll:true});
  };
  switch (verb) {
    case 'close': return dismiss();
    case 'back': return back();
    case 'guide': case 'restart': case 'cases': case 'log': return openView(verb);
    case 'calls': return openView('log',true);
    case 'definition': return openView('definition',n);
    case 'review': return openView('review');
    case 'pin': {
      if(f.filed) return;
      const [stage,code]=arg.split(',');
      // One primary record per discipline. Switch without unsetting a completed stage.
      f.cite[stage]=code;
      const scroll=modal.scrollTop;
      openView('exhibit',modalState.arg,false);
      modal.scrollTop=scroll;
      modal.querySelector(`[data-act="${action}"]`).focus({preventScroll:true});
      render(false);
      break;
    }
    case 'refs': return openView('guide',arg.split(',').map(Number));
    case 'case':
      if (n>0 && data.files[n-1].best===null) return;
      switchTo(n);
      return goStage(f.stage);
    case 'resetAll':
      data.files=CASES.map(Desk.fresh);
      switchTo(0);
      return goStage(0);
    case 'reset':
      data.files[id]={...Desk.fresh(),best:f.best};
      switchTo(id);
      return goStage(0);
    case 'begin':
      if (f.seen.length) return goStage(1);
      return doAction('spot:0');
    case 'spot':
      if (!f.filed && !f.seen.includes(n)) {
        f.seen.push(n);
        openView('exhibit',n);
        render(false);
      } else openView('exhibit',n);
      break;
    case 'call':
      if (f.filed||f.calls.includes(n)) return;
      f.calls.push(n);
      openView('exhibit',n,false);
      render(false);
      $('.interview').scrollIntoView({block:'nearest'});
      break;
    case 'stage': return goStage(n);
    case 'page': return goStage(f.stage,n);
    case 'edit': return goStage(...arg.split(',').map(Number));
    case 'choose':
      f.picks[currentKey()]=n;
      update();
      break;
    case 'cite':
      f.cite[f.stage]=arg;
      update();
      break;
    case 'prev':
      if (f.page[f.stage]===0) return goStage(f.stage-1);
      return goStage(f.stage,f.page[f.stage]-1);
    case 'next': {
      const p=f.page[f.stage]+1;
      if (p<pages().length) return goStage(f.stage,p);
      const incomplete=pages().findIndex(k=>!Desk.ready(f,k));
      if (incomplete>=0) return goStage(f.stage,incomplete);
      if (f.stage===1) return goStage(2);
      return openView('review');
    }
    case 'solution':
      f.shown=true;
      return render(false);
    case 'baseline':
      for(const input of document.querySelectorAll('.sliders input')) input.value=input.defaultValue;
      return updateSandbox();
    case 'file':
      if (!Desk.complete(id,f,1)||!Desk.complete(id,f,2)) return;
      f.filed=true;
      f.best=Math.max(f.best||0,Desk.score(c,f).total);
      return goStage(3);
    case 'revise':
      f.filed=false;
      return goStage(n||1,0);
  }
}
document.addEventListener('click',e=>{
  const el=e.target.closest('button[data-act]');
  if (el) doAction(el.dataset.act);
  if (e.target===modal && !e.target.closest('.pad')) {
    const b=modal.getBoundingClientRect();
    if (e.clientX<b.left||e.clientX>b.right||e.clientY<b.top||e.clientY>b.bottom) dismiss();
  }
});
modal.addEventListener('cancel', e=>{e.preventDefault();back();});
document.addEventListener('input',e=>{
  if (e.target.dataset.num!==undefined) {
    f.inputs[Number(e.target.dataset.num)] = e.target.value;
    e.target.removeAttribute('aria-invalid');
    save();
  }
  if (e.target.type==='range') updateSandbox();
});
document.addEventListener('submit',e=>{
  if(e.target.id!=='math') return;
  e.preventDefault();
  const checks=Desk.check(id,f.inputs);
  f.attempts++;
  if (checks.every(Boolean)) {
    f.solved=true;
    render(false);
    $('.solution').scrollIntoView({block:'nearest'});
    notice('Figures checked · '+(f.attempts===1?'20':'16')+' points');
  } else {
    save();
    checks.forEach((ok,i)=>$(`[data-num="${i}"]`).setAttribute('aria-invalid',String(!ok)));
    $('#feedback').textContent='Check '+checks.map((ok,i)=>ok?'':calcs[id].fields[i].split(' · ')[0]).filter(Boolean).join(' and ')+'. '+calcs[id].hint+' Retry for 16 points.';
    $('[aria-invalid="true"]').focus();
  }
});
render();
