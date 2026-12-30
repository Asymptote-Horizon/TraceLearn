export function mount(root,api=null){
const icon=(n,s=18)=>'<svg aria-hidden="true" width="'+s+'" height="'+s+'" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round">'+window.glyphs[n].map(([tag,attrs])=>'<'+tag+' '+Object.entries(attrs).map(([k,v])=>k+'="'+v+'"').join(' ')+'/>').join('')+'</svg>'
const esc=s=>String(s??'').replaceAll('&','&amp;').replaceAll('<','&lt;').replaceAll('>','&gt;').replaceAll('"','&quot;')
const btn=(action,title,i='',cls='')=>`<button type="button" data-a="${esc(action)}" class="${cls}">${i?icon(i):''}${esc(title)}</button>`
const brand=`<div class="brand">${icon('Layers',32)} TraceLearn</div>`
const student='Aarav Patil',teacher='Dr. Neha Rao'
const refs=[{name:'Course notes · Graph traversal',text:'Breadth first search explores a graph one level at a time. A queue stores vertices that have been discovered but not yet processed. Each edge is examined at most twice in an undirected graph.'},{name:'Lab manual · Binary search',text:'while low <= high: mid = (low + high) // 2 if arr[mid] == target: return mid'},{name:'Course notes · Databases',text:'A primary key uniquely identifies each row in a table. A foreign key links a record to a row in another table.'}]
const seed=[
['Graph traversal report',student,'Breadth first search explores a graph one level at a time. I used it to find how many bus changes I need between two stops. A queue stores vertices that have been discovered but not yet processed. I marked each stop when adding it to the queue. Otherwise two routes could add the same stop before I reach it. This gave the shortest trip by number of stops, even though the fastest trip might take a different route.','Pending','I used a chatbot to check grammar. The graph and tests are mine.'],
['Binary search.py','Isha Kulkarni','def find(arr, target):\n    low, high = 0, len(arr)-1\n    while low <= high:\n        mid = (low + high) // 2\n        if arr[mid] == target: return mid\n        if arr[mid] < target: low = mid+1\n        else: high = mid-1\n    return -1','Pending'],
['Database design',student,'A primary key uniquely identifies each row in a table. In my attendance schema I use a combination of session ID and student ID. This prevents duplicate entries when someone presses submit twice.','Appealed'],
['Sorting lab','Kabir Shah','I shuffled ten integers, then counted swaps after each pass. Sorted input needed just one pass when I enabled early exit.','Accepted'],
['Shortest paths','Meera Joshi','I compared two paths across the campus. The shortest route in metres has three turns, while the path with fewer turns runs along the boundary wall.','Pending'],
['Queue simulation','Vihaan More','A customer enters at the rear of the queue and the cashier serves from the front. I recorded waiting time in seconds.','Accepted']
].map(([title,owner,text,status,disclosure],i)=>({id:i+1,title,owner,text,status,disclosure,code:i===1,source:'Demo submission',events:[['Submitted',owner,''],...i===2?[['Revision requested',teacher,'Please cite the definition and explain your key choice.'],['Appealed',owner,'The first line is from our notes. My composite key example shows the design choice.']]:status==='Accepted'?[['Accepted',teacher,'Explanation reviewed.']]:[]]}))
const key='folio-v1'
let busy=false
let db=api?{rows:[],refs:[]}:JSON.parse(localStorage.getItem(key)||'null')||{rows:seed,refs},faculty=true,view='login',filter='All',item,tab='Evidence',query='',error='',selected=-1
const save=()=>{try{localStorage.setItem(key,JSON.stringify(db))}catch{error='Browser storage full. Export your report before closing.'}}
const mine=()=>db.rows.filter(r=>faculty||r.owner===student)
const sources=r=>api?r.analysis.checked.map(name=>({name})):db.refs.concat(db.rows.filter(x=>x.id!==r.id).map(x=>({name:'Submission #'+x.id,text:x.text})))
const report=r=>{
 if(!api)return window.analyze(r.text,sources(r),r.code)
 const result=r.analysis
 // JavaScript offsets are UTF-16. Only derive highlight boundaries locally.
 return {...result,covered:new Set(result.covered),get words(){return window.analyze(r.text,[],r.code).words}}
}
const pct=r=>r.score===null?'—':r.score+'%'
const pill=s=>`<span class="pill ${s.split(' ')[0]}">${esc(s)}</span>`
const field=(label,name,placeholder='',required=true)=>`<label>${label}<textarea name="${name}" ${required?'required':''} placeholder="${esc(placeholder)}"></textarea></label>`
const art=`<div class="specimen"><div><small>EXAMPLE &nbsp; / &nbsp; RUN A17</small><span>Accuracy</span></div>
 <div><span>Reported test</span><i style="--value:94.2%"></i><b>94.2%</b></div>
 <div><span>Logged test</span><i style="--value:82.7%"></i><b>82.7%</b></div>
 <p>94.2% appears in the validation row. Which split did the student mean?</p></div>`
function traceCheck(k,r){
 const alternate=k.alternatives||[]
 return `<details><summary>How was this checked?</summary>
 <p>Report line ${k.line}</p><blockquote>${esc(r.text.split(/\r?\n/)[k.line-1]||'')}</blockquote>
 <p>Look for one CSV record with the same run, split and metric. Compare the percentages without rounding.</p>
 ${k.row?`<p>Row ${k.row} · ${esc(k.run)} / ${esc(k.split)} / ${esc(k.metric)} → ${esc(k.recorded)}%</p>`:'<p>Missing or ambiguous evidence. Check the run, split, metric and percentage range.</p>'}
 ${alternate.map(x=>`<p>Row ${x.row} · The reported value also appears under <b>${esc(x.split)}</b> for this run and metric.</p>`).join('')}
 <p>The log was supplied with the work. This check cannot establish why two values differ.</p></details>`
}
function login(){return `<main class="login"><section>${brand}<div><small>ENGINEERING ASSESSMENTS</small><h1>Trace the work.<br><em>Check the evidence.</em></h1><p>Compare a report with the submitted results, then ask the student to explain what changed.</p></div>${art}</section>
<article><div class="entry">${error?'<p role="alert">'+esc(error)+'</p>':''}<div class="tile">${icon('Building2',26)}</div><h2>Open a workspace</h2><p>Choose a profile to try the review process.</p>
<p class="school">MIT Academy of Engineering · SY BTech</p>
<label>Sign in as</label>${[true,false].map(f=>`<button data-a="${f?'faculty':'student'}" class="role ${faculty===f?'active':''}"><b class="avatar">${f?'NR':'AP'}</b><span>${f?'Faculty':'Student'}<sub>${f?teacher:student}</sub></span><i></i></button>`).join('')}
${api?'<label>Profile passphrase (if configured)<input type="password" id="pass" autocomplete="off"></label>':''}${btn('enter','Enter workspace','ArrowRight','primary wide')}<p class="hint">${icon('Database',15)} ${api?'Shared demo · Use sample data only':'Demo data stays in this browser.'}</p></div></article></main>`}
const policies={proofreading:'Disclosed proofreading only',none:'No generative assistance',disclosed:'Declared assistance permitted'}
let results=[]
function validationPage(){
 const passed=results.filter(r=>r.passed).length
 return `<div class="heading"><div><small>REPRODUCIBLE CHECKS</small><h2>${passed} of ${results.length} checks passed</h2></div>${btn('validation','Run again','RefreshCw','primary')}</div><p>These synthetic cases test software behaviour. They do not estimate AI detection accuracy. Timings measure analysis only.</p><div class="panel pad results"><table><thead><tr><th>Case</th><th>Expected</th><th>Actual</th><th>ms</th></tr></thead><tbody>${results.map((r,i)=>`${i%4===0?'<tr><th colspan="4">'+esc(r.group)+'</th></tr>':''}<tr><td>${esc(r.label)}</td><td>${esc(String(r.expected))}</td><td class="${r.passed?'pass':'fail'}">${r.passed?'✓':'×'} ${esc(String(r.actual))}</td><td>${r.ms}</td></tr>`).join('')}</tbody></table></div>`
}
function policyPage(){
 return `<small>COURSE SETTINGS</small><h2>Assessment policy</h2><div class="split"><form class="panel pad" id="policy"><h3>Allowed AI assistance</h3><p>New submissions keep a copy of the selected rule. Changes leave earlier reviews intact.</p><label>Rule<select name="policy">${Object.entries(policies).map(([k,v])=>'<option value="'+k+'" '+(k===db.policy?'selected':'')+'>'+v+'</option>').join('')}</select></label><button class="primary">Save policy</button></form><div class="panel pad"><h3>Moodle assignments</h3><p>Read assignment names from a configured course. Student files stay in Moodle.</p>${btn('moodle','Fetch assignments','FolderSync')}<p id="courses" aria-live="polite"></p></div></div>`
}
function rewritePanel(r){
 if(!api)return `<h3>Text manipulation indicators</h3><p>Not available in offline mode</p>`
 const rw=r.analysis?.rewrite
 if(!rw)return `<h3>Text manipulation indicators</h3><p>Not available for this submission.</p>`
 const level={none:'none',low:'low',medium:'medium',insufficient:'insufficient text'}[rw.level]||'insufficient text'
 const indicators=rw.rewrite_indicators||[]
 const findings=(rw.findings||[]).slice(0,5)
 const limits=rw.limitations||[]
 return `<h3>Text manipulation indicators</h3><p>Level: <strong>${esc(level)}</strong></p>${typeof rw.types_found==='number'&&typeof rw.types_checked==='number'?`<p>Check types with findings: ${esc(rw.types_found)} of ${esc(rw.types_checked)} checked</p>`:''}${indicators.length?`<ul class="rewrite-list">${indicators.map(x=>`<li>${esc(x)}</li>`).join('')}</ul>`:''}${findings.length?`<p>Findings (${findings.length}${rw.findings.length>5?' of '+rw.findings.length:''})</p><ul class="rewrite-list">${findings.map(f=>`<li>${esc(f.detail)}</li>`).join('')}</ul>`:''}${limits.map(x=>`<p>${esc(x)}</p>`).join('')}<p>Pasted text, templates, translation tools and non-native writing can cause these cues. Ask the student before drawing a conclusion.</p>`
}
function insight(r,a){
 if(!api)return ''
 const c=a.structure, rel=a.related
 return `<section class="panel pad findings"><small>EVIDENCE SUMMARY</small><h3>${a.reasons.length?esc(a.reasons.join(' · ')):'No automatic review cues'}</h3>
 ${a.checks.map(k=>`<article class="metric ${k.state==='Mismatch'?'mismatch':''}"><strong>${esc(k.metric)} · ${esc(k.state)}</strong><div class="figures"><div>${esc(k.reported)}%<sub>Report line ${k.line}</sub></div><div>${k.recorded?esc(k.recorded)+'%':'—'}<sub>${k.row?'CSV row '+k.row:'No unique match'}</sub></div></div>${k.state==='Mismatch'?'<b>'+esc(k.gap)+' percentage points apart</b>':''}<sub>Run ${esc(k.run||'?')} / ${esc(k.split||'unspecified')} split</sub>${traceCheck(k,r)}</article>`).join('')}
 ${r.log&&!a.checks.length?'<p>No supported percentage claim found. Check the report format.</p>':''}
 ${c?`<h3>Python structure</h3><p>${c.note?esc(c.note):c.score<0?'No comparable Python submission.':Math.round(c.score*100)+'% structural similarity to #'+c.peer+' · '+c.common+' shared sequences out of '+c.union+' distinct sequences.'}</p><details><summary>How code is compared</summary><p>Four consecutive syntax node types in breadth-first order form a sequence. We compare the intersection with the union. Different algorithms can share syntax. No code runs.</p></details>`:''}
 ${rel?`<details><summary>Closest vocabulary match</summary><p>${esc(rel.name)} · TF-IDF cosine ${rel.score.toFixed(3)}. Shared terms include ${esc(rel.terms.join(', '))}. Similar topics can produce high scores.</p></details>`:''}
 <p>Review cues guide a conversation. Faculty decide the outcome.</p>${btn('tab:Understanding','Prepare viva','MessageSquare','primary wide')}</section>`
}
function summary(rows){
 if(!api||!faculty||view!=='home')return ''
 const flagged=rows.filter(r=>r.analysis.reasons.length&&r.status==='Pending')
 const top=flagged.find(r=>r.analysis.reasons.includes('Result mismatch'))||flagged[0]
 const conflict=top?.analysis.checks?.find(k=>k.state==='Mismatch')
 return `<section class="spot" ><div><small>${flagged.length} PENDING WITH REVIEW CUES</small><h3>${top?esc(top.title):'Queue checked'}</h3><span>${top?conflict?esc(conflict.reported+'% reported vs '+conflict.recorded+'% logged on '+conflict.split+' · '+conflict.gap+' points apart'):esc(top.analysis.reasons.join(' · ')):'No pending cases with review cues.'}</span></div>${top?btn('open:'+top.id,'Inspect evidence','ArrowRight'):''}</section>`
}
function viva(r,a){
 if(!api||!faculty)return ''
 return `<p>${r.events.some(e=>e[0]==='Response')?'Follow-up based on the last response':'Local question based on this submission'}</p><details><summary>OpenRouter / free ${db.cloud?'· configured':'· no key'}</summary><p>Only the excerpt below goes to an external model. Remove personal information. Use synthetic or approved material.</p><label>Excerpt to share<textarea id="excerpt" maxlength="1500">${esc(a.question)}</textarea></label>${btn('suggest','Send excerpt and draft question','Sparkles')}<p id="provider" role="status"></p></details>`
}
function rubric(){
 return api?`<details><summary>Assess understanding</summary><p>Optional faculty assessment. Complete all three criteria together.</p>${['Reasoning','Implementation','Transfer'].map(k=>'<label>'+k+'<select name="'+k+'"><option value="">Unrated</option><option>Demonstrated</option><option>Partial</option><option>Unclear</option></select></label>').join('')}</details>`:''
}
function logInput(){
 return !api?'':`<h3>Course rule</h3><p>${esc(policies[db.policy])}</p><label>AI use<select name="assistance"><option value="unspecified">Unspecified</option><option value="none">None</option><option value="proofreading">Proofreading</option><option value="generation">Content generation</option></select></label><details><summary>Attach experiment results</summary><p>Use one claim per line, for example “Run A17 test accuracy: 94.2%”. Match the run, split and metric to CSV rows. Supported metrics are accuracy, precision, recall and F1.</p><input id="csv" aria-label="Load results CSV" type="file" accept=".csv">${field('Results CSV','log','run,split,metric,percent\nA17,test,accuracy,82.7',false)}</details>`
}
async function extraction(blob,kind){
 const content=await new Promise((resolve,reject)=>{const reader=new FileReader();reader.onload=()=>resolve(reader.result.split(',')[1]);reader.onerror=reject;reader.readAsDataURL(blob)})
 return (await api('extract','POST',{content,kind})).text
}

const nav=(v,n,i)=>btn(v,n,i,view===v||v==='home'&&view==='detail'?'current':'')
function shell(body){return `<div class="shell"><aside>${brand}<div class="campus">MITAOE <sub>Computer Engineering</sub></div><nav>${nav('home',faculty?'Review queue':'My work','LayoutDashboard')}${nav('add',faculty?'Bulk import':'Submit work','Upload')}${nav('appeal','Appeals','Scale')}${api&&faculty?nav('validation','Validation','Activity'):''}${api&&faculty?nav('policy','Course policy','Settings'):''}${faculty?nav('refs','Sources','BookMarked'):''}</nav><footer><strong>${faculty?teacher:student}</strong><sub>${faculty?'Faculty':'Student'} · Demo</sub>${btn('switch','Switch profile','LogOut')}</footer></aside>
<main class="main"><header>Engineering assessments <span> / </span> SY BTech <b>${api?'Demo workspace':'Local demo'}</b></header>${error?`<p role="alert">${esc(error)}</p>`:''}<div class="content">${body}</div></main></div>`}
function list(){
const rows=mine(),count=s=>rows.filter(r=>r.status===s).length
return `<div class="heading"><div><small>ASSESSMENTS</small><h2>${view==='appeal'?'Appeals':faculty?'Review queue':'My work'}</h2></div>${btn('add',faculty?'Import submissions':'Submit work','Plus','primary')}</div>
${view==='appeal'?'<p>Open a case to review the decision and response history.</p>':`<div class="stats">${[['All','Files'],['Pending','Clock'],['Appealed','Scale'],['Accepted','CircleCheck']].map(([s,i])=>`<button data-a="filter:${s}" class="${filter===s?'chosen':''}">${icon(i,22)}<span>${s==='All'?'All submissions':s}<strong>${s==='All'?rows.length:count(s)}</strong></span></button>`).join('')}</div>`}
${summary(rows)}<div class="panel"><div class="bar"><div class="search">${icon('Search')}<input id="query" placeholder="Search title, student or #ID" aria-label="Search title, student or #ID" value="${esc(query)}"></div>${view==='appeal'?'':`<select aria-label="Filter status" id="filter">${['All',...(api?['Result mismatch','Unverified result','Any review cue']:[]),'Pending','Awaiting response','Revision requested','Appealed','Accepted'].map(s=>`<option ${s===filter?'selected':''}>${s}</option>`).join('')}</select>`}</div><div id="rows">${table()}</div></div><p class="hint">Overlap measures shared wording. Open a submission to inspect the sources and method.</p>`
}
function table(){
let rows=mine().filter(r=>(view==='appeal'?r.events.some(e=>e[0]==='Appealed'):filter==='All'||filter===r.status||(filter==='Any review cue'&&r.analysis.reasons.length)||(filter==='Result mismatch'&&r.analysis.checks.some(k=>k.state==='Mismatch'))||(filter==='Unverified result'&&r.analysis.checks.some(k=>k.state==='Unverified')))&&(r.title+' '+r.owner+' #'+r.id).toLowerCase().includes(query.toLowerCase()))
return `<div class="row labels"><span>Submission</span><span>Overlap</span><span>Status</span><span></span></div>`+rows.map(r=>{let a=report(r);return `<button class="row" data-a="open:${r.id}"><div><b class="tile">${icon(r.code?'FileCode':'FileText')}</b><span>${esc(r.title)}<sub>${esc(r.owner)} · #${r.id}${api&&a.reasons.length?' · '+esc(a.reasons[0]):''}</sub></span></div><span>${pct(a)}<progress value="${a.score||0}" max="100"></progress></span>${pill(r.status)}${icon('ChevronRight')}</button>`}).join('')+(rows.length?'':'<p class="empty">No submissions in this view.</p>')
}
function detail(){
const r=item,a=report(r),focus=selected<0?a.covered:new Set(a.hits[selected]?.indices)
let pos=0,doc=''
a.words.forEach((w,i)=>{doc+=esc(r.text.slice(pos,w.start))+(focus.has(i)?'<mark>'+esc(r.text.slice(w.start,w.end))+'</mark>':esc(r.text.slice(w.start,w.end)));pos=w.end})
doc+=esc(r.text.slice(pos))
const draft=r.draft?reportDraft(r):null
const question=api?a.question:r.code?'Walk through an edge case in this implementation. Which line handles it?':'Explain “'+r.text.split(/[.!?]/)[0].slice(0,110)+'” using a new example. When might this reasoning fail?'
const observations=inspect(r)
const check=api?a.check:r.disclosure?'Disclosure provided. Verify scope against the policy.':'Missing declaration. Ask the student to confirm whether AI was used.'
return `${btn('home','Back to submissions','ArrowLeft','plain')}
<div class="heading"><div><h2>${esc(r.title)}</h2><p>${esc(r.owner)} · #${r.id}${api&&a.reasons.length?' · '+esc(a.reasons[0]):''} · ${esc(r.source)}</p></div><div class="actions">${btn('print','Print / PDF','Printer')}${btn('download','JSON','Download')}</div></div>
<div class="tabs">${['Evidence','Understanding','Review history'].map(t=>btn('tab:'+t,t,'',tab===t?'current':'')).join('')}${pill(r.status)}</div>
<div class="split"><div class="panel paper"><small>${r.code?'SOURCE CODE':'SUBMISSION'} · ${a.words.length} TOKENS</small><div class="${r.code?'code':'doc'}">${doc}</div>
${r.log?`<details open><summary>Experiment log</summary><pre>${esc(r.log)}</pre></details>`:''}${r.draft?`<details><summary>Supporting draft</summary><p>${esc(r.draft)}</p></details>`:''}</div><div class="stack">
${tab==='Evidence'?`${insight(r,a)}<div class="panel pad"><small>SHARED WORDING</small><h2>${pct(a)} overlap</h2><p>${a.covered.size} of ${a.words.length} tokens matched across ${a.hits.length} sources.</p>
${api?`<p>Permitted material covers ${a.permitted} tokens. Peer matches add ${a.peerOnly} more.</p>`:''}${a.hits.map((h,i)=>btn('highlight:'+i,h.name+' · '+h.count,'BookOpen',selected===i?'active source':'source')).join('')}
${selected>=0?btn('highlight:-1','Show all matches','','plain'):''}
<details><summary>How was this calculated?</summary><p>Each run of five identical words or identifiers counts once per covered position. Case and punctuation are ignored. The percentage is rounded. Shorter samples are unscored. Exact matches are reproducible, but may be citations or boilerplate. Paraphrases can be missed.</p><p>Checked locally against ${sources(r).map(s=>esc(s.name)).join(', ')}.</p></details></div>
<div class="panel pad"><h3>${icon('Fingerprint')} AI & writing signals</h3><p>${a.style===null?'Inconclusive. Requires five prose sentences.':'Sentence length variation is '+a.style+'% (standard deviation ÷ mean). Counts in tokens: '+a.lengths.join(', ')+'.'}</p><p>Authorship confidence unavailable. Style alone cannot establish AI use or rewriting.</p>
${rewritePanel(r)}<h3>Policy & disclosure</h3><p>${api?esc(a.rule):'Disclosed proofreading only'}</p><blockquote>${esc(r.disclosure||'No statement')}</blockquote><p>${esc(check)}</p>
<h3>Consistency checks</h3><p>${esc(observations)}</p><h3>Provenance</h3><p>${draft?esc(draft):'No supporting draft. Consistency cannot be assessed.'}</p>
${btn('tab:Understanding','Check understanding','MessageSquare','primary wide')}${btn('tab:Review history','Review submission','ArrowRight','wide')}</div>`:''}
${tab==='Understanding'?`<div class="panel pad"><h3>Concept check</h3><p>Ask the student to defend a specific choice in their work.</p>
${r.events.filter(e=>['Question','Response'].includes(e[0])).map(e=>`<blockquote>${esc(e[1])}<p>${esc(e[2])}</p></blockquote>`).join('')}
${faculty&&['Pending','Revision requested'].includes(r.status)?`<form id="ask">${viva(r,a)}<label>Question<textarea name="note" required>${esc(question)}</textarea></label><button class="primary">Request explanation</button></form>`:!faculty&&r.status==='Awaiting response'?`<form id="answer">${field('Your explanation','note','Describe your reasoning in your own words')}<button class="primary">Send response</button></form>`:'<p>No new action available here.</p>'}
${btn('tab:Review history','View review history','History','wide')}</div>`:''}
${tab==='Review history'?`<div class="panel pad"><h3>Activity</h3>${r.events.map(([action,by,msg,time])=>`<div class="event"><strong>${esc(action)}</strong><sub>${esc(by)} · ${esc(time||'Sample event')}</sub>${msg?'<p>'+esc(msg)+'</p>':''}</div>`).join('')}
${faculty&&['Pending','Appealed','Revision requested'].includes(r.status)?`<form id="decide">${rubric()}<label>${r.status==='Appealed'?'Resolve appeal':'Faculty decision'}<select name="decision"><option>Accepted</option><option>Revision requested</option></select></label>${field('Reason shared with student','note','Explain your decision using the evidence')}<button class="primary">Record decision</button></form>`:!faculty&&r.status==='Revision requested'?`<form id="challenge">${field('Appeal this decision','note','Explain your reasoning or cite supporting evidence')}<button class="primary">Submit appeal</button></form>`:r.status==='Awaiting response'?btn('tab:Understanding','View question','MessageSquare'):''}</div>`:''}
</div></div><div class="printonly"><h3>Decision history</h3>${r.events.map(([action,by,msg,time])=>'<p>'+esc([action,by,msg,time].filter(Boolean).join(' · '))+'</p>').join('')}</div>`
}
function inspect(r){
 if(api)return r.analysis.observations
 const result=[]
 if(r.code){
 const names=Array.from(r.text.matchAll(/\b(?:def|function|class|void|int|double|float|boolean)\s+(\w+)/g),m=>m[1])
 result.push('Declaration candidates from keyword matching: '+(names.join(', ')||'none recognised')+'. Code is never executed.')
 }
 if(r.draft){
 const figures=s=>Array.from(s.matchAll(/\b\d+(?:\.\d+)?\s*(?:%|ms\b|seconds?\b|samples?\b|rows?\b|vertices\b|nodes?\b)/gi),m=>m[0])
 const old=figures(r.draft),added=figures(r.text).filter(x=>!old.includes(x))
 result.push(added.length?'Figures absent from the draft: '+added.join(', ')+'. Check whether the experiment changed.':'No new figures found for percentages, timing, sample sizes, rows or graph counts.')
 }else result.push('Attach a draft at submission to compare numeric claims.')
 return result.join(' ')
}
function reportDraft(r){
 if(api)return r.analysis.draftNote
 const a=window.analyze(r.text,[{name:'Draft',text:r.draft}])
 return pct(a)+' overlap with supplied draft. '+(a.score===0?'No shared five-token sequence. Ask about changes.':'')+' Draft ownership and dates are unverified.'
}
function add(){
const ref=view==='refs'
return `<small>${ref?'REFERENCE LIBRARY':'NEW SUBMISSION'}</small><h2>${ref?'Permitted sources':faculty?'Bulk import':'Submit work'}</h2><div class="split"><form id="upload" class="panel pad">
<label>${ref?'Reference name':'Title'}<input name="title" placeholder="Defaults to filename for uploads"></label>
${faculty&&!ref?'<label>Student<input name="owner" placeholder="Leave blank to use each filename as the student name"></label>':''}
<label class="drop">${icon('Upload',26)} Choose ${faculty?'one or more files':'a file'}<input type="file" name="files" ${faculty?'multiple':''} accept=".pdf,.txt,.md,.py,.java,.c,.cpp,.js,.ts,.html,.css,.sql,.json,.cs,.go${api?',.docx,.png,.jpg,.jpeg':''}"></label>
<p>Text PDFs, plain text or code · 2 MB each · 20 files maximum. ${api?'DOCX and images supported. Check OCR text before deciding.':'Scans require a transcript.'}</p>
${field('Or paste content','text','Paste your report, notes or code here',false)}
${ref?'':`<label>Type<select name="kind"><option>Auto</option><option>Code</option><option>Report</option></select></label>${logInput()}${field('AI-use declaration','disclosure','Describe any tools used or state none',false)}${field('Earlier draft (optional)','draft','Paste a previous version for comparison',false)}`}
<p role="alert" id="warning"></p><button class="primary">${ref?'Add sources':'Submit and analyse'}</button></form>
<div class="stack">${ref?`<div class="panel pad"><h3>Active sources</h3>${db.refs.map(s=>`<details><summary>${esc(s.name)}</summary><p>${esc(s.text)}</p></details>`).join('')}</div>`:`<div class="panel pad"><h3>${icon('ShieldCheck')} Before submitting</h3><p>Use synthetic or authorised examples. ${api?'Extracted text and review history are saved in the institute demo database.':'This demo keeps documents in browser storage.'}</p><p>Disclose proofreading. Other AI assistance requires faculty review. A match alone never determines the outcome.</p>${faculty?'<p>Each file becomes a submission. Use separate imports for different disclosures or drafts. Leave the student field blank for a mixed batch.</p>':''}</div>`}</div></div>`
}
function render(){root.innerHTML=view==='login'?login():shell(view==='validation'?validationPage():view==='policy'?policyPage():view==='detail'?detail():['add','refs'].includes(view)?add():list())}
function open(r){item=r;view='detail';tab='Evidence';selected=-1}
async function click(e){
if(busy)return
const b=e.target.closest('[data-a]');if(!b)return
const [action,value]=b.dataset.a.split(':')
error=''
if(api && ['enter','home','add','policy','appeal','refs','switch','open'].includes(action)){
 busy=true
 b.disabled=true
 try{
   if(action==='switch'){
     await api('session','DELETE').catch(()=>{})
     db={rows:[],refs:[]}
   }else if(action==='enter'){
     db=await api('session','POST',{role:faculty?'faculty':'student',passphrase:root.querySelector?.('#pass')?.value||''})
   }else{
     db=await api('workspace')
   }
 }catch(err){error=err.message;render();return}
 finally{busy=false;b.disabled=false}
}
if(action==='validation'){
 busy=true;b.disabled=true
 try{results=await api('validation');view='validation'}catch(err){error=err.message}
 finally{busy=false;render()}
 return
}
if(action==='print'){window.print();return}
if(api&&['suggest','moodle'].includes(action)){
 const target=root.querySelector(action==='suggest'?'#provider':'#courses')
 busy=true;b.disabled=true;target.textContent='Working…'
 try{
 if(action==='suggest'){
 const response=await api('submissions/'+item.id+'/suggest','POST',{version:db.version,context:root.querySelector('#excerpt').value})
 root.querySelector('#ask textarea[name="note"]').value=response.question;target.textContent=response.source
 }else{
 const res=await api('moodle');target.textContent=res.assignments.map(a=>a.title).join(' · ')||'No assignments returned.'
 }
 }catch(err){target.textContent=err.message}finally{busy=false;b.disabled=false}
 return
}
if(action==='download'){
 const a=report(item),data={...item,observations:inspect(item),method:'Five consecutive case-insensitive tokens. Unique positions, zero-based.',covered:a.covered.size,total:a.words.length,overlap:a.score,hits:a.hits,checked:sources(item).map(s=>s.name),sentenceLengths:a.lengths,variation:a.style,authorship:'Unassessed',draftComparison:item.draft?reportDraft(item):null,exported:new Date().toISOString()}
 const link=document.createElement('a');link.href=URL.createObjectURL(new Blob([JSON.stringify(data,null,2)],{type:'application/json'}));link.download='TraceLearn-'+item.id+'.json';link.click();setTimeout(()=>URL.revokeObjectURL(link.href),1000);return
}
if(['faculty','student'].includes(action))faculty=action==='faculty'
else if(action==='switch'){faculty=!faculty;view='login';item=null}
else if(action==='open')open(mine().find(r=>r.id===+value))
else if(action==='highlight')selected=+value
else if(action==='tab'){tab=value;selected=-1}
else if(action==='filter')filter=value
else{view=action==='enter'?'home':action;query='';filter='All'}
render()
if(!['highlight','filter','faculty','student'].includes(action))window.scrollTo(0,0)
}
async function extract(file){
 if(file.size>2097152)throw Error('File exceeds 2 MB.')
 if(api&&/\.docx$/i.test(file.name))return extraction(file,'docx')
 if(api&&/\.(jpg|jpeg|png)$/i.test(file.name))return extraction(file,'image')
 if(!/\.pdf$/i.test(file.name))return file.text()
 const pdf=await import(/* webpackIgnore: true */ /* turbopackIgnore: true */ '/pdf.min.mjs')
 pdf.GlobalWorkerOptions.workerSrc='/pdf.worker.min.mjs'
 const doc=await pdf.getDocument({data:await file.arrayBuffer(),isEvalSupported:false}).promise
 try{
 let output=[]
 if(doc.numPages>60)throw Error('PDF exceeds 60 pages.')
 for(let i=1;i<=doc.numPages;i++){
 let page=await doc.getPage(i),t=(await page.getTextContent()).items.map(x=>x.str).join(' ')
 if(api&&!t.trim()){
 const viewport=page.getViewport({scale:1.8})
 if(viewport.width*viewport.height>12000000)throw Error('Page too large for OCR.')
 const canvas=document.createElement('canvas');canvas.width=viewport.width;canvas.height=viewport.height
 await page.render({canvasContext:canvas.getContext('2d'),viewport}).promise
 t=await extraction(await new Promise(resolve=>canvas.toBlob(resolve,'image/jpeg',.9)),'image')
 }
 if(!t.trim())throw Error('Page '+i+' has no readable text. Paste a transcript for scanned or blank pages.')
 output.push(t)
 }
 return output.join('\n')
 }finally{await doc.destroy()}
}
async function submit(e){
 e.preventDefault()
 if(busy)return
 busy=true
 error=''
 const button=e.target.querySelector?.('button')
 if(button)button.disabled=true
 try{await send(e)}
 catch(err){
   const warning=e.target.querySelector('[role=alert]')||document.createElement('p')
   warning.setAttribute('role','alert')
   warning.textContent=err.message
   e.target.append(warning)
 }finally{busy=false;if(button)button.disabled=false}
}
async function send(e){
 const f=e.target, data=new FormData(f),get=k=>String(data.get(k)||'').trim(),note=get('note')
 if(api&&f.id==='policy'){
 db=await api('policy','POST',{version:db.version,policy:get('policy')});view='home';render();return
 }
 if(f.id==='upload'){
 const files=data.getAll('files').filter(x=>x.name),button=f.querySelector('button')
 button.disabled=true;button.textContent='Reading…'
 try{
 if(files.length>20)throw Error('Select up to 20 files.')
 if(files.length&&get('text'))throw Error('Choose files or paste content, one method at a time.')
 if(!files.length&&(!get('text')||!get('title')))throw Error('Enter a title and content or select a file.')
 if(files.length>1&&(get('log')||get('draft')||get('disclosure')))throw Error('Import individual drafts and declarations separately.')
 let batch=[]
 for(const file of files.length?files:[null]){
 let text=file?(await extract(file)).trim():get('text')
 if(!text||text.includes('\u0000')||text.length>80000)throw Error('Use readable text up to 80,000 characters per submission.')
 const name=file?.name||get('title'),title=files.length>1?name:get('title')||name
 const owner=faculty?get('owner')||name.replace(/\.[^.]+$/,''):student
 batch.push({name:title,title,owner,text,code:get('kind')==='Code'||get('kind')==='Auto'&&/\.(py|java|c|cpp|js|ts|cs|go|sql)$/i.test(name),source:file?'File · '+name:'Pasted text',draft:get('draft'),disclosure:get('disclosure'),status:'Pending',id:db.rows.length+batch.length+1,events:[['Submitted',faculty?teacher:student,'',new Date().toLocaleString()]]})
 }
 if(!f.isConnected)return
 if(api){
   const items=batch.map(({title,owner,text,code,source,draft,disclosure})=>({title,owner:owner||title,text,code,source,draft,disclosure,assistance:get("assistance")||"unspecified",log:get("log")}))
   db=await api(view==='refs'?'references':'submissions','POST',{version:db.version,items})
   if(view!=='refs'){
     filter='All';query=''
     if(db.created.length===1)open(db.rows.find(r=>r.id===db.created[0]))
     else view='home'
   }
 }else{
 if(view==='refs')db.refs.push(...batch.map(({name,text})=>({name,text})))
 else{db.rows.unshift(...batch);if(batch.length===1)open(batch[0]);else view='home'}
 save()
 }
 }catch(err){f.querySelector('#warning').textContent=err.message;button.disabled=false;button.textContent='Try again';return}
 }else{
 if(!note){f.elements.note.focus();return}
 const [action,status]={ask:['Question','Awaiting response'],answer:['Response','Pending'],decide:[get('decision'),get('decision')],challenge:['Appealed','Appealed']}[f.id]
 if(api){
   const ratings=['Reasoning','Implementation','Transfer'].map(get).filter(Boolean)
   if(ratings.length&&ratings.length!==3)throw Error('Complete all three rubric criteria.')
   db=await api('submissions/'+item.id+'/events','POST',{action,note,version:db.version,rubric:ratings})
   item=db.rows.find(r=>r.id===item.id)
   tab='Review history'
 }else{
 item.events.push([action,faculty?teacher:student,note,new Date().toLocaleString()])
 item.status=status;tab='Review history';save()
 }
 }
 render();window.scrollTo(0,0)
}
async function input(e){
 if(busy)return
 if(e.target.id==='csv'&&e.target.files[0]){
 const file=e.target.files[0]
 if(file.size>40000){root.querySelector('#warning').textContent='CSV exceeds 40 KB.';return}
 root.querySelector('textarea[name="log"]').value=await file.text()
 }
 if(e.target.id==='query'){query=e.target.value;root.querySelector('#rows').innerHTML=table()}
 if(e.target.id==='filter'){filter=e.target.value;render()}
}
root.addEventListener('click',click);root.addEventListener('input',input);root.addEventListener('submit',submit)
render()
return ()=>{root.removeEventListener('click',click);root.removeEventListener('input',input);root.removeEventListener('submit',submit)}
}
