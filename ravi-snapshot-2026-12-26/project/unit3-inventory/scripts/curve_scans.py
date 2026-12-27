"""Blink + overshoot scans over every animated F-curve (objects, materials, node trees, world...).
blender -b SCENE.blend -t 1 --python-exit-code 1 -P curve_scans.py -- OUT.json [F0 F1]
Blink: a visibility channel (scale, alpha-like, hide_*) that is 'on', drops to ~0, and is back on within 15 frames.
       Also checked on effective scale (product of parent-chain scale curves) of every object.
Overshoot: within one continuous motion interval of a location/rotation/scale channel, the value passes beyond
       the interval's end value and returns (interior extremum beyond the target), magnitude relative to travel.
       Arcs/bounces are reported too (classified later by hand); scale > end value during growth = pop overshoot.
Read-only: never saves the file."""
import bpy, sys, json
argv = sys.argv[sys.argv.index('--') + 1:]
out = argv[0]
sc = bpy.context.scene
F0 = int(argv[1]) if len(argv) > 1 else sc.frame_start
F1 = int(argv[2]) if len(argv) > 2 else sc.frame_end
FR = range(F0, F1 + 1)
WIN = 15

def owners():
    for o in bpy.data.objects: yield 'object', o.name, o
    for m in bpy.data.materials:
        yield 'material', m.name, m
        if m.node_tree: yield 'material_nodes', m.name, m.node_tree
    for w in bpy.data.worlds:
        yield 'world', w.name, w
        if w.node_tree: yield 'world_nodes', w.name, w.node_tree
    for s in bpy.data.scenes:
        yield 'scene', s.name, s
        if s.node_tree: yield 'compositor', s.name, s.node_tree
    for c in bpy.data.cameras: yield 'camera_data', c.name, c
    for l in bpy.data.lights: yield 'light_data', l.name, l
    for k in bpy.data.shape_keys: yield 'shape_keys', k.name, k
    for g in bpy.data.node_groups: yield 'node_group', g.name, g

def is_vis(path, index):
    p = path.lower()
    if p.endswith('scale') or 'hide' in p or 'alpha' in p or 'opacity' in p or 'strength' in p: return True
    if p.endswith('default_value') and index == 3: return True      # RGBA alpha
    if p.endswith('color') and index == 3: return True
    return False

def blinks(vals, on_thr, off_thr):
    hits = []
    n = len(vals); i = 0
    while i < n:
        if vals[i] <= off_thr and i > 0 and max(vals[max(0, i - WIN):i]) >= on_thr:
            # went off at i; does it come back on within WIN frames after the off run ends?
            j = i
            while j < n and vals[j] <= off_thr: j += 1
            off_len = j - i
            k = j
            while k < n and k < j + WIN and vals[k] < on_thr: k += 1
            if k < n and k < j + WIN and off_len <= WIN:
                hits.append([F0 + i, F0 + j - 1, F0 + k, off_len])
            i = j
        else:
            i += 1
    return hits

