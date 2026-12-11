#!/usr/bin/env python3
"""Mirror the context programme (text only) to the JOB branch muse/sz-jobs under
section-zero/jobs/plans/... so Noema can read it. Never touches the video branch."""
import sys, os, glob, base64, json, time
sys.path.insert(0, os.path.expanduser('~/workspace/custom-connectors/custom.github-pat/bin'))
import gh
R = '/repos/hadi-nayebi/hadosh-production-contexts'
B = 'muse/sz-jobs'
L = os.path.expanduser('~/workspace/section-zero/polish/plans/')
files = ['playbooks/CTX.md', 'CTX_JOBLIST.md', 'context/WORKER_BRIEF.md', 'context/STATS.csv',
         'context/STATS_LATEST.md', 'context/INTAKE_MAP.md', 'context/DIRECTION.md', 'context/STATS-NOEMA.csv', 'context/RESOURCES.md']
files += [os.path.relpath(p, L) for p in sorted(glob.glob(L + 'context/*.md')) + sorted(glob.glob(L + 'context/reports/*.md'))]
seen = set(); n = 0
for f in files:
    if f in seen or not os.path.exists(L + f): continue
    seen.add(f)
    path = 'section-zero/jobs/plans/' + f
    st, cur = gh.call('GET', R + '/contents/' + path + '?ref=' + B)
    data = open(L + f, 'rb').read()
    if st == 200 and base64.b64decode(cur['content']) == data: continue
    body = {'message': 'CTX sync ' + f, 'branch': B, 'content': base64.b64encode(data).decode()}
    if st == 200: body['sha'] = cur['sha']
    for k in range(3):
        st2, r = gh.call('PUT', R + '/contents/' + path, body)
        if st2 in (200, 201): n += 1; break
        time.sleep(10)
    else:
        print('FAIL', f, st2)
print('synced', n, 'of', len(seen))
