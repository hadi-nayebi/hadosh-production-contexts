"""Style frame 7, film time 0:45.0 (C5, 13.5 m out from her block's top floor, 22 m up, 45 mm, level): a window-level
facade with a room answer (review-style-v1 section 4, SF7).

v3 (review-style-v2 SF7 1-4):
- the speech arcs leave through the window opening: from the phone toward the camera, offset toward the opening's open
  side, inside the opening's outline until they are 0.35 m outside the wall plane, then rising in front of the wall;
  each grows and fades in over 0.3 s; never drawn through the wall, the lintel or the ceiling;
- the rooms are lit: a warm lamp pool and a warm-to-dark vertical gradient light the desk, the lower walls, the floor
  and the people (0.18-0.20 measured over the lower opening), the lamp shade glows, warm light spills onto the reveals
  and sills; behind the window's text the back wall stays at 0.06; the facade one step down in dusk shade (0.07),
  with stone courses, joints and weathering at 3-4 % luminance;
- the answer sits 30 px right of v2 so no glyph's ring reaches the open casement leaf;
- the people come from the figure design sheet (sfpeople.py, figures/), her beside her laptop so she is seen.
Pass: 'an answer appearing in a lit window at dusk; next door someone speaking into a phone'.
"""
import sys
import os
import math
import time
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import sflib as L
from sflib import PAL, lin, hsh
import bpy

T = 45.0
TAG = 'sf7_0045'
ENV = os.environ
t0 = time.time()
sc = L.new_scene(TAG)
L.make_groups()
cam = L.camera_at(T, clip_start=0.3, clip_end=2.0e4)

import sfstage as S
import world as Wd
import sfpeople as P

XW = Wd.XW
BL = Wd.BLOCK
FL, SILL, HEAD, WW = BL['floor'], BL['sill'], BL['head'], BL['w']
STONE = '#544E49'          # v3: the block's east face one step down in dusk shade (luminance about 0.075 as lit; v2 #625C56)
ROOM_WALL = '#4E4038'      # the back wall behind each window's text zone (sets.ROOM_WALL, luminance 0.06)

L.world_gradient([(-10.0, '#6F6274'), (0.0, '#7A6C7C'), (20.0, '#6E6280')])


mat_lit = L.mat_prelit


def mat_stone(name, col, amb=0.92, sky_k=0.18, down_k=0.35):
    """v3: the stone face with its surface: horizontal courses every 0.42 m and staggered joints every 0.9 m as fine
    shade lines (3 % luminance), slow vertical weathering (2 %), pre-lit as mat_prelit (review-style-v2 SF7: the facade
    must not be a flat grey fill)"""
    m, b = L.new_material(name)
    geo = b.geo(); N = geo.outputs['Normal']; Pp = geo.outputs['Position']
    nx, ny, nz = b.sep(N); px, py, pz = b.sep(Pp)
    lt = b.add(amb, b.add(b.mul(sky_k, b.math('MAXIMUM', nz, 0.0)), b.mul(down_k, b.math('MINIMUM', nz, 0.0))))
    c = b.cscale(col, lt)
    zc = b.math('FRACT', b.math('DIVIDE', pz, 0.42))
    course = b.sub(1.0, b.mul(b.smooth(0.0, 0.035, zc), b.sub(1.0, b.smooth(0.965, 1.0, zc))))
    row = b.math('FLOOR', b.math('DIVIDE', pz, 0.42))
    yc = b.math('FRACT', b.math('DIVIDE', b.add(py, b.mul(0.45, b.math('MODULO', row, 2.0))), 0.9))
    joint = b.sub(1.0, b.mul(b.smooth(0.0, 0.02, yc), b.sub(1.0, b.smooth(0.98, 1.0, yc))))
    lines = b.math('MAXIMUM', course, b.mul(joint, 0.7))
    weather = b.noise(b.comb(b.mul(py, 1.0), b.mul(pz, 0.08), 0.0), 1.2, detail=3.0, rough=0.6)
    c = b.cscale(c, b.sub(1.0, b.add(b.mul(0.03, lines), b.mul(0.04, b.sub(weather, 0.5)))))
    b.out_emission(c)
    return m


