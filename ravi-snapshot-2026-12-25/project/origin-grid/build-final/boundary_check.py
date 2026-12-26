"""Rendered (absolute) mask-step check: for the worst mask boundaries the gate found, render the frame with and
without the grid (isolates the grid), sample the isolated brightness along each piece of that line, and report
the step between neighbouring pieces in /255. Pass: every step <= 2/255 (soft-edge standard).
  blender -b <scene> -t 2 --python-exit-code 1 -P boundary_check.py -- <masks.json> <out.json> [n_per_event]
"""
import sys, json, bpy, numpy as np
from mathutils import Vector
from bpy_extras.object_utils import world_to_camera_view as w2c
sys.path.insert(0, '/home/hatch/workspace/projects/section-zero-blender/origin-grid/prep')
import grid_prep as gp
og = gp.og
args = sys.argv[sys.argv.index('--') + 1:]
masks = json.load(open(args[0])); out = args[1]; N = int(args[2]) if len(args) > 2 else 4
sc = bpy.context.scene; W, H = sc.render.resolution_x, sc.render.resolution_y
cases = []
for ev, r in masks['events'].items():
    seen = set()
    for t in r['top10']:
        if t['peak_alpha'] < 0.02: continue
        k = (t['frame'], t['line'])
        if k in seen: continue
        seen.add(k); cases.append((ev, t))
        if len(seen) >= N: break
shots = gp.Shots(sc); G = gp.grid_objs(); res = []
OTHERS = [o for o in bpy.data.objects if o.type in ('MESH','CURVE','FONT','GPENCIL') and not o.name.startswith('Origin grid') and not o.hide_render]
ISO = '--iso' in sys.argv
if ISO:
    for o in OTHERS: o.hide_render = True   # nothing occludes the line: pure grid alpha
cache = {}
for ev, t in cases:
    f, lid = t['frame'], t['line']
    if (f, lid) not in cache:
        mine = [o for o in G if o.name.startswith('Origin grid | line %s | ' % lid)]
        gp.set_hidden(G, True); gp.set_hidden(mine, False); a = shots.img(f)
        gp.set_hidden(mine, True); b = shots.img(f); gp.set_hidden(G, False)
        d = np.clip((np.asarray(a, float) - np.asarray(b, float)), 0, None)
        d = d.max(axis=2) if d.ndim == 3 else d
        if d.max() <= 1.0 + 1e-6: d = d * 255.
        cache[(f, lid)] = d
    d = cache[(f, lid)]; sc.frame_set(f); dg = bpy.context.evaluated_depsgraph_get()
    i0, i1 = t['segs']; vals = {}
    for i in range(max(0, i0 - 6), min(og.SEGMENTS, i1 + 7)):
        o = bpy.data.objects.get('Origin grid | line %s | seg %d' % (lid, i))
        if o is None: continue
        eo = o.evaluated_get(dg); M = eo.matrix_world
        bb = [M @ Vector(c) for c in eo.bound_box]
        # piece axis = longest bbox extent; sample 5 points along its middle 60%
        c = sum(bb, Vector()) / 8
        ext = max(((bb[j] - bb[0]) for j in range(1, 8)), key=lambda v: v.length)
        pts = [c + ext * s for s in (-.3, -.15, 0, .15, .3)]
        samp = []
        for p in pts:
            q = w2c(sc, sc.camera, p); x, y = q.x * W, (1 - q.y) * H
            xi, yi = int(round(x)), int(round(y))
            if 2 <= xi < W - 2 and 2 <= yi < H - 2 and q.z > 0:
                samp.append(d[yi - 1:yi + 2, xi - 1:xi + 2].max())    # line peak brightness near the piece axis
        if samp: vals[i] = float(np.median(samp))
    ks = sorted(vals); steps = [(abs(vals[ks[j + 1]] - vals[ks[j]]), ks[j], ks[j + 1]) for j in range(len(ks) - 1) if ks[j + 1] == ks[j] + 1]
    worst = max(steps) if steps else (0, None, None)
    res.append(dict(event=ev, frame=f, line=lid, gate_step=t['step'], peak_alpha=t['peak_alpha'],
                    piece_values={k: round(v, 1) for k, v in vals.items()}, worst_abs_step=round(worst[0], 2), at=worst[1:]))
    print('BOUNDARY', ev, f, lid, 'gate', t['step'], 'abs worst %.2f/255' % worst[0], 'at', worst[1:], 'vals', [round(vals[k], 1) for k in ks])
shots.close()
ok = all(r['worst_abs_step'] <= 2.0 for r in res)
json.dump(dict(cases=res, pass_=ok), open(out, 'w'), indent=1)
print('BOUNDARY', 'PASS' if ok else 'FAIL', 'worst', max((r['worst_abs_step'] for r in res), default=0))
sys.exit(0 if ok else 4)
