"""Style frame 5, film time 1:50.6 (C11, inside the 2017 office, 5.5 m from the whiteboard, 65 mm, pitch -3): attention
on the board (key frame K11 plus 0.2 s: "cup" has landed in the callout).

Locks: the interior look (a real room at dusk: plaster, wood, a whiteboard in its frame and tray, the reading table),
the marker treatment (ink #3A2E26, handwriting at em 0.11 m = 69 px), the honey grammar on the board (the arcs #B9772A,
the words they left and "cup" in deep honey #6A481B), the ghosting of erased writing (6-10 % luminance texture, never
scratches over the drawing), the two stacks and the motif. Board state from timeline.board_stage(110.6).
"""
import sys
import os
import math
import time
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import sflib as L
from sflib import PAL, lin
import bpy

T = 110.6
TAG = 'sf5_0150'
ENV = os.environ
t0 = time.time()
sc = L.new_scene(TAG)
L.make_groups()
cam = L.camera_at(T, clip_start=0.05, clip_end=200.0, dof=(5.47, 5.6))

import world as Wd
import sets as St
import timeline as Tl
from boardkit import F as BF

O = Wd.OFFICE
xi, xw, ys, yn, fl = O['xi'], O['xw'], O['ys'], O['yn'], O['floor']
ceil = fl+3.2
BX = xw+0.035                       # the board's writing plane
NRM = (1.0, 0.0, 0.0)               # the board faces east, toward the camera
PX = (BX-cam.pos[0])*-1.0/cam.fpx   # metres per pixel at the board (about 1.58 mm)
px = lambda w: w*abs(BX-cam.pos[0])/cam.fpx
stage = Tl.board_stage(T)

L.world_gradient([(-10.0, '#4A4248'), (0.0, '#8E7E86'), (30.0, '#6E6A86')])


# ---- the room: pre-lit plaster, wood and the board (the lamp and the dusk windows are behind the camera, east)
def lit_mat(name, base, grad=(1.0, 1.0), axis='z', lo=None, hi=None, noise=0.04, nscale=8.0, grain=None):
    m, b = L.new_material(name)
    geo = b.geo()
    P = geo.outputs['Position']
    x, y, z = b.sep(P)
    a = {'x': x, 'y': y, 'z': z}[axis]
    f = b.maprange(a, lo, hi, grad[0], grad[1]) if lo is not None else 1.0
    n = b.noise(P, nscale, detail=3.0)
    c = b.cscale(base, b.mul(f, b.add(1.0-noise, b.mul(2*noise, n))))
    if grain is not None:                     # wood: planks along x with a fine grain
        g1 = b.noise(b.comb(b.mul(x, 0.6), b.mul(y, 18.0), 0.0), 1.0, detail=4.0)
        pl = b.math('FRACT', b.mul(y, 1.0/0.18))
        seam = b.sub(1.0, b.mul(b.smooth(0.0, 0.03, pl), b.sub(1.0, b.smooth(0.97, 1.0, pl))))
        c = b.cscale(c, b.mul(b.add(0.88, b.mul(0.24, g1)), b.sub(1.0, b.mul(0.25, seam))))
    b.out_emission(c)
    return m


m_wall = lit_mat('wall_west', PAL['wall'], grad=(1.02, 0.86), axis='y', lo=80.0, hi=84.0, noise=0.03, nscale=6.0)
m_walln = lit_mat('wall_north', L.mix_hex(PAL['wall'], '#000000', 0.10), grad=(0.80, 0.95), axis='x', lo=-708.3, hi=-702.0, noise=0.03)
m_ceil = lit_mat('ceiling', '#9A9084', grad=(0.9, 0.75), axis='x', lo=-700.3, hi=-708.3)
m_floor = lit_mat('floor', PAL['floor'], grad=(1.0, 0.8), axis='x', lo=-700.3, hi=-708.3, grain=True)


def quad(name, pts, mat):
    return L.mesh_obj(name, np.array(pts), np.array([[0, 1, 2, 3]], np.int32), mat=mat)