def mat_room(name, col, lamp, floor_z, lamp_r=1.5, lamp_k=1.6, low=6.0, lamp_col='#E8B878'):
    """v3: a lit room's wall: warm and bright low down (the lamp on the desk lights the lower wall, the desk and the
    person: 0.18-0.35), dark at the height of the window's text (0.06 or less), a warm-to-dark vertical gradient"""
    m, b = L.new_material(name)
    Pp = b.geo().outputs['Position']
    pz = b.sep(Pp)[2]
    g = b.add(1.0, b.mul(low, b.sub(1.0, b.smooth(floor_z+0.45, floor_z+1.15, pz))))
    c = b.cscale(col, g)
    dl = b.vmath('DISTANCE', Pp, b.vec(lamp))
    pool = b.math('EXPONENT', b.mul(b.math('POWER', b.math('DIVIDE', dl, lamp_r), 2.0), -1.0))
    c = b.cadd(c, b.cscale(b.cmul(col, lamp_col), b.mul(lamp_k*2.2, pool)))
    b.out_emission(c)
    return m


def mat_reveal(name, col, x_in, x_out, warm='#8A6A4C'):
    """v3: a reveal or sill in the opening: the room's warm light spills onto its inner part"""
    m, b = L.new_material(name)
    geo = b.geo(); Pp = geo.outputs['Position']; N = geo.outputs['Normal']
    px = b.sep(Pp)[0]; nz = b.sep(N)[2]
    k = b.sub(1.0, b.smooth(x_in, x_out, px))
    c = b.mix(b.mul(k, 0.75), col, warm)
    c = b.cscale(c, b.add(0.92, b.mul(0.15, b.math('MAXIMUM', nz, 0.0))))
    b.out_emission(c)
    return m


def box(name, x0, x1, y0, y1, z0, z1, mat, c=0.04):
    v, walls, cham, roof = S.soft_block(x0, x1, y0, y1, z1, c=c, z0=z0)
    F = [list(f) for f in walls+cham]
    tri = [[16, 16+i, 16+i+1] for i in range(1, 7)]
    bot = [[0, 0+i+1, 0+i] for i in range(1, 7)]
    return L.mesh_obj(name, np.array(v), [np.array(F, np.int32), np.array(tri+bot, np.int32)], mat=mat)


def ellipsoid(name, c, r, mat, sub=3):
    import bmesh
    bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=sub, radius=1.0)
    V = np.array([v.co[:] for v in bm.verts])*np.array(r)+np.array(c); Fc = np.array([[v.index for v in f.verts] for f in bm.faces]); bm.free()
    return L.mesh_obj(name, V, Fc.astype(np.int32), mat=mat, smooth=True)


def capsule(name, a, b_, r, mat, n=10):
    """a limb: spheres along a segment (soft, rigid-part puppet)"""
    a, b_ = np.asarray(a, float), np.asarray(b_, float)
    k = max(2, int(np.linalg.norm(b_-a)/(0.6*r))+1)
    import bmesh
    bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=2, radius=1.0)
    p = np.array([v.co[:] for v in bm.verts]); pf = np.array([[v.index for v in f.verts] for f in bm.faces]); bm.free()
    V, F = [], []
    for i, u in enumerate(np.linspace(0, 1, k)):
        V.append(p*r+a+(b_-a)*u); F.append(pf+i*len(p))
    return L.mesh_obj(name, np.concatenate(V), np.concatenate(F).astype(np.int32), mat=mat, smooth=True)


# ---- the facade: stone in dusk shade, three window openings (her window, room 2, room 3), the floor below
LAMP = (XW-1.5, -0.8, FL+1.35)
m_stone = mat_stone('stone', STONE)
m_reveal = mat_reveal('reveal', L.mix_hex(STONE, '#000000', 0.16), XW-0.36, XW-0.02)
m_sill = mat_reveal('sill', STONE, XW-0.30, XW+0.05, warm='#9A7656')
ROOMS = [(0.0, 'her'), (4.5, 'phone'), (9.0, 'lease')]
yA, yB = -4.0, 13.0
zA, zB = FL-3.6, 26.0
# the wall as strips around the openings (quads), at x = XW
edges_y = sorted([yA, yB]+[y for (yc, _) in ROOMS for y in (yc-WW/2, yc+WW/2)])
V, F = [], []
def quad(y0, y1, z0, z1, x=XW):
    i = len(V); V.extend([(x, y0, z0), (x, y1, z0), (x, y1, z1), (x, y0, z1)]); F.append((i, i+1, i+2, i+3))
