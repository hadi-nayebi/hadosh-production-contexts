#!/usr/bin/env python3
"""Generic JSON tool for muse-scene/2: drop every node that is never visible inside [T0, T1)
(its time window, intersected with its parents', misses the span), then drop assets, cues and
shared tracks nothing uses any more. Pixels inside the span are unchanged.

  python prune_window.py IN.json OUT.json T0 T1
"""
import json, sys

src, out, T0, T1 = sys.argv[1], sys.argv[2], float(sys.argv[3]), float(sys.argv[4])
d = json.load(open(src))
cues = d.get('cues', {})


def tv(v):
    if isinstance(v, (int, float)):
        return v
    n, o = (v if isinstance(v, list) else [v, 0])
    if isinstance(n, list):
        return tv(n) + o
    return tv(cues[n]) + o


def keep(n, lo, hi):
    if 'time' in n:
        lo, hi = max(lo, tv(n['time'][0])), min(hi, tv(n['time'][1]))
    if lo >= T1 or hi <= T0 or lo >= hi:
        return None
    if 'children' in n:
        n['children'] = [c for c in (keep(c, lo, hi) for c in n['children']) if c is not None]
    return n


d['root'] = keep(d['root'], -1e18, 1e18)
d['audio'] = [a for a in d.get('audio', []) if tv(a['time'][0]) < T1 and tv(a['time'][1]) > T0]
txt = json.dumps([d['root'], d['audio']])
used = set()


def walk(n):
    for k in ('asset', 'mask'):
        if k in n:
            used.add(n[k])
    for f in n.get('frames', []):
        used.add(f[1])
    for v in n.get('views', []):
        used.add(v[0])
    for c in n.get('children', []):
        walk(c)


walk(d['root'])
used |= {a['asset'] for a in d['audio']}
d['assets'] = {k: v for k, v in d['assets'].items() if k in used}
d['tracks'] = {k: v for k, v in d.get('tracks', {}).items() if json.dumps({'use': k})[1:-1] in txt}
json.dump(d, open(out, 'w'), indent=1)
print('kept', len(d['assets']), 'assets', len(d['audio']), 'audio', len(d['tracks']), 'shared tracks')
