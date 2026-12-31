import assert from 'node:assert/strict'
import test from 'node:test'
import {audit,sampleIndices} from './webapp/review.mjs'
const data=['POS','NEG','NEG','POS'].map(label=>Object.freeze({label}))
test('Human labels and predicted labels use different axes',()=>{
  const a=audit(data,new Map([[0,'POS'],[1,'NEU'],[2,'NEG']]))
  assert.deepEqual(a.matrix,[[1,0,0],[1,0,0],[0,0,1]])
  assert.equal(a.scores[0].precision,.5)
  assert.equal(a.scores[1].recall,0)
  assert.equal(a.scores[1].precision,null)
  assert.equal(a.correct,2)
  assert.equal(a.coverage,.75)
  assert.ok(Math.abs(a.macroF1-5/9)<1e-10)
})
test('Changing one review replaces the old label without changing model output',()=>{
  const labels=new Map([[1,'NEU']])
  assert.equal(audit(data,labels).macroF1,null)
  labels.set(1,'NEG')
  const a=audit(data,labels)
  assert.equal(a.count,1)
  assert.equal(a.correct,1)
  assert.equal(data[1].label,'NEG')
})
test('No estimates for missing classes or invalid labels',()=>{
  assert.equal(audit([],new Map()).macroF1,null)
  assert.throws(()=>audit(data,new Map([[0,'UNKNOWN']])))
  assert.throws(()=>audit(data,new Map([[5,'POS']])))
})

test('Fixed sampling is reproducible, independent of labels and confidence, and without replacement',()=>{
  const seed=20261227,length=30
  const a=sampleIndices(length,seed,12)
  assert.deepEqual(a,sampleIndices(length,seed,12))
  assert.equal(a.length,12)
  assert.equal(new Set(a).size,12)
  assert.ok(a.every(i=>i>=0&&i<length))
  assert.notDeepEqual(a,sampleIndices(length,seed+1,12))
  assert.deepEqual(sampleIndices(3,seed,100).sort((a,b)=>a-b),[0,1,2])
  assert.deepEqual(sampleIndices(0,seed),[])
  assert.throws(()=>sampleIndices(6001,seed))
})

import vm from 'node:vm'
import {readFileSync} from 'node:fs'
import {webcrypto,createHash} from 'node:crypto'
const workerPaths=['infrastructure/space/worker.js','webapp/worker.js','webapp/service/worker.js']
const added=String.raw` ||
    /(^|[^\p{L}])(?:lekin|ammo|biroq)(?=$|[^\p{L}])/iu.test(text)`
const pairs=[
  ['Xizmat yaxshi lekin narxi qimmat.','Хизмат яхши лекин нархи қиммат.'],
  ['Taom yaxshi, ammo narxi qimmat.','Таом яхши, аммо нархи қиммат.'],
  ['Xizmat yaxshi, biroq sekin.','Хизмат яхши, бироқ секин.'],
]
const controls=[
  'Xizmat yaxshi, narxi qimmat.','Хизмат яхши, нархи қиммат.',
  'Таомни ёқтирмадим.','Хорошо, но дорого.','Хорошо, однако дорого.',
  'Xizmat яхши lekin qimmat.','Xizmat яхши.','Qimmat emas.',
  'Аммофос','123','Xizmat lekinlik emas.',
]
async function worker(source){
  // Constant confident logits isolate the review rule from model uncertainty.
  const b=new Float32Array(4*262144+3);b[b.length-1]=4
  const messages=[]
  const context={TextEncoder,TextDecoder,AbortSignal,crypto:webcrypto,setTimeout,Blob,
    fetch:async path=>({ok:true,arrayBuffer:async()=>b.buffer,json:async()=>({
      threshold:.5,review_messages:Object.fromEntries(
        ['contrast','negation','mixed_script','low_confidence','no_letters'].map(x=>[x,x]))
    })}),self:{postMessage:x=>messages.push(x)}}
  vm.createContext(context);vm.runInContext(source,context)
  return async(text)=>{
    messages.length=0
    await context.self.onmessage({data:{action:'single',text,id:1}})
    assert.equal(messages.length,1);assert.ok(!messages[0].error,messages[0].error)
    return JSON.parse(JSON.stringify(messages[0].result))
  }
}
test('All shipped worker sources retain prediction and review parity except Cyrillic contrast',async()=>{
  const source=readFileSync(workerPaths[0],'utf8')
  assert.equal(source.split(added).length,2,'expected exactly one normalized contrast check')
  for(const path of workerPaths){
    const current=readFileSync(path,'utf8')
    assert.equal(current,source,path)
    const before=await worker(current.replace(added,'')),after=await worker(current)
    for(const text of [...pairs.flat(),...controls]){
      const a=await before(text),b=await after(text)
      assert.deepEqual([a.label,a.confidence,a.probs],[b.label,b.confidence,b.probs],text)
      if(pairs.some(pair=>pair[1]===text)){
        assert.equal(a.status,'PREDICTED',text)
        assert.equal(b.status,'NEEDS_REVIEW',text)
        assert.deepEqual(b.review_messages,['contrast'],text)
      }else assert.deepEqual(a,b,text)
    }
    for(const [latin,cyrillic] of pairs) assert.deepEqual(await after(latin),await after(cyrillic))
    assert.deepEqual((await after(controls[2])).review_messages,['negation'])
    assert.deepEqual((await after(controls[3])).review_messages,['contrast'])
    assert.deepEqual((await after(controls[5])).review_messages,['mixed_script','contrast'])
    assert.deepEqual((await after(controls[8])).review_messages,[])
  }
})

