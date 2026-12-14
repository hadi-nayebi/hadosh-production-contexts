#!/usr/bin/env python3
"""U05-RELEASE-0605: land the Unit 5 public PDF (binary) on muse/sz-jobs via Git Data API (non-force), as LANES.md
APPROVED UNITS prescribes (the text pusher cannot carry binaries). One attempt; stops on any 403/429/other error."""
import sys, os, json, base64, hashlib
sys.path.insert(0, os.path.expanduser('~/workspace/custom-connectors/custom.github-pat/bin'))
os.environ.setdefault('GH_CALLER', 'U05-RELEASE-0605')
import gh
R = '/repos/hadi-nayebi/hadosh-production-contexts'; BR = 'muse/sz-jobs'
PATH = 'section-zero/jobs/plans/shared/approved_units/unit-05.pdf'
LOCAL = os.path.expanduser('~/workspace/section-zero/polish/plans/shared/approved_units/unit-05.pdf')
data = open(LOCAL, 'rb').read()
print('local', len(data), hashlib.sha256(data).hexdigest(), 'gitblob', hashlib.sha1(b'blob %d\0' % len(data) + data).hexdigest())
def ok(st, res, what):
    print(what, st)
    if st not in (200, 201): print(json.dumps(res)[:600]); sys.exit(2)
    return res
st, ref = gh.call('GET', f'{R}/git/ref/heads/{BR}'); ref = ok(st, ref, 'ref'); head = ref['object']['sha']
st, cm = gh.call('GET', f'{R}/git/commits/{head}'); cm = ok(st, cm, 'commit')
st, bl = gh.call('POST', f'{R}/git/blobs', {'content': base64.b64encode(data).decode(), 'encoding': 'base64'}); bl = ok(st, bl, 'blob')
st, tr = gh.call('POST', f'{R}/git/trees', {'base_tree': cm['tree']['sha'], 'tree': [{'path': PATH, 'mode': '100644', 'type': 'blob', 'sha': bl['sha']}]}); tr = ok(st, tr, 'tree')
au = {'name': 'Muse (Ravi)', 'email': 'ravi@muse.section-zero'}
st, nc = gh.call('POST', f'{R}/git/commits', {'message': 'U05-RELEASE-0605 land: Unit 5 approved public edition plans/shared/approved_units/unit-05.pdf (%d B, sha256 %s)' % (len(data), hashlib.sha256(data).hexdigest()),
                                               'tree': tr['sha'], 'parents': [head], 'author': au, 'committer': au}); nc = ok(st, nc, 'newcommit')
st, up = gh.call('PATCH', f'{R}/git/refs/heads/{BR}', {'sha': nc['sha'], 'force': False}); up = ok(st, up, 'ref-update')
print(json.dumps({'parent': head, 'commit': nc['sha'], 'blob': bl['sha']}))
