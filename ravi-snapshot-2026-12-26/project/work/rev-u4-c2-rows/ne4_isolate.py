"""Isolate the C2 fill's own effect outside 681-1298: filled vs LIVE (pre-fill) spec, and LIVE vs pinned spec-before,
per NE-4 channel, frames <681 and >1298 separately; also v3 dump look channel vs each.
cwd PROJ: render-slot/cpulock --job REV-U4-C2-ROWS -- nice -n 15 python3 work/rev-u4-c2-rows/ne4_isolate.py"""
import json, os, sys
import numpy as np
PROJ = os.path.expanduser('~/workspace/projects/section-zero-blender')
sys.path.insert(0, os.path.join(PROJ, 'work/u4-c2-rows'))
import c2lib as L
S = L.S
fill = L.J(L.FILL)
base = L.J(os.path.join(PROJ, 'work/u4-spec-merge/spec-before/look.json'))
live = L.load_specs(); filled = L.apply(fill['entries'], live)
m, mw, pres, ch = L.dump('v3')
def find(lst, s):
    h = [c for c in lst if c['owner'] == s['owner'] and c['path'] == s['path'] and c['index'] == s['index']]
    return h[0] if len(h) == 1 else None
fr = np.arange(1, 1963)
def arr(c): return np.array([S.eval_fcurve(c['keys'], int(f), 'CONSTANT') for f in fr])
lo = fr < 681; hi = fr > 1298
worst = {}
for e in fill['entries']:
    if e['op'] != 'splice_keys':
        continue
    s = e['select']
    b, l, f = arr(find(base['params'], s)), arr(find(live['look.json']['params'], s)), arr(find(filled['look.json']['params'], s))
    name = 'look|mat|%s|%s|%d' % (s['owner'], s['path'], s['index'])
    d3 = np.asarray(ch[:, m['channels'].index(name)], float) if name in m['channels'] else None
    fl = np.abs(f - l); lb = np.abs(l - b)
    r = (s['owner'][:34], s['path'][7:13], s['index'], fl[lo].max(), fl[hi].max(),
         int(fr[hi][fl[hi] > 1e-4][0]) if (fl[hi] > 1e-4).any() else None,
         int(fr[hi][fl[hi] > 1e-4][-1]) if (fl[hi] > 1e-4).any() else None,
         lb[lo].max(), lb[hi].max(), None if d3 is None else np.abs(f - d3)[hi].max())
    print('%-34s %-6s %d | fill-live <681 %.3g >1298 %.3g (frames %s..%s) | live-before <681 %.3g >1298 %.3g | fill-v3dump >1298 %s' % r)
    k = [k['co'][0] for k in find(live['look.json']['params'], s)['keys']]
    worst[s['owner']] = [x for x in k if x > 1298][:3], [x for x in k if x < 681][-2:]
print('live keys around window (first >1298, last <681):')
for o, v in worst.items(): print(' ', o, v)
