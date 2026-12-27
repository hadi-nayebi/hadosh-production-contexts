"""A/B two-way proof build (derived from g3_build_u5v7.py) (Hadi 12:09/12:14/12:14:57; PACING-TWO-WAY.md).
blender -b Direction-05-AB-base149.blend -P ab_twoway.py -- OUT.blend LOG.json
Base = v6 time-mapped to 3236 frames (149 f line slot, J49/J50), all old grid objects removed.
Adds: event B local bend grid, common-origin grids (C1, C2), dashed straight lines for the
two-way handover, the glow run on "straight lines from the distant origin". Frames are NEW (v7) frames.
J57 grid stability (Hadi Dec 24 15:02/15:04; origin-grid/stability/FIX-SPEC.md): every grid is a
world-fixed 3D object at its origin, axes g.AX, only the camera moves. Common frame = FAR/g.AX,
identical for C1/C2 (no camera axes, no 35 deg tilt); event B origin = its fork point at the first
frame it appears, frozen (no per-frame camera reference). Numeric asserts below prove it pre-bake.
"""
import sys, json, math, time, os
from pathlib import Path
sys.path.insert(0, '/home/hatch/workspace/projects/section-zero-blender/origin-grid/prep')
import bpy
from mathutils import Vector, Matrix
import grid_prep as gp
import u5geom as g
og = gp.og
argv = sys.argv[sys.argv.index('--') + 1:]
OUT = Path(argv[0]); LOG = Path(argv[1])
sc = bpy.context.scene
t0 = time.time(); log = {}

# ---- word map old -> new (voice inserts, PACING-TWO-WAY.md)
CUTS = [(1647, 95), (1706, 9), (1774, 8), (1855, 10), (1982, 9), (2944, 10)]  # J21/J49: final 149 f line slot (gaps 0.89-0.94 s), mirrors g3_build_u5v7 J50
def nf(f):
    return f + sum(d for c, d in CUTS if f >= c)
words = json.load(open('/home/hatch/workspace/projects/section-zero-blender/origin-grid/timing/words-u5.json'))
W7 = [dict(w=x['w'], f0=nf(x['f0']), f1=nf(x['f1'])) for x in words]
json.dump(W7, open(LOG.parent / 'words-u5-v7.json', 'w'), indent=0)
def word_at(txt, near):
    c = [x for x in W7 if txt.lower() in x['w'].lower()]
    return min(c, key=lambda x: abs(x['f0'] - near))

# ---- geometry
L = g.median_len(g.O); O = g.W(g.O); FARw = g.W(g.FAR)
hearth = sc.objects['Distant | hearth']
def ctr(o): return sum((o.matrix_world @ Vector(c) for c in o.bound_box), Vector()) / 8
log['L'] = L; log['O'] = list(O); log['FAR'] = list(FARw)

# ---- J57 grid stability asserts (Hadi Dec 24 15:02/15:04; origin-grid/stability/FIX-SPEC.md).
# Every grid is a real 3D object at its origin in world space with fixed axes; only the camera
# moves. These asserts run before any bake and fail the build on camera-derived or drifting specs.
def _angle_deg(u, v):
    return math.degrees(math.acos(max(-1., min(1., u.normalized().dot(v.normalized())))))

def check_grid_stability(local_specs, common_specs):
    """Numeric proof, not eyeballing: spec constant every frame, axes 90+-0.1 deg,
    common vs local matching axes <=0.5 deg, local centre-to-O <=1e-4, one common frame."""
    worst_orth = worst_match = worst_centre = 0.; frames_checked = 0
    for s in local_specs + common_specs:
        assert not callable(s.origin), (s.name, 'origin is a callable (camera-derived?)')
        assert not callable(s.axes), (s.name, 'axes are a callable (camera-derived?)')
        o0, a0 = s.at(s.appear)
        for f in range(s.appear, s.leave + 1):   # per-frame: no key/spec drift
            o, a = s.at(f); frames_checked += 1
            assert (o - o0).length == 0., (s.name, f, 'origin drift', list(o), list(o0))
            for i in range(3):
                assert (a[i] - a0[i]).length == 0., (s.name, f, 'axis drift', i)
        for i in range(3):
            for j in range(i + 1, 3):
                dev = abs(_angle_deg(a0[i], a0[j]) - 90.); worst_orth = max(worst_orth, dev)
                assert dev <= 0.1, (s.name, i, j, 'axes not 90+-0.1 deg', dev)
    for c in common_specs:   # C1/C2/C3 (and the ab commons): one identical world frame
        assert (c.origin - common_specs[0].origin).length == 0., (c.name, 'common origin differs')
        for i in range(3):
            assert (c.axes[i] - common_specs[0].axes[i]).length == 0., (c.name, 'common axis differs', i)
        for s in local_specs:
            for i in range(3):
                ang = _angle_deg(c.axes[i], s.axes[i]); worst_match = max(worst_match, ang)
                assert ang <= 0.5, (c.name, s.name, i, 'common vs local axis >0.5 deg', ang)
    for s in local_specs:    # grids at the local origin sit exactly on O (event B is the frozen
        if s.name != 'U5 B local bend':   # bend fork point, checked frozen above, not centred on O)
            d = (s.origin - O).length; worst_centre = max(worst_centre, d)
            assert d <= 1e-4, (s.name, 'local centre-to-O >1e-4', d, list(s.origin), list(O))
    out = dict(frames_checked=frames_checked, worst_orth_dev_deg=worst_orth,
               worst_common_vs_local_deg=worst_match, worst_local_centre_to_O=worst_centre,
               common_origin=list(common_specs[0].origin), local_origin=list(O))
    print('GRID STABILITY OK (J57)', json.dumps(out), flush=True)
    return out

