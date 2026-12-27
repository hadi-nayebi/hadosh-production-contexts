#!/usr/bin/env python3
# usage: jobs.py set ID key=value ...   |  jobs.py add JSON
import json,sys,fcntl,os,datetime
P=os.path.expanduser('~/workspace/goals/section-zero-blender-film/hidden_files/ops/jobs.json')
with open(P+'.lock','w') as L:
    fcntl.flock(L,fcntl.LOCK_EX)
    r=json.load(open(P))
    if sys.argv[1]=='add':
        j=json.loads(sys.argv[2])
        if not any(x['id']==j['id'] for x in r['jobs']): r['jobs'].append(j)
    else:
        for x in r['jobs']:
            if x['id']==sys.argv[2]:
                for kv in sys.argv[3:]:
                    k,v=kv.split('=',1)
                    try: v=json.loads(v)
                    except: pass
                    x[k]=v
    tmp=P+'.tmp'; json.dump(r,open(tmp,'w'),indent=1); os.replace(tmp,P)
