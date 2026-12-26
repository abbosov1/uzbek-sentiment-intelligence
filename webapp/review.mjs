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
