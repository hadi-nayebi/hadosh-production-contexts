#!/usr/bin/env python3
"""mergestretch.py BRANCH STRETCH [--dry] — V080/J0198 (generalises J0131 syncmerge.py).
2-parent merge commit on BRANCH (parents: branch head, live head) whose tree =
  live tree
  + every file the branch changed since its merge base (except root + slates.json)
  + live root with each `$include` line of this stretch that the branch root has, inserted after its branch-order predecessor
  + live slates.json minus this stretch's P110 slates (tools/slate_drop.py logic), their card images deleted.
Fast-forward ref update, never force. Refuses if live changed one of the branch's own files since the merge base."""
import sys, json, base64, os
sys.path.insert(0, os.path.expanduser('~/workspace/section-zero/polish/plans/jobs/J0131-v036'))
from ghx import api, head, tree, blob, P
br, st = sys.argv[1], sys.argv[2]
ROOT = P + 'system/scenes/section-zero-b001-035.final.json'
SL = P + 'system/scenes/section-zero/slates.json'
live = head('muse/section-zero-polish'); bh = head(br)
mb = api('GET', f'/compare/{live}...{bh}')['merge_base_commit']['sha']
lt, bt, mt = tree(live), tree(bh), tree(mb)
own = [p for p in set(bt) | set(mt) if p.startswith(P) and bt.get(p) != mt.get(p) and p not in (ROOT, SL)]
clash = [p for p in own if lt.get(p) != mt.get(p) and lt.get(p) != bt.get(p)]
if clash: sys.exit(f'live changed branch files since merge base: {clash}')
# root
r = json.loads(blob(lt[ROOT])); rb_ = json.loads(blob(bt[ROOT]))
def has(L, s): return any((isinstance(x, dict) and x.get('$include') == s) or x == s for x in L)
added = []
def walk(nb, nl, path):
    if isinstance(nb, dict):
        for k, v in nb.items():
            if isinstance(nl, dict) and k in nl: walk(v, nl[k], path + [k])
            elif isinstance(nl, dict) and isinstance(v, (list, dict)) and json.dumps(v).count(st) and k == '$include':
                nl[k] = v; added.append(path + [k])
    elif isinstance(nb, list) and isinstance(nl, list):
        for i, x in enumerate(nb):
            s = x.get('$include') if isinstance(x, dict) and len(x) == 1 else (x if isinstance(x, str) else None)
            if s and st in s and not has(nl, s):
                prev = nb[i - 1] if i else None
                j = next((k + 1 for k, y in enumerate(nl) if y == prev), len(nl)) if prev is not None else 0
                nl.insert(j, x); added.append(path + [s])
walk(rb_, r, [])
for k in ('spaces', 'styles'):
    s = f'section-zero/{st}.json#/{k}'
    if s in json.dumps(rb_.get(k, {})) and s not in json.dumps(r.get(k, {})):
        r.setdefault(k, {}).setdefault('$include', []).append(s); added.append([k, s])
rtxt = json.dumps(r, indent=1, ensure_ascii=False) + '\n'
# slates
d = json.loads(blob(lt[SL])); g = d['nodes']['slates'][0]
drop = [k for k in g['children'] if k.get('stretch') == st]; beats = {k['id'][len('slate-'):] for k in drop}
g['children'] = [k for k in g['children'] if k.get('stretch') != st]
dele = []
for b in beats:
    a = d['assets'].pop(f'slate-card-{b.lower()}', None)
    if a and P + 'system/scenes/' + a['src'] in lt: dele.append(P + 'system/scenes/' + a['src'])
    d['assets'].pop(f'slate-ravi-{b.lower()}', None)
d['audio_runs']['slate-voice'] = [c for c in d['audio_runs']['slate-voice'] if c['id'][len('slate-voice-'):].upper() not in {x.upper() for x in beats}]
stxt = json.dumps(d, ensure_ascii=False, indent=1) + '\n'
print(json.dumps({'live': live[:7], 'branch': bh[:7], 'merge_base': mb[:7], 'own': len(own), 'own_json': sorted(p[len(P):] for p in own if p.endswith('.json')),
                  'root_added': added, 'slates_dropped': sorted(beats), 'deleted': [p[len(P):] for p in dele]}, indent=1))
if '--dry' in sys.argv: sys.exit()
def B(txt): return api('POST', '/git/blobs', {'content': base64.b64encode(txt.encode()).decode(), 'encoding': 'base64'})['sha']
ent = [{'path': p, 'mode': '100644', 'type': 'blob', 'sha': bt.get(p)} for p in own if p in bt or p in lt]
ent += [{'path': ROOT, 'mode': '100644', 'type': 'blob', 'sha': B(rtxt)}, {'path': SL, 'mode': '100644', 'type': 'blob', 'sha': B(stxt)}]
ent += [{'path': p, 'mode': '100644', 'type': 'blob', 'sha': None} for p in dele]
base_tree = api('GET', f'/commits/{live}')['commit']['tree']['sha']
nt = api('POST', '/git/trees', {'base_tree': base_tree, 'tree': ent})['sha']
c = api('POST', '/git/commits', {'message': f'J0198 sync {st}: merge live {live[:7]} into {br} (additive root includes, own files kept, P110 slates for {st} dropped)', 'tree': nt, 'parents': [bh, live]})['sha']
api('PATCH', f'/git/refs/heads/{br}', {'sha': c, 'force': False})
print(json.dumps({'merge': c}))
