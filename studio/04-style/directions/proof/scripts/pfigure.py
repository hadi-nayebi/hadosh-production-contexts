"""[proof v3 copy (04-style/directions/proof/scripts/pfigure.py) of 05-keyframes/scripts/bpeople3.py. Changed for
review-proof-v2 (KF01 fixes 1-4, applied to every figure): bob and bun built as one hair shell with a rounded lip
(clean hairline, no lobe, follows the skull, falls to the jaw); no ear under a bob; eyes and cheeks on the face's own
frame (same size and height); nose 30 % smaller and sunk; typing fingers less curled and spread; laptop 0.35 m wide.]
[05-keyframes copy of 04-style/bible/scripts/bpeople2.py, round 3 (keyframes.md R3-P3). Changed, and why
(review-bible-v2 1.4; the production lead's Revision 8.4: her design fixed once, a bob, reads as a woman):
- 'bob': a real bob, one design: side curtains over the ears falling past the jaw to chin level with a turned-under
  end, a full back to the nape, a soft fringe across the forehead swept to one side; the cap is no longer a bowl rim
  (the curtains and the fringe cross it). Same mesh in every frame (CAST['her'], CAST['mother'] = her).
- women ('sex' f): a slimmer neck (0.85), lashes as a small dark flick at each eye's outer top corner, a rose lip line.
- trousers taper hip -> knee -> ankle with a knee hint (no sack); the skirt is an A-line ending at the knee with the
  calf shaped (no bell).
- shoulders: the sleeve's root sits lower and further inside the torso (its top runs under the shoulder slope: one
  curve neck -> elbow, no pad or kink).
Every other line is the bible's.]
Quadrillion visual development, round 2: the people (soft puppets, v2).

Round-2 changes (review-bible-v1 4.4): hair as one smooth mass with 3-5 sculpted locks and a sheen band (no
grooves, no knitted cap); hands with a palm, four fingers and a thumb, curled per pose (no mittens); cloth flat-dyed
with sculpted folds at elbow and waist and a ribbed cuff and hem as the only knit cue (no fuzz); a tapered torso whose
shoulders run into the sleeves (no ball), a neck 0.46 of the head width, a curve of action; skin lit by a 30 %
desaturated key; pushed expressions; a phone call that reads as a call.


Design (style bible section 6): 5 heads tall for adults (4 for the son), a slightly large head and hands, simple
readable faces (eyes with a catch-light, brows, a nose, a mouth that can smile), clothes with soft fold shading and
a fabric weave, hair as shaped masses with strand grooves. Built as rigid parts (the shot plan's puppet approach,
kept: procedural loops are cheap and exact), but every joint is hidden under an overlap (sleeve over the elbow,
collar over the neck, cuff over the wrist, trousers over the knee), so no rigid part ever shows as a part.
Poses are solved by two-bone IK from hand and foot targets with a pole, so a pose is a few points, not angles.
"""
import math
import numpy as np
import bpy
from mathutils import Vector, Matrix
import blib
from blib import BP, L, hsh
from bgeo import Acc
import bpeople as _v1


# ------------------------------------------------------------------ geometry helpers
def lathe(acc, A, B, prof, seg=14, cap=True, up_hint=(0, 1, 0), squash=1.0):
    """a body of revolution along A->B: prof [(t 0..1, rx, ry)], elliptical sections (rx across, ry depth)"""
    A = np.asarray(A, float); B = np.asarray(B, float)
    ax = B-A
    ln = np.linalg.norm(ax)
    z = ax/ln
    h = np.asarray(up_hint, float)
    x = np.cross(h, z)
    if np.linalg.norm(x) < 1e-6:
        x = np.cross((1, 0, 0), z)
    x /= np.linalg.norm(x)
    y = np.cross(z, x)
    o = len(acc.V)
    for (t, rx, ry) in prof:
        c = A+z*ln*t
        for i in range(seg):
            a = 2*math.pi*i/seg
            acc.V.append(c + x*rx*math.cos(a) + y*ry*squash*math.sin(a))
    nr = len(prof)
    for r in range(nr-1):
        for i in range(seg):
            j = (i+1) % seg
            acc.face([o+r*seg+i, o+r*seg+j, o+(r+1)*seg+j, o+(r+1)*seg+i])
    if cap:
        acc.face([o+i for i in reversed(range(seg))])
        acc.face([o+(nr-1)*seg+i for i in range(seg)])


def sweep(acc, A, E, B, radii, n=22, seg=14, cap=True):
    """one smooth tube through A -> E -> B (a quadratic Bezier that passes through E), radius by a profile
    [(t, r)]: a limb with no joint bulge (the sleeve or trouser leg reads as one piece of cloth)"""
    A, E, B = (np.asarray(v, float) for v in (A, E, B))
    C = 2*E - (A+B)/2
    ts = np.linspace(0, 1, n)
    P = [(1-t)**2*A + 2*(1-t)*t*C + t*t*B for t in ts]
    T = [2*(1-t)*(C-A) + 2*t*(B-C) for t in ts]
    T = [t/np.linalg.norm(t) for t in T]
    h = np.array([0, 1.0, 0]) if abs(T[0][1]) < 0.9 else np.array([1.0, 0, 0])
    u = np.cross(h, T[0]); u /= np.linalg.norm(u)
    o = len(acc.V)
    rt = np.array([r for (t, r) in radii]); tt = np.array([t for (t, r) in radii])
    for i, (p, t) in enumerate(zip(P, T)):
        if i > 0:                      # parallel transport of the frame
            u = u - t*np.dot(u, t); u /= np.linalg.norm(u)
        v = np.cross(t, u)
        r = float(np.interp(ts[i], tt, rt))
        for k in range(seg):
            a = 2*math.pi*k/seg
            acc.V.append(p + u*r*math.cos(a) + v*r*math.sin(a))
    for i in range(n-1):
        for k in range(seg):
            j = (k+1) % seg
            acc.face([o+i*seg+k, o+i*seg+j, o+(i+1)*seg+j, o+(i+1)*seg+k])
    if cap:
        acc.face([o+k for k in reversed(range(seg))])
        acc.face([o+(n-1)*seg+k for k in range(seg)])
    return P


def ellipsoid(acc, c, rx, ry, rz, seg=16, rings=10, R=None):
    c = np.asarray(c, float)
    o = len(acc.V)
    acc.V.append(c + (R @ np.array([0, 0, -rz]) if R is not None else np.array([0, 0, -rz])))
    for k in range(1, rings):
        ph = -math.pi/2 + math.pi*k/rings
        for i in range(seg):
            a = 2*math.pi*i/seg
            p = np.array([rx*math.cos(ph)*math.cos(a), ry*math.cos(ph)*math.sin(a), rz*math.sin(ph)])
            acc.V.append(c + (R @ p if R is not None else p))
    acc.V.append(c + (R @ np.array([0, 0, rz]) if R is not None else np.array([0, 0, rz])))
    top = len(acc.V)-1
    for i in range(seg):
        j = (i+1) % seg
        acc.face([o, o+1+j, o+1+i])
    for k in range(rings-2):
        for i in range(seg):
            j = (i+1) % seg
            a0 = o+1+k*seg
            acc.face([a0+i, a0+j, a0+seg+j, a0+seg+i])
    a0 = o+1+(rings-2)*seg
    for i in range(seg):
        j = (i+1) % seg
        acc.face([a0+i, a0+j, top])


