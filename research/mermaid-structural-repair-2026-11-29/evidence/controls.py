import json, os, pathlib, subprocess, sys, time
D=pathlib.Path(__file__).resolve().parent
W=(D.parent/(sys.argv[2] if len(sys.argv)>2 else 'repo')).resolve()
B=(D.parent/(sys.argv[3] if len(sys.argv)>3 else 'base')).resolve()
OLD=pathlib.Path('/workspace/pr623-dual-audit-2026-11-28')
PROBES=OLD/'ours-audit/evidence'
ENV=dict(os.environ, PATH='/workspace/mermaid-skill-comparison-2026-11-27/toolchain/node_modules/.bin:'+os.environ['PATH'], AGENTIC_MERMAID_SCENE_ASSERTIONS='0')
phase=sys.argv[1]
runs=[]
(D/f'{phase}-source.json').write_text(json.dumps({str(root):subprocess.check_output(['git','rev-parse','HEAD'],cwd=root,text=True).strip() for root in [W,B]},indent=2)+'\n')
def run(name, args, env=None):
    t=time.monotonic()
    r=subprocess.run(args,cwd=W,env=env or ENV,text=True,capture_output=True,timeout=150)
    (D/f'{phase}-{name}.log').write_text(r.stdout+r.stderr)
    info=dict(label=name,argv=list(map(str,args)),exit=r.returncode,elapsed=round(time.monotonic()-t,3))
    result=D/f'{phase}-{name}.json'
    if result.is_file(): info['counts']=json.loads(result.read_text())['counts']
    runs.append(info)
    (D/f'{phase}-commands.json').write_text(json.dumps(runs,indent=2)+'\n')
    print(name,r.returncode,info.get('counts',''),flush=True)
def gate(name,family,reps=2):
    run(name,['bun','run','layout:gate','--base',str(B),'--families',family,'--rounds','2','--reps',str(reps),'--json',str(D/f'{phase}-{name}.json')])
for name, path in [('minrun',PROBES/'minrun-witness.ts'),('stub',OLD/'openclaw-audit/evidence/router-stubs-witness.ts'),('note',PROBES/'note-ownership-probe.ts')]:
    run(name,['bun',str(path)])
gate('invalid-cohort','flowhcart')
for fault, family in [('paint_budget_fault','pie'),('edge_bounds_fault','state'),('repeated_pie_fault','pie')]:
    edits=json.loads((PROBES/f'{fault}.edits.json').read_text())
    originals={}
    try:
        for f, before, after in edits:
            target=W/f
            content=target.read_text()
            originals.setdefault(target,content)
            assert content.count(before)==1,(fault,f,before)
            target.write_text(content.replace(before,after))
        gate(fault,family)
    finally:
        for path, content in originals.items(): path.write_text(content)
gate('clean','pie,state')