quad('floor', [(xw, ys, fl), (xi, ys, fl), (xi, yn, fl), (xw, yn, fl)], m_floor)
quad('ceiling', [(xw, ys, ceil), (xw, yn, ceil), (xi, yn, ceil), (xi, ys, ceil)], m_ceil)
quad('wall_west', [(xw, ys, fl), (xw, yn, fl), (xw, yn, ceil), (xw, ys, ceil)], m_wall)
quad('wall_north', [(xw, yn, fl), (xi, yn, fl), (xi, yn, ceil), (xw, yn, ceil)], m_walln)
quad('wall_south', [(xw, ys, fl), (xi, ys, fl), (xi, ys, ceil), (xw, ys, ceil)], m_walln)
# skirting along the walls (a darker band: where wall meets floor)
m_sk = lit_mat('skirting', '#7A6E62', noise=0.02)
quad('skirt_w', [(xw+0.012, ys, fl), (xw+0.012, yn, fl), (xw+0.012, yn, fl+0.12), (xw+0.012, ys, fl+0.12)], m_sk)
quad('skirt_n', [(xw, yn-0.012, fl), (xi, yn-0.012, fl), (xi, yn-0.012, fl+0.12), (xw, yn-0.012, fl+0.12)], m_sk)

# the whiteboard: white enamel, its own soft falloff (brighter where the lamp reaches, south-east), the aluminium frame
m_board, b = L.new_material('whiteboard')
geo = b.geo()
x_, y_, z_ = b.sep(geo.outputs['Position'])
fall = b.maprange(b.math('SQRT', b.add(b.math('POWER', b.sub(y_, 80.6), 2.0), b.math('POWER', b.sub(z_, 8.0), 2.0))), 0.0, 4.5, 1.0, 0.93)
n = b.noise(geo.outputs['Position'], 14.0, detail=2.0)
warm = b.maprange(y_, 81.0, 84.0, 1.0, 0.0)
bc = b.mix(b.mul(warm, 0.35), PAL['board'], '#F5ECDD')          # the lamp's warmth from the south-east, fading north
b.out_emission(b.cscale(bc, b.mul(fall, b.add(0.99, b.mul(0.02, n)))))
y0b, y1b, z0b, z1b = ys+0.1, ys+4.9, fl+0.55, fl+2.0
quad('whiteboard', [(BX-0.005, y0b, z0b), (BX-0.005, y1b, z0b), (BX-0.005, y1b, z1b), (BX-0.005, y0b, z1b)], m_board)
m_al = lit_mat('board_frame', PAL['board_frame'], grad=(1.05, 0.9), axis='z', lo=fl+0.5, hi=fl+2.05, noise=0.02)
FW_ = 0.028
for (a0, a1, b0, b1) in ((y0b-FW_, y1b+FW_, z1b, z1b+FW_), (y0b-FW_, y1b+FW_, z0b-FW_, z0b), (y0b-FW_, y0b, z0b, z1b), (y1b, y1b+FW_, z0b, z1b)):
    quad('frame', [(BX+0.004, a0, b0), (BX+0.004, a1, b0), (BX+0.004, a1, b1), (BX+0.004, a0, b1)], m_al)
# the marker tray: a shallow shelf under the board, its lip catching the light
m_tray = lit_mat('tray', '#9C9A95', noise=0.02)
quad('tray_top', [(BX, y0b, z0b-0.035), (BX, y1b, z0b-0.035), (BX+0.07, y1b, z0b-0.035), (BX+0.07, y0b, z0b-0.035)], m_tray)
quad('tray_lip', [(BX+0.07, y0b, z0b-0.06), (BX+0.07, y1b, z0b-0.06), (BX+0.07, y1b, z0b-0.02), (BX+0.07, y0b, z0b-0.02)], m_al)

# the reading table (top 7.75 m) with its grain, and closed dictionaries stacked on it (sets.office_interior)
tz = O['desk']
m_tab = lit_mat('table', '#6A5444', grad=(1.0, 0.85), axis='x', lo=-701.0, hi=-707.3, grain=True)
tx0, tx1, ty0, ty1 = -700.9-6.4, -700.9-1.0, 79.08, 81.3
quad('table_top', [(tx0, ty0, tz), (tx1, ty0, tz), (tx1, ty1, tz), (tx0, ty1, tz)], m_tab)
m_tabe = lit_mat('table_edge', '#4E3E33', noise=0.02)
quad('table_edge', [(tx0, ty1, tz-0.05), (tx1, ty1, tz-0.05), (tx1, ty1, tz), (tx0, ty1, tz)], m_tabe)
book_cols = ('#7A4A3A', '#5D6B55', '#8A7046', '#4F5A6E')
stacks = ((-703.6, 79.55), (-704.4, 80.7), (-705.2, 79.45))
for k, (sx, sy) in enumerate(stacks):
    for j in range(2+k % 3):
        zb = tz+j*0.055
        mb = lit_mat(f'book{k}{j}', book_cols[(k+j) % 4], noise=0.03)
        V = [(sx, sy-0.12, zb), (sx-0.26, sy-0.12, zb), (sx-0.26, sy+0.12, zb), (sx, sy+0.12, zb),
             (sx, sy-0.12, zb+0.05), (sx-0.26, sy-0.12, zb+0.05), (sx-0.26, sy+0.12, zb+0.05), (sx, sy+0.12, zb+0.05)]
        Fq = [(4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)]
        L.mesh_obj(f'book{k}{j}', np.array(V), np.array(Fq, np.int32), mat=mb)

