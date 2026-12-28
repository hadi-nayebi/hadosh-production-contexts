"""Style frame 2, film time 1:12.5 (C8, 3.3 km up, 20.5 mm, pitch -20.8): the deck top from above, at "at this scale".

v3 (review-style-v2 SF2 1-7): one cloud layer over the region that reads as cloud over lit land, never as a brown tint:
its tops carry cumulus heads near the camera (300 m and 120 m cells fading with distance) and thin-thick-thin texture
at 2.5 km and 800 m, lit by the low western sky (lit side peach-lavender, shade side lavender-grey; lit caps at most
about 0.3); it is thick in the lower third and thins beyond, so the land and its towns are the subject; honey pools
over the towns beneath; the three gaps over the uninhabited hill crest are holes whose edges thin in wisps and slope
a little into them, lit warm by the glow, the dark ground and its lights on their floors; the deck stops at the bay's
water (a signed distance to the coast), the shore's towns lit; lights are graded from each town's core (1-3 px), main
streets a step brighter, fewer lights outside the cores, fading with distance so the horizon has no sparkle row; the
limb hazes into the dusk; no light or river is drawn under thick cloud (rivers dropped within 7 km under the deck; the
break's far rim is below the frame foot, so no seam). Pass: 'a thin cloud layer over lit land; holes in the cloud with
land below; a bay'; fail: brown land, lakes, shadows, craters, meringue, snow, glitter, a pole.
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
m_land = R.mat_night_land('night_land', haze='#A88E98', haze_D=90000.0, haze_max=0.88, fpx=cam.fpx, relief_k=0.9,
                          far_haze=('#C9A9A0', 70000.0, 50000.0), honey=0.6, honey_col='#7E6046')   # v3: the limb hazes into the dusk sky


def gap_floor_glow(X, Y):
    """v3: on the gaps' floors the ground near the rims takes the glow's warm light (it falls through the hole's thin
    edges), so a floor reads as lit land seen through a hole, never a dark pond"""
    G = Wd.GAPS_TOP_U
    inside = shapely.contains_xy(G, X, Y)
    out = np.zeros_like(X)
    if inside.any():
        dd = shapely.distance(G.boundary, shapely.points(X[inside], Y[inside]))
        out[inside] = 0.35+0.65*np.exp(-(dd/650.0)**2)
    return out


R.land_mesh('night_land', cam, m_land, r0=300.0, r1=150000.0, half_fov=75.0, na=600, growth=1.0055, hglow=gap_floor_glow)
m_riv = L.new_material('rivers'); mr, b = m_riv
b.out_emission(L.hazed(b, b.rgb('#262A36'), haze='#A88E98', D=60000.0, mx=0.92))
R.river_ribbons('rivers', cam, mr, minpx=2.2, z_fn=lambda x, y: R.relief(x, y, cam),
                keep_fn=lambda x, y: (np.hypot(x-cam.pos[0], y-cam.pos[1]) > 7000.0) | ~shapely.contains_xy(Tl.DECK_REGION, x, y))   # v3: hidden under the thick near cloud (no seam at mid-frame)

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
    tp, tw, tarm = R.town_points(x, y, rk, kind, ang, i, arms_out=True)
    for (px_, py_), w, am in zip(tp, tw, tarm):
        if R.on_land(px_, py_, 30.0):                 # v3: main streets (the arms) a step brighter than the blocks round them
            P_e.append((px_, py_)); W_e.append(min(1.0, w+0.18) if am else w); C_e.append(el if hsh(i, int(px_), 562) < 0.7 else wa)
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
ok = R.thin_by_pixels(cam, P3, We, min_px=3.0)
P3, We, Ce = P3[ok], We[ok], Ce[ok]
d_e = np.linalg.norm(P3-cam.pos[None, :], axis=1)
# v3 (review-style-v2 SF2 6-7): lights graded from each town's core outward (size 1-3 px and brightness by the core
# weight, so a town reads as a settlement, never an even sprinkle of equal points); far lights fade with distance so the
# horizon carries no sparkle row; no light is drawn under the opaque near cloud (it is occluded there, alpha-weighted
# through the thin shell beyond)
g = np.clip((We-0.5)/0.5, 0.0, 1.0)
# v3b (plan line 23: lights read through the translucent glow at 3:1 or more; measured by scripts/lights_measure.py):
# the first v3 render gave 2.1:1 (median) over the far land, so the glow's cover is held to 0.30-0.50 (the plan's range
# is 0.35-0.5) and the lights beneath it keep at least 0.7 of their strength at 2.0 x electric, fading only beyond 60 km
LFLOOR = float(ENV.get('SF_LFLOOR', '0.7'))
FAR0, FAR1 = float(ENV.get('SF_FAR0', '60000')), float(ENV.get('SF_FAR1', '70000'))
COVER = tuple(map(float, ENV.get('SF_COVER', '0.30,0.50').split(',')))
okk = np.array([hsh(int(p_[0]), int(p_[1]), 571) < 0.40+0.60*g_ for p_, g_ in zip(P3, g)])   # fewer lights outside the cores
P3, We, Ce, g, d_e = P3[okk], We[okk], Ce[okk], g[okk], d_e[okk]
far = np.clip(1.0-(d_e-FAR0)/FAR1, 0.0, 1.0)**1.5
ok = far > 0.04
P3, We, Ce, g, d_e, far = P3[ok], We[ok], Ce[ok], g[ok], d_e[ok], far[ok]
core = np.clip((1.0+2.1*g**1.3)*(7000.0/d_e)**0.18, 1.0, 3.0)
m_el = C.mat_sprite('electric', halo=0.22, core=0.36, soft=0.14)
C.sprites('lights', cam, P3, R.sprite_px(cam, P3, core, 2.8), Ce*float(ENV.get('SF_LGAIN', '2.0')), np.clip((LFLOOR+0.85*g)*far, 0, 1), m_el, lift=3.0)

# ---- the deck top: billowed heads near the camera, a translucent honey glow beyond; three soft gaps; the region's edges
region = Tl.DECK_REGION
brk = Wd.break_top_poly(1400.0)
gaps_near = Wd.GAPS_TOP_U.union(brk) if brk is not None else Wd.GAPS_TOP_U
towns_under = [(x, y, r) for (x, y, r) in town_glow if region.contains(shapely.Point(x, y))]
# v3 (review-style-v2 SF2 1, 5): no separate near-head mesh: the one cloud layer carries its own cumulus heads near the
# camera (300 m and 120 m cells, fading out with distance), thick (opaque) in the lower third and thinning beyond, so
# the near cloud is quiet and the land and towns are the subject. (The break's far rim projects at y 1151, below the
# frame foot: the layer covers the frame's bottom edge, so the city's river and lights under the break are not seen.)
# v3 (SF2 2-4): the shell reads as a thin cloud layer over lit land (lavender-grey tops lit by the low western sky,
# honey pooling over the towns, thin-thick-thin at 2.5 km), the three gaps holes with lit rims, the deck stopping at
# the bay's water
m_glow = K.mat_glow_shell3('deck_glow')
K.glow_shell3('deck_glow', cam, m_glow, region, gaps=Wd.GAPS_TOP_U, gap_w=800.0, town_pts=[(x, y, r*1.1) for (x, y, r) in towns_under],
              land_sd=R.coast_sd, cover=COVER, near_thick=(0.88, 2900.0, 5400.0), r0=1300.0, start=(1300.0, 1500.0))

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