test('phone mask never suppresses existing Cyrillic review cues or changes model outputs',async()=>{
  const current=readFileSync(workerPaths[0],'utf8')
  const start=current.indexOf('  // The model keeps the original [telefon] mask.')
  const end=current.indexOf('  return {\n    label',start)
  assert.ok(start>0&&end>start)
  const old=current.slice(0,start)+"  if (\n    /(^|[^\\p{L}])(?:lekin|ammo|biroq|but|но|однако)(?=$|[^\\p{L}])/iu.test(\n      original,\n    ) ||\n    /(^|[^\\p{L}])(?:lekin|ammo|biroq)(?=$|[^\\p{L}])/iu.test(text)\n  )\n    reasons.push(\"contrast\");\n  if (\n    /(?<![\\p{L}\\p{N}_])(?:yo[\\x27‘’ʻʼ`´]q|йўқ)(?![\\p{L}\\p{N}_])/iu.test(original) ||\n    (text.match(/[\\p{L}]+/gu) || []).some((word) =>\n      /^(?:emas(?:man|san|miz|siz)?|[\\p{L}]*(?:madim|madi|maydi|magan))$/iu.test(word),\n    )\n  )\n    reasons.push(\"negation\");\n"+current.slice(end)
  const bytes=Buffer.from(old)
  assert.equal(createHash('sha1').update('blob '+bytes.length+'\0').update(bytes).digest('hex'),'28e8af6caf67228bd56417ce80248a854c8e4b31')
  const cases=[["Мен мамнун эмасман. +998 00 000 00 00","negation"],["Хизматни ёқтирмадим. +998 00 000 00 00","negation"],["Хизмат яхши эмас. +998 00 000 00 00","negation"],["Хизмат ёмон, лекин тўлов осон. +998 00 000 00 00","contrast"],["+998 00 000 00 00эмасман.","negation"],["Мен +998 00 000 00 00 мамнун эмасман. +998 00 000 00 00","negation"],["Хизмат яхши эмас. +998\t00\n000 00 00","negation"]]
  const unchanged=["Мен мамнун эмасман.","Мен мамнун эмасман. 123","Men mamnun emasman. +998 00 000 00 00","Хизмат йўқ. +998 00 000 00 00","Хизмат жуда яхши. +998 00 000 00 00","Хизмат эмасман. PDF +998 00 000 00 00","Хизмат эмасман. test@example.invalid +998 00 000 00 00","Хизмат эмасман. [telefon] +998 00 000 00 00","Хизмат эмасман. +998 00","Хизмат яхши. +998 00 000 00 00 12","Хизмат аммони яхши. +998 00 000 00 00","Хорошо, но дорого. +998 00 000 00 00","Хизмат яхши эмас. +998 00 000 00 000","=1+1"]
  for(const path of workerPaths){
    assert.equal(readFileSync(path,'utf8'),current)
    const before=await worker(old),after=await worker(current)
    for(const [text,cue] of cases){
      const a=await before(text),b=await after(text)
      assert.equal(a.status,'PREDICTED',text)
      assert.equal(b.status,'NEEDS_REVIEW',text)
      assert.deepEqual(a.review_messages,[],text)
      assert.deepEqual(b.review_messages,[cue],text)
      assert.deepEqual([a.label,a.confidence,a.probs],[b.label,b.confidence,b.probs],text)
    }
    for(const text of unchanged) assert.deepEqual(await before(text),await after(text),text)
  }
})
