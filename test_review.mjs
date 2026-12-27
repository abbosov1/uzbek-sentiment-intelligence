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
