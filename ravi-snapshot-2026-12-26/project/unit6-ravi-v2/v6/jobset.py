#!/usr/bin/env python3
"""jobset.py ID key=value ... : atomic update of one job in ops/jobs.json (flock)."""
import sys, json, fcntl, os
P=os.path.expanduser('~/workspace/goals/section-zero-blender-film/hidden_files/ops/jobs.json')
with open(P+'.lock','w') as L:
    fcntl.flock(L, fcntl.LOCK_EX)
    r=json.load(open(P))
    for j in r['jobs']:
        if j['id']==sys.argv[1]:
            for kv in sys.argv[2:]:
                k,v=kv.split('=',1); j[k]=v
            break
    else: raise SystemExit('no job '+sys.argv[1])
    t=P+'.tmp'; json.dump(r,open(t,'w'),indent=1); os.replace(t,P)
print('ok',sys.argv[1])
