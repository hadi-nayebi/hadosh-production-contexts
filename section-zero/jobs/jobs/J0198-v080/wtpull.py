#!/usr/bin/env python3
"""wtpull.py WT_DIR BRANCH — bring a sz_job worktree to BRANCH head by blob diff (workaround: `sz_job.py sync` crashes
with 'provider response was not valid JSON' when the merge API returns 204 because the branch already contains live)."""
import sys, json, os, pathlib, base64
sys.path.insert(0, os.path.expanduser('~/workspace/section-zero/polish/plans/jobs/J0131-v036'))
from ghx import api, head, tree, blob, P
wt = pathlib.Path(sys.argv[1]); br = sys.argv[2]
st = json.loads((wt / '.sz_worktree.json').read_text())
h = head(br); t = tree(h)
key = next(k for k, v in st.items() if isinstance(v, dict))
old = st[key]
new = {p[len(P):]: s for p, s in t.items() if p.startswith(P)}
n = 0
for rel, s in new.items():
    if old.get(rel) != s:
        f = wt / rel; f.parent.mkdir(parents=True, exist_ok=True); f.write_bytes(blob(s)); n += 1
gone = [rel for rel in old if rel not in new]
for rel in gone:
    try: (wt / rel).unlink()
    except FileNotFoundError: pass
st[key] = new; st['base'] = h
(wt / '.sz_worktree.json').write_text(json.dumps(st))
print(json.dumps({'head': h[:7], 'downloaded': n, 'deleted': len(gone)}))
