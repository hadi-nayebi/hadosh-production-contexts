import os,sys,subprocess
OPS=os.path.abspath(os.path.join(os.path.dirname(__file__),'..','..'))
# run test_dailies_trigger with focus.preview_job mutated via sitecustomize-style wrapper
wrap = """
import sys; sys.path.insert(0, %r)
import focus
_o = focus.preview_job
MODE = %r
def pj(reg):
    if MODE == 'ignore_status':
        for j in (reg or {}).get('jobs', []):
            if isinstance(j, dict) and j.get('preview_delivery') is True: return j
        return None
    if MODE == 'always_none': return None
    return _o(reg)
focus.preview_job = pj
import runpy; sys.argv=['test_dailies_trigger.py']; runpy.run_path(%r, run_name='__main__')
"""
for mode in ('none','ignore_status','always_none'):
    r=subprocess.run([sys.executable,'-c',wrap%(OPS,mode,os.path.join(OPS,'test_dailies_trigger.py'))],cwd=OPS,capture_output=True,text=True)
    last=(r.stdout.strip().splitlines() or ['?'])[-1]
    print(f"{mode:14s} rc={r.returncode} {last}")