LABELS = og.LABEL_PATTERNS + ('Name •',)
rects = lambda f, cf: og.scene_label_rects(sc, cf, patterns=LABELS)
floor = lambda f: gp.onscreen_floor(sc)

KC = float(os.environ.get('KC', '0.30'))      # common grid size as a fraction of |FAR-O|
KB = float(os.environ.get('KB', '0.425'))     # B' local size (as delivered B)
DIST = (O - FARw).length
LC = DIST * KC
# J57: common axes are g.AX, the same world axes as the local frame (shared, no tilt, no camera).
# C1/C2 below are one identical frame at FAR; only their timings differ.

T = dict(c1_in=1250, c1_leave=1869, b_in=1744, b_word=1769, b_leave=2019, c2_in=1989, c2_leave=2353)  # post-slot -2 vs 151 f proof
T.update(json.loads(os.environ.get('AB_T', '{}'))); log['T'] = T
# J57: event B origin = the fork point at the first frame B appears (T['b_in']), evaluated ONCE
# here and frozen as a world point. The spec holds this Vector, never a callable, so no frame of
# the bake can move it with the camera.
sc.frame_set(T['b_in'])
B_ORIGIN, _b_d = g.fork_from_hearth(sc.camera.matrix_world.translation, ctr(hearth))
B_ORIGIN = B_ORIGIN.copy()
log['b_origin_frozen'] = dict(frame=T['b_in'], origin=list(B_ORIGIN),
                              minus_O=(B_ORIGIN - O).length, minus_FAR=(B_ORIGIN - FARw).length)
print('B ORIGIN FROZEN (J57) f%d' % T['b_in'], list(B_ORIGIN),
      'minus_O %.6f minus_FAR %.6f' % ((B_ORIGIN - O).length, (B_ORIGIN - FARw).length), flush=True)
LOCAL = [og.Spec(B_ORIGIN, g.AX, L * KB, appear=T['b_in'], pulse_word=T['b_word'], leave=T['b_leave'], name='U5 B local bend')]
COMMON = [
    og.Spec(FARw, g.AX, LC, appear=T['c1_in'], pulse_word=None, leave=T['c1_leave'], role='common', name='U5 C1 common'),
    og.Spec(FARw, g.AX, LC, appear=T['c2_in'], pulse_word=None, leave=T['c2_leave'], role='common', name='U5 C2 common'),
]
log['specs'] = [dict(name=s.name, role=s.role, appear=s.appear, full=s.full_at, exit0=s.exit0, leave=s.leave,
                     pulses=[p['word'] for p in s.pulses], L=s.L, origin=list(s.origin), notes=s.notes)
                for s in LOCAL + COMMON]
log['grid_stability'] = check_grid_stability(LOCAL, COMMON)   # J57: fails the build before any bake
rep = []
og.bake_objects(sc, LOCAL, prefix='Origin grid', rects=rects, shaft_floor=floor, report=rep, fast=True)
og.bake_objects(sc, COMMON, prefix='Common grid', rects=rects, shaft_floor=floor, report=rep, fast=True)
log['bake_report'] = rep

# ---- straight shafts at bend 0 (captured at f1600, two-way side view)
sc.frame_set(1600)
shafts = sorted([o for o in sc.objects if o.name.startswith('Shaft |')], key=lambda o: o.name)
def ends(o):
    zs = [c[2] for c in o.bound_box]
    M = o.matrix_world
    return M @ Vector((0, 0, min(zs))), M @ Vector((0, 0, max(zs)))
info = []
for s in shafts:
    p0, p1 = ends(s)
    info.append(dict(o=s, p0=p0.copy(), p1=p1.copy(), col=tuple(s.color), rot=s.matrix_world.to_quaternion(),
                     sx=s.scale[0], sy=s.scale[1], zmin=min(c[2] for c in s.bound_box), zmax=max(c[2] for c in s.bound_box)))
for i in info:
    i['rev'] = (i['p1'] - FARw).length < (i['p0'] - FARw).length   # True if local zmin end is the tip
log['shaft_rev'] = [i['rev'] for i in info]
# J57: no per-frame fork() any more; the frozen B origin distances are logged above
# (log['b_origin_frozen']).
m = shafts[0].active_material
log['shaft_material_nodes'] = [n.bl_idname + ':' + n.name for n in m.node_tree.nodes] if m and m.use_nodes else None
log['shaft_material_blend'] = getattr(m, 'surface_render_method', None)
log['shaft_len_world'] = [round((i['p1'] - i['p0']).length, 4) for i in info]
coll = bpy.data.collections.new('Grammar dashes'); sc.collection.children.link(coll)

