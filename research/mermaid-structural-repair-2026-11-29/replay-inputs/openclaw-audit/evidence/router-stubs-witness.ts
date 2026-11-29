import { strict as assert } from 'node:assert'
const {routeOrthogonal}=await import(process.cwd()+'/src/layout/orthogonal-router.ts')
// The allowed directions provide an alternative first step away from the peer.
const peer = [{x:3,y:0},{x:7,y:0}]
const request={start:{x:0,y:0},end:{x:40,y:0},exit:['E','N'],entry:'E',stub:[12,2],obstacles:[],clearance:0,channels:{x:[20],y:[-12]},avoid:{segments:[peer],separation:2,gap:0}}
for(const [variant,exit] of [['north','N'],['both',['E','N']]] as const) {
 const route=routeOrthogonal({...request,exit})
 console.log(JSON.stringify({variant,peer,route}))
 assert.ok(route,'a clear alternate exit exists')
 let positiveOverlap=0
 for(let i=1;i<route.length;i++) {
   const [a,b]=[route[i-1],route[i]]
   if(a.y===0 && b.y===0) positiveOverlap+=Math.max(0,Math.min(Math.max(a.x,b.x),7)-Math.max(Math.min(a.x,b.x),3))
 }
 console.log(JSON.stringify({variant,positiveOverlap}))
 assert.equal(positiveOverlap,0,'a selected route must avoid sharing a line with the unrelated peer')
}
