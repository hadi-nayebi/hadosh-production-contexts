"""The token cloud model sheet: one design in every appearance, rendered in the chosen render rule.

Panels (each 960x540, composed by compose_sheets.py):
  1 face     the wall face side-on (Act 1, line 8: the cliff over the coast), crest heads at three scales, one tower
  2 three4   three-quarter from below the base: face, foot and underside together (the turnaround's middle)
  3 under    the underside from below (Act 1, C1): dark mauve-grey pouches, honey seams, lit bellies
  4 top      the top from above (Act 2, C8): billows, value groups, the warm rim
  5 seed     the newborn seed (Act 3, line 34): flat-based, wider than tall, honey-lit from within, motes rising
  6 film     the Act 4 spreading layer: a thin translucent honey sheet with a lobed arc front and a warm rim
  7 rain     the rain threads under the base to the roofs (Act 2): one thread per roof, beads sliding down
usage: python3.13 cloud_sheet.py PANEL OUT [--mode paint] [--res W H]
"""
import sys
import os
import math
import argparse
import json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
import bpy
import blib
import bcloud
import bgeo
import bpeople
from blib import BP

ap = argparse.ArgumentParser()
ap.add_argument('panel')
ap.add_argument('out')
ap.add_argument('--mode', default='paint')
ap.add_argument('--res', type=int, nargs=2, default=(960, 540))
ap.add_argument('--spp', type=int, default=16)
a = ap.parse_args([x for x in sys.argv[1:] if x != '--'])
mode = a.mode

look = dict(blib.LOOK_DUSK)
# the sheet's key: the afterglow from the west-south-west, low (as in Act 1)
look['key_dir'] = (-0.72, -0.58, 0.34)
# the film's own light per view: in Act 1 the camera faces west into the afterglow, so the face and the underside are
# seen against the key (backlit: shadowed face, lit crest rims, tops lit by the sky); from above the key rakes across
KEYS = dict(face=(-0.25, 0.92, 0.22), three4=(-0.25, 0.92, 0.22), under=(-0.30, 0.92, 0.12), rain=(-0.25, 0.92, 0.22),
            top=(-0.75, 0.55, 0.30), seed=(-0.30, 0.90, 0.25), film=(-0.25, 0.92, 0.18))
look['key_dir'] = KEYS.get(a.panel, look['key_dir'])
sc = blib.new_scene('cloud_'+a.panel, 'cycles', a.res[0], a.res[1])
blib.set_engine(sc, mode, spp=a.spp)
blib.sky_world(blib.SKY_DUSK_W, blib.SKY_DUSK_E, west=tuple(look['key_dir'][:2]))