res = dict(blinks=[], eff_blinks=[], overshoot=[], scanned=0, scene=bpy.data.filepath, range=[F0, F1])
scale_curves = {}   # object name -> {axis: vals}
for kind, name, idb in owners():
    ad = getattr(idb, 'animation_data', None)
    if not ad or not ad.action: continue
    for fc in ad.action.fcurves:
        vals = [fc.evaluate(f) for f in FR]
        res['scanned'] += 1
        vmax, vmin = max(vals), min(vals)
        if vmax - vmin < 1e-6: continue
        tag = dict(kind=kind, owner=name, path=fc.data_path, index=fc.array_index)
        if kind == 'object' and fc.data_path == 'scale':
            scale_curves.setdefault(name, {})[fc.array_index] = vals
        if is_vis(fc.data_path, fc.array_index):
            on = vmin + 0.5 * (vmax - vmin); off = vmin + 0.02 * (vmax - vmin)
            for h in blinks(vals, on, off): res['blinks'].append(dict(tag, off_from=h[0], off_to=h[1], back_on=h[2], off_frames=h[3]))
        # overshoot within continuous motion intervals
        if fc.data_path.split('.')[-1] in ('location', 'rotation_euler', 'scale') or fc.data_path.endswith('default_value'):
            d = [vals[i] - vals[i - 1] for i in range(1, len(vals))]
            i = 0
            while i < len(d):
                if abs(d[i]) <= 1e-6: i += 1; continue
                j = i
                while j < len(d) and (abs(d[j]) > 1e-6 or (j + 1 < len(d) and abs(d[j + 1]) > 1e-6)): j += 1
                seg = vals[i:j + 1]; a, b = seg[0], seg[-1]
                travel = abs(b - a)
                if travel > 1e-4:
                    lo, hi = min(a, b), max(a, b)
                    beyond = max(max(seg) - hi, lo - min(seg))
                    if beyond > 0.02 * travel and beyond > 1e-4:
                        # where is the extreme beyond the end?
                        if max(seg) - hi >= lo - min(seg): fx = F0 + i + seg.index(max(seg)); ex = max(seg)
                        else: fx = F0 + i + seg.index(min(seg)); ex = min(seg)
                        res['overshoot'].append(dict(tag, start=F0 + i, end=F0 + j, v_start=round(a, 4), v_end=round(b, 4),
                            extreme=round(ex, 4), at=fx, beyond_pct=round(100 * beyond / travel, 1),
                            past_end=bool(abs(ex - b) < abs(ex - a))))
                i = j + 1

# effective scale = own scale x parents' scale (animated curves only; static scales are constant factors)
def chain(o):
    c = []
    while o: c.append(o.name); o = o.parent
    return c
for o in bpy.data.objects:
    ch = [n for n in chain(o) if n in scale_curves]
    if not ch or (len(ch) == 1 and ch[0] == o.name and o.name in scale_curves and False): continue
    if len(ch) < 2: continue   # single-curve cases already covered above
    eff = [1.0] * len(FR)
    for n in ch:
        sx = scale_curves[n].get(0) or scale_curves[n].get(1) or scale_curves[n].get(2)
        eff = [e * abs(s) for e, s in zip(eff, sx)]
    vmax = max(eff)
    if vmax < 1e-6: continue
    for h in blinks(eff, 0.5 * vmax, 0.02 * vmax):
        res['eff_blinks'].append(dict(object=o.name, chain=ch, off_from=h[0], off_to=h[1], back_on=h[2], off_frames=h[3]))
# exit drift: an object (or its parent chain) moves while/just before it shrinks to 0 -> it slides past where it rested
res['exit_drift'] = []
for o in bpy.data.objects:
    ad = o.animation_data
    if not ad or not ad.action or o.name not in scale_curves: continue
    sx = scale_curves[o.name].get(0) or list(scale_curves[o.name].values())[0]
    smax = max(abs(v) for v in sx)
    if smax < 1e-6: continue
    for i in range(1, len(sx)):
        if abs(sx[i]) <= 0.02 * smax and abs(sx[i - 1]) > 0.02 * smax:      # reaches 0 at i
            j = i
            while j > 0 and abs(sx[j - 1]) < 0.98 * smax and abs(sx[j-1]-sx[j]) > 1e-7: j -= 1   # shrink start
            a0 = max(0, j - 10)
            for fc in ad.action.fcurves:
                if fc.data_path != 'location': continue
                v = [fc.evaluate(F0 + k) for k in range(a0, i + 1)]
                rest = v[0]
                drift = max(abs(x - rest) for x in v)
                if drift > 0.02:
                    res['exit_drift'].append(dict(object=o.name, axis=fc.array_index, shrink=[F0 + j, F0 + i],
                        rest=round(rest, 4), extreme=round(max(v, key=lambda x: abs(x - rest)), 4), drift=round(drift, 4)))
json.dump(res, open(out, 'w'), indent=1)
print('EXIT_DRIFT', len(res['exit_drift']))
print('SCANNED', res['scanned'], 'BLINKS', len(res['blinks']), 'EFF_BLINKS', len(res['eff_blinks']), 'OVERSHOOT', len(res['overshoot']))
