"""U6-point read-only probe: per-frame size of every B7 point in a scene (no save).
Prints JSON to argv[-1]."""
import sys, json
from pathlib import Path
HERE = Path(__file__).resolve().parent.parent
sys.path[:0] = [str(HERE), str(HERE.parents[2] / 'origin-grid' / 'stability' / 'atomic')]
import bpy, numpy as np
import b_u6_bpy as g, b_u6_core as K
out = sys.argv[-1]
POINTS = ['Boatness end', 'Joint', 'Travel pin', 'House mean point', 'Average glint']
fr = g.frames(); C, Q, F = g.cam(fr)
res = dict(F=float(F), frames=[int(fr[0]), int(fr[-1])], points={})
for n in POINTS:
    if n not in bpy.data.objects: res['points'][n] = 'absent'; continue
    o, a = g.track(n, fr); oc, c = g.track(n + ' • core', fr)
    me = o.data; rad = max(max(abs(v.co[i]) for v in me.vertices) for i in range(3)) if hasattr(me, 'vertices') else 1.0
    D = K.depth(C, Q, a['location'])
    wr = a['scale'][:, 0] * rad
    px = wr * F / np.maximum(D, 1e-9)
    # screen position
    B = K.back(Q); R = K.qrot(Q, np.broadcast_to([1., 0, 0], Q.shape[:-1] + (3,))); U = K.qrot(Q, np.broadcast_to([0, 1., 0], Q.shape[:-1] + (3,)))
    rel = a['location'] - C
    sx = 640 + F * np.einsum('ij,ij->i', rel, R) / D; sy = 360 - F * np.einsum('ij,ij->i', rel, U) / D
    vis = a['vis']; al = a['color'][:, 3]
    rows = []
    for i in np.flatnonzero(vis)[::15].tolist() + [int(np.flatnonzero(vis)[-1])] if vis.any() else []:
        rows.append(dict(f=int(fr[i]), alpha=round(float(al[i]), 3), D=round(float(D[i]), 4), px_r=round(float(px[i]), 2),
                         xy=[round(float(sx[i]), 1), round(float(sy[i]), 1)]))
    res['points'][n] = dict(mesh_r=float(rad), parent=o.parent.name if o.parent else None, rot_mode=o.rotation_mode,
                            spans=[[int(fr[i0]), int(fr[i1])] for i0, i1 in K.spans(vis)],
                            core_has_keys=bool(oc.animation_data and oc.animation_data.action),
                            px_r_min_visible=float(px[vis & (al > .5)].min()) if (vis & (al > .5)).any() else None,
                            px_r_max_visible=float(px[vis].max()) if vis.any() else None,
                            samples=rows)
Path(out).write_text(json.dumps(res, indent=1)); print('PROBE OK', out)
