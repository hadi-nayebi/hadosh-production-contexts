"""Quadrillion visual development: the people (soft puppets).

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
    smile=dict(brow=0.15, tilt=0.0, mouth='smile', eye=0.85, look=(0.0, 0.0)),
    curious=dict(brow=0.35, tilt=0.25, mouth='small', eye=1.05, look=(0.25, 0.15)),
    talk=dict(brow=0.2, tilt=0.0, mouth='open', eye=1.0, look=(-0.2, 0.0)),
    surprised=dict(brow=0.7, tilt=0.0, mouth='o', eye=1.2, look=(0.0, 0.1)),
    focused=dict(brow=-0.25, tilt=-0.1, mouth='neutral', eye=0.9, look=(0.0, -0.35)),
)


# ------------------------------------------------------------------ poses (targets in the figure's frame: facing -y,
# its left = +x; units are head units hu; pelvis/torso params)
POSES = dict(
    stand=dict(seat=None, lean=0.0, head=(0, 0, 0), hands=((-0.80, -0.12, 2.00), (0.80, -0.12, 2.00)), hpole=((-0.25, 1, 0), (0.25, 1, 0)),
               feet=((-0.32, 0, 0), (0.32, 0, 0))),
    wave=dict(seat=None, lean=0.0, head=(0, 8, 0), hands=((-0.78, -0.05, 2.02), (1.35, -0.25, 4.7)), hpole=((-1, 1, 0), (1, 0.2, -1)),
              feet=((-0.32, 0, 0), (0.32, 0, 0))),
    phone=dict(seat=None, lean=0.0, head=(-12, 4, 6), hands=((-0.78, -0.05, 2.02), (0.42, -0.12, 4.45)), hpole=((-1, 1, 0), (1.2, 0.4, -1.0)),
               feet=((-0.3, 0, 0), (0.34, 0.05, 0)), prop='phone_ear'),
    typing=dict(seat=1.55, lean=10.0, head=(0, -14, 0), hands=((-0.32, -1.55, 2.62), (0.32, -1.55, 2.62)), hpole=((-1.4, 0.6, 0), (1.4, 0.6, 0)),
                feet=((-0.32, -1.05, 0), (0.32, -1.05, 0)), prop='laptop'),
    reading=dict(seat=None, lean=4.0, head=(0, -18, 0), hands=((-0.38, -0.75, 3.15), (0.38, -0.75, 3.15)), hpole=((-1.3, 0.5, -0.5), (1.3, 0.5, -0.5)),
                 feet=((-0.3, 0, 0), (0.3, 0, 0)), prop='paper'),
    sit_tablet=dict(seat=1.55, lean=-4.0, head=(0, -16, 0), hands=((-0.30, -0.95, 2.75), (0.30, -0.95, 2.75)), hpole=((-1.3, 0.5, -0.8), (1.3, 0.5, -0.8)),
                    feet=((-0.32, -1.0, 0), (0.32, -1.0, 0)), prop='tablet'),
    dish=dict(seat=None, lean=6.0, head=(0, -10, 0), hands=((-0.42, -1.0, 2.95), (0.42, -1.0, 2.95)), hpole=((-1.4, 0.4, -0.4), (1.4, 0.4, -0.4)),
              feet=((-0.3, 0, 0), (0.3, -0.1, 0)), prop='dish'),
    point=dict(seat=None, lean=0.0, head=(25, 6, 0), hands=((-0.78, -0.05, 2.02), (1.9, -1.2, 4.0)), hpole=((-1, 1, 0), (1, 1, -1)),
               feet=((-0.32, 0, 0), (0.36, 0.08, 0)), prop='marker'),
    lookup=dict(seat=None, lean=-3.0, head=(-18, 20, 0), hands=((-0.78, -0.05, 2.02), (0.30, -0.95, 3.05)), hpole=((-1, 1, 0), (1.3, 0.6, -0.6)),
                feet=((-0.32, 0, 0), (0.34, 0.08, 0)), prop='phone_hand'),
    sit_phone=dict(seat=1.55, lean=2.0, head=(0, -20, 0), hands=((-0.25, -1.0, 2.75), (0.25, -1.05, 2.8)), hpole=((-1.3, 0.5, -0.8), (1.3, 0.5, -0.8)),
                   feet=((-0.32, -1.0, 0), (0.32, -1.0, 0)), prop='phone_hand'),
)


_MATS = {}


def mats_for(key, spec, mode, look):
    k = (key, mode, id(look))
    if k in _MATS:
        return _MATS[k]
    m = dict(
        skin=blib.painted(f'{key}_skin', 'skin', dict(c=spec['skin'], space='OBJECT', bump=0.05, rim=1.6), mode, look),
        hair=blib.painted(f'{key}_hair', 'hair', dict(c=spec['hair'], space='OBJECT', groove=26.0, dir='X', bump=0.25), mode, look),
        top=blib.painted(f'{key}_top', 'cloth', dict(c=spec['top'], space='OBJECT', fold_scale=4.0, fold=0.12, bump=0.25), mode, look),
        bottom=blib.painted(f'{key}_bottom', 'cloth', dict(c=spec['bottom'], space='OBJECT', fold_scale=3.0, fold=0.10, bump=0.2), mode, look),
        shoe=blib.painted(f'{key}_shoe', 'plain', dict(c=spec['shoe'], space='OBJECT', bscale=8.0, dab=0.05), mode, look),
        eye=blib.mat_emit(f'{key}_eye', '#2A201E'),
        white=blib.mat_emit(f'{key}_catch', '#FFF8EE'),
        brow=blib.painted(f'{key}_brow', 'plain', dict(c=blib_darker(spec['hair']), space='OBJECT', bscale=20.0, dab=0.04), mode, look),
        mouth=blib.mat_emit(f'{key}_mouth', '#6E3A34'),
        nose=blib.painted(f'{key}_nose', 'skin', dict(c=spec['skin'], space='OBJECT', bump=0.02), mode, look),
        cheek=blib.mat_emit(f'{key}_cheek', '#E59A88'),
        prop=blib.painted(f'{key}_prop', 'plain', dict(c='#4A4650', space='OBJECT', bscale=10.0, dab=0.04), mode, look),
        paper=blib.painted(f'{key}_paper', 'plain', dict(c='#F2EBDD', space='OBJECT', bscale=10.0, dab=0.02, grain=0.015, bump=0.02), mode, look),
        screen=blib.mat_emit(f'{key}_screen', '#E9E4F0'),
        glasses=blib.painted(f'{key}_glasses', 'plain', dict(c='#3A3036', space='OBJECT', bscale=20.0, dab=0.03), mode, look),
    )
    _MATS[k] = m
    return m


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
    acc = {k: Acc() for k in ('skin', 'hair', 'top', 'bottom', 'shoe', 'eye', 'white', 'brow', 'mouth', 'nose', 'prop', 'paper', 'screen', 'glasses', 'cheek')}
    curves = []

    leg = 2.25*hu if not kid else 1.75*hu
    seat = P['seat']
    hip_z = (seat*hu + 0.12*hu) if seat else leg - P.get('hip_drop', 0.0)*hu
    lean = math.radians(P['lean'])
    pelvis = np.array([0.0, 0.0, hip_z])
    torso_len = 1.55*hu
    spine_dir = np.array([0.0, -math.sin(lean), math.cos(lean)])
    chest = pelvis + spine_dir*torso_len
    sw = (1.30 if not fem else 1.16)*hu*bk*(0.92 if kid else 1.0)
    hw = (1.08 if not fem else 1.14)*hu*bk
    neck_top = chest + spine_dir*0.22*hu
    yaw, pitch, roll = [math.radians(a) for a in P['head']]
    Rh = (Matrix.Rotation(yaw, 3, 'Z') @ Matrix.Rotation(-pitch, 3, 'X') @ Matrix.Rotation(roll, 3, 'Y'))
    Rh = np.array(Rh)
    head_c = neck_top + Rh @ np.array([0, 0, 0.47*hu])

    # ---- torso (clothing shape): shoulders, chest, waist, hips (elliptical sections)
    depth = 0.62
    prof = [(0.0, hw*0.50, hw*0.36), (0.18, hw*0.50, hw*0.37), (0.45, sw*0.40*(1.0 if not fem else 0.92), sw*0.26),
            (0.78, sw*0.47, sw*0.30), (0.93, sw*0.44, sw*0.27), (1.0, sw*0.26, sw*0.20)]
    lathe(acc['top'], pelvis+np.array([0, 0.02*hu, -0.05*hu]), chest+spine_dir*0.06*hu, prof, seg=18, up_hint=(1, 0, 0))
    # collar band and neck
    lathe(acc['skin'], chest, neck_top+spine_dir*0.08*hu, [(0, 0.17*hu, 0.17*hu), (1, 0.15*hu, 0.15*hu)], seg=12, up_hint=(1, 0, 0))
    lathe(acc['top'], chest+spine_dir*0.02*hu, chest+spine_dir*0.10*hu, [(0, 0.27*hu, 0.22*hu), (1, 0.22*hu, 0.19*hu)], seg=16, up_hint=(1, 0, 0))
    if spec['top_kind'] == 'hoodie':
        ellipsoid(acc['top'], chest+np.array([0, 0.18*hu, 0.08*hu]), 0.34*hu, 0.16*hu, 0.12*hu, seg=14, rings=8)
    if spec['top_kind'] == 'cardigan':   # buttons line: a darker placket
        lathe(acc['bottom'], pelvis+np.array([0, -hw*0.34, 0.25*hu]), chest+np.array([0, -sw*0.25, -0.05*hu]),
              [(0, 0.03*hu, 0.01*hu), (1, 0.03*hu, 0.01*hu)], seg=6)

    # ---- head
    hx, hy, hz = 0.41*hu, 0.43*hu, 0.50*hu
    if kid:
        hx, hy, hz = 0.45*hu, 0.46*hu, 0.52*hu
    Rhm = Rh
    ellipsoid(acc['skin'], head_c, hx, hy, hz, seg=24, rings=16, R=Rhm)
    # jaw/cheek mass (soften the lower face, give a chin)
    ellipsoid(acc['skin'], head_c + Rhm @ np.array([0, -0.06*hu, -0.22*hu]), hx*0.82, hy*0.80, hz*0.55, seg=20, rings=10, R=Rhm)
    # ears
    for s in (-1, 1):
        ellipsoid(acc['skin'], head_c + Rhm @ np.array([s*hx*0.98, 0.02*hu, -0.04*hu]), 0.06*hu, 0.10*hu, 0.13*hu, seg=10, rings=6, R=Rhm)

    def face_pt(x, z, out=0.0):
        """a point on the face (head frame), x across, z up, pushed out by 'out' along the surface normal"""
        t = 1 - (x/hx)**2 - (z/hz)**2
        y = -hy*math.sqrt(max(t, 0.02))
        n = np.array([x/hx**2, y/hy**2, z/hz**2]); n /= np.linalg.norm(n)
        return head_c + Rhm @ (np.array([x, y, z]) + n*out)
    # eyes: dark ovals with a catch-light, set on the face
    eo = E['eye']
    lx, lz = E['look']
    for s in (-1, 1):
        ex, ez = s*0.17*hu, -0.04*hu
        c = face_pt(ex, ez, -0.01*hu)
        Rn = rot_to(c - head_c) if False else Rhm
        ellipsoid(acc['eye'], c, 0.055*hu, 0.04*hu, 0.075*hu*eo, seg=12, rings=8, R=Rhm)
        ellipsoid(acc['white'], face_pt(ex + 0.018*hu*lx - 0.016*hu, ez + 0.03*hu + 0.012*hu*lz, 0.025*hu), 0.016*hu, 0.01*hu, 0.016*hu, seg=8, rings=5, R=Rhm)
        # brows
        br = E['brow']*0.06*hu
        tl = E['tilt']*s*0.03*hu
        pts = [face_pt(ex + s*k*0.06*hu - 0.0, ez + 0.13*hu + br + (0.012*hu*(1-k*k)) + tl*k, 0.012*hu) for k in (-1.1, -0.5, 0.0, 0.5, 1.1)]
        curves.append(('brow', pts, 0.016*hu))
        # cheeks (a soft warm patch)
        ellipsoid(acc['cheek'], face_pt(s*0.24*hu, -0.17*hu, -0.012*hu), 0.07*hu, 0.03*hu, 0.045*hu, seg=10, rings=6, R=Rhm)
    # nose
    ellipsoid(acc['nose'], face_pt(0.0, -0.13*hu, 0.01*hu), 0.055*hu, 0.06*hu, 0.06*hu, seg=12, rings=8, R=Rhm)
    # mouth
    mz = -0.27*hu
    mk = E['mouth']
    if mk in ('smile', 'neutral', 'small'):
        wdt = dict(smile=0.13, neutral=0.09, small=0.06)[mk]*hu
        cv = dict(smile=0.045, neutral=0.008, small=0.012)[mk]*hu
        pts = [face_pt(x, mz + cv*(x/wdt)**2 - cv*0.3, 0.004*hu) for x in np.linspace(-wdt, wdt, 7)]
        curves.append(('mouth', pts, 0.017*hu))
    else:
        rx, rz = dict(open=(0.075, 0.045), o=(0.055, 0.07))[mk]
        ellipsoid(acc['mouth'], face_pt(0.0, mz-0.01*hu, -0.004*hu), rx*hu, 0.03*hu, rz*hu, seg=14, rings=8, R=Rhm)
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
    # hair styles: masses
    hs = spec['style']
    H_ = lambda x, y, z: head_c + Rhm @ np.array([x, y, z])   # noqa: E731
    if hs in ('bob', 'bun', 'ponytail', 'short', 'cropped', 'curly'):
        cap = dict(bob=1.07, bun=1.05, ponytail=1.05, short=1.06, cropped=1.035, curly=1.10)[hs]
        ellipsoid(acc['hair'], H_(0, 0.05*hu, 0.10*hu), hx*cap, hy*cap*1.02, hz*0.86*cap, seg=22, rings=12, R=Rhm)
    if hs == 'bob':
        for s in (-1, 1):
            ellipsoid(acc['hair'], H_(s*0.33*hu, 0.06*hu, -0.12*hu), 0.15*hu, 0.33*hu, 0.36*hu, seg=14, rings=10, R=Rhm)
        ellipsoid(acc['hair'], H_(0.06*hu, -0.30*hu, 0.30*hu), 0.36*hu, 0.12*hu, 0.13*hu, seg=14, rings=8, R=Rhm)   # fringe
    if hs == 'bun':
        ellipsoid(acc['hair'], H_(0, 0.30*hu, 0.42*hu), 0.20*hu, 0.20*hu, 0.20*hu, seg=14, rings=10, R=Rhm)
    if hs == 'ponytail':
        ellipsoid(acc['hair'], H_(0, 0.46*hu, 0.05*hu), 0.12*hu, 0.12*hu, 0.34*hu, seg=12, rings=8, R=Rhm @ np.array(Matrix.Rotation(0.5, 3, 'X')))
    if hs == 'short':
        ellipsoid(acc['hair'], H_(0.08*hu, -0.22*hu, 0.40*hu), 0.30*hu, 0.18*hu, 0.12*hu, seg=14, rings=8, R=Rhm)   # quiff
    if hs == 'curly':
        for i in range(11):
            a = i*2*math.pi/11
            ellipsoid(acc['hair'], H_(0.36*hu*math.cos(a), 0.05*hu+0.34*hu*math.sin(a), 0.28*hu + 0.06*hu*math.sin(3*a)), 0.13*hu, 0.13*hu, 0.13*hu, seg=10, rings=6, R=Rhm)
    if hs == 'receding':
        for s in (-1, 1):
            ellipsoid(acc['hair'], H_(s*0.33*hu, 0.12*hu, 0.02*hu), 0.13*hu, 0.28*hu, 0.22*hu, seg=12, rings=8, R=Rhm)
        ellipsoid(acc['hair'], H_(0, 0.30*hu, 0.05*hu), 0.32*hu, 0.14*hu, 0.25*hu, seg=14, rings=8, R=Rhm)

    # ---- arms (IK to the hand targets)
    ua, fa = 0.88*hu*(0.95 if kid else 1.0), 0.80*hu*(0.95 if kid else 1.0)
    for side, s in ((0, -1), (1, 1)):
        S = chest + np.array([s*sw*0.44, 0.0, -0.10*hu])
        T = np.array(P['hands'][side])*hu
        if seat is None:
            pass
        pole = S + np.array(P['hpole'][side])*hu
        Eb, T = ik2(S, T, ua, fa, pole)
        dirf = (T-Eb)/np.linalg.norm(T-Eb)
        cuff = Eb + dirf*fa*0.86
        root = S + np.array([-s*0.10*hu, 0, 0.02*hu])
        ellipsoid(acc['top'], S + np.array([-s*0.05*hu, 0, -0.02*hu]), 0.22*hu*bk, 0.21*hu*bk, 0.21*hu*bk, seg=12, rings=8)
        sweep(acc['top'], root, Eb, cuff, [(0, 0.23*hu*bk), (0.45, 0.185*hu*bk), (0.92, 0.155*hu*bk), (1.0, 0.165*hu*bk)], n=20, seg=14)
        lathe(acc['skin'], cuff - dirf*0.05*hu, T, [(0, 0.085*hu, 0.08*hu), (1, 0.075*hu, 0.07*hu)], seg=10)
        # hand: palm (mitten, slightly large) + thumb toward the body's midline-up
        hand_c = T + dirf*0.17*hu
        Rp = rot_to(dirf)
        ellipsoid(acc['skin'], hand_c, 0.15*hu, 0.085*hu, 0.23*hu, seg=14, rings=8, R=Rp)
        th = hand_c + Rp @ np.array([-s*0.12*hu, -0.03*hu, -0.04*hu])
        ellipsoid(acc['skin'], th, 0.05*hu, 0.05*hu, 0.12*hu, seg=10, rings=6, R=Rp @ np.array(Matrix.Rotation(s*0.5, 3, 'Y')))
        if side == 1:
            hand_r = (hand_c, Rp, dirf)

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
            sweep(acc['skin'], K + (K-F)*0.0 + np.array([0, 0, 0.02*hu]), (K+F)/2, F, [(0, 0.12*hu*bk), (1, 0.105*hu*bk)], n=8, seg=12)
            if seat:
                sweep(acc['bottom'], Hj + np.array([0, 0, 0.1*hu]), (Hj+K)/2, K, [(0, 0.30*hu*bk), (1, 0.24*hu*bk)], n=10, seg=14)
        else:
            sweep(acc['bottom'], Hj + np.array([0, 0, 0.12*hu]), K, F, [(0, 0.32*hu*bk), (0.5, 0.245*hu*bk), (0.95, 0.225*hu*bk), (1.0, 0.235*hu*bk)], n=22, seg=14)
        # shoe: rounded, pointing forward
        ellipsoid(acc['shoe'], F + np.array([0, -0.17*hu, -0.05*hu]), 0.17*hu, 0.34*hu, 0.12*hu, seg=14, rings=8)
    if spec['bottom_kind'] == 'skirt':
        if seat:
            lathe(acc['bottom'], pelvis + np.array([0, 0, 0.12*hu]), pelvis + np.array([0, -1.0*hu, 0.0]),
                  [(0, hw*0.5, hw*0.4), (1, hw*0.62, hw*0.3)], seg=16)
        else:
            lathe(acc['bottom'], pelvis + np.array([0, 0, 0.15*hu]), pelvis + np.array([0, 0, -1.05*hu]),
                  [(0, hw*0.52, hw*0.38), (0.6, hw*0.66, hw*0.48), (1.0, hw*0.74, hw*0.54)], seg=18)
    # seat proxy for seated poses (a stool/chair seat hint the sheet draws; rooms bring their own furniture)
    # ---- props
    pk = P.get('prop')
    if pk:
        hc, Rp, dirf = hand_r
        if pk == 'phone_ear':
            acc['prop'].box(hc + Rp @ np.array([0.03*hu, -0.05*hu, 0.05*hu]), (0.09*hu, 0.03*hu, 0.42*hu), R=Rp)
            acc['screen'].box(hc + Rp @ np.array([0.03*hu, -0.071*hu, 0.05*hu]), (0.07*hu, 0.005*hu, 0.36*hu), R=Rp)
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
            base = np.array([0, -1.95*hu, 2.55*hu])
            acc['prop'].box(base, (1.35*hu, 0.95*hu, 0.06*hu))
            Rq = rot_to((0, 0.30, 1.0))
            lid = base + np.array([0, -0.48*hu, 0.03*hu]) + Rq @ np.array([0, 0, 0.45*hu])
            acc['prop'].box(lid + np.array([0, -0.03*hu, 0]), (1.35*hu, 0.04*hu, 0.9*hu), R=Rq)
            acc['screen'].box(lid + Rq @ np.array([0, 0.03*hu, 0]), (1.22*hu, 0.005*hu, 0.80*hu), R=Rq)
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
        if k in ('skin', 'hair', 'top', 'bottom', 'shoe', 'nose'):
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
