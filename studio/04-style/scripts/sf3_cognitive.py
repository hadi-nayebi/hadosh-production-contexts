"""Style frame 3, film time 1:21.0 (C10, 3.0 km up over the sea, 23.6 mm, pitch -40.2): "cognitive revolution".

Locks (style-frame item 13, the first test): the land stays at night (dark, with its relief, rivers and coast), the
white-blue electric lights stay lit at full strength, and honey points grow inside them in every town in view
(Tl.honey_strength 0.71 at 1:21.0; no cloud yet: the deck top builds from 1:21.0). Pass: "warm lights appearing among
the city lights"; fail: fog, dawn, lights out.

v3 (review-style-v2 SF3 1-4): an organic city, never a table, rectangle or stadium: its light comes from a density
field round the old town (sfregion.city_density3: the core, the outer city at 40-60 % of its density, an irregular
domain-warped edge running out along the main roads into suburbs), the street grid's rows only in the core (elsewhere
jittered and broken into runs), building and honey lights on their own jittered lattices by that density alone (the
blocks' rectangle no longer shows); brighter main roads and lit quays on both banks; five bridges as short lines of
light across the river; the park's lit paths; a river that bends west of the city (sfregion.river_y3, R83-4), a step
above black with a faint sky reflection; a cool near-black night land (#25262C-#2E2D33, hill shading kept). The moment
is 1:21.0, the end of the reviewer's window, so the city and its suburbs fill more of the frame.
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

T = float(os.environ.get('SF_T', '81.0'))     # v3: the end of the reviewer's window (1:20.3-1:21.0), the city larger
TAG = 'sf3_0120'
ENV = os.environ
t0 = time.time()
sc = L.new_scene(TAG)
L.make_groups()
cam = L.camera_at(T, clip_start=5.0, clip_end=4.0e5)

import sfstage as S
import sfchar as C
import sfregion as R
import world as Wd
import timeline as Tl

HONEY = Tl.honey_strength(T)

# ---- the night sky above the far haze (the limb is out of frame at this height)
L.world_gradient([(-12.0, '#2C2A38'), (-2.0, '#3B3848'), (0.0, '#5E566A'), (3.0, '#4A4760'), (20.0, '#2E2C48'), (70.0, '#24223A')])

# ---- the night land (relief, the soft coast, the dark sea) and its rivers
m_land = R.mat_night_land('night_land', land='#25262C', land_hi='#2E2D33', haze='#2A2C3A', haze_D=70000.0, haze_max=0.85,
                          fpx=cam.fpx, relief_k=0.75)          # v3: a cool near-black night land, not brown
land, (LX, LY, LZ) = R.land_mesh('night_land', cam, m_land, r0=200.0, r1=180000.0, half_fov=70.0, na=720, growth=1.0045)
m_riv = L.new_material('rivers'); mr, b = m_riv          # v3: a step above black with a faint sky reflection
rv = b.mix(b.smooth(0.0, 1.0, b.noise(b.geo().outputs['Position'], 1.0/900.0, detail=2.0)), '#2B2F3D', '#353A4C')
b.out_emission(L.hazed(b, rv, haze='#2A2C3A', D=70000.0, mx=0.85))
R.river_ribbons('rivers', cam, mr, minpx=2.2, z_fn=lambda x, y: R.relief(x, y, cam))

# ---- lights: the city from its blocks, the settlements, the roads; honey inside them
el = np.array(lin(PAL['electric'])[:3]); wa = np.array(lin('#F2E6CE')[:3]); hn = np.array(lin(PAL['honey'])[:3])
P_e, W_e, C_e = [], [], []        # electric points (x, y, weight), colour
P_h, W_h = [], []
P_g, R_g = [], []                 # shared town glows (x, y), radius m

cp, cw, ck = R.city_lights3()                 # v3: an organic city (no rectangle), lit quays and bridges
for (x, y), w, k in zip(cp, cw, ck):
    P_e.append((x, y)); W_e.append(w); C_e.append(wa if ((k == 0 and hsh(int(x), int(y), 561) < 0.35) or k == 3 or (k == 2 and hsh(int(x), int(y), 566) < 0.4)) else el)
hp, hw = R.city_honey3(frac=HONEY)
P_h += [tuple(p) for p in hp]; W_h += list(hw)

SET = R.settlements()
vis_set = []
for i, (x, y, rk, kind, ang) in enumerate(SET):
    c = cam.to_cam(np.array([x, y, 0.0]))
    if c[2] < 500 or abs(c[0]/c[2]*cam.fpx) > 1300 or abs(c[1]/c[2]*cam.fpx) > 800:
        continue
    if np.hypot(x-150.0, y) < 3600.0:
        continue                                  # (the city's own suburbs are drawn by city_lights3)
    vis_set.append((x, y, rk, kind, ang))
    tp, tw = R.town_points(x, y, rk, kind, ang, i)
    for (px_, py_), w in zip(tp, tw):
        if R.on_land(px_, py_, 30.0):
            P_e.append((px_, py_)); W_e.append(w); C_e.append(el if hsh(i, int(px_), 562) < 0.8 else wa)
    hp_, hw_ = R.honey_points(x, y, rk, kind, ang, i, frac=HONEY)
    for (px_, py_), w in zip(hp_, hw_):
        if R.on_land(px_, py_, 30.0):
            P_h.append((px_, py_)); W_h.append(w)
    P_g.append((x, y)); R_g.append(rk*1000.0*0.9)
for route in R.roads(vis_set+[(0.0, 0.0, 3.0, 'city', 0.0)]):      # strings of small lights, about 5 px apart
    seg = np.hypot(*np.diff(route, axis=0).T).sum()
    cum = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(route, axis=0).T))])
    s_ = 0.0
    while s_ < seg:
        x = np.interp(s_, cum, route[:, 0]); y = np.interp(s_, cum, route[:, 1])
        dd = float(np.linalg.norm(np.array([x, y, 0.0])-cam.pos))
        if R.on_land(x, y, 40.0) and not (R.CITY_RECT[0] < x < R.CITY_RECT[1] and R.CITY_RECT[2] < y < R.CITY_RECT[3]):
            P_e.append((x, y)); W_e.append(0.03+0.06*hsh(int(x), int(y), 563)); C_e.append(el)
        s_ += max(20.0, (2.5+2.5*hsh(int(s_), 3, 564))*dd/cam.fpx)


def to3(P2, lift=6.0):
    P2 = np.asarray(P2, float)
    z = R.relief(P2[:, 0], P2[:, 1], cam)+lift
    return np.column_stack([P2, z])


P3e = to3(P_e); We = np.array(W_e); Ce = np.array(C_e)
ok = R.in_view(cam, P3e)
P3e, We, Ce = P3e[ok], We[ok], Ce[ok]
ok = R.thin_by_pixels(cam, P3e, We, min_px=2.6)
P3e, We, Ce = P3e[ok], We[ok], Ce[ok]
d_e = np.linalg.norm(P3e-cam.pos[None, :], axis=1)
core_e = np.clip(3.0*np.maximum(We, 0.36)*(4500.0/d_e)**0.35, 1.1, 3.2)                      # light size falls with distance
m_el = C.mat_sprite('electric', halo=0.22, core=0.36, soft=0.14)
C.sprites('electric_lights', cam, P3e, R.sprite_px(cam, P3e, core_e, 2.8), Ce, np.clip(0.2+0.8*We, 0, 1), m_el, lift=3.0)

P3h = to3(P_h, 7.0); Wh = np.array(W_h)
ok = R.in_view(cam, P3h)
P3h, Wh = P3h[ok], Wh[ok]
ok = R.thin_by_pixels(cam, P3h, Wh, min_px=2.6)
P3h, Wh = P3h[ok], Wh[ok]
d_h = np.linalg.norm(P3h-cam.pos[None, :], axis=1)
core_h = np.clip(3.2*Wh*(4500.0/d_h)**0.35, 1.8, 3.4)
m_ho = C.mat_sprite('honey', halo=0.26, core=0.36, soft=0.14)
C.sprites('honey_points', cam, P3h, R.sprite_px(cam, P3h, core_h, 2.8), np.tile(hn, (len(P3h), 1)),
          np.full(len(P3h), min(1.0, 0.45+0.6*HONEY)), m_ho, lift=3.2)

# one faint shared glow per settlement (a far town reads as a cluster with a soft glow, never a disc)
P3g = to3(P_g, 2.0); Rg = np.array(R_g)
okg = R.in_view(cam, P3g, 200.0)
m_gl = C.mat_sprite('town_glow', halo=0.9, core=0.0, soft=0.01)
if okg.any():
    C.sprites('town_glow', cam, P3g[okg], Rg[okg]*1.1, np.tile(np.array(lin('#9FA9C2')[:3]), (int(okg.sum()), 1)),
              np.full(int(okg.sum()), 0.035), m_gl, lift=1.0)

t_build = time.time()-t0
if ENV.get('SF_TEST'):
    sc.render.resolution_percentage = int(ENV.get('SF_PCT', '50'))
    sc.cycles.samples = 8
    sc.render.filepath = '/tmp/sf/test3_'+ENV['SF_TEST']+'.png'
    bpy.ops.render.render(write_still=True)
    raise SystemExit
frame = f'{L.OUT}/frames/{TAG}.png'
times = L.render_timed(frame, warm=True)
size = L.save_blend(f'{L.OUT}/{TAG}.blend')
info = dict(tag=TAG, t=T, build_s=round(t_build, 1), render=times, blend_mb=round(size, 1), electric=int(len(P3e)), honey=int(len(P3h)),
            honey_strength=round(HONEY, 3), settlements_in_view=len(vis_set),
            camera=dict(pos=cam.pos.tolist(), pitch=cam.pitch, yaw=cam.yaw, focal=cam.focal))
L.log_json(f'{L.OUT}/frames/{TAG}.json', info)
print(info)