def key_alpha(o, frames_vals):
    o.color = o.color  # ensure RNA
    for f, a in frames_vals:
        c = list(o.color); c[3] = a; o.color = c
        o.keyframe_insert('color', index=3, frame=f)
    for fc in o.animation_data.action.fcurves:
        for k in fc.keyframe_points: k.interpolation = 'BEZIER'

def piece(i, name, t0_, t1_, rgb):
    """A piece of shaft i from fraction t0_ to t1_ along FAR->tip, same mesh/material as the shaft."""
    s = i['o']; ob = bpy.data.objects.new(name, s.data); coll.objects.link(ob)
    ob.rotation_mode = 'QUATERNION'; ob.rotation_quaternion = i['rot']
    span = i['zmax'] - i['zmin']; frac = (t1_ - t0_)
    d = (i['p1'] - i['p0'])
    # mesh z runs zmin..zmax; scale z by frac and place so that local zmin lands at t0_
    ob.scale = (i['sx'] * 1.0, i['sy'] * 1.0, s.scale[2] * frac)
    ob.location = i['p0'] + d * t0_ - (ob.rotation_quaternion @ Vector((0, 0, i['zmin'] * ob.scale[2])))
    ob.color = (*rgb, 0.)
    return ob

# dashes: 14 dashes per line, 55% duty, from FAR to tip
ND, DUTY = 14, .55
DASH_IN = (1640, 1700); DASH_OUT = (1819, 1869)   # dashing during the new line; vanish under 'Their fourth coordinate is identical.'   # arrows bunch -> dashed; landing -> vanish behind curves
ndash = 0
for i in info:
    rgb = i['col'][:3]
    for j in range(ND):
        a_ = j / ND; b_ = a_ + DUTY / ND
        ob = piece(i, 'Dash | %s | %02d' % (i['o'].name.split('| ')[-1], j), a_, b_, rgb)
        # the dashes nearest the tip vanish last (they disappear "behind" the curves from the hub view inward)
        tipdist = (1 - a_) if not i['rev'] else a_
        lag = int(round(tipdist * 10))
        key_alpha(ob, [(DASH_IN[0], 0.), (DASH_IN[1], 1.), (DASH_OUT[0] - lag, 1.), (DASH_OUT[1] - lag, 0.)])
        ndash += 1
for i in info:
    s_ = i['o']; a_s = i['col'][3]
    s_.animation_data.action.fcurves.find('color', index=3) and None
    fc = s_.animation_data.action.fcurves.find('color', index=3)
    for f_, v_ in ((DASH_IN[0], a_s), (DASH_IN[1], 0.), (1740, 0.), (1747, a_s)):
        for k in [k for k in fc.keyframe_points if abs(k.co[0] - f_) < .5]: fc.keyframe_points.remove(k)
        fc.keyframe_points.insert(f_, v_).interpolation = 'BEZIER'
    fc.update()
log['dashes'] = dict(count=ndash, per_line=ND, duty=DUTY, fade_in=DASH_IN, fade_out=DASH_OUT)

# glow run: a short bright piece runs FAR -> tip along every straight shaft on "straight lines from the distant origin"
w_str = word_at('straight', 1541); w_ori = word_at('origin', 1585)
G0, G1 = w_str['f0'], w_ori['f1']
nglow = 0
for i in info:
    rgb = tuple(min(1., .45 * c + .55) for c in i['col'][:3])
    ob = piece(i, 'Glow run | %s' % i['o'].name.split('| ')[-1], 0., .07, rgb)
    span = G1 - G0
    for k_, f in enumerate(range(G0, G1 + 1)):
        t = (f - G0) / span; e = t * t * (3 - 2 * t)
        tt = e * .93
        if i['rev']: tt = .93 - tt
        d = (i['p1'] - i['p0'])
        ob.location = i['p0'] + d * tt - (ob.rotation_quaternion @ Vector((0, 0, i['zmin'] * ob.scale[2])))
        ob.keyframe_insert('location', frame=f)
        a = min(1., t / .15, (1 - t) / .2)
        c = list(ob.color); c[3] = max(0., a) * .9; ob.color = c; ob.keyframe_insert('color', index=3, frame=f)
    c = list(ob.color); c[3] = 0.; ob.color = c
    ob.keyframe_insert('color', index=3, frame=G0 - 1); ob.keyframe_insert('color', index=3, frame=G1 + 1)
    nglow += 1
log['glow'] = dict(count=nglow, frames=[G0, G1], words=[w_str, w_ori])


bpy.ops.wm.save_as_mainfile(filepath=str(OUT), compress=False)
log['secs'] = round(time.time() - t0, 1); log['saved'] = str(OUT)
LOG.write_text(json.dumps(log, indent=1, default=str))
print('G3 BUILD OK', json.dumps({k: log[k] for k in ('L', 'dashes', 'glow', 'secs')}, default=str))
for r in rep: print('REPORT', r)