LOWS = [(-4.5, ''), (0.0, ''), (4.5, ''), (9.0, '')]
LW = WW-0.4                       # the floor below: narrower openings (sill 17.4, head 20.0)
lo_s, lo_h = SILL-3.3, HEAD-3.3
edges_y = sorted(set([yA, yB]+[y for (yc, _) in ROOMS for y in (yc-WW/2, yc+WW/2)]+[y for (yc, _) in LOWS for y in (yc-LW/2, yc+LW/2)]))
for (y0, y1) in zip(edges_y[:-1], edges_y[1:]):
    ym = (y0+y1)/2
    is_win = any(abs(ym-yc) < WW/2-1e-3 for (yc, _) in ROOMS)
    is_low = any(abs(ym-yc) < LW/2-1e-3 for (yc, _) in LOWS)
    zs = [zA]+([lo_s, lo_h] if is_low else [])+([SILL, HEAD] if is_win else [])+[zB]
    for k in range(0, len(zs)-1, 2):
        quad(y0, y1, zs[k], zs[k+1])
L.mesh_obj('facade', np.array(V), np.array(F, np.int32), mat=m_stone)
# string courses (floor lines) and the cornice: soft projecting bands that catch the sky
for zc in (FL-0.12, ):
    box('course_%d' % int(zc*10), XW-0.05, XW+0.07, yA, yB, zc-0.1, zc+0.12, m_stone, c=0.03)
box('cornice', XW-0.05, XW+0.22, yA, yB, 25.05, 25.5, m_stone, c=0.06)
# the floor below: its windows' heads at the frame foot (dark, a few lit), recessed
for (yc, _) in LOWS:
    lit = hsh(int(yc*10)+7, 3, 701) < 0.45
    m_low = mat_lit('low_%d' % int(yc*10), '#6A5848' if lit else '#45403F', amb=1.0, sky_k=0.0, down_k=0.0, noise=0.0)
    box('low_win_%d' % int(yc*10), XW-0.36, XW-0.32, yc-LW/2, yc+LW/2, lo_s, lo_h, m_low, c=0.0)
    for (a_, b_) in ((yc-LW/2-0.01, yc-LW/2), (yc+LW/2, yc+LW/2+0.01)):
        box('low_rev_%d_%d' % (int(yc*10), int(a_*100)), XW-0.34, XW+0.002, a_, b_, lo_s, lo_h, m_reveal, c=0.0)
    box('low_rev_t_%d' % int(yc*10), XW-0.34, XW+0.002, yc-LW/2, yc+LW/2, lo_h-0.01, lo_h, m_reveal, c=0.0)
    box('low_sill_%d' % int(yc*10), XW-0.34, XW+0.09, yc-LW/2-0.07, yc+LW/2+0.07, lo_s-0.07, lo_s, m_stone, c=0.03)

