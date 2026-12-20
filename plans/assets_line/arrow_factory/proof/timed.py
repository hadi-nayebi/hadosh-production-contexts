#!/usr/bin/env python3
"""timed.py <label> <logfile> -- cmd...  : run cmd, append {label, wall, cpu(user+sys of the child tree)} to timed.jsonl"""
import sys, subprocess, time, resource, json, os
i = sys.argv.index('--'); label, log = sys.argv[1], sys.argv[2]; cmd = sys.argv[i+1:]
r0 = resource.getrusage(resource.RUSAGE_CHILDREN); t0 = time.time()
with open(log, 'a') as f:
    rc = subprocess.call(cmd, stdout=f, stderr=subprocess.STDOUT)
r1 = resource.getrusage(resource.RUSAGE_CHILDREN)
rec = {'label': label, 'rc': rc, 'wall': round(time.time()-t0, 2),
       'cpu': round((r1.ru_utime-r0.ru_utime)+(r1.ru_stime-r0.ru_stime), 2), 'at': time.strftime('%F %T')}
open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'timed.jsonl'), 'a').write(json.dumps(rec)+'\n')
print(json.dumps(rec), flush=True)