def deck(L=1600.0, D=900.0, base=600.0, T=800.0, seed=4.0):
    """a segment of the deck: the cliff face along y = 0 (facing -y, the coast), billowed top, pouched base"""
    P = []
    h = blib.hsh
    nx, ny = int(L//230), int(D//260)
    for i in range(nx):
        for j in range(ny):
            x = -L/2 + (i+0.5+0.3*(h(seed, i, j)-0.5))*L/nx
            y = 140 + (j+0.5)*(D-140)/ny
            r = 190*(0.85+0.3*h(seed, i, j, 1))
            P.append((x, y, base+r*0.55, r))
            # mid layer, thinning away from the face
            r2 = 170*(0.8+0.4*h(seed, i, j, 2))
            P.append((x+60*(h(seed, i, j, 3)-0.5), y+40, base+T*0.42, r2))
    # the face: a row of masses at the front (y ~ 150), from the foot to the crest
    nf = int(L//170)
    for i in range(nf):
        x = -L/2 + (i+0.5+0.4*(h(seed, i, 7)-0.5))*L/nf
        r = 150*(0.8+0.4*h(seed, i, 8))
        P.append((x, 150.0, base+r*0.6, r))
        P.append((x+40*(h(seed, i, 9)-0.5), 170.0, base+T*0.45+80*h(seed, i, 10), r*1.05))
    # crest heads at three scales (unequal spacing), one tower
    for i in range(9):
        x = -L/2 + (i+0.15+0.7*h(seed, i, 11))*L/9
        r = 150*(0.85+0.35*h(seed, i, 12))
        P.append((x, 220.0+120*h(seed, i, 13), base+T*0.70+50*h(seed, i, 14), r))
    for i in range(15):
        x = -L/2 + (i+0.2+0.6*h(seed, i, 15))*L/15
        r = 85*(0.7+0.6*h(seed, i, 16))
        P.append((x, 200.0+200*h(seed, i, 17), base+T*0.80+60*h(seed, i, 18), r))
    for i in range(24):
        x = -L/2 + (i+0.2+0.6*h(seed, i, 19))*L/24
        r = 45*(0.7+0.6*h(seed, i, 20))
        top = base+T*0.85+40*h(seed, i, 21)
        P.append((x, 180.0+260*h(seed, i, 22), top, r))
    tx = -L*0.18
    for k in range(4):
        P.append((tx+10*k, 300.0, base+T*0.70+k*120, 150-18*k))
    return P


def ground_city(mats, n=7, span=900.0, y0=-300.0, cam_scale=1.0):
    """a band of simple blocks with roofs under the cloud (for the rain panel and the face's foot)"""
    objs = []
    for i in range(n):
        x = -span/2 + i*span/(n-1)
        objs += bgeo.building(300+i, x-14, y0, 28.0, 18.0, 5, ('plaster', 'brick', 'stone')[i % 3], mode, mats,
                              faces=('s',), look=look, wall_col=(BP['plaster_cream'], None, None)[i % 3])[0]
    return objs


mats = {}
P = a.panel
cmat = bcloud.mat_cloud('cloud', mode, look)

if P in ('face', 'three4', 'under', 'top', 'rain'):
    pts = bcloud.puffs_bank(L=2400.0, seed=4.0)
    cl = bcloud.cumulus_mesh('deck', pts, 600.0, res=14.0, lobe_cell=85.0, lobe_depth=24.0, seed=4.0, flat_band=90.0)
    cl.data.materials.append(cmat)
    # the land under it (a quiet stage: darker than the sky, hazed)
    land = bgeo.Acc(); land.quad((-20000, -20000, 0), (20000, -20000, 0), (20000, 20000, 0), (-20000, 20000, 0))
    land.build('land', blib.painted('land', 'plain', dict(c='#585266', bscale=0.02, dab=0.06), mode, dict(look, haze_D=9000.0, haze_max=0.6)))

if P == 'face':
    blib.camera((-200.0, -3300.0, 700.0), (0.0, 400.0, 1000.0), focal=30.0)
elif P == 'three4':
    blib.camera((1500.0, -1500.0, 300.0), (-150.0, 350.0, 880.0), focal=28.0)
elif P == 'under':
    blib.camera((-250.0, 150.0, 330.0), (-600.0, 900.0, 620.0), focal=22.0)
elif P == 'top':
    blib.camera((-1900.0, -1500.0, 2300.0), (0.0, 350.0, 1150.0), focal=30.0)
elif P == 'rain':
    # threads from the base to the roofs of the block row below the face's foot
    mats_g = {}
    objs = []
    roofs = []
    for i in range(7):
        x = -330 + i*110
        objs += bgeo.building(400+i, x-14, 300.0, 28.0, 18.0, 6, ('plaster', 'brick', 'stone')[i % 3], mode, mats_g,
                              faces=('s',), look=look, wall_col=(BP['plaster_rose'], None, None)[i % 3])[0]
        roofs.append((x+4*(i % 2), 309.0, 24.0))
    tops = [(x, y, 595.0) for (x, y, z) in roofs]
    thr = blib.mat_emit('thread', BP['honey'], strength=1.0, alpha=0.35)
    bead = blib.mat_emit('bead', BP['honey'])
    bcloud.rain_threads('rain', tops, [z for (x, y, z) in roofs], thr, bead, beads=7, width=0.55, bead_r=1.25)
    blib.camera((0.0, -260.0, 30.0), (0.0, 320.0, 260.0), focal=24.0)
elif P == 'seed':
    pts = bcloud.puffs_cumulus(w=336.0, d=150.0, base=300.0, seed=7.0, tower=False, n_heads=(4, 0, 0))
    cl = bcloud.cumulus_mesh('seed', pts, 300.0, res=7.0, lobe_cell=40.0, lobe_depth=8.0, seed=7.0)
    cl.data.materials.append(bcloud.mat_cloud('seed', mode, look, c=dict(glow_k=0.45, seam_k=0.5, ao_d=20.0, dab=12.0, base=300.0, thick=150.0), scale=0.4))
    # motes rising from below, leaning 35 deg with the wind, in proportion to height
    mot = bgeo.Acc()
    for lane in range(5):           # five lanes of motes from the 2017 roof (x 0, z 20), leaning 35 deg with the wind
        for i in range(10):
            t = (i+0.5*blib.hsh(lane, i))/10
            z = 20 + 280*t**1.5
            x = -40 + lane*14 + z*math.tan(math.radians(35))*0.6 - 30
            r = 1.4+1.2*blib.hsh(lane, i, 3.0)
            bpeople.ellipsoid(mot, (x, -10+lane*4.0, z), r*(1+0.6*t), r*(1+0.6*t), r*(1+0.6*t), seg=8, rings=5)
    mot.build('motes', blib.mat_emit('mote', BP['honey']), smooth=True)
    land = bgeo.Acc(); land.quad((-6000, -6000, 0), (6000, -6000, 0), (6000, 6000, 0), (-6000, 6000, 0))
    land.build('land', blib.painted('land', 'plain', dict(c='#5E5868', bscale=0.02, dab=0.06), mode, look))
    blib.camera((-60.0, -640.0, 200.0), (0.0, 0.0, 280.0), focal=50.0)
elif P == 'film':
    # the spreading film: a thin sheet (a disc sector) with a lobed arc front, seen from just below and in front
    R = 9000.0
    acc = bgeo.Acc()
    nr, na = 60, 220
    for i in range(nr+1):
        for j in range(na+1):
            r = R*i/nr
            th = math.radians(-35+70*j/na)
            x, y = r*math.sin(th), -r*math.cos(th)+R
            z = 600.0 + 9.0*math.sin(x/140.0+math.cos(y/170.0))*math.cos(y/120.0) - 14.0*min(1.0, r/400.0)
            acc.V.append(np.array([x, y, z]))
    for i in range(nr):
        for j in range(na):
            o = i*(na+1)+j
            acc.face([o, o+1, o+na+2, o+na+1])
    sheet = acc.build('film', None, smooth=True)
    fm = bcloud.mat_cloud('film', mode, look, scale=1.6, c=dict(glow_k=0.6, seam_k=0.0, edge=0.0, opacity=0.68, haze_D=12000.0, base=560.0, thick=60.0, under='#8E6A60', under_b='#B08260'))
    sheet.data.materials.append(fm)
    # the lobed front: a continuous roll of heads 20-60 m tall every 60-150 m along the arc, overlapping (never beads)
    pts = []
    th = -35.0
    i = 0
    while th < 35.0:
        x, y = R*math.sin(math.radians(th)), -R*math.cos(math.radians(th))+R
        r = 34+26*blib.hsh(i, 5.0)
        pts.append((x, y, 600.0+r*0.35, r))
        ux, uy = math.sin(math.radians(th)), -math.cos(math.radians(th))
        pts.append((x-ux*r*0.9, y-uy*r*0.9, 600.0+r*0.1, r*0.9))
        th += math.degrees((r*0.9)/R)
        i += 1
    fr = bcloud.cumulus_mesh('front', pts, 590.0, res=6.0, lobe_cell=30.0, lobe_depth=6.0, seed=9.0, disp=0.5, squash=0.7)
    fr.data.materials.append(bcloud.mat_cloud('front', mode, look, c=dict(glow_k=0.35, seam_k=0.3, ao_d=12.0, dab=10.0, base=590.0, thick=90.0), scale=0.3))
    land = bgeo.Acc(); land.quad((-20000, -20000, 0), (20000, -20000, 0), (20000, 20000, 0), (-20000, 20000, 0))
    land.build('land', blib.painted('land', 'plain', dict(c='#5E5868', bscale=0.02, dab=0.06), mode, look))
    blib.camera((-150.0, -1100.0, 330.0), (0.0, 900.0, 560.0), focal=24.0)

cold, warm = blib.render(a.out, P, twice=False)
print('STATS', json.dumps(dict(panel=P, mode=mode, cold_s=round(cold, 2))), flush=True)
