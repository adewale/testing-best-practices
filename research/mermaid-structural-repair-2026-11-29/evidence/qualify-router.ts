import assert from 'node:assert/strict'
import { mkdtempSync, readFileSync, rmSync, writeFileSync } from 'node:fs'
import { tmpdir } from 'node:os'
import { join, resolve } from 'node:path'
type Point = { x: number; y: number }
type Heading = 'E' | 'S' | 'W' | 'N'
const headings: Heading[] = ['E','S','W','N']
const delta = [[1,0],[0,1],[-1,0],[0,-1]]
const directions = [0,1,2,3]
type Grid = { x: number[]; y: number[] }
type Request = { start: Point; end: Point; exit: Heading; entry: Heading; minRun: number; channels: Grid; channelsOnly: true; obstacles: []; clearance: 0; guided: boolean }
const fromDir = (d: number): Heading => headings[d]!
const weight = (path: Point[]): number => path.slice(1).reduce((v,p,i) => v + Math.abs(p.x-path[i]!.x)+Math.abs(p.y-path[i]!.y), (path.length - 2)*10_000)
const physicalEdges = (g: Grid) => 2*((g.x.length-1)*g.y.length+(g.y.length-1)*g.x.length)
const same = (a: Point,b: Point) => a.x===b.x && a.y===b.y
const reachableCost = (r: Request): number => {
  // Independent turn-graph oracle: each arc is a whole straight run.
  // No router helper, run-length bucket or per-grid-step search is shared.
  const todo=[{i:r.channels.x.indexOf(r.start.x),j:r.channels.y.indexOf(r.start.y),d:headings.indexOf(r.exit),first:true,cost:0}]
  const seen=new Set<string>(); let cheapest=Infinity
  while(todo.length) {
    todo.sort((a,b)=>b.cost-a.cost)
    const {i,j,d,first,cost}=todo.pop()!, key=[i,j,d,first].join(',')
    if(seen.has(key) || cost>=cheapest)continue
    seen.add(key)
    let x=i,y=j
    for(;;){
      x+=delta[d]![0]!; y+=delta[d]![1]!
      const px=r.channels.x[x], py=r.channels.y[y]
      if(px===undefined || py===undefined)break
      const distance=Math.abs(px-r.channels.x[i]!)+Math.abs(py-r.channels.y[j]!)
      if(px===r.end.x&&py===r.end.y&&headings[d]===r.entry)cheapest=Math.min(cheapest,cost+distance)
      if(first||distance>=r.minRun)for(const turn of [(d+1)%4,(d+3)%4])todo.push({i:x,j:y,d:turn,first:false,cost:cost+distance+10_000})
    }
  }
  return cheapest
}
const seed=875231
let random=seed
const rnd=(n:number)=>{random=(Math.imul(random,1664525)+1013904223)>>>0;return (random>>>7)%n}
const grid:Grid={x:[0,0.5,1,2,3,4,5,7],y:[0,1,2.5,3,5,7]}
const point=()=>({x:grid.x[rnd(grid.x.length)]!,y:grid.y[rnd(grid.y.length)]!})
const cases:Request[]=[]
for(let k=0;k<240;k++){
  const start=point(),end=point()
  if(same(start,end)){k--;continue}
  cases.push({start,end,exit:fromDir(rnd(4)),entry:fromDir(rnd(4)),minRun:[0,1.25,3,4][rnd(4)]!,channels:grid,channelsOnly:true,obstacles:[],clearance:0,guided:!!(k%2)})
}
cases.push({start:{x:1,y:5},end:{x:3,y:7},exit:'E',entry:'E',minRun:4,channels:{x:[0,1,3,4,5],y:[1,5,7]},channelsOnly:true,obstacles:[],clearance:0,guided:false})
const oracle=cases.map(reachableCost)
const work=mkdtempSync(join(tmpdir(),'mermaid-router-work-'))
const out:Record<string,unknown>={}
try {
  for(const rev of ['base','repo']){
    const file=resolve(import.meta.dir,'..',rev,'src/layout/orthogonal-router.ts'),src=readFileSync(file,'utf8')
    const marker='const slot = this.size++'
    assert.equal(src.split(marker).length,2)
    const ins=join(work,rev+'.ts')
    writeFileSync(ins,"export let auditPushes = 0\n"+src.replace(marker,marker+"; auditPushes++"))
    const service=await import(ins),native=await import(file)
    let maxEdges=0,maxPushes=0,unroutableRegressions=0,costRegressions=0,nativeMismatch=0,feasible=0
    for(const [k,r] of cases.entries()){
      let edges=0
      const startPushes=service.auditPushes
      const route=service.routeOrthogonal({...r,charge:()=>{if(++edges>physicalEdges(r.channels))throw Error('edge work exceeded')}})
      const clean=native.routeOrthogonal(r)
      if(JSON.stringify(route)!==JSON.stringify(clean))nativeMismatch++
      maxEdges=Math.max(maxEdges,edges);maxPushes=Math.max(maxPushes,service.auditPushes-startPushes)
      if(oracle[k]!==Infinity)feasible++
      if((route?weight(route):Infinity)!==oracle[k]){
        if(route===undefined)unroutableRegressions++;else costRegressions++
      }
    }
    let multiMismatches=0
    const paired=cases.slice(0,40)
    for(const [at,r] of paired.entries()){
      // All ports are grid coordinates, so each alternative sees the identical grid.
      const other={x:grid.x[(grid.x.indexOf(r.start.x)+1)%grid.x.length]!,y:r.start.y}
      if(same(other,r.end))continue
      const starts=[{point:r.start,direction:r.exit,stub:0,cost:4},{point:other,direction:r.exit,stub:0,cost:0},{point:r.start,direction:r.exit,stub:0,cost:1}]
      const goal={point:r.end,direction:r.entry,stub:0,cost:2}
      const best=Math.min(...starts.map(src=>reachableCost({...r,start:src.point,exit:src.direction})+src.cost+goal.cost))
      const actual=service.routeOrthogonalPorts({...r,starts,ends:[goal]})
      if((actual?weight(actual.points)+starts[actual.start]!.cost+goal.cost:Infinity)!==best)multiMismatches++
    }
    const workCases=[]
    for(const side of [13,25,41])for(const minRun of [0,4.5,8]){
      const coords=Array.from({length:side},(_,i)=>i*0.5),p=Math.floor(side/2)
      const channels={x:coords,y:coords},r={...cases[0],minRun,start:{x:1,y:coords[p]},end:{x:3,y:coords[p+1]},exit:'E',entry:'E',channels,guided:true}
      let edges=0;const pushesBefore=service.auditPushes,t0=performance.now()
      const path=service.routeOrthogonal({...r,charge:()=>{if(++edges>physicalEdges(channels))throw Error('edge work exceeded')}})
      workCases.push({side,minRun,feasible:!!path,chargedEdges:edges,edgeBound:physicalEdges(channels),pushes:service.auditPushes-pushesBefore,ms:Number((performance.now()-t0).toFixed(3))})
      if(edges>10){let charged=0;const limit=Error('chosen budget')
        assert.throws(()=>native.routeOrthogonal({...r,charge:()=>{if(++charged>10)throw limit}}),err=>err===limit)
        assert.equal(charged,11)
      }
    }
    for(const side of [13,25,41]) {
      const coords=Array.from({length:side},(_,i)=>i*0.5), channels={x:coords,y:coords}
      const r={...cases[0],minRun:4,start:{x:0,y:0},end:{x:coords.at(-1),y:coords.at(-2)},exit:'E',entry:'E',channels,guided:true}
      let edges=0;const pushesBefore=service.auditPushes,t0=performance.now()
      const path=service.routeOrthogonal({...r,charge:()=>{if(++edges>physicalEdges(channels))throw Error('edge work exceeded')}})
      assert.ok(path)
      workCases.push({kind:'shared feasible two-turn corridor',side,minRun:4,feasible:true,chargedEdges:edges,edgeBound:physicalEdges(channels),pushes:service.auditPushes-pushesBefore,ms:Number((performance.now()-t0).toFixed(3))})
    }
    out[rev]={cases:cases.length,seed,feasible,multiCases:paired.filter(r=>!same({x:grid.x[(grid.x.indexOf(r.start.x)+1)%grid.x.length]!,y:r.start.y},r.end)).length,multiMismatches,unroutableRegressions,costRegressions,nativeMismatch,maxEdges,maxPushes,workCases}
    if(rev==='repo'){assert.equal(unroutableRegressions,0);assert.equal(costRegressions,0);assert.equal(multiMismatches,0);assert.equal(nativeMismatch,0)}
  }
} finally {
  console.log(JSON.stringify(out,null,2))
  rmSync(work,{recursive:true,force:true})
}