def rot_to(z):
    """rotation matrix taking local z to the unit vector z"""
    z = np.asarray(z, float); z = z/np.linalg.norm(z)
    h = np.array([0, 1.0, 0]) if abs(z[1]) < 0.9 else np.array([1.0, 0, 0])
    x = np.cross(h, z); x /= np.linalg.norm(x)
    y = np.cross(z, x)
    return np.stack([x, y, z], axis=1)


def ik2(S, T, l1, l2, pole):
    """two-bone IK: joint position between S and T (lengths l1, l2), bending toward pole"""
    S = np.asarray(S, float); T = np.asarray(T, float); pole = np.asarray(pole, float)
    d = T-S
    D = np.linalg.norm(d)
    D = min(D, (l1+l2)*0.999)
    u = d/np.linalg.norm(d)
    T = S+u*D
    a = (l1*l1 - l2*l2 + D*D)/(2*D)
    hgt = math.sqrt(max(l1*l1-a*a, 0.0))
    pv = pole - S
    pv = pv - u*np.dot(pv, u)
    if np.linalg.norm(pv) < 1e-6:
        pv = np.array([0, -1.0, 0])
    pv /= np.linalg.norm(pv)
    return S + u*a + pv*hgt, T


def curve_tube(name, pts, radius, mat, coll):
    cu = bpy.data.curves.new(name, 'CURVE')
    cu.dimensions = '3D'
    cu.bevel_depth = radius
    cu.bevel_resolution = 3
    cu.use_fill_caps = True
    sp = cu.splines.new('POLY')
    sp.points.add(len(pts)-1)
    for i, p in enumerate(pts):
        sp.points[i].co = (p[0], p[1], p[2], 1.0)
    sp.use_smooth = True
    ob = bpy.data.objects.new(name, cu)
    coll.objects.link(ob)
    cu.materials.append(mat)
    return ob


# ------------------------------------------------------------------ cast
# hu = head units. Heights in metres. Colours from the palette's cloth family (warm, low saturation, distinct values
# so each figure separates from its room: every figure has one mid-light garment against the darker room).
CAST = dict(
    her=dict(H=1.66, heads=5.0, sex='f', skin=BP['skin_a'], hair=BP['hair_brown'], style='bob', top='#5F8A72', top_kind='sweater',
             bottom='#3E4458', bottom_kind='trousers', shoe='#4A3A34', build=1.0),
    phone=dict(H=1.63, heads=5.0, sex='f', skin=BP['skin_c'], hair=BP['hair_black'], style='bun', top='#D88A7A', top_kind='blouse',
               bottom='#5A4A60', bottom_kind='skirt', shoe='#3A3034', build=1.0),
    lease=dict(H=1.80, heads=5.2, sex='m', skin=BP['skin_d'], hair=BP['hair_auburn'], style='short', top='#7E8EB0', top_kind='shirt',
               bottom='#4A4A52', bottom_kind='trousers', shoe='#3A3236', build=1.08),
    older=dict(H=1.72, heads=5.0, sex='m', skin=BP['skin_b'], hair=BP['hair_grey'], style='receding', top='#B49870', top_kind='cardigan',
               bottom='#5A5046', bottom_kind='trousers', shoe='#4A3A30', build=1.12, beard=True, glasses=True),
    mother=dict(H=1.66, heads=5.0, sex='f', skin=BP['skin_a'], hair=BP['hair_brown'], style='bob', top='#5F8A72', top_kind='sweater',
                bottom='#3E4458', bottom_kind='trousers', shoe='#4A3A34', build=1.0),
    father=dict(H=1.82, heads=5.2, sex='m', skin=BP['skin_b'], hair=BP['hair_dark'], style='cropped', top='#C47E4E', top_kind='shirt',
                bottom='#3E4A5A', bottom_kind='trousers', shoe='#3A3236', build=1.12, beard=True),
    son=dict(H=1.32, heads=4.2, sex='m', skin=BP['skin_a'], hair=BP['hair_dark'], style='curly', top='#E0B44E', top_kind='hoodie',
             bottom='#4E5E7A', bottom_kind='trousers', shoe='#B84A3E', build=0.95),
    res1=dict(H=1.70, heads=5.0, sex='f', skin=BP['skin_d'], hair=BP['hair_auburn'], style='ponytail', top='#8E6E9E', top_kind='sweater',
              bottom='#3E4458', bottom_kind='trousers', shoe='#3A3034', build=1.0, glasses=True),
    res2=dict(H=1.78, heads=5.1, sex='m', skin=BP['skin_c'], hair=BP['hair_black'], style='short', top='#E2D6BE', top_kind='shirt',
              bottom='#56606E', bottom_kind='trousers', shoe='#3A3236', build=1.04),
    res3=dict(H=1.75, heads=5.1, sex='m', skin=BP['skin_a'], hair=BP['hair_brown'], style='cropped', top='#4E6A8A', top_kind='hoodie',
              bottom='#4A4A52', bottom_kind='trousers', shoe='#6A5A50', build=1.0, glasses=True, beard=True),
)
CAST['mother'] = dict(CAST['her'])          # the family's mother is 'her' (plan line 38: her, her husband and their son)


# ------------------------------------------------------------------ expressions
EXPR = dict(
    neutral=dict(brow=0.0, tilt=0.0, mouth='neutral', eye=1.0, look=(0.0, 0.0)),
    smile=dict(brow=0.20, tilt=0.0, mouth='smile', eye=0.80, look=(0.0, 0.0), cheek=1.25),
    curious=dict(brow=0.45, tilt=0.35, mouth='small', eye=1.08, look=(0.30, 0.18)),
    talk=dict(brow=0.25, tilt=0.0, mouth='talk', eye=1.0, look=(-0.2, 0.0)),
    surprised=dict(brow=0.98, tilt=0.0, mouth='o', eye=1.44, look=(0.0, 0.1)),
    focused=dict(brow=-0.30, tilt=-0.15, mouth='neutral', eye=0.88, look=(0.0, -0.35)),
    soft=dict(brow=0.22, tilt=0.0, mouth='small', eye=0.96, look=(0.10, -0.30)),          # proof v3: KF01, reading her screen, at ease
)