# ---- the board's drawing (sets.board_drawings at board_stage(110.6)), as real strokes and glyphs on the board plane
INK = PAL['ink']; ARC = St.ARC; TXH = St.TXT_HONEY
m_ink = L.mat_emit('ink', INK)
m_arc = L.mat_emit('arc', ARC)
m_txh = L.mat_emit('ink_honey', TXH)
ghost = {}


def ghost_mat(col, a):
    key = (col, round(a, 2))
    if key not in ghost:
        ghost[key] = L.mat_emit(f'ghost{len(ghost)}', col, alpha=a)
    return ghost[key]


def B(a, up, dz=0.0):
    return (BX+dz, ys+a, fl+up)


k_ = 0
# ghosting of older erased writing over the whole board (R7-20): 64 soft smears, 6-10 % darker than the board
for k in range(64):
    a0 = 0.15+4.5*Wd.hsh(k, 1)
    up = 0.60+1.35*Wd.hsh(k, 3)
    Lg = 0.18+0.45*Wd.hsh(k, 4)
    col = '#E9E7E1' if k % 3 else '#E5E2DB'
    pts = [B(a0+Lg*s_, up+0.025*math.sin(6*s_+k), 0.0005) for s_ in np.linspace(0, 1, 12)]
    L.stroke_obj(f'ghost{k}', pts, px(10+18*Wd.hsh(k, 5)), ghost_mat(col, 0.7), flat_n=NRM)
# the freshly erased patch round the motif (R6-14): smears 16 px
for k in range(7):
    pts = [B(2.20+0.12*k+0.05*math.sin(q+k), 0.70+0.86*(q/math.pi), 0.0008) for q in np.linspace(0, math.pi, 12)]
    L.stroke_obj(f'patch{k}', pts, px(16), ghost_mat('#E8E6E0', 0.6), flat_n=NRM)
# the attention motif: five dots, honey arcs from the first four into the fifth (8, 6, 8, 7 px)
mc, mz0 = 2.62, 0.92
dots = [mc-0.12+0.06*j for j in range(5)]
AW = (8, 6, 8, 7)
L.disc_obj('motif_dots', [B(dx_, mz0, 0.002) for dx_ in dots], [px(16 if j == 4 else 12)/2 for j in range(5)], m_arc, flat_n=NRM)
for j, dx_ in enumerate(dots[:4]):
    tgt = dots[4]
    hgt = 0.06+0.16*(tgt-dx_)/0.24
    arc = [B(dx_+(tgt-dx_)*s_, mz0+0.02+hgt*math.sin(math.pi*s_), 0.0021) for s_ in np.linspace(0, 1, 24)]
    L.stroke_obj(f'motif_arc{j}', arc, px(AW[j]), m_arc, flat_n=NRM)
# the two six-layer stacks, each layer a box with its own small row-and-arcs (R7-15), the links and the dashed link
for si, a0 in enumerate((2.20, 2.78)):
    for k in range(6):
        z0 = 0.62+k*0.155
        box = [B(a0, z0, 0.002), B(a0+0.26, z0, 0.002), B(a0+0.26, z0+0.13, 0.002), B(a0, z0+0.13, 0.002)]
        L.stroke_obj(f'stack{si}_{k}', box, px(4), m_ink, closed=True, flat_n=NRM)
        dts = [a0+0.035+0.0475*j for j in range(5)]
        L.disc_obj(f'stack{si}_{k}_dots', [B(dts[j], z0+0.03, 0.0022) for j in range(5)], [px(4 if j < 4 else 5.5)/2 for j in range(5)], m_ink, flat_n=NRM)
        for j in range(4):
            arc = [B(dts[j]+(dts[4]-dts[j])*s_, z0+0.035+(0.025+0.04*(dts[4]-dts[j])/0.19)*math.sin(math.pi*s_), 0.0022) for s_ in np.linspace(0, 1, 12)]
            L.stroke_obj(f'stack{si}_{k}_arc{j}', arc, px(3), m_ink, flat_n=NRM)
