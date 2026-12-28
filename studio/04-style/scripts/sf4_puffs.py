"""Style frame 4, film time 2:05.3 (C13, 900 m up over the sea, 24 mm, pitch +1.15): Act 4's spreading layer.

Locks (style-frame item 17 and review-story-v7 6.5): the film from just above as a ragged, open field of small clouds,
each with rounded lit tops and a soft base (never flat-bottomed half-domes, mushroom caps, jellyfish, a tray or a lens);
its edge breaking into scattered puffs; the first rain under it as honey threads to the roofs it has reached
(0.36 of them at 2:05.3); the city at dusk with no deck overhead; the dusk sky large in frame.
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

T = 125.3
TAG = 'sf4_0205'
ENV = os.environ
t0 = time.time()
sc = L.new_scene(TAG)
L.make_groups()
cam = L.camera_at(T, clip_start=2.0, clip_end=3.0e5)

import sfstage as S
import sfcloud as K
import sfchar as C
import world as Wd
import timeline as Tl

FILM = 600.0
R = Tl.film_r(T)                  # 2,465.8 m: the front has reached the cliff line
XC, YC = Tl.FILM_XC, Tl.FILM_YC

# ---- the dusk sky from 900 m (no deck overhead): peach afterglow on the horizon, lavender above
L.world_gradient([(-4.0, '#C7A79E'), (-0.9, PAL['afterglow_hot']), (1.0, '#E3BCA0'), (3.5, '#D6B3AA'), (8.0, '#C2AAB8'),
                  (18.0, PAL['sky_low']), (35.0, PAL['sky_mid']), (80.0, PAL['sky_top'])])

# ---- the stage: the city at dusk, the terrain to the hills, the river and its trees
haze_air = '#B39CA8'             # open dusk air (no deck): lighter, peach-mauve (for the clouds)
haze_land = '#8E7E90'            # the land and city under it: the dusk air seen down onto shaded ground
m_city = S.mat_stage('stage_city', haze=haze_land, haze_D=9000.0, haze_max=0.8, honey_from_above=0.06, sky=0.34, roof_sky=0.06,
                     win_fade=(2600.0, 5200.0))
blds = S.visible_buildings(cam, maxd=12000.0, margin_px=300.0)
S.city_mesh('city', blds, m_city, chamfer=1.2)
S.city_mesh('suburbs', S.suburbs(), m_city, chamfer=0.8)
m_ground = S.mat_ground('stage_ground', haze=haze_land, haze_D=12000.0, haze_max=0.85, fields=1.0, light=0.75,
                         far_haze=('#C9A99E', 9000.0, 22000.0))
S.terrain('terrain', cam, m_ground, r0=200.0, r1=60000.0, half_fov=45.0, na=420, growth=1.006)
m_water = S.mat_water('stage_water', near_col='#4E5470', refl_near='#7E7088', refl_far=PAL['afterglow_hot'], far=(2500.0, 9000.0),
                      haze=haze_land, haze_D=9000.0, haze_max=0.6)
S.river('river', m_water)
m_tree = S.mat_trees('stage_trees', haze=haze_land, haze_D=9000.0, haze_max=0.8)
S.river_trees('river_trees', m_tree, x0=1700.0, x1=-3000.0)

# ---- the layer: small cumulus puffs on the fixed 110 m world grid inside the film's ragged outline (timeline.film_puffs)
G = 110.0
m_puff = K.mat_puff('film_puff', light=(-0.96, 0.0, 0.28), shadow='#BE968A', glow='#F0AA4E', glow_amt=0.9, haze=haze_air, haze_D=12000.0, haze_max=0.7,
                    rim_amt=0.65, wrap=0.6)
protos = K.puff_set('filmpuff', m_puff, n=8)
place = []
ixa = int((XC-R)//G)-1; ixb = int(min(XC+R, Wd.FACE)//G)+1
iya = int((YC-R)//G)-1; iyb = int((YC+R)//G)+1
for ix in range(ixa, ixb+1):
    for iy in range(iya, iyb+1):
        px_ = (ix+0.15+0.7*Wd.hsh(ix, iy, 801))*G
        py_ = (iy+0.15+0.7*Wd.hsh(ix, iy, 802))*G
        if px_ > Wd.FACE:
            continue
        dx, dy = px_-XC, py_-YC
        dist = math.hypot(dx, dy)
        q = math.atan2(dy, dx)
        redge = R*Tl._film_shape(q, T)
        if dist >= redge:
            continue
        age = T-Tl._film_t_of_r(dist/Tl._film_shape(q, T))
        ek = min(max(((redge-dist)/900.0-0.85*Wd.hsh(ix, iy, 807))/0.15, 0.0), 1.0)
        k = Tl._sm(min(age/0.5, 1.0))*ek*(0.55+0.45*Wd.hsh(ix, iy, 803))
        if k <= 0.02:
            continue
        cc = cam.to_cam(np.array([px_, py_, FILM]))
        if cc[2] < 30.0 or abs(cc[0]) > cc[2]*1.2*960.0/cam.fpx+150.0:
            continue
        cl = 0.8+0.45*float(L.lowfreq(np.array(px_), np.array(py_), 0.5, 2.2))      # puffs cluster: bigger in places
        w = (70.0+80.0*Wd.hsh(ix, iy, 805))*(0.6+0.4*k)*cl
        hh = (25.0+30.0*Wd.hsh(ix, iy, 806))*(0.6+0.4*k)*cl
        z = FILM-6.0+10.0*Wd.hsh(ix, iy, 804)-0.25*hh
        place.append((px_, py_, z, w, hh, 6.283*Wd.hsh(ix, iy, 808), min(1.0, 0.35+0.75*k), ix*7+iy))
        if Wd.hsh(ix, iy, 809) < 0.35:              # a smaller companion beside it: the layer is ragged, never a lattice
            a_ = 6.283*Wd.hsh(ix, iy, 810)
            place.append((px_+0.55*w*math.cos(a_), py_+0.55*w*math.sin(a_), z+2.0, 0.55*w, 0.6*hh, a_, min(1.0, 0.3+0.6*k), ix*5+iy*3+1))
K.place_puffs('filmpuff', protos, place)

# ---- the faint haze of the film under the puffs (nested, the outermost clear): one soft disc, its alpha by radius
m_fh = L.new_material('film_haze')
mf, b = m_fh
a = b.attr('fa').outputs['Fac']
b.out_emission(L.hazed(b, b.rgb('#F0C27E'), haze=haze_air, D=12000.0, mx=0.7), alpha=a)
nrr, naa = 40, 240
rr = np.linspace(0, 1, nrr)
aa = np.linspace(0, 2*math.pi, naa, endpoint=False)
V, A = [], []
for r_ in rr:
    for q in aa:
        rad = R*Tl._film_shape(q, T)*r_
        x, y = XC+rad*math.cos(q), YC+rad*math.sin(q)
        V.append((min(x, Wd.FACE), y, FILM-12.0))
        A.append(0.08*max(0.0, 1.0-r_/0.75)**1.5)
F = []
for i in range(nrr-1):
    for j in range(naa):
        a0 = i*naa+j; a1 = i*naa+(j+1) % naa
        F.append((a0, a1, a1+naa, a0+naa))
L.mesh_obj('film_haze', np.array(V), np.array(F, np.int32), attrs={'fa': ('POINT', np.array(A))}, mat=mf)

# ---- the first rain under the film: threads from the film to 0.36 of the roofs it covers (60 m in from its edge)
f_ = 0.36
m_thr = L.new_material('rain_thread')
mt, b = m_thr
b.out_emission(L.hazed(b, b.rgb(PAL['honey']), haze=haze_air, D=9000.0, mx=0.6), alpha=b.attr('ta').outputs['Fac'])
TV, TF, TA = [], [], []
_taken = []
beads, bsz = [], []
for bld in Wd.CITY:
    if bld.kind not in ('new', 'mid', 'old', 'town', 'bay'):
        continue
    x, y = float(bld.c[0]), float(bld.c[1])
    if not (Wd.hsh(bld.i, bld.j, 13) < f_ and Tl.in_film(x, y, T, 60.0)):
        continue
    qq = math.atan2(y-YC, x-XC)
    if math.hypot(x-XC, y-YC) > R*Tl._film_shape(qq, T)-250.0:     # only under the ragged layer itself
        continue
    cc = cam.to_cam(np.array([x, y, 300.0]))
    if cc[2] < 50 or abs(cc[0]/cc[2]*cam.fpx) > 1100:
        continue
    d = float(np.linalg.norm(cc))
    if d > 4200.0:
        continue
    # threads at least 10 px apart at the base line on screen (shot plan 2.1)
    bx = cc[0]/cc[2]*cam.fpx
    if any(abs(bx-o_) < 10.0 for o_ in _taken):
        continue
    _taken.append(bx)
    fade = min(1.0, (4200.0-d)/1500.0)
    wpx = 2.0
    w = max(0.35*2.75, wpx*cc[2]/cam.fpx)
    top = np.array([x, y, FILM-8.0]); bot = np.array([x, y, bld.h+0.5])
    side = cam.right*w/2
    i = len(TV)
    TV += [top-side, top+side, bot+side, bot-side]
    TF.append((i, i+1, i+2, i+3)); TA += [0.22*fade]*4
    # beads on the thread: at most 6 a second over the 1.2 s fall, phase by the hash; a soft honey drop each
    fp, vc = Wd.fall_profile(bld.h)
    for kb in range(7):
        tau = ((Wd.hsh(bld.i, bld.j, 70)+kb/6.0) % 1.0)*1.2
        zb, vb = fp(tau)
        if zb < bld.h+1:
            continue
        beads.append((x, y, zb)); bsz.append((max(2.75, 3.4*cc[2]/cam.fpx), fade))
L.mesh_obj('rain_threads', np.array(TV), np.array(TF, np.int32), attrs={'ta': ('POINT', np.array(TA))}, mat=mt)
m_bd = C.mat_sprite('rain_bead', halo=0.3, core=0.32, soft=0.12)
if beads:
    bcol = np.tile(np.array(lin(L.mix_hex(PAL['honey'], PAL['warm_white'], 0.35))[:3], np.float32), (len(beads), 1))
    C.sprites('rain_beads', cam, np.array(beads), np.array([s_[0] for s_ in bsz])/0.32/1.0*0.5,
              bcol, np.array([0.9*s_[1] for s_ in bsz]), m_bd, lift=1.0)

t_build = time.time()-t0
if ENV.get('SF_TEST'):
    sc.render.resolution_percentage = 50
    sc.cycles.samples = 8
    sc.render.filepath = '/tmp/sf/test4_'+ENV['SF_TEST']+'.png'
    bpy.ops.render.render(write_still=True)
    raise SystemExit
frame = f'{L.OUT}/frames/{TAG}.png'
times = L.render_timed(frame, warm=True)
size = L.save_blend(f'{L.OUT}/{TAG}.blend')
info = dict(tag=TAG, t=T, build_s=round(t_build, 1), render=times, blend_mb=round(size, 1), puffs=len(place), threads=len(TF),
            beads=len(beads), buildings=len(blds), camera=dict(pos=cam.pos.tolist(), pitch=cam.pitch, yaw=cam.yaw, focal=cam.focal))
L.log_json(f'{L.OUT}/frames/{TAG}.json', info)
print(info)
