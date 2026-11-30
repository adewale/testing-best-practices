import assert from 'node:assert/strict'
const {routeOrthogonal} = await import(process.cwd() + '/src/layout/orthogonal-router.ts')
const request = {start:{x:1,y:5}, end:{x:3,y:7}, exit:'E', entry:'E', minRun:4, obstacles:[], channelsOnly:true, clearance:0}
const sparse = {x:[0,5], y:[1,5,7]}
const expanded = {x:[0,4,5], y:sparse.y}
const legalPath=[[1,5],[5,5],[5,1],[0,1],[0,7],[3,7]]
assert.deepEqual(legalPath[0], [request.start.x,request.start.y])
assert.deepEqual(legalPath.at(-1), [request.end.x,request.end.y])
for(const channels of [sparse,expanded]){
  const xs=[...channels.x,request.start.x,request.end.x], ys=[...channels.y,request.start.y,request.end.y]
  for (let i=1;i<legalPath.length;i++){
    const [a,b]=[legalPath[i-1],legalPath[i]]
    assert.ok(xs.includes(b[0])&&ys.includes(b[1]))
    assert.notEqual(a[0]===b[0],a[1]===b[1])
    if(i===1||i===legalPath.length-1)assert.ok(b[0]>a[0] && a[1]===b[1])
    else assert.ok(Math.abs(a[0]-b[0])+Math.abs(a[1]-b[1])>=request.minRun)
  }
}
const first=routeOrthogonal({...request,channels:sparse})
const second=routeOrthogonal({...request,channels:expanded})
console.log(JSON.stringify({request,sparse,first:first??null,expanded,second:second??null,legalPath}))
assert.ok(first,'coarse corridors can route')
assert.ok(second,'one additional unblocked corridor cannot invalidate an existing legal route')