for k in range(6):
    z0 = 0.62+k*0.155+0.065
    L.stroke_obj(f'link_l{k}', [B(2.46, z0, 0.002), B(2.50, z0, 0.002)], px(3), m_ink, flat_n=NRM)
    L.stroke_obj(f'link_r{k}', [B(2.74, z0, 0.002), B(2.78, z0, 0.002)], px(3), m_ink, flat_n=NRM)
    a = 2.47+k*0.052
    L.stroke_obj(f'dash{k}', [B(a, 1.52, 0.002), B(a+0.03, 1.52, 0.002)], px(3), m_ink, flat_n=NRM)
# the callout: an ellipse drawn out of one layer of the right stack, its sentence, the arcs, the blank and "cup"
ca, cu = 3.95, 1.35
ell = [B(ca+0.95*math.cos(tq), cu+0.35*math.sin(tq), 0.002) for tq in np.linspace(math.pi, 3*math.pi, 97)[:-1]]
L.stroke_obj('callout', ell, px(5), m_ink, closed=True, flat_n=NRM)
L.stroke_obj('callout_lead', [B(3.04, 1.32, 0.002), B(3.08, 1.33, 0.002)], px(4), m_ink, flat_n=NRM)
EMB = St.EM_BOARD
LH = EMB*BF['hand'].line_em
words = []
a = 3.13
b0 = 3.13+BF['hand'].width('She poured coffee into her ', LH)
texts = []
for i, wd in enumerate(St.ARC_WORDS):
    wl = BF['hand'].width(wd, LH)
    col_m = m_txh if stage['arcs'][i] >= 0.5 else m_ink
    texts.append(L.text_obj(f'word_{wd}', wd, 'hand', EMB, B(a, 1.225, 0.003), (0, 1, 0), (0, 0, 1), col_m, align_x='LEFT', align_y='BOTTOM_BASELINE', offset=px(1.1)))
    words.append((wd, a+wl/2))
    a += wl+BF['hand'].width(' ', LH)
L.stroke_obj('blank', [B(b0, 1.215, 0.002), B(b0+0.22, 1.215, 0.002)], px(4), m_ink, flat_n=NRM)
tgt = b0+0.11
for i, (wd, c0) in enumerate(words):
    p_ = stage['arcs'][i]
    if p_ <= 0:
        continue
    ss = np.linspace(0, p_, 32)
    arc = [B(c0+(tgt-c0)*s, 1.36+0.24*math.sin(math.pi*s)*(0.5+0.5*abs(tgt-c0)/1.4), 0.0025) for s in ss]
    L.stroke_obj(f'arc_{wd}', arc, px(St.ARC_W[wd]), m_arc, flat_n=NRM)
cup = L.text_obj('word_cup', 'cup', 'hand', EMB, B(b0+0.01, 1.23, 0.003), (0, 1, 0), (0, 0, 1), m_txh, align_x='LEFT', align_y='BOTTOM_BASELINE', offset=px(1.1))
texts.append(cup)

t_build = time.time()-t0
if ENV.get('SF_TEST'):
    sc.render.resolution_percentage = 50
    sc.cycles.samples = 8
    sc.render.filepath = '/tmp/sf/test5_'+ENV['SF_TEST']+'.png'
    bpy.ops.render.render(write_still=True)
    raise SystemExit
frame = f'{L.OUT}/frames/{TAG}.png'
times = L.render_timed(frame, warm=True)
L.render_mask(f'{L.OUT}/frames/masks/{TAG}_callout.png', texts)
L.render_mask(f'{L.OUT}/frames/masks/{TAG}_cup.png', [cup])
size = L.save_blend(f'{L.OUT}/{TAG}.blend')
em_px = EMB*cam.fpx/abs(BX-cam.pos[0])
info = dict(tag=TAG, t=T, build_s=round(t_build, 1), render=times, blend_mb=round(size, 1), em_px=round(em_px, 1),
            board_distance=round(abs(BX-cam.pos[0]), 3), camera=dict(pos=cam.pos.tolist(), pitch=cam.pitch, yaw=cam.yaw, focal=cam.focal))
L.log_json(f'{L.OUT}/frames/{TAG}.json', info)
print(info)
