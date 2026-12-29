"""Verify actual edit, timing and undo behavior without running Blender.

Run in the untouched private package. All changes go to a temporary copy.
"""
import json
import os
from pathlib import Path
import sys
import tempfile
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from timeline import Production,ROOT,load
from warm_review import copy
from acceptance import CASES
from statistics import median
import subprocess

def main():
    os.environ.pop('CHAPTER_CACHE', None)
    benchmarks=load(ROOT/'inputs/benchmarks.json')['rows']
    with tempfile.TemporaryDirectory() as tmp:
        root=Path(tmp)
        copy(root)
        def call(*args):
            out=subprocess.check_output([sys.executable,'studio.py',*map(str,args)],cwd=root,text=True)
            return json.loads(out[out.index('{\n'):])
        plan={}
        paired={}
        for k,value in CASES.items():
            row=benchmarks[k]
            original=Production(root).revision()
            call('edit',k,value,'--apply')
            r=call('estimate',k)
            assert r['active']==[k] and not any(r['already_finished'].values())
            assert r['missing_now']['five_seconds']==row['quick_poses']
            assert r['missing_now']['whole_review']==row['poses']
            costs=[x['seconds'] for x in row['direct_quick_trials'] if x['profile']==r['preview_work']]
            prediction=r['estimates']['new_quick_clip']
            assert costs and prediction['basis']=='development trial' and prediction['seconds']==round(median(costs),3),k
            assert prediction['observed_seconds']==[min(costs),max(costs)] and prediction['observations']==len(costs)
            assert r['estimates']['new_verified_join']['seconds'] is None
            plan[k]=prediction['seconds']
            matches=[x for x in row['direct_quick_trials'] if x['profile']==r['preview_work']]
            amounts=[round(x['seconds']+x['remaining_s'],3) for x in matches]
            paired[k]=r['estimates']['clip_plus_join']['seconds']
            assert paired[k]==round(median(amounts),3)
            assert r['estimates']['join_after_clip']['seconds']==round(median(x['remaining_s'] for x in matches),3)
            assert r['estimates']['restore_after_join']['seconds']==round(median(x['restore_s'] for x in matches),3)
            if k=='size':
                assert matches[0]['remaining_profile']==[[2,'strip',50,6,'ready',False]]
            if k=='hold':
                fresh=call('--threads',3,'estimate',k)
                assert fresh['estimates']['new_quick_clip']['basis']=='unmeasured'
                assert 'clip_plus_join' not in fresh['estimates']
                # Isolate successful comparable observations from incompatible
                # and failed attempts in the temporary log.
                path=root/'out/times.jsonl'
                history=path.read_bytes() if path.exists() else b''
                entry=dict(stage='quick',mode='edited',control=k,renders=1,threads=6,profile=r['preview_work'])
                with path.open('a') as f:
                    for seconds in (60,50,48):print(json.dumps(dict(entry,seconds=seconds)),file=f)
                    print(json.dumps(dict(entry,seconds=400,status=-9)),file=f)
                    print(json.dumps(dict(entry,seconds=80,profile=fresh['preview_work'],threads=3)),file=f)
                actual=call('estimate',k)['estimates']['new_quick_clip']
                assert actual==dict(seconds=50,basis='local median',observations=3,observed_seconds=[48,60])
                path.write_bytes(history)
            call('restore')
            assert Production(root).revision()==original
        print(json.dumps({'project':'disposable','first_clip_seconds':plan,'clip_plus_join_seconds':paired,'rollback_count':len(plan),
                         'different_load_excluded':True,'failed_run_excluded':True},indent=2))
if __name__=='__main__':
    if not __debug__: raise RuntimeError('Assertions required')
    main()
