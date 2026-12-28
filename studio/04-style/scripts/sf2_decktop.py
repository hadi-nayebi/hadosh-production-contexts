"""Style frame 2, film time 1:12.5 (C8, 3.3 km up, 20.5 mm, pitch -20.8): the deck top from above, at "at this scale".

Revision v2: rebuilt to the locked plan for line 23 (review-style-v1 SF2 1-5). Billowed cloud only near the camera (the
lower third: heads at four scales gathered into towers and cloud streets along the wind, honey in their creases, the
towns' light pattern through them); beyond it the deck top is a translucent honey glow over real land (cover
0.35-0.5): the land's relief, rivers, roads, coast and its towns' lights reading through at 3:1 or more; three soft
gaps over the uninhabited hill crest at mid-frame, where the cloud thins out in wisps (no walls, no streaks) onto lit
ground and the one hill village; the bay's south shore at the right, its towns lit, the water dark, the deck stopping at
the water; the deck's west edge with lit land beyond to a hazy horizon. Towns are the subject: every inhabited place
under the weather. Pass: 'land with towns under a glowing cloud, a bay and its shore'; fail: crater, snow, sea, duvet.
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

T = 72.5
TAG = 'sf2_0112'
ENV = os.environ
t0 = time.time()
sc = L.new_scene(TAG)
L.make_groups()
cam = L.camera_at(T, clip_start=5.0, clip_end=4.0e5)

import sfstage as S
import sfcloud as K
import sfchar as C
import sfregion as R
import world as Wd
import timeline as Tl
import shapely

# ---- the dusk sky from 3.3 km: the horizon dips 1.85 deg; the afterglow band just above it
L.world_gradient([(-6.0, '#B79A9A'), (-1.9, PAL['afterglow_hot']), (0.0, '#E6C0A2'), (2.0, '#D8B4AA'), (5.0, '#C4ACB8'),
                  (12.0, PAL['sky_low']), (30.0, PAL['sky_mid']), (75.0, PAL['sky_top'])])

# ---- the night land under and beyond the deck: relief, soft coast, dark sea, rivers; hazing into the dusk at the horizon
m_land = R.mat_night_land('night_land', haze='#A88E98', haze_D=90000.0, haze_max=0.88, fpx=cam.fpx, relief_k=0.6)
R.land_mesh('night_land', cam, m_land, r0=300.0, r1=150000.0, half_fov=75.0, na=600, growth=1.0055)
m_riv = L.new_material('rivers'); mr, b = m_riv
b.out_emission(L.hazed(b, b.rgb('#262A36'), haze='#A88E98', D=60000.0, mx=0.92))
R.river_ribbons('rivers', cam, mr, minpx=2.2, z_fn=lambda x, y: R.relief(x, y, cam))

# ---- the lights: the city, the settlements (organic clusters), the roads; never on the sea
el = np.array(lin(PAL['electric'])[:3]); wa = np.array(lin('#F2E6CE')[:3])
P_e, W_e, C_e = [], [], []
cp, cw, ck = R.city_lights()
for (x, y), w, k in zip(cp, cw, ck):
    P_e.append((x, y)); W_e.append(w); C_e.append(wa if (k == 0 and hsh(int(x), int(y), 561) < 0.35) else el)
SET = R.settlements(r_max=200000.0)
vis_set, town_glow = [], []
for i, (x, y, rk, kind, ang) in enumerate(SET):
    c = cam.to_cam(np.array([x, y, 0.0]))
    if c[2] < 500 or abs(c[0]/c[2]*cam.fpx) > 1200 or abs(c[1]/c[2]*cam.fpx) > 700:
        continue
    vis_set.append((x, y, rk, kind, ang))
    town_glow.append((x, y, rk*1000.0*0.9))
    tp, tw = R.town_points(x, y, rk, kind, ang, i)
    for (px_, py_), w in zip(tp, tw):
        if R.on_land(px_, py_, 30.0):
            P_e.append((px_, py_)); W_e.append(w); C_e.append(el if hsh(i, int(px_), 562) < 0.7 else wa)
for route in R.roads(vis_set):
    seg = np.hypot(*np.diff(route, axis=0).T).sum()
    cum = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(route, axis=0).T))])
    s_ = 0.0
    while s_ < seg:
        x = np.interp(s_, cum, route[:, 0]); y = np.interp(s_, cum, route[:, 1])
        dd = float(np.linalg.norm(np.array([x, y, 0.0])-cam.pos))
        if R.on_land(x, y, 40.0):
            P_e.append((x, y)); W_e.append(0.03+0.06*hsh(int(x), int(y), 563)); C_e.append(el)
        s_ += max(20.0, (2.5+2.5*hsh(int(s_), 3, 564))*dd/cam.fpx)
P2 = np.array(P_e)
P3 = np.column_stack([P2, R.relief(P2[:, 0], P2[:, 1], cam)+6.0]); We = np.array(W_e); Ce = np.array(C_e)
ok = R.in_view(cam, P3)
P3, We, Ce = P3[ok], We[ok], Ce[ok]
ok = R.thin_by_pixels(cam, P3, We, min_px=2.6)
P3, We, Ce = P3[ok], We[ok], Ce[ok]
d_e = np.linalg.norm(P3-cam.pos[None, :], axis=1)
dh = np.hypot(P3[:, 0]-cam.pos[0], P3[:, 1]-cam.pos[1])
We = We*np.where(dh < 4800.0, 0.35, 1.0)          # under the near billowed cloud the lights are only a diffuse glow
core = np.clip(3.0*np.maximum(We, 0.42)*(6000.0/d_e)**0.30, 1.5, 3.2)
m_el = C.mat_sprite('electric', halo=0.22, core=0.36, soft=0.14)
C.sprites('lights', cam, P3, R.sprite_px(cam, P3, core, 2.8), Ce*1.6, np.clip(0.35+0.8*We, 0, 1), m_el, lift=3.0)   # light sources: 1.6 x (they read through the glow at 3:1)

# ---- the deck top: billowed heads near the camera, a translucent honey glow beyond; three soft gaps; the region's edges
region = Tl.DECK_REGION
brk = Wd.break_top_poly(1400.0)
gaps_near = Wd.GAPS_TOP_U.union(brk) if brk is not None else Wd.GAPS_TOP_U
towns_under = [(x, y, r) for (x, y, r) in town_glow if region.contains(shapely.Point(x, y))]
m_top = K.mat_cloud_top('deck_top', lit='#F2C793', shadow='#8A7896', trough='#DC984C', eglow_amt=0.40, tglow_amt=0.55,
                        rim_amt=0.5)
K.deck_top_near('deck_top', cam, m_top, region=region, gaps=gaps_near, town_pts=towns_under+[(0.0, 0.0, 2500.0)],
                city_box=(-1300.0, 1700.0, -1500.0, 1500.0))
m_glow = K.mat_glow_shell('deck_glow')
K.glow_shell('deck_glow', cam, m_glow, region, gaps=Wd.GAPS_TOP_U, town_pts=towns_under)

sc.cycles.transparent_max_bounces = 6        # two alpha layers over the land (heads, glow shell) and sprites: 6 is enough
t_build = time.time()-t0
if ENV.get('SF_TEST'):
    sc.render.resolution_percentage = int(ENV.get('SF_PCT', '50'))
    sc.cycles.samples = 8
    sc.render.filepath = '/tmp/sf/test2_'+ENV['SF_TEST']+'.png'
    bpy.ops.render.render(write_still=True)
    raise SystemExit
frame = f'{L.OUT}/frames/{TAG}.png'
times = L.render_timed(frame, warm=True)
size = L.save_blend(f'{L.OUT}/{TAG}.blend')
info = dict(tag=TAG, t=T, build_s=round(t_build, 1), render=times, blend_mb=round(size, 1), lights=int(len(P3)),
            settlements_in_view=len(vis_set), camera=dict(pos=cam.pos.tolist(), pitch=cam.pitch, yaw=cam.yaw, focal=cam.focal))
L.log_json(f'{L.OUT}/frames/{TAG}.json', info)
print(info)
