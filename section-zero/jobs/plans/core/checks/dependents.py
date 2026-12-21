#!/usr/bin/env python3
"""Dependent-node check (anatomy cold check a5 N1, 2026-12-21): which other nodes must change when one node changes?

Gap it closes: moving u2-twice-token-b014 40 px, or retiming its pulse to a word, left its baked glow overlay
u2-twice-pulse-b014 behind (same pulse times 3.563/3.713, full-frame box over the token): the picture came apart in
two places, while migration_acceptance's move case passed because it only checked one-file locality.

A node D depends on target N when any of these hold (video-agnostic: reads only node shape, no ids):
  ref        D holds N's id as a reference value (any key except D's own `id`; "@<id>" anchors; {"$ref": id}).
  copy       D draws the same asset or sits in the identical (non-full-frame) box anywhere in the unit/film files;
             overlays coincident with a copy are dependents too.
  coincident D shares >= 2 track key times with N (|dt| <= TOL s), its time window overlaps N's, and its box covers
             or overlaps N's box (a full-frame overlay covers everything). That is a baked overlay or companion
             emphasis timed to N, so moving or retiming N alone leaves it behind.
Scope: every scene JSON under the scenes dir (unit files, root, A/B files), so cross-file consumers are found too.

CLI:  dependents.py <scenes_dir> <node_id> [--json]     -> list, exit 0 (none) / 3 (dependents found)
API:  find(scenes_dir, node_id) -> [{'id','file','why'}];  left_behind(base_dir, after_dir, node_id) -> dependents
      found in base whose node JSON is byte-identical after the edit (changed N, untouched dependent = fault).
Planted test: test_dependents.py (B014 token -> pulse found; a lone token move is a left-behind fault)."""
import json, os, sys

TOL = 0.02

def _files(scenes):
    for dp, dn, fn in os.walk(scenes):
        dn[:] = [d for d in dn if d not in ('assets', '_archive', 'legacy')]
        for f in sorted(fn):
            if f.endswith('.json') and not f.startswith('_'):
                yield os.path.join(dp, f)

def _nodes(o, out):
    if isinstance(o, dict):
        if isinstance(o.get('id'), str) and ('box' in o or 'tracks' in o or 'time' in o): out.append(o)
        for v in o.values(): _nodes(v, out)
    elif isinstance(o, list):
        for v in o: _nodes(v, out)
    return out

def _key_times(n):
    ts = []
    for v in (n.get('tracks') or {}).values():
        if isinstance(v, list):
            ts += [k[0] for k in v if isinstance(k, list) and k and isinstance(k[0], (int, float))]
    return sorted(set(ts))

def _num_window(n):
    t = n.get('time')
    return t if isinstance(t, list) and len(t) == 2 and all(isinstance(x, (int, float)) for x in t) else None

def _box(n):
    b = n.get('box')
    return b if isinstance(b, list) and len(b) == 4 and all(isinstance(x, (int, float)) for x in b) else None

def _fullframe(b, W=1280, H=720):
    return b[0] <= 0 and b[1] <= 0 and b[0] + b[2] >= W and b[1] + b[3] >= H

def _overlap(a, b):
    return a[0] < b[0] + b[2] and b[0] < a[0] + a[2] and a[1] < b[1] + b[3] and b[1] < a[1] + a[3]

def _refs(o, nid, skip_id=True):
    if isinstance(o, dict):
        for k, v in o.items():
            if k == 'id' and skip_id: continue
            if k in ('why', 'src', 'note', '_readme', '_why'): continue
            if v == nid or v == '@' + nid: return f'{k} = {v!r}'
            r = _refs(v, nid, False)
            if r: return f'{k}.{r}'
    elif isinstance(o, list):
        for v in o:
            if v == nid or v == '@' + nid: return f'[{v!r}]'
            r = _refs(v, nid, False)
            if r: return r
    return None

