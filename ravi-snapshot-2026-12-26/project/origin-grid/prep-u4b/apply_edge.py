"""Unit 4 v4b: grid lines that leave the picture dissolve INSIDE it (Hadi 19:50: no visible end or boundary).
v4 holds line widths through the oval fade, so lines that run off the frame are still lit at the frame edge
(review-v4 flag: right edge 33-53/255). Fix = pull the fade's zero point inside the visible frame, per line,
only where a line leaves the frame: new fade = v4 fade * smoothstep((m - EDGE0)/RAMP), m = the smallest
distance in px from that point of the line to any frame side over every frame the grid is on (camera is the
fixed cam0097 view for 97..1788; grid moves/scales, so all frames are sampled). Nothing else changes: no keys,
widths, colours, geometry. Usage: blender -b v4.blend -t 2 --python-exit-code 1 -P apply_edge.py -- OUT.blend REPORT.json
env PROOF=dir: also render grid-only/empty/full proof frames before and after (fast tabletop pass)."""
import bpy, sys, os, json, math, hashlib, re
from mathutils import Vector
from bpy_extras.object_utils import world_to_camera_view
out, rep = sys.argv[sys.argv.index('--')+1:][:2]
EDGE0, RAMP, FA, FB, STEP = 12., 120., 77, 1802, 3
def ease(x): x = min(1., max(0., x)); return x*x*(3-2*x)
def sig():
    h = hashlib.sha256(); n = k = 0
    for a in sorted(bpy.data.actions, key=lambda a: a.name):
        for c in sorted(a.fcurves, key=lambda c: (c.data_path, c.array_index)):
            n += 1; ts = [round(p.co[0], 4) for p in c.keyframe_points]; k += len(ts)
            h.update(f"{a.name}|{c.data_path}|{c.array_index}|{ts}".encode())
    return h.hexdigest(), n, k
def valsig():
    h = hashlib.sha256()
    for a in sorted(bpy.data.actions, key=lambda a: a.name):
        for c in sorted(a.fcurves, key=lambda c: (c.data_path, c.array_index)):
            h.update(str([(round(p.co[1], 6), round(p.handle_left[1], 6), round(p.handle_right[1], 6)) for p in c.keyframe_points]).encode())
    return h.hexdigest()
def geosig():
    h = hashlib.sha256()
    for o in sorted(bpy.data.objects, key=lambda o: o.name):
        if o.type == 'MESH':
            co = [0.]*(len(o.data.vertices)*3); o.data.vertices.foreach_get('co', co); h.update(str([round(c, 6) for c in co]).encode())
    return h.hexdigest()
s = bpy.context.scene; cam = s.camera
W = s.render.resolution_x * s.render.resolution_percentage // 100; H = s.render.resolution_y * s.render.resolution_percentage // 100
s0, v0, g0 = sig(), valsig(), geosig()
names = sorted(o.name for o in bpy.data.objects if o.name.startswith('B037 | Parallel to ') and o.type == 'MESH') + ['Principal measure', 'Principal measure.001']
assert len(names) == 38, len(names)
def keyf(n):
    if n.startswith('Principal'): return lambda co: round(co.z, 5)
    return (lambda co: round(co.y, 5)) if 'history' in n else (lambda co: round(co.x, 5))
groups = {}
for n in names:
    me = bpy.data.objects[n].data; assert 'fade' in me.attributes, n; k = keyf(n); g = {}
    for v in me.vertices: g.setdefault(k(v.co), []).append(v.index)
    cen = {kk: sum((me.vertices[i].co for i in ii), Vector()) / len(ii) for kk, ii in g.items()}
    groups[n] = (g, cen)