for (yc, who) in ROOMS:
    y0, y1 = yc-WW/2, yc+WW/2
    rv = 0.35
    # the reveal (rounded edges), the sill (projecting, catching the sky), the lintel
    box('rev_l_%d' % int(yc), XW-rv, XW+0.002, y0-0.02, y0+0.0, SILL, HEAD, m_reveal, c=0.0)
    box('rev_r_%d' % int(yc), XW-rv, XW+0.002, y1, y1+0.02, SILL, HEAD, m_reveal, c=0.0)
    box('rev_t_%d' % int(yc), XW-rv, XW+0.002, y0, y1, HEAD-0.02, HEAD, m_reveal, c=0.0)
    box('sill_%d' % int(yc), XW-rv, XW+0.10, y0-0.08, y1+0.08, SILL-0.07, SILL, m_sill, c=0.035)
    # a soft stone surround (architrave): 0.14 m wide, 0.04 m proud, rounded, catching the sky on its top
    for (a_, b_, c0, c1) in ((y0-0.14, y0, SILL, HEAD+0.14), (y1, y1+0.14, SILL, HEAD+0.14), (y0-0.14, y1+0.14, HEAD, HEAD+0.14)):
        box('arch_%d_%d_%d' % (int(yc), int(a_*100), int(c0*10)), XW, XW+0.04, a_, b_, c0, c1, m_stone, c=0.025)
    # the room: back wall, side walls, floor, ceiling; warm and dim (luminance 0.12 or less behind the text)
    xb = XW-4.5
    lamp = (XW-1.55, yc-0.85, FL+1.05) if who == 'her' else (XW-2.4, yc+0.9, FL+1.0)
    m_wall = mat_room('wall_%d' % int(yc), ROOM_WALL, lamp, FL)
    m_floor = mat_lit('floor_%d' % int(yc), '#5A4838', lamp=lamp, lamp_r=2.0, lamp_k=1.6, amb=1.5)
    L.mesh_obj('back_%d' % int(yc), np.array([(xb, y0-1.5, FL), (xb, y1+1.5, FL), (xb, y1+1.5, FL+3.5), (xb, y0-1.5, FL+3.5)]),
               np.array([[0, 1, 2, 3]], np.int32), mat=m_wall)
    L.mesh_obj('side_%d' % int(yc), np.array([(xb, y0-1.5, FL), (XW-rv, y0-1.5, FL), (XW-rv, y0-1.5, FL+3.5), (xb, y0-1.5, FL+3.5),
                                              (xb, y1+1.5, FL), (XW-rv, y1+1.5, FL), (XW-rv, y1+1.5, FL+3.5), (xb, y1+1.5, FL+3.5)]),
               np.array([[0, 1, 2, 3], [4, 7, 6, 5]], np.int32), mat=m_wall)
    L.mesh_obj('floor_%d' % int(yc), np.array([(xb, y0-1.5, FL), (XW, y0-1.5, FL), (XW, y1+1.5, FL), (xb, y1+1.5, FL)]),
               np.array([[0, 1, 2, 3]], np.int32), mat=m_floor)
    L.mesh_obj('ceil_%d' % int(yc), np.array([(xb, y0-1.5, FL+3.45), (XW, y0-1.5, FL+3.45), (XW, y1+1.5, FL+3.45), (xb, y1+1.5, FL+3.45)]),
               np.array([[0, 3, 2, 1]], np.int32), mat=mat_lit('ceil_%d' % int(yc), '#6A5444', lamp=lamp, lamp_r=2.2, lamp_k=0.9, amb=1.0))
    # a picture on the back wall, a shelf: quiet interior detail
    if who != 'her':           # (never behind a window's text)
        box('pic_%d' % int(yc), xb+0.01, xb+0.04, yc-1.5, yc-0.9, FL+1.6, FL+2.2, mat_lit('pic_%d' % int(yc), '#5C625E', amb=0.95), c=0.0)
    # the casement leaves opened inward against the jambs
    m_leaf = mat_lit('leaf_%d' % int(yc), '#5D5852', amb=0.95, sky_k=0.1)
    for (yy, sg) in ((y0, 1), (y1, -1)):
        box('leaf_%d_%d' % (int(yc), sg), XW-rv-1.3, XW-rv, yy+sg*0.03-0.02, yy+sg*0.03+0.02, SILL+0.03, HEAD-0.03, m_leaf, c=0.0)
    # the desk
    deskz = FL+0.75
    wx = XW-1.6
    m_desk = mat_lit('desk_%d' % int(yc), PAL['desk'], lamp=lamp, lamp_r=1.4, lamp_k=1.8, amb=1.1)
    box('desk_%d' % int(yc), wx-0.35, wx+0.35, yc-1.1, yc+1.2, deskz-0.05, deskz, m_desk, c=0.015)
    for ly in (yc-1.05, yc+1.12):
        box('leg_%d_%d' % (int(yc), int(ly*10)), wx-0.3, wx-0.25, ly, ly+0.05, FL, deskz-0.05, m_desk, c=0.0)
    if who == 'her':
        # v3: the woman at her laptop from the figure design sheet (sfpeople), seated facing the window
        pm = P.materials('her', lamp=lamp, lamp_k=1.3, amb=1.0, tag='her')
        P.person('her', 'typing', pm, origin=(wx-0.80, yc+0.98, FL), yaw_deg=-28.0, tag='her')
        box('chair_h', wx-1.02, wx-0.60, yc+0.78, yc+1.18, FL, FL+0.47, mat_lit('chair_h', '#4A3A30', lamp=lamp, lamp_k=0.6, amb=0.9), c=0.02)
        m_lap = mat_lit('laptop', '#34343A', amb=0.9)
        box('laptop_base', wx-0.25, wx+0.05, yc+0.07, yc+0.62, deskz, deskz+0.02, m_lap, c=0.0)
        box('laptop_lid', wx-0.27, wx-0.25, yc+0.07, yc+0.62, deskz+0.02, deskz+0.30, m_lap, c=0.0)
        box('laptop_screen', wx-0.245, wx-0.24, yc+0.10, yc+0.59, deskz+0.04, deskz+0.28, mat_lit('screen', '#6E7C88', amb=1.0, sky_k=0, down_k=0, noise=0), c=0.0)
        m_lampc = mat_lit('lamp_body', '#5A4A3C', lamp=lamp, lamp_k=0.8, amb=0.9)
        capsule('lamp_stem', (wx+0.05, yc-0.85, deskz), (wx+0.05, yc-0.85, deskz+0.40), 0.012, m_lampc)
        ellipsoid('lamp_base', (wx+0.05, yc-0.85, deskz+0.01), (0.07, 0.07, 0.015), m_lampc, sub=2)
        # the shade: a truncated cone, glowing (the room's light source)
        m_shade = L.mat_emit('lamp_shade', '#F4D8A8')
        a_ = np.linspace(0, 2*math.pi, 24, endpoint=False)
        Vs = [(wx+0.05+0.07*math.cos(t), yc-0.85+0.07*math.sin(t), deskz+0.50) for t in a_]+[(wx+0.05+0.13*math.cos(t), yc-0.85+0.13*math.sin(t), deskz+0.36) for t in a_]
        Fs = [(i, (i+1) % 24, 24+(i+1) % 24, 24+i) for i in range(24)]
        L.mesh_obj('lamp_shade', np.array(Vs), np.array(Fs, np.int32), mat=m_shade)
        m_pot = mat_lit('pot', '#8A5E45', lamp=lamp, lamp_k=0.5, amb=0.9); m_plant = mat_lit('plant', '#5F7052', lamp=lamp, lamp_k=0.4, amb=0.9, sky_k=0.15)
        box('pot', XW-0.28, XW-0.1, y0+0.3, y0+0.5, SILL, SILL+0.17, m_pot, c=0.02)
        for k in range(9):                                   # long leaves fanning out of the pot (never stacked tiles)
            ang = -1.1+2.2*k/8
            tip = np.array([XW-0.19+0.05*math.sin(1.3*k), y0+0.4+0.30*math.sin(ang), SILL+0.17+0.30*math.cos(ang)*(0.8+0.25*math.sin(2.1*k))])
            capsule('leaf_p%d' % k, np.array([XW-0.19, y0+0.4, SILL+0.16]), tip, 0.022, m_plant, n=8)
    elif who == 'phone':
        pm = P.materials('phone', lamp=lamp, lamp_k=1.3, amb=1.0, tag='ph')
        _, Jp = P.person('phone', 'phone_ear', pm, origin=(wx-0.9, yc+0.1, FL), tag='ph')
        wr = Jp['wr_r']+np.array([wx-0.9, yc+0.1, FL])
        PHONE2 = wr.copy()
        box('phone', wr[0]-0.015, wr[0]+0.015, wr[1]-0.03, wr[1]+0.03, wr[2]-0.02, wr[2]+0.13, mat_lit('phone', '#2E2E34', amb=0.9), c=0.0)
        box('chair_p', wx-1.12, wx-0.70, yc-0.1, yc+0.3, FL, FL+0.47, mat_lit('chair_p', '#4A3A30', lamp=lamp, lamp_k=0.6, amb=0.9), c=0.02)
    elif who == 'lease':
        pm = P.materials('lease', lamp=lamp, lamp_k=1.3, amb=1.0, tag='ls')
        P.person('lease', 'reading', pm, origin=(wx-0.95, yc-0.3, FL), tag='ls')
        box('monitor', wx-0.2, wx-0.17, yc-0.9, yc+0.3, deskz+0.08, deskz+0.85, mat_lit('monitor', '#4A4F55', amb=0.95), c=0.0)

