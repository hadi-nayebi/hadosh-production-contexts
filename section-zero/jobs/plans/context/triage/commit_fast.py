#!/usr/bin/env python3
"""Commit the TRIAGE-1815 deferred job files in ONE commit under job id TRIAGE-1815 (author Muse (Ravi)).
One recursive tree read instead of one GET per file; only files listed in argv[1] that differ from the branch."""
import sys, os, hashlib, time
sys.path.insert(0, os.path.expanduser('~/workspace/custom-connectors/custom.github-pat/bin'))
import gh
R = '/repos/hadi-nayebi/hadosh-production-contexts'; BR = 'muse/sz-jobs'; PRE = 'section-zero/jobs/plans/'
L = os.path.expanduser('~/workspace/section-zero/polish/plans/')
def bsha(d): return hashlib.sha1(b'blob %d\0' % len(d) + d).hexdigest()
paths = [l.strip() for l in open(sys.argv[1]) if l.strip()]
msgtxt = sys.argv[2]
for attempt in range(5):
    st, ref = gh.call('GET', R + '/git/ref/heads/' + BR); head = ref['object']['sha']
    st, c = gh.call('GET', R + '/git/commits/' + head)
    st, t = gh.call('GET', R + '/git/trees/' + c['tree']['sha'] + '?recursive=1')
    rem = {x['path']: x['sha'] for x in t['tree'] if x['type'] == 'blob'}
    items = []
    for p in paths:
        data = open(L + p, 'rb').read(); rel = PRE + p
        if rem.get(rel) != bsha(data):
            items.append({'path': rel, 'mode': '100644', 'type': 'blob', 'content': data.decode()})
    if not items: print('nothing to commit'); sys.exit(0)
    base = c['tree']['sha']
    for i in range(0, len(items), 300):
        st, nt = gh.call('POST', R + '/git/trees', {'base_tree': base, 'tree': items[i:i+300]})
        assert st in (200, 201), (st, nt); base = nt['sha']
    who = {'name': 'Muse (Ravi)', 'email': 'ravi@muse.section-zero'}
    msg = f'TRIAGE-1815 observe/running: {msgtxt} ({len(items)} job files)\n\njob: TRIAGE-1815\nauthor-agent: ravi\n'
    st, nc = gh.call('POST', R + '/git/commits', {'message': msg, 'tree': base, 'parents': [head], 'author': who, 'committer': who})
    assert st in (200, 201), (st, nc)
    st, up = gh.call('PATCH', R + '/git/refs/heads/' + BR, {'sha': nc['sha'], 'force': False})
    if st == 200: print('committed', nc['sha'][:7], len(items), 'files'); sys.exit(0)
    print('ref moved, retry', st); time.sleep(2)
sys.exit(1)