PROOF = os.environ.get('PROOF')
FR = [int(x) for x in os.environ.get('PFRAMES', '').split(',') if x]
def renders(tag):
    if not PROOF: return {}
    OPEN = '/home/hatch/workspace/projects/section-zero-blender/unit4-ravi-v2/work/project/opening'
    if OPEN not in sys.path: sys.path.insert(0, OPEN)
    import fast, focus, retime
    from pathlib import Path
    ORIG = retime.mapper(s.get('retime')); u = s['unit']
    plate = focus.plate(Path(os.environ['CACHE']) / 'u4' / 'cam0097.png')
    allact = [o for o in s.objects if o.get('lesson') == u and not o.get('background')]
    grid = [o for o in allact if re.search(r'B037 \| Parallel to |Principal measure', o.name)]
    done = {}
    for var, act, frames in (('gridonly', grid, FR), ('full', allact, [176, 491, 697])):
        d = Path(PROOF) / f'{tag}-{var}'; d.mkdir(parents=True, exist_ok=True); r = fast.Renderer(s, act, plate); ok = []
        for f in frames:
            if not (97 <= ORIG(f) < 1788): continue
            s.frame_set(f); r.render(str(d / f'f{f:04d}.png')); ok.append(f)
        r.close(); done[var] = ok
    if tag == 'v4':   # empty plate: grid-only minus this = grid light alone
        d = Path(PROOF) / 'empty'; d.mkdir(parents=True, exist_ok=True)
        try:
            r = fast.Renderer(s, [], plate); s.frame_set(491); r.render(str(d / 'plate.png')); r.close(); done['empty'] = 'actors=[]'
        except Exception as e:
            done['empty_err'] = repr(e)
    return done
pre = renders('v4')
# smallest margin to the frame over all grid frames, per line point
marg = {n: {kk: 1e9 for kk in groups[n][1]} for n in names}
nfr = 0
for f in range(FA, FB + 1, STEP):
    s.frame_set(f); nfr += 1
    for n in names:
        o = bpy.data.objects[n]; M = o.matrix_world
        if max(abs(x) for x in M.to_scale()) < 1e-4: continue
        for kk, c in groups[n][1].items():
            p = world_to_camera_view(s, cam, M @ c)
            m = -1e9 if p.z <= 0 else min(p.x * W, W - p.x * W, (1 - p.y) * H, H - (1 - p.y) * H)
            if m < marg[n][kk]: marg[n][kk] = m
info = {}
for n in names:
    me = bpy.data.objects[n].data; at = me.attributes['fade']; vals = [0.] * len(me.vertices); at.data.foreach_get('value', vals)
    old = list(vals); g = groups[n][0]; ch = 0; mx = 0.
    for kk, ii in g.items():
        e = ease((marg[n][kk] - EDGE0) / RAMP)
        for i in ii: vals[i] = old[i] * e
        if e < 1: ch += 1
        mx = max(mx, max(old[i] - vals[i] for i in ii))
    at.data.foreach_set('value', vals); me.update()
    info[n] = {"points": len(g), "points_ramped": ch, "min_margin_px": round(min(marg[n].values()), 1), "max_fade_drop": round(mx, 4)}
s1, v1, g1 = sig(), valsig(), geosig()
assert s0 == s1, 'key times changed'; assert v0 == v1, 'key values changed'; assert g0 == g1, 'geometry changed'
post = renders('v4b')
# projected polylines (new fade) for the step check
proj = {"W": W, "H": H, "frames": {}}
for f in (176, 491):
    s.frame_set(f); fr = {}
    for n in names:
        o = bpy.data.objects[n]; M = o.matrix_world; at = o.data.attributes['fade']; g, cen = groups[n]; pts = []
        for kk in sorted(cen):
            p = world_to_camera_view(s, cam, M @ cen[kk]); pts.append([p.x * W, (1 - p.y) * H, p.z, max(at.data[i].value for i in g[kk])])
        fr[n] = {"pts": pts}
    proj["frames"][str(f)] = fr
bpy.ops.wm.save_as_mainfile(filepath=out, compress=True, copy=False)
json.dump({"edge0_px": EDGE0, "ramp_px": RAMP, "frames_sampled": nfr, "step": STEP, "lines": info,
           "key_signature": {"sha": s0[0], "curves": s0[1], "keys": s0[2]}, "values_unchanged": True, "geometry_unchanged": True,
           "proof_pre": pre, "proof_post": post, "proj": proj, "out": out}, open(rep, 'w'), indent=1)
print("EDGE OK", sum(1 for v in info.values() if v["points_ramped"]), "of", len(info), "lines ramped;", s0[1], "curves", s0[2], "keys")