# ------------------------------------------------------------------ poses (targets in the figure's frame: facing -y,
# its left = +x; units are head units hu; pelvis/torso params)
POSES = dict(
    stand=dict(seat=None, lean=0.0, curve=0.06, head=(0, 0, -4), hands=((-0.80, -0.12, 2.00), (0.80, -0.12, 2.00)), hpole=((-0.25, 1, 0), (0.25, 1, 0)),
               feet=((-0.32, 0, 0), (0.32, 0, 0))),
    wave=dict(seat=None, lean=0.0, head=(0, 8, 0), hands=((-0.78, -0.05, 2.02), (1.35, -0.25, 4.7)), hpole=((-1, 1, 0), (1, 0.2, -1)),
              feet=((-0.32, 0, 0), (0.32, 0, 0))),
    phone=dict(seat=None, lean=0.0, head=(-14, 4, 9), hands=((-0.42, -0.80, 3.05), (0.36, -0.36, 4.16)), hpole=((-1.2, 0.4, -0.8), (0.2, -2.0, -0.6)),
               feet=((-0.3, 0, 0), (0.34, 0.05, 0)), prop='phone_ear', curl=((0.25, 0.25), (0.95, 0.85)), spread=(0.9, 0.3)),
    typing=dict(seat=1.55, lean=10.0, palm=((0, 0, -1), (0, 0, -1)), curl=((0.16, 0.2), (0.16, 0.2)), spread=(0.55, 0.55), head=(0, -14, 0), hands=((-0.32, -1.55, 2.62), (0.32, -1.55, 2.62)), hpole=((-1.4, 0.6, 0), (1.4, 0.6, 0)),
                feet=((-0.32, -1.05, 0), (0.32, -1.05, 0)), prop='laptop'),
    reading=dict(seat=None, lean=4.0, head=(0, -18, 0), hands=((-0.38, -0.75, 3.15), (0.38, -0.75, 3.15)), hpole=((-1.3, 0.5, -0.5), (1.3, 0.5, -0.5)),
                 feet=((-0.3, 0, 0), (0.3, 0, 0)), prop='paper'),
    sit_tablet=dict(seat=1.55, lean=-4.0, head=(0, -16, 0), hands=((-0.30, -0.95, 2.75), (0.30, -0.95, 2.75)), hpole=((-1.3, 0.5, -0.8), (1.3, 0.5, -0.8)),
                    feet=((-0.32, -1.0, 0), (0.32, -1.0, 0)), prop='tablet'),
    dish=dict(seat=None, lean=6.0, head=(0, -10, 0), hands=((-0.42, -1.0, 2.95), (0.42, -1.0, 2.95)), hpole=((-1.4, 0.4, -0.4), (1.4, 0.4, -0.4)),
              feet=((-0.3, 0, 0), (0.3, -0.1, 0)), prop='dish'),
    point=dict(seat=None, lean=0.0, point_side=1, curl=((0.35, 0.3), (0.0, 0.8)), palm=((1, 0, 0), (0, 0, -1)), head=(25, 6, 0), hands=((-0.78, -0.05, 2.02), (1.9, -1.2, 4.0)), hpole=((-1, 1, 0), (1, 1, -1)),
               feet=((-0.32, 0, 0), (0.36, 0.08, 0)), prop='marker'),
    lookup=dict(seat=None, lean=-3.0, curl=((0.35, 0.3), (0.55, 0.6)), palm=((1, 0, 0), (0, 0.4, 1)), head=(-18, 20, 0), hands=((-0.78, -0.05, 2.02), (0.30, -0.95, 3.05)), hpole=((-1, 1, 0), (1.3, 0.6, -0.6)),
                feet=((-0.32, 0, 0), (0.34, 0.08, 0)), prop='phone_hand'),
    sit_phone=dict(seat=1.55, lean=2.0, head=(0, -20, 0), hands=((-0.25, -1.0, 2.75), (0.25, -1.05, 2.8)), hpole=((-1.3, 0.5, -0.8), (1.3, 0.5, -0.8)),
                   feet=((-0.32, -1.0, 0), (0.32, -1.0, 0)), prop='phone_hand'),
)


_MATS = {}
LAP_W, LAP_H = 1.04, 0.68           # proof v3: laptop width and lid height in head units (shared with the shots' glow cards)


def mats_for(key, spec, mode, look):
    k = (key, mode, id(look))
    if k in _MATS:
        return _MATS[k]
    H = spec['H']
    m = dict(
        skin=blib.painted(f'{key}_skin', 'plain', dict(c=spec['skin'], space='OBJECT', bump=0.0, rim=1.2, key_desat=0.30, bscale=6.0, dab=0.02, grain=0.0, brush_t=0.01), mode, look),
        hair=blib.painted(f'{key}_hair', 'hair2', dict(c=spec['hair'], space='OBJECT', bump=0.05, sheen_z=H*0.955, sheen_w=H*0.016,
                                                      sheen_c=blib_lighter(spec['hair']), lock_scale=6.0, brush_t=0.02), mode, look),
        top=blib.painted(f'{key}_top', 'cloth2', dict(c=spec['top'], space='OBJECT', fold_scale=2.4, fold=0.05, bump=0.0, brush_t=0.02), mode, look),
        rib=blib.painted(f'{key}_rib', 'plain', dict(c=blib_darker(spec['top'], 0.88), space='OBJECT', bscale=4.0, dab=0.03, grain=0.0,
                                                     aniso=(1, 1, 14), bump=0.12), mode, look),
        bottom=blib.painted(f'{key}_bottom', 'cloth2', dict(c=spec['bottom'], space='OBJECT', fold_scale=2.0, fold=0.05, bump=0.0, brush_t=0.02), mode, look),
        shoe=blib.painted(f'{key}_shoe', 'plain', dict(c=spec['shoe'], space='OBJECT', bscale=8.0, dab=0.04, grain=0.0), mode, look),
        eye=blib.mat_emit(f'{key}_eye', '#2A201E'),
        white=blib.mat_emit(f'{key}_catch', '#FFF8EE'),
        brow=blib.painted(f'{key}_brow', 'plain', dict(c=blib_darker(spec['hair']), space='OBJECT', bscale=20.0, dab=0.02, grain=0.0), mode, look),
        mouth=blib.mat_emit(f'{key}_mouth', '#6E3A34'),
        inner=blib.mat_emit(f'{key}_inner', '#4A2624'),
        nose=blib.painted(f'{key}_nose', 'plain', dict(c=spec['skin'], space='OBJECT', bump=0.0, key_desat=0.30, bscale=6.0, dab=0.02, grain=0.0, brush_t=0.01), mode, look),
        cheek=blib.mat_emit(f'{key}_cheek', '#E59A88'),
        prop=blib.painted(f'{key}_prop', 'plain', dict(c='#3E3A46', space='OBJECT', bscale=10.0, dab=0.03, grain=0.0), mode, look),
        paper=blib.painted(f'{key}_paper', 'plain', dict(c='#F2EBDD', space='OBJECT', bscale=10.0, dab=0.02, grain=0.015, bump=0.02), mode, look),
        screen=blib.mat_emit(f'{key}_screen', '#F3EBDA'),
        glasses=blib.painted(f'{key}_glasses', 'plain', dict(c='#3A3036', space='OBJECT', bscale=20.0, dab=0.03), mode, look),
    )
    _MATS[k] = m
    return m


def blib_lighter(h, k=0.45):
    c = [int(h[i:i+2], 16) for i in (1, 3, 5)]
    t = (232, 214, 196)
    return '#%02X%02X%02X' % tuple(int(v+(tv-v)*k) for v, tv in zip(c, t))


def blib_darker(h, k=0.75):
    c = int(h[1:3], 16), int(h[3:5], 16), int(h[5:7], 16)
    return '#%02X%02X%02X' % tuple(int(v*k) for v in c)


