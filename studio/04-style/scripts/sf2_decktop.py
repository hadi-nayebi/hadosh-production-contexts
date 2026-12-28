"""Style frame 2, film time 1:12.5 (C8, 3.3 km up, 20.5 mm, pitch -20.8): the deck top from above.

Locks: cloud from above (cumulus heads: lit caps, cool shadows, honey troughs, backlit rims; never sand, pebbles or a
leopard print), the hill openings as gaps in cloud with lit towns far below (never pools), the deck's far edge and the
coast as cloud thinning out (never a cut line), the night land and its lights beyond the deck, the dusk sky from 3 km.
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
import world as Wd
import timeline as Tl
import scenes as Sc
import shapely
from shapely.geometry import Polygon as SPoly

# ---- the sky from 3.3 km: the horizon dips 1.85 deg; the afterglow band just above it
L.world_gradient([(-6.0, '#B79A9A'), (-1.9, PAL['afterglow_hot']), (0.0, '#E6C0A2'), (2.0, '#D8B4AA'), (5.0, '#C4ACB8'),
                  (12.0, PAL['sky_low']), (30.0, PAL['sky_mid']), (75.0, PAL['sky_top'])])

# ---- the night land under and beyond the deck (relief, the coast, the bay), with the earth's curvature
def night_z(X, Y):
    d = np.hypot(X-cam.pos[0], Y-cam.pos[1])
    z = (S.hills(X, Y)+18.0*(0.5+0.5*L.lowfreq(X, Y, 3.0, 0.4)))/(1.0+(d/30000.0)**2)
    return z-d*d/(2*K.R_E)

def night_col(X, Y, Z):
    C_ = np.empty(X.shape+(3,), np.float32)
    rel = 0.5+0.5*L.lowfreq(X, Y, 6.0, 1.3)
    a = np.array(lin(PAL['night_land'])[:3]); b_ = np.array(lin(PAL['night_land_hi'])[:3])
    C_[:] = a*(1-rel[..., None])+b_*rel[..., None]
    shore = np.vectorize(Wd.shore_x)(Y)
    C_[X > shore] = lin(PAL['night_sea'])[:3]
    return C_

m_land = L.new_material('night_land')
ml, b = m_land
g = b.attr('gcol').outputs['Color']
geo = b.geo()
nx, ny, nz = b.sep(geo.outputs['Normal'])
cc = b.cscale(g, b.add(0.7, b.mul(0.3, b.math('MAXIMUM', b.add(nz, b.mul(-0.6, nx)), 0.0))))
fac = b.math('ABSOLUTE', b.dot(geo.outputs['Normal'], geo.outputs['Incoming']))
sea = b.math('LESS_THAN', b.sep(g)[2], 0.02)        # (sea is the bluest; reflect the afterglow at grazing)
cc = L.hazed(b, cc, haze='#A88E98', D=45000.0, mx=0.92)
b.out_emission(cc)
S.terrain('night_land', cam, ml, r0=300.0, r1=230000.0, half_fov=75.0, na=600, growth=1.006, z_fn=night_z, colour=night_col)

# ---- the deck top (today: 1,400 m), its hill openings, its west edge 25 km inland and its edge along the bay
region = Tl.DECK_REGION
brk = Wd.break_top_poly(1400.0)
gaps = Wd.GAPS_TOP_U.union(brk) if brk is not None else Wd.GAPS_TOP_U
towns_under = [(x, y, 800.0+1000.0*rk) for (x, y, rk, kind) in Sc.TOWNS if -40000 < x < 3000 and abs(y) < 40000 and kind == 'town']
m_top = K.mat_cloud_top('deck_top', eglow_amt=0.35, tglow_amt=0.45)
top_ob = K.deck_top('deck_top', cam, m_top, region=region, gaps=gaps, town_pts=towns_under, city_box=(-1300.0, 1700.0, -1500.0, 1500.0), fade_w=4000.0)


# ---- lights: through the openings (towns and hamlets on a 1.2 km grid, the hill village), and beyond the deck
pts, cols, sizes, strs = [], [], [], []
el = np.array(lin(PAL['electric'])[:3]); cr = np.array(lin(L.mix_hex(PAL['win_lit'], PAL['warm_white'], 0.6))[:3])
o = cam.pos
for gi, g_ in enumerate(getattr(Wd.GAPS_TOP_U, 'geoms', [Wd.GAPS_TOP_U])):
    kk = o[2]/max(o[2]-1400.0, 1.0)
    vis = SPoly([(o[0]+(x-o[0])*kk, o[1]+(y-o[1])*kk) for (x, y) in list(g_.exterior.coords)[:-1]]).buffer(900.0).union(g_.buffer(600.0))
    x0, y0, x1, y1 = vis.bounds
    for ix in range(int(x0//1200), int(x1//1200)+1):
        for iy in range(int(y0//1200), int(y1//1200)+1):
            hx = (ix+0.2+0.6*Wd.hsh(ix, iy, 633+gi))*1200.0; hy = (iy+0.2+0.6*Wd.hsh(ix, iy, 634+gi))*1200.0
            if not vis.contains(shapely.Point(hx, hy)):
                continue
            big = Wd.hsh(ix, iy, 635+gi) > 0.6
            nn, sx, sy = (30, 560.0, 440.0) if big else (12, 240.0, 200.0)
            for j in range(nn):
                x = hx+sx*(Wd.hsh(ix*97+j, iy, 631)-0.5)*2*abs(Wd.hsh(ix, iy*89+j, 638)); y = hy+sy*(Wd.hsh(ix, iy*97+j, 632)-0.5)*2
                elec = Wd.hsh(ix*31+j, iy, 639) < 0.45
                z = float(night_z(np.array([x]), np.array([y]))[0])+8.0
                pts.append((x, y, z)); cols.append(el if elec else cr); sizes.append(85.0 if big else 70.0); strs.append(1.0)
for b_ in Wd.CITY:
    if b_.kind == 'village':
        x, y = b_.c[0], b_.c[1]
        z = float(night_z(np.array([x]), np.array([y]))[0])+8.0
        pts.append((x, y, z)); cols.append(cr); sizes.append(70.0); strs.append(1.0)
# beyond the deck's west edge and along the bay: the region's towns (each a cluster), today's electric light
for i, (x, y, rk, kind) in enumerate(Sc.TOWNS):
    if x > -22000 and Tl.DECK_REGION.contains(shapely.Point(x, y)):
        continue
    c = cam.to_cam(np.array([x, y, 0.0]))
    if c[2] < 2000 or abs(c[0]/c[2]*cam.fpx) > 1100:
        continue
    dd = float(np.hypot(x-o[0], y-o[1]))
    if dd > 230000:
        continue
    zc = -dd*dd/(2*K.R_E)+30.0
    tp = Sc._town_points(i, x, y, rk, kind)
    stp = max(1, len(tp)//max(3, int(rk*1000*cam.fpx/c[2]*0.5)))
    for (px_, py_) in tp[::stp]:
        d2 = float(np.hypot(px_-o[0], py_-o[1]))
        pts.append((px_, py_, -d2*d2/(2*K.R_E)+30.0)); cols.append(el); sizes.append(max(14.0, 0.0045*d2)); strs.append(0.5)
pts = np.array(pts); sizes = np.array(sizes)
m_sp = C.mat_sprite('lights', halo=0.35, core=0.22, soft=0.08)
C.sprites('lights', cam, pts, sizes, np.array(cols), np.array(strs), m_sp)

t_build = time.time()-t0
if ENV.get('SF_TEST'):
    sc.render.resolution_percentage = 50
    sc.cycles.samples = 8
    sc.render.filepath = '/tmp/sf/test2_'+ENV['SF_TEST']+'.png'
    bpy.ops.render.render(write_still=True)
    raise SystemExit
frame = f'{L.OUT}/frames/{TAG}.png'
times = L.render_timed(frame, warm=True)
size = L.save_blend(f'{L.OUT}/{TAG}.blend')
info = dict(tag=TAG, t=T, build_s=round(t_build, 1), render=times, blend_mb=round(size, 1), lights=len(pts),
            camera=dict(pos=cam.pos.tolist(), pitch=cam.pitch, yaw=cam.yaw, focal=cam.focal))
L.log_json(f'{L.OUT}/frames/{TAG}.json', info)
print(info)
