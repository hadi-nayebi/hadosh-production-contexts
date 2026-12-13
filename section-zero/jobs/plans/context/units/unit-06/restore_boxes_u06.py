#!/usr/bin/env python3
"""restore_boxes_v1.json: for each Unit 6 panel, the boxes of every word label / name chip / ceramic / slot chip / home-patrol
wire visible at the panel's frame time, read from the staging scene JSON (work/u04-staging fragments b056-060/b061-065, blob-exact
muse/sz-next fc85c6d). Node time = film - 2.133333 (stated in every node why). Opacity/x/y tracks evaluated piecewise-linear
(smooth easing ignored, +8 px restore pad covers it). Used by grade_v1_u06.py RESTORE and by build_pdf_u06.py as keep-outs."""
import json, os
H = os.path.dirname(os.path.abspath(__file__))
S = os.path.expanduser('~/workspace/section-zero/polish/work/u04-staging/system/scenes/section-zero/')
OFF = 2.133333
KEYS = ('label', 'chip', 'ceramic', 'slot', 'wire')
def ev(tr, t, dflt):
    if not tr: return dflt
    if t <= tr[0][0]: return tr[0][1]
    for a, b in zip(tr, tr[1:]):
        if a[0] <= t <= b[0]: return a[1] + (b[1] - a[1]) * (t - a[0]) / max(1e-9, b[0] - a[0])
    return tr[-1][1]
nodes = []
for f in ('b056-060.json', 'b061-065.json'):
    for g in json.load(open(S + f))['nodes']['film']:
        def walk(x, gt):
            for c in x.get('children', []) or []:
                if c.get('type') == 'image' and any(k in c['id'] for k in KEYS): nodes.append((gt, x, c))
                walk(c, gt)
        walk(g, g.get('time'))
P = json.load(open(os.path.join(H, 'panels_v1.json'))); out = {}
for p in P:
    t = p['frame_t'] - OFF; bx = []
    for gt, par, c in nodes:
        if not gt or not (gt[0] <= t < gt[1]): continue
        tr = c.get('tracks', {})
        op = ev(tr.get('opacity'), t, 1) * ev(par.get('tracks', {}).get('opacity'), t, 1)
        if op < 0.05: continue
        x, y, w, h = c['box']; x = ev(tr.get('x'), t, x); y = ev(tr.get('y'), t, y)
        bx.append([round(x, 1), round(y, 1), w, h, c['id']])
    out[str(p['panel'])] = [b[:4] for b in bx]
    print(p['panel'], p['beat'], [b[4] for b in bx])
json.dump(out, open(os.path.join(H, 'restore_boxes_v1.json'), 'w'), indent=0)
