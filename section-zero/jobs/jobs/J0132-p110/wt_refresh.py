#!/usr/bin/env python3
"""Refresh pipeline/wt (system/ + tools/) to the live head of muse/section-zero-polish (EXE-wt-refresh method: blob compare, atomic write, sha check)."""
import sys, os, json, base64, hashlib, pathlib
sys.path.insert(0, os.path.expanduser('~/workspace/custom-connectors/custom.github-pat/bin'))
import gh
R = '/repos/hadi-nayebi/hadosh-production-contexts'
P = 'section-zero/muse-polish/'
WT = pathlib.Path(os.path.expanduser('~/workspace/section-zero/polish/pipeline/wt'))
def api(m, p, b=None):
    st, r = gh.call(m, R + p, b)
    assert st < 300, (st, p, r)
    return r
head = api('GET', '/git/ref/heads/muse/section-zero-polish')['object']['sha']
tree = api('GET', f'/git/trees/{head}?recursive=1')['tree']
bs = lambda b: hashlib.sha1(b'blob %d\0' % len(b) + b).hexdigest()
fetched = []
for e in tree:
    if e['type'] != 'blob' or not e['path'].startswith(P): continue
    rel = e['path'][len(P):]
    if not (rel.startswith('system/') or rel.startswith('tools/')): continue
    f = WT / rel
    if f.is_file() and bs(f.read_bytes()) == e['sha']: continue
    data = base64.b64decode(api('GET', f"/git/blobs/{e['sha']}")['content'])
    assert bs(data) == e['sha'], rel
    f.parent.mkdir(parents=True, exist_ok=True)
    tmp = f.with_name(f.name + '.tmp_refresh'); tmp.write_bytes(data); os.replace(tmp, f)
    fetched.append(rel)
print(json.dumps({'head': head, 'fetched': len(fetched), 'files': fetched[:60]}))