# ---- her answer: "Quay Diner" / "400 m" in light cream, centred in her window opening at em 68 px
yc = 0.0
dist = float(np.linalg.norm(np.array([XW, yc, 22.0])-cam.pos))
em_m = 68.0*dist/cam.fpx
m_txt = L.mat_text('answer_text', PAL['cream_light'])
U = np.array([0.0, 1.0, 0.0]); Vv = np.array([0.0, 0.0, 1.0])
zc = (SILL+HEAD)/2+0.02
lh = 1.28*em_m
ysh = 30.0*dist/cam.fpx                               # v3: 30 px right, so no glyph's ring reaches the open casement leaf
t1 = L.text_obj('answer_l1', 'Quay Diner', 'lora', em_m, (XW-0.05, yc+ysh, zc+lh/2), U, Vv, m_txt)
t2 = L.text_obj('answer_l2', '400 m', 'lora', em_m, (XW-0.05, yc+ysh, zc-lh/2), U, Vv, m_txt)

# ---- room 2's voice (v3, review-style-v2 SF7 1): three soft cream speech arcs (about 100 deg), one leaving her phone
#      every 0.25 s from 0:44.45. Each grows in from 0.5 of its size and fades in over 0.3 s (nothing pops); for its first
#      0.4 s it travels from the phone toward the camera and a little up, offset 0.45 m toward the opening's open side (so
#      it never sits on her head), and stays inside the opening's outline until it is 0.35 m outside the wall plane
#      (plan: first ring out of the opening 0:44.85); then it rises at 3.5 m/s toward the roof and her thread, in front
#      of the wall. None is ever drawn through the wall, the lintel or the ceiling.
m_ring = L.new_material('ring'); mr_, b_ = m_ring
b_.out_emission(PAL['cream'], alpha=b_.attr('ra').outputs['Fac'])
yc2 = 4.5
EXIT = np.array([XW+0.35, PHONE2[1]-0.45, SILL+0.62*(HEAD-SILL)])