# ------------------------------------------------------------------ the figure
def person(key, pose='stand', expr='neutral', origin=(0, 0, 0), yaw_deg=0.0, mode='paint', look=blib.LOOK_DUSK,
           coll=None, tag=None):
    """build one figure; returns the list of objects (all parented to one empty at the figure's feet)"""
    spec = CAST[key]
    P = POSES[pose] if isinstance(pose, str) else pose
    E = EXPR[expr]
    tag = tag or f'{key}_{pose if isinstance(pose, str) else "walk"}'
    coll = coll or bpy.context.scene.collection
    M = mats_for(key, spec, mode, look)
    hu = spec['H']/spec['heads']
    bk = spec['build']
    fem = spec['sex'] == 'f'
    kid = key == 'son'
    acc = {k: Acc() for k in ('skin', 'hair', 'top', 'rib', 'bottom', 'shoe', 'eye', 'white', 'brow', 'mouth', 'inner', 'nose', 'prop', 'paper', 'screen', 'glasses', 'cheek')}
    curves = []

    leg = 2.25*hu if not kid else 1.75*hu
    seat = P['seat']
    hip_z = (seat*hu + 0.12*hu) if seat else leg - P.get('hip_drop', 0.0)*hu
    lean = math.radians(P['lean'])
    pelvis = np.array([0.0, 0.0, hip_z])
    torso_len = 1.55*hu
    cv = P.get('curve', 0.0)
    spine_dir = np.array([cv, -math.sin(lean), math.cos(lean)]); spine_dir /= np.linalg.norm(spine_dir)
    chest = pelvis + spine_dir*torso_len
    sw = (1.30 if not fem else 1.16)*hu*bk*(0.92 if kid else 1.0)
    hw = (1.08 if not fem else 1.14)*hu*bk
    neck_top = chest + spine_dir*0.22*hu
    yaw, pitch, roll = [math.radians(a) for a in P['head']]
    roll -= cv*1.6
    Rh = (Matrix.Rotation(yaw, 3, 'Z') @ Matrix.Rotation(-pitch, 3, 'X') @ Matrix.Rotation(roll, 3, 'Y'))
    Rh = np.array(Rh)
    head_c = neck_top + Rh @ np.array([0, 0, 0.47*hu])

    # ---- torso (clothing shape): shoulders, chest, waist, hips (elliptical sections)
    depth = 0.62
    wst = sw*0.39*(1.0 if not fem else 0.93)
    prof = [(0.0, hw*0.50, hw*0.36), (0.14, hw*0.51, hw*0.37), (0.30, wst*1.04, sw*0.27), (0.36, wst*0.99, sw*0.255),
            (0.42, wst*1.03, sw*0.265), (0.50, wst, sw*0.26), (0.74, sw*0.465, sw*0.30), (0.86, sw*0.47, sw*0.29),
            (0.94, sw*0.40, sw*0.25), (1.0, sw*0.24, sw*0.19)]
    lathe(acc['top'], pelvis+np.array([0, 0.02*hu, -0.05*hu]), chest+spine_dir*0.06*hu, prof, seg=22, up_hint=(1, 0, 0))
    if spec['top_kind'] in ('sweater', 'cardigan', 'hoodie'):     # the ribbed hem: the only knit cue
        hb = pelvis+np.array([0, 0.02*hu, -0.05*hu])
        lathe(acc['rib'], hb - spine_dir*0.02*hu, hb + spine_dir*0.16*hu, [(0, hw*0.515, hw*0.375), (1, hw*0.52, hw*0.38)], seg=22, up_hint=(1, 0, 0))
    # collar band and neck
    nk = 0.85 if fem else 1.0
    lathe(acc['skin'], chest, neck_top+spine_dir*0.10*hu, [(0, 0.20*hu*nk, 0.19*hu*nk), (1, 0.19*hu*nk, 0.18*hu*nk)], seg=14, up_hint=(1, 0, 0))
    lathe(acc['top'], chest+spine_dir*0.02*hu, chest+spine_dir*0.10*hu, [(0, 0.27*hu, 0.22*hu), (1, 0.22*hu, 0.19*hu)], seg=16, up_hint=(1, 0, 0))
    if spec['top_kind'] == 'hoodie':
        ellipsoid(acc['top'], chest+np.array([0, 0.18*hu, 0.08*hu]), 0.34*hu, 0.16*hu, 0.12*hu, seg=14, rings=8)
    if spec['top_kind'] == 'cardigan':   # buttons line: a darker placket
        lathe(acc['bottom'], pelvis+np.array([0, -hw*0.34, 0.25*hu]), chest+np.array([0, -sw*0.25, -0.05*hu]),
              [(0, 0.03*hu, 0.01*hu), (1, 0.03*hu, 0.01*hu)], seg=6)

    # ---- head (proof v3, review-proof-v2 KF01 fix 1: a clean hairline from one hair shell with a rounded lip, eyes
    # set on the face's own surface (same size, same height), a nose 30 % smaller sunk into the face, no ear knob
    # under a bob)
    hx, hy, hz = 0.41*hu, 0.43*hu, 0.50*hu
    if kid:
        hx, hy, hz = 0.45*hu, 0.46*hu, 0.52*hu
    Rhm = Rh
    hs = spec['style']
    shell = hs in ('bob', 'bun')
    # skull and jaw as ONE surface: along every ray from the head's centre the radius is a smooth max (p-norm, k 16)
    # of the skull ellipsoid's and the jaw ellipsoid's (v2 built two shells: a seam and a value step across the face)
    jo = np.array([0, -0.06*hu, -0.22*hu]); jr = np.array([hx*0.82, hy*0.80, hz*0.55])
    ho = len(acc['skin'].V)
    segH, ringH = 40, 28
    dirs = [np.array([0, 0, -1.0])]
    for k in range(1, ringH):
        ph = -math.pi/2 + math.pi*k/ringH
        for i in range(segH):
            a_ = 2*math.pi*i/segH
            dirs.append(np.array([math.cos(ph)*math.cos(a_), math.cos(ph)*math.sin(a_), math.sin(ph)]))
    dirs.append(np.array([0, 0, 1.0]))
    for d in dirs:
        t1 = 1.0/math.sqrt((d[0]/hx)**2 + (d[1]/hy)**2 + (d[2]/hz)**2)
        dq, oq = d/jr, jo/jr
        qa, qb, qc = dq @ dq, -2*(dq @ oq), oq @ oq - 1.0
        disc = qb*qb - 4*qa*qc
        t2 = (-qb + math.sqrt(disc))/(2*qa) if disc > 0 else 0.0
        t = (t1**16 + max(t2, 0.0)**16)**(1/16)
        acc['skin'].V.append(head_c + Rhm @ (d*t))
    for i in range(segH):
        j = (i+1) % segH
        acc['skin'].face([ho, ho+1+j, ho+1+i])
    for k in range(ringH-2):
        for i in range(segH):
            j = (i+1) % segH
            a0 = ho+1+k*segH
            acc['skin'].face([a0+i, a0+j, a0+segH+j, a0+segH+i])
    a0 = ho+1+(ringH-2)*segH
    for i in range(segH):
        j = (i+1) % segH
        acc['skin'].face([a0+i, a0+j, len(acc['skin'].V)-1])
    # ears (none under a bob: its curtains cover them; the v2 ear showed as a pale knob in the hair)
    if hs != 'bob':
        for s in (-1, 1):
            ellipsoid(acc['skin'], head_c + Rhm @ np.array([s*hx*0.98, 0.02*hu, -0.04*hu]), 0.06*hu, 0.10*hu, 0.13*hu, seg=12, rings=8, R=Rhm)

    def face_pt(x, z, out=0.0):
        """a point on the face (head frame), x across, z up, pushed out by 'out' along the surface normal"""
        t = 1 - (x/hx)**2 - (z/hz)**2
        y = -hy*math.sqrt(max(t, 0.02))
        n = np.array([x/hx**2, y/hy**2, z/hz**2]); n /= np.linalg.norm(n)
        return head_c + Rhm @ (np.array([x, y, z]) + n*out)

    def face_R(x, z):
        """the face's own frame at (x, z): columns across, outward normal, up (so a feature lies on the surface
        instead of sinking into it on the side of the head: v2's far eye read smaller and lower)"""
        t = 1 - (x/hx)**2 - (z/hz)**2
        y = -hy*math.sqrt(max(t, 0.02))
        n = np.array([x/hx**2, y/hy**2, z/hz**2]); n /= np.linalg.norm(n)
        up = np.array([0, 0, 1.0]) - n*n[2]; up /= np.linalg.norm(up)
        ac = np.cross(n, up)
        return Rhm @ np.stack([ac, n, up], axis=1)
    # eyes: dark ovals with one catch-light from one side, mirrored placement, each on the face's own frame
    eo = E['eye']
    lx, lz = E['look']
    for s in (-1, 1):
        ex, ez = s*0.165*hu, -0.05*hu
        Re = face_R(ex, ez)
        c = face_pt(ex, ez, -0.012*hu)
        ellipsoid(acc['eye'], c, 0.050*hu, 0.035*hu, 0.068*hu*eo, seg=16, rings=10, R=Re)
        ellipsoid(acc['white'], c + Re @ np.array([0.012*hu*lx - 0.016*hu, 0.030*hu, 0.024*hu*eo + 0.008*hu*lz]), 0.015*hu, 0.008*hu, 0.015*hu, seg=8, rings=5, R=Re)
        # brows
        br = E['brow']*0.06*hu
        tl = E['tilt']*s*0.03*hu
        pts = [face_pt(ex + s*k*0.06*hu - 0.0, ez + 0.14*hu + br + (0.012*hu*(1-k*k)) + tl*k, 0.012*hu) for k in (-1.1, -0.5, 0.0, 0.5, 1.1)]
        curves.append(('brow', pts, 0.016*hu))
        if fem:   # lashes: a small dark flick at the outer top corner of each eye
            curves.append(('brow', [face_pt(ex + s*0.02*hu, ez + 0.062*hu*eo, 0.012*hu), face_pt(ex + s*0.062*hu, ez + 0.066*hu*eo, 0.012*hu),
                                    face_pt(ex + s*0.090*hu, ez + 0.090*hu*eo, 0.012*hu)], 0.013*hu))
        # cheeks (a soft warm patch on the face's frame)
        ck = E.get('cheek', 1.0)
        ellipsoid(acc['cheek'], face_pt(s*0.235*hu, -0.17*hu, -0.020*hu), 0.070*hu*ck, 0.03*hu, 0.046*hu*ck, seg=12, rings=8, R=face_R(s*0.235*hu, -0.17*hu))
    # nose: 30 % smaller than v2 and sunk into the face (v2's ball stood past the cheek line in profile)
    ellipsoid(acc['nose'], face_pt(0.0, -0.125*hu, -0.006*hu), 0.040*hu, 0.040*hu, 0.044*hu, seg=14, rings=10, R=face_R(0.0, -0.125*hu))
    # mouth
    mz = -0.27*hu
    mk = E['mouth']
    if mk in ('smile', 'neutral', 'small'):
        wdt = dict(smile=0.15, neutral=0.09, small=0.06)[mk]*hu
        cvm = dict(smile=0.09, neutral=0.008, small=0.012)[mk]*hu
        pts = [face_pt(x, mz + cvm*(x/wdt)**2 - cvm*0.45, 0.052*hu - 0.02*hu*(x/wdt)**2) for x in np.linspace(-wdt, wdt, 9)]
        curves.append(('mouth', pts, 0.019*hu))
    elif mk == 'talk':
        # an open D: flat upper lip, round lower, wider than tall, the dark inside of the mouth
        ellipsoid(acc['inner'], face_pt(0.0, mz-0.025*hu, 0.035*hu), 0.085*hu, 0.03*hu, 0.045*hu, seg=16, rings=8, R=Rhm)
        pts = [face_pt(x, mz+0.012*hu, 0.055*hu - 0.02*hu*(x/(0.09*hu))**2) for x in np.linspace(-0.09*hu, 0.09*hu, 7)]
        curves.append(('mouth', pts, 0.014*hu))
    else:
        ellipsoid(acc['inner'], face_pt(0.0, mz-0.02*hu, 0.035*hu), 0.05*hu, 0.03*hu, 0.075*hu, seg=14, rings=8, R=Rhm)
    if spec.get('glasses'):
        for s in (-1, 1):
            c = face_pt(s*0.17*hu, -0.04*hu, 0.045*hu)
            ring = [c + Rhm @ np.array([0.10*hu*math.cos(a), 0, 0.08*hu*math.sin(a)]) for a in np.linspace(0, 2*math.pi, 17)]
            curves.append(('glasses', ring, 0.011*hu))
        curves.append(('glasses', [face_pt(-0.07*hu, -0.02*hu, 0.05*hu), face_pt(0.0, -0.0*hu, 0.06*hu), face_pt(0.07*hu, -0.02*hu, 0.05*hu)], 0.011*hu))
    if spec.get('beard'):
        ellipsoid(acc['hair'], head_c + Rhm @ np.array([0, -0.10*hu, -0.30*hu]), hx*0.86, hy*0.78, 0.22*hu, seg=18, rings=10, R=Rhm)
        # keep the mouth visible: re-place it in front of the beard
        if mk in ('smile', 'neutral', 'small'):
            curves[-1 if not spec.get('glasses') else -1] = curves[-1]
    # hair (proof v3): bob and bun are one shell over the skull with a rounded lip at every edge (a clean hairline,
    # no skin/hair intersection to jag); the other styles keep the bible's cap and locks
    H_ = lambda x, y, z: head_c + Rhm @ np.array([x, y, z])   # noqa: E731

    def sstep(e0, e1, x):
        t = min(max((x - e0)/(e1 - e0), 0.0), 1.0)
        return t*t*(3 - 2*t)

    def hair_shell(pb_fn, th_fn, hang, na=176, n_out=36, n_in=6):
        """one closed shell: for each azimuth a (0 = the face, + toward the figure's left) a profile from the crown
        down to pb(a) (an angle from the crown; past pi/2 a hanging bob falls straight from the skull's widest line,
        tucking in 5 % at the end), offset th(a, p) out from the skull; then a semicircular lip turning in and a
        path back up the inside into the skull. The edge is the lip: smooth at any distance."""
        ah = acc['hair']
        o = len(ah.V)
        ah.V.append(H_(0.0, 0.0, hz + th_fn(0.0, 0.0)))
        M = None
        for i in range(na):
            a = 2*math.pi*i/na - math.pi
            sa, ca = math.sin(a), math.cos(a)
            rr = 1.0/math.sqrt((sa/hx)**2 + (ca/hy)**2)
            pb = pb_fn(a)
            prof = []
            for p in np.linspace(0.0, pb, n_out)[1:]:
                if p <= math.pi/2 or not hang:
                    th = th_fn(a, p)
                    r0, z0 = rr*math.sin(p), hz*math.cos(p)
                    nr, nz = math.sin(p)/rr, math.cos(p)/hz
                    nn = math.hypot(nr, nz)
                    prof.append((r0 + nr/nn*th, z0 + nz/nn*th))
                else:
                    th = th_fn(a, math.pi/2)
                    s_ = (p - math.pi/2)/max(pb - math.pi/2, 1e-6)
                    prof.append(((rr + th)*(1 - 0.09*s_**1.5), -(p - math.pi/2)*hz))      # follows the skull in toward the jaw
            rB, zB = prof[-1]
            te = th_fn(a, min(pb, math.pi/2))*0.85
            if hang and pb > math.pi/2:
                ir, iz, dr, dz = -1.0, 0.0, 0.0, -1.0
            else:
                nr, nz = math.sin(pb)/rr, math.cos(pb)/hz
                nn = math.hypot(nr, nz); ir, iz = -nr/nn, -nz/nn
                dr, dz = -iz, ir                                  # the profile's heading (down the skull)
                if dr*math.cos(pb) - dz*math.sin(pb) < 0:
                    dr, dz = -dr, -dz
            cr, cz = rB + ir*te/2, zB + iz*te/2
            for k in range(1, 7):
                t_ = math.pi*k/6
                prof.append((cr - ir*te/2*math.cos(t_) + dr*te/2*math.sin(t_), cz - iz*te/2*math.cos(t_) + dz*te/2*math.sin(t_)))
            Er, Ez = prof[-1]
            if hang and pb > math.pi/2:
                top_r = rr + th_fn(a, math.pi/2) - te
                for k in range(1, n_in - 1):
                    f = k/(n_in - 2)
                    zz = Ez + (0.0 - Ez)*f
                    prof.append((Er + (top_r - Er)*f, zz))
                prof.append((rr*0.80, hz*0.30))
            else:
                Tr, Tz = 0.80*rr*math.sin(min(pb, 2.6)), 0.80*hz*math.cos(min(pb, 2.6))
                for k in range(1, n_in):
                    f = k/(n_in - 1)
                    prof.append((Er + (Tr - Er)*f, Ez + (Tz - Ez)*f))
            for (r_, z_) in prof:
                ah.V.append(H_(r_*sa, -r_*ca, z_))
            M = len(prof)
        col = lambda i, k: o + 1 + (i % na)*M + k   # noqa: E731
        for i in range(na):
            ah.face([o, col(i, 0), col(i + 1, 0)])
            for k in range(M - 1):
                ah.face([col(i, k), col(i, k + 1), col(i + 1, k + 1), col(i + 1, k)])

    if hs == 'bob':
        def pb_bob(a):
            aa = abs(a)
            # the hairline: a soft fringe across the forehead, a little longer on her right (a < 0), swept to her left
            front = 1.00 + 0.10*sstep(0.0, 0.55, -a) - 0.04*sstep(0.0, 0.55, a)
            side = math.pi/2 + 0.84                          # the curtains end at the jaw, chin level
            back = math.pi/2 + 0.66                          # the nape a little shorter (a classic bob's line)
            bottom = side + (back - side)*sstep(1.7, 2.9, aa)
            w = sstep(0.70, 0.98, aa)                        # the curtain's front edge: in front of the ear, outside the eyes
            return front*(1 - w) + bottom*w

        def th_bob(a, p):
            return hu*(0.042 + 0.032*max(math.cos(p), 0.0) + 0.016*(1 - math.cos(a))/2*math.sin(p))*(1 + 0.05*math.sin(p)*math.cos(7*a + 0.5))
        hair_shell(pb_bob, th_bob, True)
    if hs == 'bun':
        def pb_bun(a):
            aa = abs(a)
            # a sleek pulled-back line: high on the forehead, dipping at the temples, over the ear, low at the nape
            return 0.90 + 0.34*sstep(0.25, 0.95, aa) + 0.10*sstep(1.0, 1.45, aa) + 0.82*sstep(1.75, 2.8, aa)

        def th_bun(a, p):
            return hu*(0.032 + 0.016*max(math.cos(p), 0.0))
        hair_shell(pb_bun, th_bun, False, n_out=30)
        ellipsoid(acc['hair'], H_(0, 0.30*hu, 0.46*hu), 0.19*hu, 0.18*hu, 0.18*hu, seg=20, rings=12, R=Rhm)
    if hs in ('ponytail', 'short', 'cropped', 'curly'):
        cap = dict(ponytail=1.05, short=1.05, cropped=1.035, curly=1.09)[hs]
        ellipsoid(acc['hair'], H_(0, 0.05*hu, 0.10*hu), hx*cap, hy*cap*1.02, hz*0.86*cap, seg=24, rings=14, R=Rhm)

    def lock(a, b_, w, dpt, bulge=1.0):
        a = H_(*[v*hu for v in a]); b_ = H_(*[v*hu for v in b_])
        z = b_-a; ln = np.linalg.norm(z); z /= ln
        mid = (a+b_)/2
        out = mid-head_c; out -= z*np.dot(out, z); out /= np.linalg.norm(out)
        x = np.cross(out, z)
        Rl = np.stack([x, out, z], axis=1)
        ellipsoid(acc['hair'], mid - out*0.035*hu*bulge, w*hu, dpt*hu*0.8, ln/2*1.04, seg=16, rings=10, R=Rl)
    if hs == 'ponytail':
        lock((0.0, -0.36, 0.32), (0.0, 0.34, 0.20), 0.22, 0.10)
        lock((-0.36, -0.12, 0.10), (-0.08, 0.40, 0.12), 0.13, 0.09)
        lock((0.36, -0.12, 0.10), (0.08, 0.40, 0.12), 0.13, 0.09)
        lock((0.0, 0.44, 0.10), (0.02, 0.62, -0.50), 0.13, 0.11, 1.5)   # the tail
    if hs in ('short', 'cropped'):
        k = 1.0 if hs == 'short' else 0.7
        lock((0.08, -0.40, 0.30), (-0.10, 0.10, 0.52), 0.22*k+0.05, 0.10*k+0.02)   # front lock lifting back
        lock((-0.30, -0.20, 0.32), (-0.42, 0.20, 0.02), 0.13, 0.08)
        lock((0.30, -0.20, 0.32), (0.42, 0.20, 0.02), 0.13, 0.08)
    if hs == 'curly':
        for i in range(9):
            a = i*2*math.pi/9 + 0.2
            ellipsoid(acc['hair'], H_(0.38*hu*math.cos(a), 0.05*hu+0.36*hu*math.sin(a), 0.26*hu + 0.07*hu*math.sin(2*a)),
                      0.15*hu, 0.15*hu, 0.14*hu, seg=12, rings=8, R=Rhm)
        ellipsoid(acc['hair'], H_(0.02*hu, 0.02*hu, 0.50*hu), 0.26*hu, 0.24*hu, 0.14*hu, seg=14, rings=8, R=Rhm)
    if hs == 'receding':
        lock((-0.32, -0.10, 0.10), (-0.30, 0.34, -0.06), 0.14, 0.10)
        lock((0.32, -0.10, 0.10), (0.30, 0.34, -0.06), 0.14, 0.10)
        lock((-0.24, 0.30, 0.20), (0.24, 0.30, 0.20), 0.18, 0.10)

    # ---- arms (IK to the hand targets): the sleeve starts inside the torso (no shoulder ball), two soft folds at
    # the elbow, a ribbed cuff; the hand is a palm, four fingers and a thumb, curled per pose
    ua, fa = 0.76*hu*(0.95 if kid else 1.0), 0.80*hu*(0.95 if kid else 1.0)     # proof v3: upper arm 15 % shorter (lock review item; v2 arms read long)
    curls = P.get('curl', ((0.52, 0.35), (0.52, 0.35)))
    spreads = P.get('spread', (0.25, 0.25))
    for side, s in ((0, -1), (1, 1)):
        S = chest + np.array([s*sw*0.42, 0.0, -0.12*hu])
        T = np.array(P['hands'][side])*hu
        pole = S + np.array(P['hpole'][side])*hu
        Eb, T = ik2(S, T, ua, fa, pole)
        dirf = (T-Eb)/np.linalg.norm(T-Eb)
        cuff = Eb + dirf*fa*0.86
        # R3-P3: the sleeve's root sits 0.07 head-units lower and a little inside, so its top runs under the torso's
        # shoulder slope (bpeople2's root stood proud of it: the pad / kink in every silhouette)
        root = S + np.array([-s*0.19*hu, 0, -0.05*hu])
        tE = np.linalg.norm(Eb-root)/(np.linalg.norm(Eb-root)+np.linalg.norm(cuff-Eb))
        r0 = 0.185*hu*bk
        sweep(acc['top'], root, Eb, cuff, [(0, r0*1.05), (0.25, r0*0.98), (tE-0.10, r0*0.86), (tE-0.05, r0*0.92), (tE, r0*0.84),
                                           (tE+0.05, r0*0.90), (tE+0.11, r0*0.80), (0.92, r0*0.72), (1.0, r0*0.74)], n=28, seg=16)
        lathe(acc['rib'], cuff - dirf*0.10*hu, cuff + dirf*0.02*hu, [(0, r0*0.76, r0*0.76), (1, r0*0.74, r0*0.74)], seg=16)
        lathe(acc['skin'], cuff - dirf*0.05*hu, T + dirf*0.04*hu, [(0, 0.085*hu, 0.08*hu), (1, 0.078*hu, 0.068*hu)], seg=12)
        # the hand frame: z along the forearm, y the palm normal (toward the body's midline unless the pose says),
        # x across the knuckles
        ph = np.array(P.get('palm', ((1, 0, 0), (-1, 0, 0)))[side], float)
        z = dirf
        y = ph - z*np.dot(ph, z)
        if np.linalg.norm(y) < 1e-3:
            y = np.cross(z, (0, 0, 1.0))
        y /= np.linalg.norm(y)
        x = np.cross(y, z)
        Rp = np.stack([x, y, z], axis=1)
        palm_c = T + z*0.12*hu
        ellipsoid(acc['skin'], palm_c, 0.125*hu, 0.058*hu, 0.135*hu, seg=16, rings=10, R=Rp)
        cf, ct = curls[side]
        sp = spreads[side]
        tside = s*x                                   # the thumb is on the forward side of the hand
        fl = (0.20, 0.23, 0.215, 0.17)
        for fi, off in enumerate((0.085, 0.030, -0.025, -0.078)):
            if P.get('point_side') == side:
                cf = 0.0 if fi == 0 else 0.95
            A = palm_c + z*0.10*hu + tside*off*hu*(1.0+0.25*sp) + y*0.005*hu
            spread_dir = tside*np.sign(off)*0.10*sp*abs(off)/0.085
            d0 = z + spread_dir; d0 /= np.linalg.norm(d0)
            th1, th2 = math.radians(75*cf), math.radians(85*cf)
            seg1, seg2 = fl[fi]*hu*0.55, fl[fi]*hu*0.50
            d1 = d0*math.cos(th1) + y*math.sin(th1)
            d2 = d0*math.cos(th1+th2) + y*math.sin(th1+th2)
            Ej = A + d1*seg1
            Bt = Ej + d2*seg2
            sweep(acc['skin'], A - d0*0.03*hu, Ej, Bt, [(0, 0.036*hu), (0.6, 0.032*hu), (1, 0.028*hu)], n=10, seg=10)
        # thumb
        A = palm_c + tside*0.09*hu - z*0.03*hu + y*0.035*hu
        dt = z*0.55 + tside*0.55 + y*0.45; dt /= np.linalg.norm(dt)
        tht = math.radians(55*ct)
        d2 = dt*math.cos(tht) + y*math.sin(tht)*0.8 - tside*math.sin(tht)*0.3; d2 /= np.linalg.norm(d2)
        Ej = A + dt*0.10*hu
        sweep(acc['skin'], A - dt*0.03*hu, Ej, Ej + d2*0.09*hu, [(0, 0.045*hu), (0.6, 0.036*hu), (1, 0.030*hu)], n=10, seg=10)
        if side == 1:
            hand_r = (palm_c, Rp, dirf)

    # ---- legs
    th_l, sh_l = (1.10 if not kid else 0.85)*hu, (1.05 if not kid else 0.82)*hu
    for side, s in ((0, -1), (1, 1)):
        Hj = pelvis + np.array([s*hw*0.24, 0.0, -0.05*hu])
        F = np.array(P['feet'][side])*hu + np.array([0, 0, 0.10*hu])
        if seat:
            pole = Hj + np.array([0, -3.0, 0.4])*hu
        else:
            pole = Hj + np.array([0, -2.0, -1.0])*hu
        K, F = ik2(Hj, F, th_l, sh_l, pole)
        if spec['bottom_kind'] == 'skirt':
            sweep(acc['skin'], K + np.array([0, 0, 0.02*hu]), (K+F)/2, F, [(0, 0.115*hu*bk), (0.35, 0.135*hu*bk), (0.8, 0.085*hu*bk), (1, 0.08*hu*bk)], n=12, seg=12)
            if seat:
                sweep(acc['bottom'], Hj + np.array([0, 0, 0.1*hu]), (Hj+K)/2, K, [(0, 0.30*hu*bk), (1, 0.24*hu*bk)], n=10, seg=14)
        else:
            sweep(acc['bottom'], Hj + np.array([0, 0, 0.12*hu]), K, F, [(0, 0.27*hu*bk), (0.25, 0.235*hu*bk), (0.48, 0.19*hu*bk), (0.52, 0.195*hu*bk), (0.85, 0.15*hu*bk), (0.97, 0.145*hu*bk), (1.0, 0.155*hu*bk)], n=24, seg=14)
        # shoe: rounded, pointing forward
        ellipsoid(acc['shoe'], F + np.array([0, -0.17*hu, -0.05*hu]), 0.17*hu, 0.34*hu, 0.12*hu, seg=14, rings=8)
    if spec['bottom_kind'] == 'skirt':
        if seat:
            lathe(acc['bottom'], pelvis + np.array([0, 0, 0.12*hu]), pelvis + np.array([0, -1.0*hu, 0.0]),
                  [(0, hw*0.5, hw*0.4), (1, hw*0.62, hw*0.3)], seg=16)
        else:
            lathe(acc['bottom'], pelvis + np.array([0, 0, 0.15*hu]), pelvis + np.array([0, 0, -1.05*hu]),
                  [(0, hw*0.50, hw*0.37), (0.5, hw*0.56, hw*0.42), (1.0, hw*0.62, hw*0.47)], seg=18)
    # seat proxy for seated poses (a stool/chair seat hint the sheet draws; rooms bring their own furniture)
    # ---- props
    pk = P.get('prop')
    if pk:
        hc, Rp, dirf = hand_r
        if pk == 'phone_ear':
            ax = Rhm @ np.array([0.0, -0.52, -0.85]); ax /= np.linalg.norm(ax)
            sd = Rhm @ np.array([1.0, 0.0, 0.0])
            wd = np.cross(ax, sd); wd /= np.linalg.norm(wd)
            Rq = np.stack([sd, wd, ax], axis=1)
            pc = head_c + Rhm @ np.array([0.47*hu, -0.12*hu, -0.16*hu])
            acc['prop'].box(pc, (0.035*hu, 0.23*hu, 0.50*hu), R=Rq)
            acc['screen'].box(pc + wd*(-0.118*hu), (0.03*hu, 0.008*hu, 0.46*hu), R=Rq)       # the lit edge toward the face's front
        if pk == 'phone_hand':
            Rq = rot_to((0, -0.35, 1.0))
            acc['prop'].box(hc + np.array([-0.12*hu, -0.12*hu, 0.06*hu]), (0.24*hu, 0.03*hu, 0.42*hu), R=Rq)
            acc['screen'].box(hc + np.array([-0.12*hu, -0.11*hu, 0.065*hu]) + Rq @ np.array([0, 0.018*hu, 0]), (0.20*hu, 0.005*hu, 0.36*hu), R=Rq)
        if pk in ('paper', 'tablet'):
            mid = (np.array(P['hands'][0])+np.array(P['hands'][1]))/2*hu + np.array([0, -0.15*hu, 0.35*hu])
            Rq = rot_to((0, 0.55, 1.0))
            if pk == 'paper':
                acc['paper'].box(mid, (0.95*hu, 0.02*hu, 1.25*hu), R=Rq)
            else:
                acc['prop'].box(mid, (0.95*hu, 0.04*hu, 0.70*hu), R=Rq)
                acc['screen'].box(mid + Rq @ np.array([0, -0.025*hu, 0]), (0.85*hu, 0.005*hu, 0.6*hu), R=Rq)
        if pk == 'laptop':
            # proof v3 (review-proof-v2 KF01 fix 4): a 13-inch laptop, the lid no wider than her shoulders (v2: 0.45 m)
            base = np.array([0, -1.95*hu, 2.55*hu])
            acc['prop'].box(base, (LAP_W*hu, 0.72*hu, 0.05*hu))
            Rq = rot_to((0, 0.30, 1.0))
            lid = base + np.array([0, -0.36*hu, 0.025*hu]) + Rq @ np.array([0, 0, LAP_H/2*hu])
            acc['prop'].box(lid + np.array([0, -0.03*hu, 0]), (LAP_W*hu, 0.035*hu, LAP_H*hu), R=Rq)
            acc['screen'].box(lid + Rq @ np.array([0, 0.03*hu, 0]), ((LAP_W - 0.10)*hu, 0.005*hu, (LAP_H - 0.08)*hu), R=Rq)
        if pk == 'dish':
            mid = (np.array(P['hands'][0])+np.array(P['hands'][1]))/2*hu + np.array([0, -0.2*hu, 0.15*hu])
            lathe(acc['paper'], mid, mid + np.array([0, 0, 0.12*hu]), [(0, 0.35*hu, 0.35*hu), (1, 0.60*hu, 0.60*hu)], seg=20)
        if pk == 'marker':
            acc['prop'].box(hc + dirf*0.18*hu, (0.05*hu, 0.05*hu, 0.30*hu), R=Rp)

    # ---- build objects, parent to a root empty at the feet
    root = bpy.data.objects.new(tag, None)
    coll.objects.link(root)
    out = [root]
    for k, a in acc.items():
        if not a.F:
            continue
        ob = a.build(f'{tag}_{k}', M[k], smooth=True, coll=coll)
        if k in ('skin', 'hair', 'top', 'rib', 'bottom', 'shoe', 'nose'):
            md = ob.modifiers.new('sub', 'SUBSURF')
            md.levels = 1
            md.render_levels = 1
        ob.parent = root
        out.append(ob)
    for (k, pts, r) in curves:
        ob = curve_tube(f'{tag}_{k}', pts, r, M['brow' if k == 'brow' else ('mouth' if k == 'mouth' else 'glasses')], coll)
        ob.parent = root
        out.append(ob)
    root.location = origin
    root.rotation_euler = (0, 0, math.radians(yaw_deg))
    return out


def walk_pose(phase, stride=0.62, lift=0.22, swing=0.55, hold_phone=True):
    """a walk-cycle pose at phase (radians, 2 pi = two steps), toward -y (the figure's forward). Feet on an
    elliptical path (forward reach, lift only while swinging), the free arm swinging against the legs, the phone
    hand held at the chest. A pose is still only targets (the IK solves the limbs), so every phase has the same
    topology and the phases become shape keys."""
    import math as _m
    P = dict(POSES['lookup'])
    feet = []
    for s, ph in ((-1, phase), (1, phase+_m.pi)):
        y = -stride*_m.cos(ph)
        z = lift*max(0.0, -_m.sin(ph))          # the foot lifts only on its swing forward
        feet.append((0.32*s, y, z))
    P['feet'] = tuple(feet)
    a = swing*_m.cos(phase+_m.pi)
    P['hands'] = ((-0.80, -a*0.9, 2.05+0.12*abs(a)), (0.30, -0.95, 3.05) if hold_phone else (0.80, a*0.9, 2.05))
    P['hpole'] = ((-1, 1, 0), (1.3, 0.6, -0.6))
    P['hip_drop'] = 0.06
    P['head'] = (0, -14, 0)
    P['lean'] = 3.0
    return P
