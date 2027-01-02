import {$,html,action,notice,esc,table,stat,csv,readCSV,plot,pct} from './tools.js'
import {audit,classes,sampleIndices} from './review.mjs'
const worker=new Worker('service/worker.js'),pending=new Map()
let seq=0,revision=0
worker.onmessage=({data})=>{const pair=pending.get(data.id);if(!pair)return;pending.delete(data.id);data.error?pair[1](Error(data.error)):pair[0](data.result)}
worker.onerror=()=>{for(const [,pair] of pending)pair[1](Error('Model ochilmadi'));pending.clear()}
function infer(text){return new Promise((resolve,reject)=>{pending.set(++seq,[resolve,reject]);worker.postMessage({id:seq,action:'single',text})})}
const groups={Yetkazish:/yetkaz|dostav|курьер|kuryer|достав|етказ/i,Xizmat:/xizmat|xodim|sotuvchi|хизмат|официант|обслуж|muomala|operator/i,Narx:/narx|qimmat|arzon|pul|цена|дорог|дешев|нарх/i,Sifat:/sifat|taom|ovqat|maza|buzuq|sinib|качест|вкус|сифат/i,Qadoq:/qadoq|paket|упаков|karobka|короб/i}
const sample='2026-12-07 Yetkazib berish yaxshi.\n2026-12-14 Xizmat juda yaxshi, lekin narxi qimmat.\n2026-12-16 Mahsulot sifati zo‘r.\n2026-12-21 Qadoq yirtilgan, yetkazib berish kechikdi.\n2026-12-22 Xodim juda xushmuomala.'
html('#work',`<div class="panel stack"><div class="between"><h2>Sharhlar</h2><button id="sample" class="light sm">Namuna</button></div>
<label>Har satrda bitta sharh · sana ixtiyoriy<textarea rows="6" id="comments">${sample}</textarea></label><label>CSV · date,text<input id="input" type="file" accept=".csv"></label>
<small>2 000 ta sharhgacha, har birida dastlabki 1 200 UTF-16 kod birligi (odatda 1 200 belgi). Sanasiz sharhlarga bugungi sana beriladi. Kirish o‘zgarsa, oldingi hisobot va tekshiruvlar o‘chadi; avval CSV saqlang.</small>
<button id="analyse">Haftalik hisobot tuzish →</button></div><div class="stack" id="report"></div>`)
function invalidate(){
 revision++
 html('#report','')
 notice('Kirish o‘zgardi. Yangi hisobot tuzing.')
}
$('#sample').onclick=()=>{
 if(!$('#input').files[0]&&$('#comments').value===sample)return
 $('#input').value='';$('#comments').value=sample;invalidate()
}
$('#comments').oninput=()=>{$('#input').value='';invalidate()}
$('#input').onchange=invalidate
$('#analyse').onclick=action(async()=>{
 const run=++revision,f=$('#input').files[0],comments=$('#comments').value
 const current=()=>run===revision&&f===$('#input').files[0]&&comments===$('#comments').value
 const forCurrent=fn=>()=>{if(current())fn()}
 html('#report','')
 const report=[],coverage=[]
 const coverageVersion='weekly-fragments-v1'
 try{
 const raw=f?await readCSV(f,2000):comments.trim().split(/\n/).filter(x=>x.trim()).map(s=>{
 const m=s.match(/^(\d{4}-\d\d-\d\d)[,; ]+(.+)/);return {text:m?m[2]:s,date:m?.[1]}})
 if(!current())return
 if(!raw.length||raw.length>2000)throw Error('1–2000 ta sharh kiriting.')
 const topics={},weeks={},today=new Date().toLocaleDateString('sv-SE')
 for(const [i,row] of raw.entries()){
  if(!row.text?.trim())throw Error((i+1)+'-qatorda text ustuni bo‘sh')
  const date=row.date||today,d=new Date(date+'T00:00:00Z')
  if(isNaN(d)||d.toISOString().slice(0,10)!==date)throw Error('Sanani YYYY-MM-DD shaklida yozing.')
  d.setUTCDate(d.getUTCDate()-(d.getUTCDay()+6)%7)
  const week=d.toISOString().slice(0,10)
  if(i%30===0)notice('Tahlil · '+(i+1)+' / '+raw.length)
  const prefix=row.text.slice(0,1200)
  const scope={source_row:i+1,date,week,source_utf16_units:row.text.length,prefix_utf16_units:prefix.length,clipped_utf16_units:row.text.length-prefix.length,scored_fragments:0,skipped_short_fragments:0,unscored_model_fragments:0,first_scored_fragment:'',last_scored_fragment:'',method:coverageVersion}
  coverage.push(scope)
  for(let text of prefix.split(/[;.!?,\n]+|\b(?:lekin|ammo|biroq)\b|\sно\s/i)){
   text=text.trim();if(text.length<3){if(text.length)scope.skipped_short_fragments++;continue}
   if(report.length>=6000)throw Error('6 000 tagacha gapni birga tekshirish mumkin')
   const tags=Object.keys(groups).filter(k=>groups[k].test(text));if(!tags.length)tags.push('Boshqa')
   const r=await infer(text)
   if(!current())return
   if(!['POS','NEG','NEU'].includes(r.label)){scope.unscored_model_fragments++;continue}
   for(let key of tags.concat([week])){
    const summary=key===week?weeks:topics
    ;(summary[key]??={POS:0,NEG:0,NEU:0})[r.label]++
   }
   report.push({date,week,text,topics:tags.join(', '),label:r.label,confidence:r.confidence,review:r.status==='NEEDS_REVIEW'})
   if(!scope.scored_fragments)scope.first_scored_fragment=report.length
   scope.scored_fragments++
   scope.last_scored_fragment=report.length
  }
 }
 const scopeByWeek={}
 for(const row of coverage){
  const x=scopeByWeek[row.week]??={rows:0,scoredRows:0,clippedRows:0,scored:0,short:0,unscored:0}
  x.rows++;x.scoredRows+=Number(row.scored_fragments>0);x.clippedRows+=Number(row.clipped_utf16_units>0)
  x.scored+=row.scored_fragments;x.short+=row.skipped_short_fragments;x.unscored+=row.unscored_model_fragments
 }
 const scopePanel=`<div class="panel stack" id="inputScope"><h2>Kirish qamrovi</h2>
 <p>Jami ${coverage.length} sharhdan ${coverage.filter(x=>x.scored_fragments>0).length} tasida baholangan qismlar bor; ${coverage.filter(x=>!x.scored_fragments).length} tasi bahosiz. ${coverage.filter(x=>x.clipped_utf16_units>0).length} ta sharh 1 200 UTF-16 kod birligida kesildi.</p>
 <p>Baholangan qismlar: ${report.length}. Qisqaligi sabab o‘tkazilgan bo‘sh bo‘lmagan qismlar: ${coverage.reduce((n,x)=>n+x.skipped_short_fragments,0)}. Model toifa bermagan qismlar: ${coverage.reduce((n,x)=>n+x.unscored_model_fragments,0)}.</p>
 <small>Haftalik salbiy ulush va tekshiruv tanlamasi butun sharhlarga emas, baholangan qismlarga asoslanadi. Qismlar tinish belgilari va ayrim bog‘lovchilar bo‘yicha ajratiladi; nol baholi haftada salbiy ulush hisoblanmaydi. Qamrov matnning to‘liq tahlil qilinganini anglatmaydi.</small>
 ${table(['Hafta','Kirish sharhlari','Baholi sharhlar','Bahosiz sharhlar','Kesilgan sharhlar','Baholi qismlar','Qisqa qismlar','Toifasiz qismlar'],Object.keys(scopeByWeek).sort().map(week=>{const x=scopeByWeek[week];return [week,x.rows,x.scoredRows,x.rows-x.scoredRows,x.clippedRows,x.scored,x.short,x.unscored]}))}
 <small>Qamrov CSV: importdan keyingi mantiqiy sharh raqami va baholangan qismlarning 1 dan boshlangan reviews.csv tartib raqamlari; asl matn yoki kesilgan davomi kiritilmaydi.</small>
 <button class="light" id="coverageExport">Kirish qamrovi · CSV</button></div>`
 const saveCoverage=forCurrent(()=>csv('coverage.csv',coverage))
 if(!report.length){
  html('#report',scopePanel)
  $('#coverageExport').onclick=saveCoverage
  throw Error('Tahlil uchun yetarli matn topilmadi')
 }
 const t=Object.keys(weeks).sort(),tableOf=src=>table(['Guruh','Ijobiy','Salbiy','Betaraf','Salbiy ulush'],Object.entries(src).sort().map(([k,x])=>[k,x.POS,x.NEG,x.NEU,pct(x.NEG/(x.NEG+x.POS+x.NEU))]))
 html('#report',`<div class="grid3">${stat('Kirish sharhlari',raw.length)+stat('Baholangan qismlar',report.length)+stat('Tekshirish kerak',report.filter(x=>x.review).length)}</div>
 ${scopePanel}
 <div class="panel"><h2>Mavzular</h2>${tableOf(topics)}<small>Bitta gap bir nechta mavzuga kirishi mumkin.</small></div>
 <div class="panel"><h2>Haftalar bo‘yicha salbiy qismlar ulushi</h2>${t.length>1?plot([['Salbiy · %',t.map(k=>{let x=weeks[k];return 100*x.NEG/(x.POS+x.NEG+x.NEU)}),'#a4313f']],t.map((x,i)=>i%Math.ceil(t.length/7)?'':x.slice(5))):''}${tableOf(weeks)}</div>
 <div class="panel stack"><h2>Gaplar bo‘yicha baholar</h2>${table(['Sana','Matn','Mavzu','Baho','Ishonch'],report.slice(0,100).map(r=>[r.date,r.text.slice(0,120),r.topics,r.label,pct(r.confidence)]))}
 <div class="row"><button id="export">Barcha gaplar · CSV</button><button class="light" id="weekly">Haftalar · CSV</button></div></div>`)

 const priorityQueue=report.map((row,index)=>({...row,index})).sort((a,b)=>Number(b.review)-Number(a.review)||a.confidence-b.confidence)
 const review=document.createElement('section')
 review.className='panel stack';review.id='auditQueue'
 review.innerHTML=`<h2>Qo‘lda tekshirish</h2><label>Tekshirish usuli<select id="reviewMode"><option value="priority">Muammoli gaplar navbati</option><option value="sample">Tasodifiy tanlama · 100 tagacha</option></select></label><small id="reviewModeHelp"></small><details id="reviewStats"><summary>Qo‘lda tekshirilgan gaplar bo‘yicha natija</summary>
 <div id="reviewDetails"></div>
 <small>Macro F1 uchun uchala toifa ham qo‘lda belgilanishi kerak. Tanlama kichik bo‘lishi mumkin; bu kelajakdagi model sifatining kafolati emas.</small></details><p id="reviewCount"  role="status"></p><blockquote id="quote"></blockquote><div class="row" id="reviewActions"></div><div class="row"><button id="back" class="sm light">Oldingi</button><button id="next" class="sm light">Keyingi</button><button id="corrections">Tekshirilganlar · CSV</button></div>`
 $('#report').prepend(review)
 let at=0
 const seed=crypto.getRandomValues(new Uint32Array(1))[0]
 const sampleQueue=sampleIndices(report.length,seed).map(index=>({...report[index],index}))
 const decisions={priority:new Map(),sample:new Map()}
 let mode='priority',queue=priorityQueue,approved=decisions.priority
 function showAudit(){
  const {matrix,scores,count,correct,coverage,macroF1}=audit(report,approved)
  const rate=x=>x===null?'—':pct(x,2)
  if(mode==='sample'&&count<queue.length){html('#reviewDetails','Tanlama to‘liq tekshirilgach model bilan solishtirish ko‘rsatiladi. '+count+' / '+queue.length);return}
  html('#reviewDetails',count?
    `<p>${mode==='sample'?'Tasodifiy tanlama':'Muammoli gaplar'} · Baholangan qismlar qamrovi ${pct(coverage)} · Mos ${correct} / ${count} · Macro F1 ${rate(macroF1)}</p>`
    +table(['Inson ↓ / Model →',...classes],matrix.map((row,i)=>[classes[i],...row]))
    +table(['Baho','Soni','Precision','Recall','F1'],scores.map(s=>[s.label,s.actual,rate(s.precision),rate(s.recall),rate(s.f1)]))
    :'Avval kamida bitta gapni baholang.')
 }
 showAudit()
 function showReview(){
  const r=queue[at]
  const reveal=mode==='priority'||approved.size===queue.length
  $('#reviewCount').textContent=(at+1)+' / '+queue.length+(reveal?' · Model '+r.label+' · '+pct(r.confidence):' · Model bahosi yashirilgan')+' · Tanlov '+(approved.get(r.index)||'—')+' · Tekshirildi '+approved.size
  $('#quote').textContent=r.text
  $('#corrections').disabled=!approved.size||(mode==='sample'&&approved.size!==queue.length)
  $('#next').disabled=at===queue.length-1;$('#back').disabled=!at
 }
 for(const [key,label] of [['POS','Ijobiy'],['NEU','Betaraf'],['NEG','Salbiy']]){
  const b=document.createElement('button');b.type='button';b.textContent=label;b.dataset.decision=key
  b.onclick=forCurrent(()=>{approved.set(queue[at].index,key);showMode();showAudit();at=Math.min(queue.length-1,at+1);showReview()})
  $('#reviewActions').append(b)
 }
 $('#next').onclick=forCurrent(()=>{at++;showReview()})
 $('#back').onclick=forCurrent(()=>{at--;showReview()})
 $('#corrections').onclick=forCurrent(()=>csv('checked-'+mode+'.csv',[...approved].map(([i,manual])=>({sentence:i+1,...report[i],manual,review_mode:mode,sample_seed:mode==='sample'?seed:''}))))
 function showMode(){
  $('#reviewModeHelp').textContent=mode==='sample'?'Tasodifiy tanlama (seed '+seed+'). Model baholari bu panelda barcha tanlangan gaplar belgilanguncha yashiriladi. Mustaqilroq baholash uchun avval model natijalariga qaramang.':'Avval ishonchi past yoki tekshirish talab qilingan gaplar chiqadi. Bu navbat butun hisobot sifatini ifodalamaydi. Tanlovlar alohida saqlanadi.'
  // Hide model summaries while rating a sample, to reduce prediction anchoring.
  for(const panel of $('#report').children)if(panel!==review)panel.hidden=mode==='sample'&&approved.size!==queue.length
 }
 $('#reviewMode').onchange=forCurrent(()=>{
  mode=$('#reviewMode').value
  queue=mode==='sample'?sampleQueue:priorityQueue
  approved=decisions[mode];at=0;showMode();showAudit();showReview()
 })
 showMode()
 showReview()

 $('#coverageExport').onclick=saveCoverage
 $('#weekly').onclick=forCurrent(()=>csv('weekly.csv',t.map(week=>({week,...weeks[week]}))))
 $('#export').onclick=forCurrent(()=>csv('reviews.csv',report))
 notice('Hisobot tayyor.')
 }catch(e){if(current())throw e}
})
