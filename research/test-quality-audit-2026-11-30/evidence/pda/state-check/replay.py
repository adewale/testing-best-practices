"""Evaluate a bounded candidate-manifest invariant against original CLI receipts."""
import argparse
import copy
import hashlib
import json
from pathlib import Path
import subprocess
import sys
import tempfile

HERE=Path(__file__).resolve().parent
CHECKER=HERE.parents[3]/'guidance/check-state-map.py'
OWNER='scripts/upgrade-dry-run.mjs:82-107'
REQUEST=['~1.7.0','0.35.0']
MODEL={
    'machine':'PDA candidate trial attribution',
    'scope':'One fixture candidate, one real npm manifest write and recorded downstream install/typecheck doubles. This checks which manifest was credited. It cannot verify registry resolution or dependency typechecking.',
    'initial':['invoked'],
    'states':{'invoked':{'phase':'entry'},'claimed_pass':{'phase':'final','passed':True,'write_ok':True,'requested':REQUEST,'observed':REQUEST},'no_pass':{'phase':'final','passed':False}},
    'transitions':[{'from':'invoked','action':'publish','to':end,'source':OWNER} for end in ('claimed_pass','no_pass')],
    'invariants':{
        'PublishedPassNeedsSuccessfulPreparation':{'when':{'phase':'final','passed':True},'require':{'write_ok':True}},
        'PublishedPassMustIdentifyActualManifest':{'when':{'phase':'final','passed':True},'require':{'observed':{'field':'requested'}}}
    }
}
def receipt(mode):
    text=(HERE.parent/(mode+'.txt')).read_text()
    case=json.JSONDecoder().raw_decode(text[text.index('{'):])[0]
    assert case['mode']==mode and case['cli_exit']==0
    events=case['events']
    assert events[0]['step']=='real npm pkg set'
    claim=next(x for x in case['printed'] if x.startswith('| Candidate |'))
    _,pi,agents=[x.strip() for x in claim.strip('|').split('|')]
    result={'phase':'final','passed':'| npm run typecheck | passed |' in case['printed'],'write_ok':events[0]['exit']==0,'requested':['~'+pi,agents]}
    typecheck=[x for x in events if x['step']=='stub run typecheck']
    if typecheck:
        assert len(typecheck)==1
        result['observed']=[typecheck[0]['pi'],typecheck[0]['agents']]
    return {'source':mode+'.txt, printed candidate and reported pass compared with the manifest captured by the downstream command double',
            'steps':[{'state':'invoked','facts':{'phase':'entry'}},{'action':'publish','state':'claimed_pass' if result['passed'] else 'no_pass','facts':result}]}
def main():
    ap=argparse.ArgumentParser(description=__doc__);ap.add_argument('--checker',type=Path,default=CHECKER);ap.add_argument('--record',type=Path);args=ap.parse_args()
    raw=args.checker.read_bytes()
    blob=hashlib.sha1(f'blob {len(raw)}\0'.encode()+raw).hexdigest()
    expected=(HERE/'checker.blob').read_text().strip()
    if blob!=expected:raise ValueError('Supplied checker differs from the recorded tool revision')
    with tempfile.TemporaryDirectory(prefix='pda-finite-check-') as work:
        work=Path(work)
        healthy=receipt('healthy');broken=receipt('read-only');repaired=receipt('repaired')
        missing=copy.deepcopy(healthy);missing['source']='Deliberately suppressed downstream telemetry from the healthy receipt';del missing['steps'][1]['facts']['observed']
        items={'map':MODEL,'healthy':healthy,'read-only':broken,'repaired':repaired,'missing-observation':missing}
        for name,v in items.items():(work/(name+'.json')).write_text(json.dumps(v,indent=2)+'\n')
        for label,traces,status,wanted in [('healthy-and-repaired',['healthy','repaired'],'checked',0),('failed-preparation',['read-only'],'counterexample',1),('missing-telemetry',['missing-observation'],'incomplete',3)]:
            command=[sys.executable,str(args.checker),'map.json']
            for name in traces:command+=['--trace',name+'.json']
            proc=subprocess.run(command,cwd=work,capture_output=True,text=True,timeout=10)
            verdict=json.loads(proc.stdout)
            kinds=[x['kind'] for t in verdict['traces'] for x in t['findings']]
            print(label,'exit',proc.returncode,verdict['status'],'trace findings',kinds)
            assert (proc.returncode,verdict['status'])==(wanted,status)
            if label=='failed-preparation':assert kinds.count('invariant-violation')==2
            (work/(label+'-verdict.json')).write_text(proc.stdout)
        if args.record:
            args.record.mkdir(parents=True,exist_ok=True)
            for p in work.glob('*.json'):(args.record/p.name).write_bytes(p.read_bytes())
if __name__=='__main__':main()