def ease(u):
    u = min(max(u, 0.0), 1.0)
    return u*u*(3-2*u)


rings = []
ring_info = []
for k in range(3):
    age = T-(44.45+0.25*k)
    if age < 0:
        continue
    if age <= 0.4:
        st0 = PHONE2+np.array([0.15, -0.20, 0.05])
        c_ = st0+(EXIT-st0)*ease(age/0.4)
    else:
        c_ = EXIT+np.array([0.8*(age-0.4), 0.0, 3.5*(age-0.4)])
    if c_[2] > 25.4:
        continue
    grow = 0.5+0.5*ease(age/0.3)
    alpha = ease(age/0.3)
    d_ = float(np.linalg.norm(c_-cam.pos))
    r_ = 0.5*53.0*d_/cam.fpx*grow
    w_ = 5.0*d_/cam.fpx
    a = np.radians(np.linspace(40.0, 140.0, 24))
    pts = np.stack([np.full_like(a, c_[0]), c_[1]+r_*np.cos(a), c_[2]+r_*np.sin(a)-0.6*r_], 1)
    ob = L.stroke_obj('ring_%d' % k, pts, w_, mr_, flat_n=(1.0, 0.0, 0.0))
    me = ob.data
    at = me.attributes.new('ra', 'FLOAT', 'POINT'); at.data.foreach_set('value', np.full(len(me.vertices), alpha, np.float32))
    rings.append(ob)
    px_, py_, _ = cam.px(pts)
    ring_info.append(dict(age=round(age, 2), alpha=round(alpha, 2), x_out_of_wall_m=round(float(c_[0]-XW), 2),
                          top_px=round(float(py_.min()), 1), head_px=round(float(cam.px(np.array([XW, c_[1], HEAD]))[1]), 1)))

t_build = time.time()-t0
if ENV.get('SF_TEST'):
    sc.render.resolution_percentage = int(ENV.get('SF_PCT', '50'))
    sc.cycles.samples = 8
    sc.render.filepath = '/tmp/sf/test7_'+ENV['SF_TEST']+'.png'
    bpy.ops.render.render(write_still=True)
    raise SystemExit
frame = f'{L.OUT}/frames/{TAG}.png'
times = L.render_timed(frame, warm=True)
L.render_mask(f'{L.OUT}/frames/masks/{TAG}_answer.png', [t1, t2])
L.render_mask(f'{L.OUT}/frames/masks/{TAG}_l1.png', [t1])
size = L.save_blend(f'{L.OUT}/{TAG}.blend')
info = dict(tag=TAG, t=T, build_s=round(t_build, 1), render=times, blend_mb=round(size, 1), answer_em_m=round(em_m, 4),
            answer_em_px_planned=68.0, rings=ring_info, camera=dict(pos=cam.pos.tolist(), pitch=cam.pitch, yaw=cam.yaw, focal=cam.focal))
L.log_json(f'{L.OUT}/frames/{TAG}.json', info)
print(info)
