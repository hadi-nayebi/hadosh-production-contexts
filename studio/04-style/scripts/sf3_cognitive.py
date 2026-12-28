"""Style frame 3, film time 1:20.5 (C10, 4.3 km up over the sea, 18.8 mm, pitch -38.7): "cognitive revolution".

Locks (style-frame item 13, the first test): the land stays at night (dark, with its relief, rivers and coast), the
white-blue electric lights stay lit at full strength, and honey points grow inside and beside them in many towns
(honey_strength 0.51 at 1:20.5; no cloud yet: honey_cover 0 until 1:21.0). Any haze is a dark night haze above a
still-dark land, never a grey wash. Pass: "warm lights appearing among the city lights"; fail: fog, dawn, lights out.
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

T = 80.5
TAG = 'sf3_0120'
ENV = os.environ
t0 = time.time()
sc = L.new_scene(TAG)
L.make_groups()
cam = L.camera_at(T, clip_start=5.0, clip_end=4.0e5)

import sfstage as S
import sfcloud as K
import sfchar as C
import world as Wd
import timeline as Tl
import scenes as Sc
import shapely

HONEY = Tl.honey_strength(T)          # 0.51
GROWTH = Tl.electric_growth(T)        # 1.0

L.world_gradient([(-10.0, '#3A3546'), (0.0, '#8E7E92'), (10.0, '#5E5A7A'), (60.0, '#2E2C48')])

# ---- the night land: relief (hill shading, the region's dark and light patches), the coast, the sea
def land_z(X, Y):
    return S.hills(X, Y)+14.0*(0.5+0.5*L.lowfreq(X, Y, 2.0, 0.4))

def land_col(X, Y, Z):
    C_ = np.empty(X.shape+(3,), np.float32)
    base = np.array(lin(PAL['night_land'])[:3])
    C_[:] = base
    # the relief patches, softened: each sample averages nine points 350 m apart (never hard camouflage shapes)
    rel = np.zeros_like(X)
    for ox in (-350.0, 0.0, 350.0):
        for oy in (-350.0, 0.0, 350.0):
            rel += 0.12*shapely.contains_xy(Tl.RELIEF_L, X+ox, Y+oy)-0.22*shapely.contains_xy(Tl.RELIEF_D, X+ox, Y+oy)
    C_ *= (1.0+rel/9.0)[..., None]
    fields = 0.5+0.5*L.lowfreq(X, Y, 0.25, 3.1)
    C_ *= (0.92+0.16*fields)[..., None]
    # the city's ground: a slightly lighter warm grey (streets, roofs) under its lights
    shore = np.vectorize(Wd.shore_x)(Y)
    C_[X > shore] = lin(PAL['night_sea'])[:3]
    return C_

m_land = L.new_material('night_land')
ml, b = m_land
g = b.attr('gcol').outputs['Color']
geo = b.geo()
nx, ny, nz = b.sep(geo.outputs['Normal'])
shade = b.add(0.62, b.mul(0.5, b.math('MAXIMUM', b.add(b.mul(nz, 0.7), b.mul(nx, -0.55)), 0.0)))     # hill shading from the west
cc = b.cscale(g, shade)
cc = L.hazed(b, cc, haze=PAL['night_haze'], D=40000.0, mx=0.55)
b.out_emission(cc)
S.terrain('night_land', cam, ml, r0=200.0, r1=120000.0, half_fov=80.0, na=700, growth=1.004, z_fn=land_z, colour=land_col)

# ---- rivers (faint, the sky's last light on water) and the coastline (a pale thread)
m_riv = L.new_material('rivers')
mr, b = m_riv
b.out_emission(L.hazed(b, b.rgb('#485068'), haze=PAL['night_haze'], D=40000.0, mx=0.55), alpha=0.8)
V, F = [], []
for pts in Tl.RIVERS+[[(x, Wd.river_y(x)) for x in np.arange(1850.0, -9000.0, -100.0)]]:
    pts = np.array(pts)
    if len(pts) < 2:
        continue
    for k in range(len(pts)-1):
        p0, p1 = pts[k], pts[k+1]
        dx, dy = p1-p0
        ln = math.hypot(dx, dy) or 1.0
        dd = float(np.hypot(p0[0]-cam.pos[0], p0[1]-cam.pos[1]))
        w = max(30.0, 0.0019*dd)            # about 1.5 px wide on screen
        nx_, ny_ = -dy/ln*w/2, dx/ln*w/2
        z0 = float(land_z(np.array([p0[0]]), np.array([p0[1]]))[0])+3.0
        z1 = float(land_z(np.array([p1[0]]), np.array([p1[1]]))[0])+3.0
        i = len(V)
        V += [(p0[0]-nx_, p0[1]-ny_, z0), (p0[0]+nx_, p0[1]+ny_, z0), (p1[0]+nx_, p1[1]+ny_, z1), (p1[0]-nx_, p1[1]-ny_, z1)]
        F.append((i, i+1, i+2, i+3))
L.mesh_obj('rivers', np.array(V), np.array(F, np.int32), mat=mr)
m_cst = L.new_material('coastline')
mc, b = m_cst
b.out_emission(L.hazed(b, b.rgb('#6A6E80'), haze=PAL['night_haze'], D=40000.0, mx=0.55), alpha=0.75)
ys = np.arange(-60000.0, 60000.0, 120.0)
V, F = [], []
for k in range(len(ys)-1):
    x0, x1 = Wd.shore_x(ys[k]), Wd.shore_x(ys[k+1])
    dd = float(np.hypot(x0-cam.pos[0], ys[k]-cam.pos[1]))
    w = max(25.0, 0.0022*dd)
    i = len(V)
    V += [(x0-w, ys[k], 2.0), (x0, ys[k], 2.0), (x1, ys[k+1], 2.0), (x1-w, ys[k+1], 2.0)]
    F.append((i, i+1, i+2, i+3))
L.mesh_obj('coastline', np.array(V), np.array(F, np.int32), mat=mc)

# ---- the lights (shot plan: region_lights, night_land's strings; electric growth 1.0, honey_strength 0.51)
EL = np.array(lin(PAL['electric'])[:3]); ELW = np.array(lin(L.mix_hex(PAL['electric'], PAL['warm_white'], 0.4))[:3])
HO = np.array(lin(PAL['honey'])[:3]); HOW = np.array(lin(L.mix_hex(PAL['honey'], PAL['warm_white'], 0.3))[:3])
el_p, el_s, el_c, el_k = [], [], [], []
ho_p, ho_s, ho_c, ho_k = [], [], [], []


def px_to_m(px_radius, P, core):
    c = cam.to_cam(np.asarray(P, float))
    return px_radius/core*c[2]/cam.fpx


def onscreen(P, m=150.0):
    c = cam.to_cam(np.asarray(P, float))
    if c[2] < 200:
        return False
    sx, sy = c[0]/c[2]*cam.fpx, c[1]/c[2]*cam.fpx
    return abs(sx) < 960+m and abs(sy) < 540+m


def gz(x, y, h=12.0):
    return float(land_z(np.array([x]), np.array([y]))[0])+h


CORE_E, CORE_H = 0.24, 0.20
# this city: its blocks' own lights (one in three or so), each a soft point; honey grows inside them
for j, (x, y) in enumerate(Tl.HERE_LIGHTS):
    P = (x, y, gz(x, y))
    if not onscreen(P):
        continue
    el_p.append(P); el_s.append(px_to_m(1.6, P, CORE_E)); el_c.append(ELW); el_k.append(1.0)
    if Wd.hsh(j, 7, 648) <= 0.15+0.55*HONEY:
        ho_p.append((x+0.0, y, gz(x, y, 14.0))); ho_s.append(px_to_m(0.9+0.9*HONEY, P, CORE_H)); ho_c.append(HOW); ho_k.append(min(1.0, HONEY*2.0))
# this city's streets: a faint grid of street lights on its 80 m blocks (so it reads as a city, never loose dots)
for i, x in enumerate(np.arange(-2200.0, 1780.0, 80.0)):
    for j, y in enumerate(np.arange(-2400.0, 2400.0, 80.0)):
        for (ox, oy) in ((0.0, 40.0*Wd.hsh(i, j, 51)), (40.0*Wd.hsh(i, j, 52), 0.0)):
            xx, yy = x+ox, y+oy
            if abs(yy-Wd.river_y(xx)) < Wd.river_w(xx)/2+8:
                continue
            # an organic edge: density falls off from the centre with a slow irregular field (never a rectangle);
            # the open meadows keep a few lights (paths), the old town's lanes are denser
            rn = math.sqrt(((xx-150.0)/1650.0)**2+(yy/1500.0)**2)
            dens = min(max(1.25-rn+0.35*float(L.lowfreq(np.array(xx), np.array(yy), 0.7, 0.9)), 0.0), 1.0)
            if Wd.BREAK_X[0] < xx < Wd.BREAK_X[1] and Wd.BREAK_Y[0] < yy < Wd.BREAK_Y[1]:
                dens *= 0.25
            if Wd.hsh(i*3+int(ox > 0), j, 53) > 0.75*dens or xx > Wd.shore_x(yy)-30.0:
                continue
            P = (xx, yy, gz(xx, yy, 6.0))
            if onscreen(P):
                el_p.append(P); el_s.append(px_to_m(0.75, P, CORE_E)); el_c.append(ELW); el_k.append(0.55)
# the region's towns: each a cluster with a faint halo, a bright core where densest, honey blooming inside and beside
for idx, (x, y, rk, kind) in enumerate(Sc.TOWNS):
    if x == 0.0 and y == 0.0:
        continue
    Pc = (x, y, gz(x, y))
    if not onscreen(Pc, 400.0):
        continue
    c = cam.to_cam(np.asarray(Pc))
    rpx = rk*1000*cam.fpx/c[2]
    pts = Sc._town_points(idx, x, y, rk, kind)
    pts = pts[:max(3, int(len(pts)*0.45))]
    step = 1 if rpx > 25 else max(1, len(pts)//max(3, int(rpx*2)))
    for (px_, py_) in pts[::step]:
        P = (px_, py_, gz(px_, py_))
        el_p.append(P); el_s.append(px_to_m(1.3 if rpx < 40 else 1.5, P, CORE_E)); el_c.append(EL); el_k.append(1.0)
    if rpx > 6:
        el_p.append(Pc); el_s.append(px_to_m(min(4.5, 1.0+0.06*rpx), Pc, CORE_E)); el_c.append(ELW); el_k.append(1.0)
    # honey: a warm point at the town's heart and, in the bigger towns, points among its lights (never one blob)
    hr = max(1.0, min(4.5, 0.11*rpx*HONEY))
    ho_p.append((x+0.3*rk*1000*(Wd.hsh(idx, 3, 650)-0.5), y+0.3*rk*1000*(Wd.hsh(idx, 4, 650)-0.5), gz(x, y, 16.0)))
    ho_s.append(px_to_m(hr, Pc, CORE_H)); ho_c.append(HOW); ho_k.append(min(1.0, HONEY*2.2))
    if rpx > 4:
        for (px_, py_) in pts[::3][:24]:
            P = (px_+40.0, py_+25.0, gz(px_, py_, 16.0))        # beside a light, not on it
            ho_p.append(P); ho_s.append(px_to_m(1.0+0.9*HONEY, P, CORE_H)); ho_c.append(HO); ho_k.append(min(1.0, HONEY*2.0))
# strings of light along the coast and the rivers (fixed hash order)
for j, y in enumerate(np.arange(-300000.0, 160000.0, 1600.0)):
    if Wd.hsh(j, 621) > GROWTH*0.85:
        continue
    x = Wd.shore_x(y)-250.0-500.0*Wd.hsh(j, 622)
    P = (x, y, gz(x, y))
    if onscreen(P):
        el_p.append(P); el_s.append(px_to_m(1.1, P, CORE_E)); el_c.append(ELW); el_k.append(0.75)
for r_, pts in enumerate(Tl.RIVERS):
    for j, (x, y) in enumerate(pts[::2]):
        if Wd.hsh(r_, j, 623) > GROWTH*0.7:
            continue
        P = (x, y, gz(x, y))
        if onscreen(P):
            el_p.append(P); el_s.append(px_to_m(1.0, P, CORE_E)); el_c.append(ELW); el_k.append(0.7)

m_el = C.mat_sprite('electric', halo=0.22, core=CORE_E, soft=0.07)
m_ho = C.mat_sprite('honey', halo=0.38, core=CORE_H, soft=0.10)
C.sprites('electric_lights', cam, np.array(el_p), np.array(el_s), np.array(el_c), np.array(el_k), m_el, lift=3.0)
C.sprites('honey_points', cam, np.array(ho_p), np.array(ho_s), np.array(ho_c), np.array(ho_k), m_ho, lift=3.2)

t_build = time.time()-t0
if ENV.get('SF_TEST'):
    sc.render.resolution_percentage = 50
    sc.cycles.samples = 8
    sc.render.filepath = '/tmp/sf/test3_'+ENV['SF_TEST']+'.png'
    bpy.ops.render.render(write_still=True)
    raise SystemExit
frame = f'{L.OUT}/frames/{TAG}.png'
times = L.render_timed(frame, warm=True)
size = L.save_blend(f'{L.OUT}/{TAG}.blend')
info = dict(tag=TAG, t=T, build_s=round(t_build, 1), render=times, blend_mb=round(size, 1), electric=len(el_p), honey=len(ho_p),
            honey_strength=HONEY, camera=dict(pos=cam.pos.tolist(), pitch=cam.pitch, yaw=cam.yaw, focal=cam.focal))
L.log_json(f'{L.OUT}/frames/{TAG}.json', info)
print(info)
