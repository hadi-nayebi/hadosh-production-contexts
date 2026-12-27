"""Run every live film-tier check from kit/ci.py CHECKS exactly as listed (command + cwd), record rc and seconds.
Proves each command in the skill table runs from its stated cwd. Run under cpulock."""
import sys, subprocess, time, json, os
sys.path.insert(0,'kit'); import ci
out=[]
for c in ci.film_checks():
    name,cwd,cmd=c[1],c[2],[str(x) for x in c[3]]
    t=time.time()
    try:
        p=subprocess.run(cmd,cwd=cwd,capture_output=True,text=True,timeout=600)
        rc=p.returncode; tail=(p.stdout+p.stderr)[-300:]
    except subprocess.TimeoutExpired: rc='timeout'; tail=''
    out.append(dict(name=name,cwd=cwd,cmd=' '.join(cmd),rc=rc,sec=round(time.time()-t,1),tail=tail))
    print(name,rc,out[-1]['sec'],flush=True)
json.dump(out,open('work/skill-checks-2/film_checks_run.json','w'),indent=1)
