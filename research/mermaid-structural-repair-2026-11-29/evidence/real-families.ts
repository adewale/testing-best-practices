import { mkdtempSync,readFileSync,rmSync,writeFileSync } from 'node:fs'
import { tmpdir } from 'node:os'
import { join,resolve } from 'node:path'
import { classify,gateInputs,summarize } from '../repo/eval/layout-compare/gate.ts'
import { readCapture } from '../repo/eval/layout-compare/gate-capture.ts'
const families=['architecture','c4','gantt','swimlane']
const all=gateInputs({families,generatedCount:0,balanced:false})
const short=all.filter(s=>!s.role)
const selected=families.flatMap(family=>{
  const rows=short.filter(row=>row.family===family)
  const official=rows.find(row=>row.key.startsWith('official/'))
  const issue=rows.find(row=>row.key.startsWith('fixture/'))
  return [...new Set([official,issue,rows[0],rows.at(-1)].filter(row=>row!==undefined))]
})
const work=mkdtempSync(join(tmpdir(),'mermaid-real-families-'))
try {
  const inputs=join(work,'inputs.json')
  writeFileSync(inputs,JSON.stringify(selected))
  const captures=['base','repo'].map(rev=>{
    const root=resolve(import.meta.dir,'..',rev), output=join(work,rev+'.json')
    const cmd=[process.execPath,resolve(import.meta.dir,'../repo/eval/layout-compare/gate-capture.ts'),root,inputs,output,'1','1']
    const r=Bun.spawnSync(cmd,{cwd:root,env:{...process.env,AGENTIC_MERMAID_ELK_CACHE:'0',AGENTIC_MERMAID_SCENE_ASSERTIONS:'0'},stdout:'inherit',stderr:'inherit'})
    if(r.exitCode!==0)throw Error('capture failed')
    return readCapture(JSON.parse(readFileSync(output,'utf8')),selected,1,true)
  })
  const result=summarize(selected.map((s,k)=>classify(s,[captures[0]![k]!],[captures[1]![k]!])))
  console.log(JSON.stringify(result,null,2))
  if(result.counts.broken||result.counts.regressed)process.exitCode=1
} finally {rmSync(work,{recursive:true,force:true})}