def _coincident(n, d):
    kn, kd = _key_times(n), _key_times(d)
    shared = [t for t in kn if any(abs(t - u) <= TOL for u in kd)]
    if len(shared) < 2: return None
    wn, wd = _num_window(n), _num_window(d)
    if wn and wd and not (wn[0] < wd[1] and wd[0] < wn[1]): return None
    bn, bd = _box(n), _box(d)
    if bn and bd and not _overlap(bn, bd): return None
    return f'coincident: shares key times {shared[:4]} and overlaps its box'

def find(scenes, nid):
    docs = {}
    for p in _files(scenes):
        try: docs[p] = json.load(open(p))
        except Exception: continue
    targets = [(p, n) for p, d in docs.items() for n in _nodes(d, []) if n.get('id') == nid]
    out = []
    for p, d in docs.items():     # override maps keyed by node id (A/B variant files: {"<node id>": {...}})
        def keyed(o, path=''):
            if isinstance(o, dict):
                for k, v in o.items():
                    if k == nid: out.append({'id': path or '(file)', 'file': os.path.relpath(p, scenes), 'why': f'ref: keyed override {path}.{k}'.lstrip('.')})
                    else: keyed(v, f'{path}.{k}' if path else k)
            elif isinstance(o, list):
                for v in o: keyed(v, path)
        keyed(d)
        for x in _nodes(d, []):
            if x.get('id') == nid: continue
            why = _refs(x, nid)
            if why: out.append({'id': x['id'], 'file': os.path.relpath(p, scenes), 'why': 'ref: ' + why}); continue
            for tp, n in targets:
                if tp != p: continue          # coincidence is judged inside the file that owns the node
                c = _coincident(n, x)
                if c: out.append({'id': x['id'], 'file': os.path.relpath(p, scenes), 'why': c}); break
    # copies (scope correction 2026-12-21 01:30): the same picture drawn again anywhere in the unit or film, matched by
    # asset id or identical box (u2-twice-token-b013/14/15/16 share one box; B016 is in another scene), and then the
    # overlays coincident with each copy (u2-twice-pulse-b013/15). Editing one copy alone splits the picture.
    tgt = [n for _, n in targets]
    tasset = {n.get('asset') for n in tgt if isinstance(n.get('asset'), str)}
    tbox = {tuple(_box(n)) for n in tgt if _box(n)}
    copies = []
    for p, d in docs.items():
        for x in _nodes(d, []):
            if x.get('id') == nid: continue
            if (isinstance(x.get('asset'), str) and x['asset'] in tasset) or (_box(x) and tuple(_box(x)) in tbox
                                                                              and not _fullframe(_box(x))):
                why = 'copy: same asset ' + x['asset'] if x.get('asset') in tasset else f'copy: same box {_box(x)}'
                out.append({'id': x['id'], 'file': os.path.relpath(p, scenes), 'why': why}); copies.append((p, x))
    for cp, c in copies:
        for x in _nodes(docs[cp], []):
            if x.get('id') in (nid, c['id']): continue
            co = _coincident(c, x)
            if co: out.append({'id': x['id'], 'file': os.path.relpath(cp, scenes), 'why': f'overlay of copy {c["id"]}: ' + co})
    seen = set(); res = []
    for r in out:
        k = (r['id'], r['file'])
        if k not in seen: seen.add(k); res.append(r)
    return res

def _node_json(scenes, rel, nid):
    try: d = json.load(open(os.path.join(scenes, rel)))
    except Exception: return None
    hits = [json.dumps(n, sort_keys=True) for n in _nodes(d, []) if n.get('id') == nid]
    return hits

def left_behind(base, after, nid):
    """Dependents of nid (found in base) whose own JSON did not change in after, while nid itself changed."""
    deps = find(base, nid)
    out = []
    for r in deps:
        if _node_json(base, r['file'], r['id']) == _node_json(after, r['file'], r['id']):
            out.append(r)
    return out

if __name__ == '__main__':
    if len(sys.argv) < 3: sys.exit(__doc__)
    r = find(sys.argv[1], sys.argv[2])
    if '--json' in sys.argv: print(json.dumps(r, indent=1))
    else:
        for x in r: print(f"{x['id']:40s} {x['file']:40s} {x['why']}")
        print(f'{len(r)} dependent(s) of {sys.argv[2]}')
    sys.exit(3 if r else 0)
