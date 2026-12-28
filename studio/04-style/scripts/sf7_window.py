"""Style frame 7, film time 0:45.0 (C5, 13.5 m out from her block's top floor, 22 m up, 45 mm, level): a window-level
facade with a room answer (review-style-v1 section 4, SF7).

Locks: the near city at its closest, its soft edges (rounded reveals, sills and string courses, the facade a quiet dark
dusk stone, never a grid of holes or a sea of windows); the window text measured: her answer "Quay Diner" / "400 m"
formed in her window opening in light cream #FCF3E0 (em 68 px, 4.5:1 or better against the ring, the room behind
held at luminance 0.12 or less, no halo, no patch); room 2's woman speaking into her phone, her voice leaving as soft
cream speech arcs (about 100 deg each, never the wifi icon's nested quarter circles), rising out of the window toward
the roof; room 3's edge at the frame's right. Pass: 'an answer appearing in a window at dusk'.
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

XW = Wd.XW
BL = Wd.BLOCK
FL, SILL, HEAD, WW = BL['floor'], BL['sill'], BL['head'], BL['w']
STONE = '#625C56'          # the block's east face in dusk shade (sets.SHADE_STONE, luminance 0.11)
ROOM_WALL = '#4E4038'      # the back wall behind each window's text zone (sets.ROOM_WALL, luminance 0.06)

L.world_gradient([(-10.0, '#6F6274'), (0.0, '#7A6C7C'), (20.0, '#6E6280')])


mat_lit = L.mat_prelit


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
m_stone = mat_lit('stone', STONE, amb=0.92, sky_k=0.18, down_k=0.35, noise=0.05)
m_reveal = mat_lit('reveal', L.mix_hex(STONE, '#000000', 0.16), amb=0.9, sky_k=0.2, down_k=0.3)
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
    box('sill_%d' % int(yc), XW-rv, XW+0.10, y0-0.08, y1+0.08, SILL-0.07, SILL, m_stone, c=0.035)
    # a soft stone surround (architrave): 0.14 m wide, 0.04 m proud, rounded, catching the sky on its top
    for (a_, b_, c0, c1) in ((y0-0.14, y0, SILL, HEAD+0.14), (y1, y1+0.14, SILL, HEAD+0.14), (y0-0.14, y1+0.14, HEAD, HEAD+0.14)):
        box('arch_%d_%d_%d' % (int(yc), int(a_*100), int(c0*10)), XW, XW+0.04, a_, b_, c0, c1, m_stone, c=0.025)
    # the room: back wall, side walls, floor, ceiling; warm and dim (luminance 0.12 or less behind the text)
    xb = XW-4.5
    lamp = (XW-1.5, yc-0.8, FL+1.35) if who == 'her' else (XW-2.2, yc+0.9, FL+1.5)
    m_wall = mat_lit('wall_%d' % int(yc), ROOM_WALL, lamp=lamp, lamp_r=1.3, lamp_k=0.55, amb=0.95, sky_k=0.0, down_k=0.0)
    m_floor = mat_lit('floor_%d' % int(yc), '#3E332D', lamp=lamp, lamp_r=1.5, lamp_k=0.6, amb=0.9)
    L.mesh_obj('back_%d' % int(yc), np.array([(xb, y0-1.5, FL), (xb, y1+1.5, FL), (xb, y1+1.5, FL+3.5), (xb, y0-1.5, FL+3.5)]),
               np.array([[0, 1, 2, 3]], np.int32), mat=m_wall)
    L.mesh_obj('side_%d' % int(yc), np.array([(xb, y0-1.5, FL), (XW-rv, y0-1.5, FL), (XW-rv, y0-1.5, FL+3.5), (xb, y0-1.5, FL+3.5),
                                              (xb, y1+1.5, FL), (XW-rv, y1+1.5, FL), (XW-rv, y1+1.5, FL+3.5), (xb, y1+1.5, FL+3.5)]),
               np.array([[0, 1, 2, 3], [4, 7, 6, 5]], np.int32), mat=m_wall)
    L.mesh_obj('floor_%d' % int(yc), np.array([(xb, y0-1.5, FL), (XW, y0-1.5, FL), (XW, y1+1.5, FL), (xb, y1+1.5, FL)]),
               np.array([[0, 1, 2, 3]], np.int32), mat=m_floor)
    L.mesh_obj('ceil_%d' % int(yc), np.array([(xb, y0-1.5, FL+3.45), (XW, y0-1.5, FL+3.45), (XW, y1+1.5, FL+3.45), (xb, y1+1.5, FL+3.45)]),
               np.array([[0, 3, 2, 1]], np.int32), mat=mat_lit('ceil_%d' % int(yc), '#463A33', lamp=lamp, lamp_r=1.4, lamp_k=0.4, amb=0.9))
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
    m_desk = mat_lit('desk_%d' % int(yc), PAL['desk'], lamp=lamp, lamp_r=1.0, lamp_k=0.6, amb=0.85)
    box('desk_%d' % int(yc), wx-0.35, wx+0.35, yc-1.1, yc+1.2, deskz-0.05, deskz, m_desk, c=0.015)
    for ly in (yc-1.05, yc+1.12):
        box('leg_%d_%d' % (int(yc), int(ly*10)), wx-0.3, wx-0.25, ly, ly+0.05, FL, deskz-0.05, m_desk, c=0.0)
    if who == 'her':
        # the woman at her laptop (seated, facing the window), the laptop, the lamp, the plant on the sill
        skin = mat_lit('skin_h', '#B58D72', lamp=lamp, lamp_r=1.0, lamp_k=0.25, amb=0.78)
        shirt = mat_lit('shirt_h', '#7C8A70', lamp=lamp, lamp_r=1.0, lamp_k=0.3, amb=0.8)
        hair = mat_lit('hair_h', '#3A2C26', amb=0.85)
        px_, py_ = wx-0.85, yc+0.35
        ellipsoid('her_torso', (px_, py_, FL+0.95), (0.16, 0.21, 0.30), shirt)
        ellipsoid('her_head', (px_+0.02, py_, FL+1.38), (0.105, 0.095, 0.125), skin)
        ellipsoid('her_hair', (px_-0.03, py_, FL+1.42), (0.10, 0.105, 0.115), hair)
        for sgn in (-1, 1):
            capsule('her_arm_%d' % sgn, (px_+0.02, py_+sgn*0.19, FL+1.12), (px_+0.42, py_+sgn*0.14, FL+0.82), 0.045, shirt)
        m_lap = mat_lit('laptop', '#34343A', amb=0.9)
        box('laptop_base', wx-0.25, wx+0.05, yc+0.07, yc+0.62, deskz, deskz+0.02, m_lap, c=0.0)
        box('laptop_lid', wx-0.27, wx-0.25, yc+0.07, yc+0.62, deskz+0.02, deskz+0.30, m_lap, c=0.0)
        box('laptop_screen', wx-0.245, wx-0.24, yc+0.10, yc+0.59, deskz+0.04, deskz+0.28, mat_lit('screen', '#6E7C88', amb=1.0, sky_k=0, down_k=0, noise=0), c=0.0)
        m_lampc = mat_lit('lamp_body', PAL['lamp'], amb=0.9)
        capsule('lamp_stem', (wx+0.05, yc-0.85, deskz), (wx+0.05, yc-0.85, deskz+0.42), 0.012, m_lampc)
        m_shade = mat_lit('lamp_shade', '#E8C48A', amb=1.15, sky_k=0, down_k=0, noise=0)
        ellipsoid('lamp_shade', (wx+0.05, yc-0.85, deskz+0.47), (0.12, 0.12, 0.07), m_shade, sub=2)
        m_pot = mat_lit('pot', '#8A5E45', amb=0.9); m_plant = mat_lit('plant', '#5F7052', amb=0.9, sky_k=0.15)
        box('pot', XW-0.28, XW-0.1, y0+0.3, y0+0.5, SILL, SILL+0.17, m_pot, c=0.02)
        for k in range(7):
            ellipsoid('leaf_p%d' % k, (XW-0.19+0.06*math.cos(k), y0+0.4+0.12*math.sin(2.3*k), SILL+0.28+0.06*math.sin(1.7*k)),
                      (0.07, 0.09, 0.06), m_plant, sub=1)
    elif who == 'phone':
        skin = mat_lit('skin_p', '#A87E66', lamp=lamp, lamp_r=1.0, lamp_k=0.25, amb=0.8)
        shirt = mat_lit('shirt_p', '#9B6E62', lamp=lamp, lamp_r=1.0, lamp_k=0.3, amb=0.8)
        hair = mat_lit('hair_p', '#2A2220', amb=0.85)
        px_, py_ = wx-0.9, yc+0.1
        ellipsoid('p_torso', (px_, py_, FL+0.95), (0.16, 0.21, 0.30), shirt)
        ellipsoid('p_head', (px_+0.02, py_, FL+1.38), (0.105, 0.095, 0.125), skin)
        ellipsoid('p_hair', (px_-0.02, py_+0.01, FL+1.43), (0.11, 0.11, 0.12), hair)
        capsule('p_arm_up', (px_+0.02, py_+0.19, FL+1.12), (px_+0.12, py_+0.2, FL+1.0), 0.045, shirt)
        capsule('p_arm_fore', (px_+0.12, py_+0.2, FL+1.0), (px_+0.06, py_+0.13, FL+1.36), 0.04, shirt)
        box('phone', px_+0.03, px_+0.06, py_+0.08, py_+0.12, FL+1.3, FL+1.44, mat_lit('phone', '#2E2E34', amb=0.9), c=0.0)
        capsule('p_arm_l', (px_+0.02, py_-0.19, FL+1.12), (px_+0.4, py_-0.15, FL+0.82), 0.045, shirt)
    elif who == 'lease':
        box('monitor', wx-0.2, wx-0.17, yc-0.9, yc+0.3, deskz+0.08, deskz+0.85, mat_lit('monitor', '#4A4F55', amb=0.95), c=0.0)

# ---- her answer: "Quay Diner" / "400 m" in light cream, centred in her window opening at em 68 px
yc = 0.0
dist = float(np.linalg.norm(np.array([XW, yc, 22.0])-cam.pos))
em_m = 68.0*dist/cam.fpx
m_txt = L.mat_text('answer_text', PAL['cream_light'])
U = np.array([0.0, 1.0, 0.0]); Vv = np.array([0.0, 0.0, 1.0])
zc = (SILL+HEAD)/2+0.02
lh = 1.28*em_m
t1 = L.text_obj('answer_l1', 'Quay Diner', 'lora', em_m, (XW-0.05, yc, zc+lh/2), U, Vv, m_txt)
t2 = L.text_obj('answer_l2', '400 m', 'lora', em_m, (XW-0.05, yc, zc-lh/2), U, Vv, m_txt)

# ---- room 2's voice: three soft cream speech arcs (about 100 deg), one leaving every 0.25 s from 0:44.45, rising 3.5 m/s
m_ring = L.mat_emit('ring', PAL['cream'])
yc2 = 4.5
phone = np.array([XW-2.5+0.05, yc2+0.2, FL+1.4])
rings = []
for k in range(3):
    age = T-(44.45+0.25*k)
    if age < 0:
        continue
    up = 3.5*age
    c_ = phone+np.array([min(1.0, up/1.5)*2.6, 0.0, up])           # rises out of the window toward the roof
    if c_[2] > 25.4:
        continue
    d_ = float(np.linalg.norm(c_-cam.pos))
    r_ = 0.5*53.0*d_/cam.fpx
    w_ = 5.0*d_/cam.fpx                                              # a 5 px stroke (secondary stroke minimum 4 px)
    a = np.radians(np.linspace(40.0, 140.0, 24))
    pts = np.stack([np.full_like(a, c_[0]), c_[1]+r_*np.cos(a), c_[2]+r_*np.sin(a)-0.6*r_], 1)
    rings.append(L.stroke_obj('ring_%d' % k, pts, w_, m_ring, flat_n=(1.0, 0.0, 0.0)))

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
            answer_em_px_planned=68.0, rings=len(rings), camera=dict(pos=cam.pos.tolist(), pitch=cam.pitch, yaw=cam.yaw, focal=cam.focal))
L.log_json(f'{L.OUT}/frames/{TAG}.json', info)
print(info)
