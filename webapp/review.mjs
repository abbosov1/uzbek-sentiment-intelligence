export const classes=['NEG','NEU','POS']

// Rows are human labels, columns are predictions. Count each reviewed index once.
export function audit(report, approved) {
  const matrix=classes.map(()=>classes.map(()=>0))
  for(const [id,manual] of approved) {
    const row=classes.indexOf(manual), col=classes.indexOf(report[id]?.label)
    if(row<0 || col<0) throw Error('Baho yoki gap topilmadi.')
    matrix[row][col]++
  }
  const count=approved.size
  const correct=matrix.reduce((sum,row,i)=>sum+row[i],0)
  const scores=classes.map((label,i)=>{
    const actual=matrix[i].reduce((a,b)=>a+b,0)
    const predicted=matrix.reduce((sum,row)=>sum+row[i],0)
    const tp=matrix[i][i]
    return {label,actual,predicted,precision:predicted?tp/predicted:null,
      recall:actual?tp/actual:null,f1:actual?2*tp/(actual+predicted):null}
  })
  return {matrix,scores,count,correct,
    coverage:report.length?count/report.length:0,
    macroF1:scores.every(s=>s.actual)?scores.reduce((a,s)=>a+s.f1,0)/classes.length:null}
}

// Choose a fixed, uniform-order sample without consulting model predictions.
// Reusing the recorded unsigned seed and input order reproduces the selection.
export function sampleIndices(length,seed,limit=100){
  if(!Number.isSafeInteger(length)||length<0||length>6000||!Number.isInteger(seed)||seed<0||seed>0xffffffff||!Number.isSafeInteger(limit)||limit<0)throw Error('Tanlama sozlamasi noto‘g‘ri.')
  const out=Array.from({length},(_,i)=>i)
  let state=seed
  const random=()=>{
    state=(state+0x6D2B79F5)>>>0
    let t=state
    t=Math.imul(t^(t>>>15),t|1)
    t^=t+Math.imul(t^(t>>>7),t|61)
    return ((t^(t>>>14))>>>0)/4294967296
  }
  for(let i=out.length-1;i>0;i--){
    const j=Math.floor(random()*(i+1))
    ;[out[i],out[j]]=[out[j],out[i]]
  }
  return out.slice(0,limit)
}
