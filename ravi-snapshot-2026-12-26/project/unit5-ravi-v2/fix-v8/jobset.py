import json, sys, fcntl, datetime, os
P = os.path.expanduser('~/workspace/goals/section-zero-blender-film/hidden_files/ops/jobs.json')
jid = sys.argv[1]; kv = dict(a.split('=', 1) for a in sys.argv[2:])
now = datetime.datetime.now(__import__('zoneinfo').ZoneInfo('America/New_York')).strftime('%Y-%m-%d %H:%M')
with open(P + '.lock', 'w') as lk:
    fcntl.flock(lk, fcntl.LOCK_EX)
    r = json.load(open(P))
    for j in r['jobs']:
        if j['id'] == jid:
            for k, v in kv.items():
                j[k] = now if v == 'NOW' else v
            j.setdefault('worker', 'cc82bd8c')
            break
    else:
        raise SystemExit('no job ' + jid)
    tmp = P + '.tmp'; json.dump(r, open(tmp, 'w'), indent=1); os.replace(tmp, P)
print(jid, kv)
