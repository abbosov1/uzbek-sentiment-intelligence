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
import {webcrypto} from 'node:crypto'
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
