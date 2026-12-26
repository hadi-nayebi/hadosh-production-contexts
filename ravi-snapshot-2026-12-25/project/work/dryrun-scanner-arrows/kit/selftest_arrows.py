"""Arrow-standard self-test (no render). Run:
blender -b --factory-startup -t 1 --python-exit-code 1 -P kit/selftest_arrows.py
Checks: standard proportions, tips never move, converters keep keys/materials/parents,
draw-on keys, curved arrows end tangent at the tip, baked (Units 5/6) upgrade keeps the
apex and per-frame keys and gives world-constant perspective with floors/ceilings.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy
from mathutils import Vector, Quaternion
import arrows

ok = True


def chk(name, cond, detail=''):
    global ok
    ok &= bool(cond)
    print(('PASS ' if cond else 'FAIL ') + name, detail, flush=True)


def wpts(o):
    return [o.matrix_world @ v.co for v in o.data.vertices]


bpy.ops.wm.read_factory_settings(use_empty=True)
s = bpy.context.scene
s.render.resolution_x, s.render.resolution_y = 1280, 720
mat = bpy.data.materials.new('Inlay | #132B39')
camd = bpy.data.cameras.new('cam'); cam = bpy.data.objects.new('cam', camd)
s.collection.objects.link(cam); s.camera = cam
cam.location = (0, -6, 0); cam.rotation_euler = (math.pi / 2, 0, 0)   # looks along +Y
bpy.context.view_layer.update()

# 1 proportions
hl, hd = arrows.head_dims(0.018)
chk('standard head = doubled Unit 3/4 map head', abs(hl - 0.153) < 0.002 and abs(hd - 0.122) < 0.003, (hl, hd))
chk('head capped at 35% of a short arrow', arrows.head_dims(0.05, 0.4)[0] <= 0.14 + 1e-9)
chk('B016 (9.4x) needs no upgrade; map head (4.3x) does',
    not arrows.needs_upgrade(0.29, 0.031) and arrows.needs_upgrade(0.077, 0.018))
chk('perspective factor clamps', arrows.perspective_factor(1, 100) == arrows.PERSPECTIVE_CLAMP[0]
    and arrows.perspective_factor(100, 1) == arrows.PERSPECTIVE_CLAMP[1])

# 2 arrow_2d
a2 = arrows.arrow_2d('t2d', (0, 0, 0), (1, 0.5, 0), 0.02, mat)
tipd = min((p - Vector((1, 0.5, 0))).length for p in wpts(a2))
chk('arrow_2d tip exactly on end', tipd < 1e-6, tipd)
chk('arrow_2d is flat', max(abs(p.z) for p in wpts(a2)) < 1e-9)

# 3 arrow_3d + draw_on
r3 = arrows.arrow_3d('t3d', (0, 0, 0), (1, 2, 0.5), 0.01, mat)
bpy.context.view_layer.update()
cone = [o for o in r3.children_recursive if o.name.startswith('Arrowhead')][0]
apex = max(wpts(cone), key=lambda p: (p - Vector()).length)
chk('arrow_3d cone apex on end', (apex - Vector((1, 2, 0.5))).length < 1e-5, apex)
chk('arrow_3d cone is real 3D (24 sides)', len(cone.data.vertices) == 2 * arrows.SEGMENTS_3D + 2)
chk('arrow_3d cone smooth-shaded sides', all(p.use_smooth for p in cone.data.polygons[:arrows.SEGMENTS_3D]))
arrows.draw_on(r3, 10, 30)
ln = [c for c in r3.children if c.name.startswith('Length')][0]
hdE = [c for c in r3.children if c.name.startswith('Head')][0]
s.frame_set(10); bpy.context.view_layer.update()
small = ln.scale.x < 0.01 and hdE.scale.x < 0.05
s.frame_set(30); bpy.context.view_layer.update()
apex30 = max(wpts(cone), key=lambda p: p.length)
chk('draw_on grows from a dot to full, head rides the tip', small and (apex30 - Vector((1, 2, 0.5))).length < 1e-4)

# 4 curved arrow
pts = [Vector((math.cos(t), math.sin(t), 0)) for t in [i * math.pi / 2 / 20 for i in range(21)]]
rc = arrows.arrow_3d_curve('tcurve', pts, 0.01, mat)
bpy.context.view_layer.update()
cc = [o for o in rc.children if o.name.startswith('Arrowhead')][0]
ap = cc.matrix_world @ cc.data.vertices[arrows.SEGMENTS_3D].co   # the apex vertex
chk('curved arrow tip on last point', (ap - pts[-1]).length < 1e-4, ap)
chk('curved arrow cone tangent (points -x at the end of a quarter circle)',
    (cc.matrix_world.to_3x3() @ Vector((0, 0, 1))).normalized().x < -0.95)

# 5 rod+cone converter (Units 3/4 plane.cone)
v = [(0.031 * math.cos(2 * math.pi * i / 16), 0.031 * math.sin(2 * math.pi * i / 16), 0) for i in range(16)] + [(0, 0, 0.077)]
me = bpy.data.meshes.new('Arrowhead'); me.from_pydata(v, [], [(i, (i + 1) % 16, 16) for i in range(16)]); me.materials.append(mat)
par = bpy.data.objects.new('Head | x', None); s.collection.objects.link(par)
par.location = (0, 0, 0); par.keyframe_insert('location', frame=1); par.location = (1, 0, 0); par.keyframe_insert('location', frame=20)
ah = bpy.data.objects.new('Arrowhead', me); s.collection.objects.link(ah); ah.parent = par
ah.rotation_euler = (math.pi / 2, 0, math.pi / 2)
bpy.context.view_layer.update()
before_tip = max(wpts(ah), key=lambda p: p.x)
arrows.upgrade_rodcone_head(ah)
bpy.context.view_layer.update()
after = wpts(ah); after_tip = max(after, key=lambda p: p.x)
L = max(p.x for p in after) - min(p.x for p in after)
chk('K1 tip unchanged', (after_tip - before_tip).length < 1e-6)
chk('K1 head doubled', abs(L - 0.154) < 0.002, L)
chk('K1 parent keys + material kept', ah.parent == par and len(par.animation_data.action.fcurves) == 3 and ah.data.materials[0] == mat)
chk('K1 idempotent', arrows.upgrade_rodcone_head(ah) is False)

# 6 flat head (2D) and flat->cone (3D)
me2 = bpy.data.meshes.new('flat'); me2.from_pydata([(0, 0.02, 0), (0, -0.02, 0), (0.05, 0, 0)], [], [(0, 1, 2)])
f2 = bpy.data.objects.new('Size | Arrow', me2); s.collection.objects.link(f2)
f3 = bpy.data.objects.new('Trial | Point', me2.copy()); s.collection.objects.link(f3)
arrows.upgrade_flat_head(f2, tip_index=2)
co = [v.co for v in f2.data.vertices]
chk('flat head x2 about its tip', co[2] == Vector((0.05, 0, 0)) and abs(co[0].x + 0.05) < 1e-6)
arrows.head_to_cone(f3, (1, 0, 0))
co3 = [v.co for v in f3.data.vertices]
chk('flat->cone: real cone, tip kept, length x2',
    len(co3) > 20 and abs(max(c.x for c in co3) - 0.05) < 1e-6 and abs(max(c.x for c in co3) - min(c.x for c in co3) - 0.1) < 1e-6)

# 7 baked (Units 5/6): one key per frame, rod/tip meshes scaled (r, r, length)
def baked(name, rows):
    me_ = arrows.cone_mesh_data(name, 1.0, 1.0) if name.startswith('Head') else bpy.data.meshes.new(name)
    o = bpy.data.objects.new(name, me_); s.collection.objects.link(o)
    o.rotation_mode = 'QUATERNION'
    for f, loc, q, sc in rows:
        o.location, o.rotation_quaternion, o.scale = loc, q, sc
        for p in ('location', 'rotation_quaternion', 'scale'):
            o.keyframe_insert(p, frame=f)
    o['flat'] = True
    return o


def ray(origin, tip, r_sh, r_hd, hl, f):
    v = (tip - origin); d = v.normalized(); q = d.to_track_quat('Z', 'Y')
    neck = tip - d * hl
    return (f, origin, q, (r_sh, r_sh, (neck - origin).length)), (f, neck, q, (r_hd, r_hd, hl))


# toward camera (tip at y=-3, near) and away (tip at y=+3, far); px-constant sizes like stage.line
rows = {}
for name, tip in (('toward', Vector((0.3, -3, 0))), ('away', Vector((-0.3, 3, 0)))):
    sh, hd = [], []
    for f in (1, 2, 3):
        pix = 2.0 * (6 + tip.y) / 1778.0      # shaft ~4 px, head base ~12 px on screen
        a_, b_ = ray(Vector((0, 0, 0)), tip, 1.0 * pix, 3 * pix, 9 * pix, f)
        sh.append(a_); hd.append(b_)
    rows[name] = (baked('Shaft | ' + name, sh), baked('Head | ' + name, hd))
track = arrows.CameraTrack(s, [1, 2, 3])
ref = arrows.group_ref_depth([rows[k][1] for k in rows], track)
res = {}
rows['toward'][1]['bloom'] = 0.68
for k, (sh, hd) in rows.items():
    at_l, _ = arrows._fc_eval(hd, 'location', 3, list(hd.location))
    at_q, _ = arrows._fc_eval(hd, 'rotation_quaternion', 4, list(hd.rotation_quaternion))
    at_s, _ = arrows._fc_eval(hd, 'scale', 3, list(hd.scale))
    apex0 = Vector(at_l(2)) + (Quaternion(at_q(2)).normalized() @ Vector((0, 0, 1))) * at_s(2)[2]
    r0 = at_s(2)[0]; sr0 = arrows._fc_eval(sh, 'scale', 3, list(sh.scale))[0](2)[0]
    out = arrows.upgrade_baked_arrow(hd, [sh], track=track, ref_depth=ref)
    at_l, _ = arrows._fc_eval(hd, 'location', 3, list(hd.location))
    at_s, _ = arrows._fc_eval(hd, 'scale', 3, list(hd.scale))
    apex1 = Vector(at_l(2)) + (Quaternion(at_q(2)).normalized() @ Vector((0, 0, 1))) * at_s(2)[2]
    sr1 = arrows._fc_eval(sh, 'scale', 3, list(sh.scale))[0](2)[0]
    res[k] = (at_s(2)[0] / r0, sr1 / sr0, (apex1 - apex0).length, hd.get('flat'), out)
chk('baked: apex (data point) unchanged', all(v[2] < 1e-6 for v in res.values()), [v[2] for v in res.values()])
chk('baked: toward-camera head grows more than x2 (world-constant), away less',
    res['toward'][0] > 2.0 > res['away'][0] >= 1.0, (res['toward'][0], res['away'][0]))
chk('baked: toward shaft thicker, away thinner', res['toward'][1] > 1.0 > res['away'][1], (res['toward'][1], res['away'][1]))
chk('baked: shaded (flat False) and key per frame kept', all(v[3] is False for v in res.values())
    and all(v[4]['frames'] == 3 for v in res.values()))
chk('baked: idempotent', arrows.upgrade_baked_arrow(rows['toward'][1], [rows['toward'][0]], track=track) is None)

# 8 view rules (b1 review, Dec 23 ~15:10): end-on heads read as a direction
def vis_len(hd_obj, f, track):
    at_l, _ = arrows._fc_eval(hd_obj, 'location', 3, list(hd_obj.location))
    at_q, _ = arrows._fc_eval(hd_obj, 'rotation_quaternion', 4, list(hd_obj.rotation_quaternion))
    at_s, _ = arrows._fc_eval(hd_obj, 'scale', 3, list(hd_obj.scale))
    q = Quaternion(at_q(f)).normalized(); r_ = q @ Vector((0, 0, 1))
    base = Vector(at_l(f)); apex = base + r_ * at_s(f)[2]
    v = (Vector(track.project(f, apex)) - Vector(track.project(f, base))).length
    return v, track.px(f, base, 2 * at_s(f)[0]), apex, r_


v_aw, w_aw, ap_aw, ray_aw = vis_len(rows['away'][1], 2, track)
chk('baked away head: visible length >= base width and >= 14 px (or half-arrow cap)',
    v_aw >= min(max(w_aw, arrows.VIEW_HEAD_MIN_PX) - 0.05, 0.5 * (Vector(track.project(2, ap_aw)) -
                Vector(track.project(2, Vector((0, 0, 0))))).length - 0.05), (round(v_aw, 2), round(w_aw, 2)))
cap_aw = [c for c in rows['away'][1].children if c.get('arrow_base_cap')]
cap_to = [c for c in rows['toward'][1].children if c.get('arrow_base_cap')]
chk('baked: darker base cap child on each head', len(cap_aw) == 1 and len(cap_to) == 1)
ca = arrows._fc_eval(cap_aw[0], 'color', 4, list(cap_aw[0].color))[0](2)
ct = arrows._fc_eval(cap_to[0], 'color', 4, list(cap_to[0].color))[0](2)
hc = arrows._fc_eval(rows['away'][1], 'color', 4, list(rows['away'][1].color))[0](2)
chk('cap: shows only pointing away; same hue, 30% darker',
    ca[3] > 0.99 * hc[3] and ct[3] < 1e-6 and all(abs(ca[i] - 0.7 * hc[i]) < 1e-6 for i in range(3)), (ca, ct))
bl = arrows._fc_eval(rows['toward'][1], '["bloom"]', 1, [0.68])[0](2)[0]
chk('glow eased on a head pointing at the camera (0.68 -> 0.30), colour untouched',
    abs(bl - 0.30) < 0.02 and 'bloom' not in rows['away'][1], bl)
chk('capped_bloom never raises; across view unchanged',
    arrows.capped_bloom(0.2, 1.0) == 0.2 and arrows.capped_bloom(0.68, 0.3) == 0.68)

tr1 = arrows.CameraTrack(s, [1])
aw = arrows.arrow_3d('vaway', (0, 0, 0), (0.5, 3, 0.25), 0.01, mat, view=tr1, frame=1)
dead = arrows.arrow_3d('vdead', (0, 0, 0), (0.01, 3, 0.005), 0.01, mat, view=tr1, frame=1)
ac = arrows.arrow_3d('vacross', (-1, 0, -0.5), (1, 0.2, -0.5), 0.01, mat, view=tr1, frame=1)
bpy.context.view_layer.update()
def cone_of(r): return [o for o in r.children_recursive if o.name.startswith('Arrowhead')][0]
ca3, cc3 = cone_of(aw), cone_of(ac)
tip_aw = max(wpts(ca3), key=lambda p: p.y)
chk('arrow_3d view fit: tip unchanged', (tip_aw - Vector((0.5, 3, 0.25))).length < 1e-5, tip_aw)
zs = [v.co.z for v in ca3.data.vertices]
rad = max((v.co.x ** 2 + v.co.y ** 2) ** 0.5 for v in ca3.data.vertices)
hl0, hd0 = arrows.head_dims(0.02, Vector((0.5, 3, 0.25)).length)
chk('arrow_3d view fit: end-on cone lengthened, width unchanged',
    max(zs) - min(zs) > hl0 * 1.05 and abs(rad - hd0 / 2) < 1e-6, (max(zs) - min(zs), hl0))
chk('arrow_3d view fit: rule met and recorded', 'met True' in aw.get('arrow_view_fit', ''), aw.get('arrow_view_fit'))
chk('arrow_3d view fit: dead end-on arrow honestly flagged (met False -> per-scene call)',
    'met False' in dead.get('arrow_view_fit', ''), dead.get('arrow_view_fit'))
chk('arrow_3d: across-screen arrow unchanged, no cap',
    abs(max(v.co.z for v in cc3.data.vertices) - arrows.head_dims(0.02, Vector((2, 0.2, 0)).length)[0]) < 1e-6
    and not [c for c in cc3.children if c.get('arrow_base_cap')])
chk('arrow_3d: away arrow gets the darker base cap (driver x0.70)',
    any(c.get('arrow_base_cap') and c.animation_data and c.animation_data.drivers[0].driver.expression == 'c*0.7000'
        for c in ca3.children))

# overlap: two heads whose footprints overlap -> the smaller shrinks about its tip until touching
H = [dict(apex=(0, 0), base=(-40, 0), w=30), dict(apex=(10, 12), base=(-14, 12), w=20)]
fac = arrows.overlap_factors(H, min_base_px=0)
def fpk(h, k):
    ax, ay = h['apex']; bx, by = h['base']
    return arrows.head_footprint((ax, ay), (ax + (bx - ax) * k, ay + (by - ay) * k), h['w'] * k)
c0, c1 = fpk(H[0], fac[0]), fpk(H[1], fac[1])
gapv = math.hypot(c0[0] - c1[0], c0[1] - c1[1]) - c0[2] - c1[2]
chk('overlap: bigger head kept, smaller shrunk until heads touch', fac[0] == 1.0 and fac[1] < 1.0 and abs(gapv) < 0.05,
    (fac, round(gapv, 3)))
chk('overlap: apart heads untouched; floor respected',
    arrows.overlap_factors([dict(apex=(0, 0), base=(-20, 0), w=12), dict(apex=(200, 0), base=(180, 0), w=12)]) == [1.0, 1.0]
    and min(arrows.overlap_factors(H, min_base_px=18)) * 20 >= 18 - 1e-6)
# baked separation: two baked heads side by side on screen, overlapping
o_rows = {}
# (offset 0.06 = ~9 px: the true triangles overlap; at the old 0.1 only the circle footprints did)
for name, tip, sz in (('big', Vector((0.0, 0, 0.0)), 12.0), ('small', Vector((0.0, 0, 0.06)), 8.0)):
    hd = []
    for f in (1, 2):
        pix = 2.0 * 6 / 1778.0
        _, b_ = ray(Vector((-1.0, 0, tip.z)), tip, pix, sz * pix, 3 * sz * pix, f)
        hd.append(b_)
    o_rows[name] = baked('Head | ov ' + name, hd)
ap_before = vis_len(o_rows['small'], 1, track)[2]
sep = arrows.separate_baked_heads(list(o_rows.values()), track)
ap_after = vis_len(o_rows['small'], 1, track)[2]
chk('baked separation: smaller head shrinks, tip kept, bigger untouched',
    'Head | ov small' in sep and 'Head | ov big' not in sep and (ap_after - ap_before).length < 1e-6, sep)

# Unit 6 flicker (Hadi 19:14 Dec 23): two EQUAL baked heads overlapping on frames 1-2 must shrink
# TOGETHER by one constant factor, tips kept (the old per-frame rule shrank one at random)
e_rows = {}
for name, tip in (('eqA', Vector((0.0, 0, 0.0))), ('eqB', Vector((0.0, 0, 0.06)))):
    hd = []
    for f in (1, 2):
        pix = 2.0 * 6 / 1778.0
        _, b_ = ray(Vector((-1.0, 0, tip.z)), tip, pix, 10.0 * pix, 30 * pix, f)
        hd.append(b_)
    e_rows[name] = baked('Head | ov ' + name, hd)
apA = vis_len(e_rows['eqA'], 1, track)[2]
sz0 = {k: arrows._fc_eval(o, 'scale', 3, list(o.scale))[0](1)[2] for k, o in e_rows.items()}
sepE = arrows.separate_baked_heads(list(e_rows.values()), track)
kE = {k: [arrows._fc_eval(o, 'scale', 3, list(o.scale))[0](f)[2] / sz0[k] for f in (1, 2)] for k, o in e_rows.items()}
chk('baked separation: equal heads shrink together, one constant factor, tip kept',
    len(sepE) == 2 and abs(kE['eqA'][0] - kE['eqB'][0]) < 1e-6 and abs(kE['eqA'][0] - kE['eqA'][1]) < 1e-6
    and kE['eqA'][0] < 1.0 and (vis_len(e_rows['eqA'], 1, track)[2] - apA).length < 1e-6, (sepE, kE))

# tray overlap (Units 3/4, proof a review): true triangles, smaller/both give way about the tip
T1 = arrows.head_triangle_px((0, 0), (-36, 0), 30)
chk('tray: triangle gap negative when overlapping, positive when apart',
    arrows.poly_gap(T1, arrows.head_triangle_px((5, 20), (-31, 20), 30)) < 0
    and arrows.poly_gap(T1, arrows.head_triangle_px((0, 60), (-36, 60), 30)) > 0)
# the real Unit 3 f2700 houseboat/speedboat pair (screen px measured from u3-after.blend)
HS = [dict(apex=(63.4, -161.0), base=(50.6, -127.7), w=29.8), dict(apex=(85.7, -150.6), base=(68.3, -119.3), w=29.7)]
fk, un = arrows.overlap_factors_tri(HS)
g = arrows.poly_gap(arrows.head_triangle_px(HS[0]['apex'], HS[0]['base'], HS[0]['w'], fk[0]),
                    arrows.head_triangle_px(HS[1]['apex'], HS[1]['base'], HS[1]['w'], fk[1]))
chk('tray: equal heads give way alike until one phone px apart', abs(fk[0] - fk[1]) < 1e-6 and fk[0] < 1
    and abs(g - arrows.TRAY_TOUCH_PAD_PX) < 0.05 and not un, (fk, round(g, 3)))
chk('tray: shrunk heads stay above the 11 px floor', min(f * h['w'] for f, h in zip(fk, HS)) >= arrows.MIN_HEAD_PX[1])
UH = [dict(apex=(0, 0), base=(-36, 0), w=30), dict(apex=(4, 16), base=(-14, 16), w=18)]
fu, _ = arrows.overlap_factors_tri(UH)
chk('tray: unequal heads - bigger untouched, smaller gives way', fu[0] == 1.0 and fu[1] < 1.0, fu)
PH = [dict(apex=(0, 0), base=(-36, 0), w=30), dict(apex=(0, 30), base=(-36, 30), w=20)]
chk('tray: parallel heads whose triangles do not overlap are left alone (no circle false alarm)',
    arrows.overlap_factors_tri(PH, pad_px=1.0)[0] == [1.0, 1.0]
    and min(arrows.overlap_factors(PH)) < 1.0)
XH = [dict(apex=(0, 0), base=(-36, 0), w=30), dict(apex=(1, 0), base=(-35, 0), w=30)]
fx, ux = arrows.overlap_factors_tri(XH)
chk('tray: heads that cannot clear at the floor are reported, not faked',
    ux == [(0, 1)] and min(f * h['w'] for f, h in zip(fx, XH)) >= arrows.MIN_HEAD_PX[1] - 1e-6, (fx, ux))
# in Blender: two upgraded cones side by side, seen by the self-test camera (looks along +Y)
tmat = bpy.data.materials.new('Map | houseboat | line')
cones = []
for i, z in enumerate((0.0, 0.05)):
    me = arrows.cone_mesh_data('tc%d' % i, 0.062 / 2, 0.077)
    me.materials.append(tmat)
    o = bpy.data.objects.new('Arrowhead.t%d' % i, me); s.collection.objects.link(o)
    o.location = (2.0 + 0.03 * i, 0, z); o.rotation_euler = (0, math.pi / 2, 0)   # cone axis along +X
    cones.append(o)
for o in cones:
    arrows.upgrade_rodcone_head(o)
bpy.context.view_layer.update(); s.frame_set(1)
def apex_w(o): return o.matrix_world @ Vector((0, 0, max(v.co.z for v in o.data.vertices)))
ap0 = [apex_w(o).copy() for o in cones]
res = arrows.separate_tray_heads(cones, s, frames=[1])
bpy.context.view_layer.update()
ap1 = [apex_w(o) for o in cones]
chk('tray: separate_tray_heads shrinks overlapping cones about the tip, material kept',
    len(res['factors']) >= 1 and all((a - b).length < 1e-6 for a, b in zip(ap0, ap1))
    and all(o.data.materials[0] == tmat for o in cones) and all('arrow_overlap_k' in o for o in cones if o.name in res['factors']),
    res)
print('ALL PASS' if ok else 'SELFTEST FAILED', flush=True)
if not ok:
    sys.exit(1)
