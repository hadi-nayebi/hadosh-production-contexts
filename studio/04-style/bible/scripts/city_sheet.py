"""City and building design sheet panels (rendered in the chosen render rule; composed by compose_sheets.py).

  districts   the three districts side by side: old town (brick, sash windows, mansard), mid city (plaster in cream,
              ochre and sage, casements with shutters, clay-tile roofs), new town (pale stone, set-backs, flat roofs)
  landmarks   the landmark set: the clock tower (old town), the domed market hall (mid city), the stone bridge
  herblock    her block: 6 storeys of pale stone, top-floor double casements (2.8 m, 4.5 m pitch, centred 22 m up),
              a skylight over each top-floor room (roof 25.5 m)
  office      the 2017 building: a narrow old-town brick house with a green timber ground floor, cream window surrounds,
              two tall east casements lit by the brass lamp, a slate roof with one dormer: its own identity
  power       the power station (turbine hall, four banded stacks), pylon corridor, wires
  streams     the electron stream (plant -> pylon -> wire -> street lamps) beside the token stream (cloud -> thread -> roof)
usage: python3.13 city_sheet.py PANEL OUT [--mode paint] [--res W H]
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
import bgeo
import bpeople
import bcloud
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
sc = blib.new_scene('city_'+a.panel, 'cycles', a.res[0], a.res[1])
blib.set_engine(sc, mode, spp=a.spp)
blib.sky_world(blib.SKY_DUSK_W, blib.SKY_DUSK_E, west=(-0.86, -0.38))
mats = {}


def ground(c='#8A8290', size=3000):
    g = bgeo.Acc(); g.quad((-size, -size, 0), (size, -size, 0), (size, size, 0), (-size, size, 0))
    return g.build('ground', blib.painted('ground', 'stone', dict(c1=c, c2='#7E7684', joint='#6E6674', bw=0.9, rh=0.6, bscale=0.6), mode, look))


def pylon(acc, x, y, h=38.0, base=7.0, top=1.6):
    """a lattice pylon: four tapered legs, X bracing in 5 panels, two crossarms"""
    legs = [(-1, -1), (1, -1), (1, 1), (-1, 1)]
    def at(z):
        s = base + (top-base)*z/h
        return [(x+sx*s/2, y+sy*s/2, z) for (sx, sy) in legs]
    for i in range(4):
        p0 = np.array(at(0)[i]); p1 = np.array(at(h)[i])
        bpeople.lathe(acc, p0, p1, [(0, 0.18, 0.18), (1, 0.10, 0.10)], seg=4, cap=False)
    zs = np.linspace(0, h, 6)
    for k in range(5):
        A, B = at(zs[k]), at(zs[k+1])
        for i in range(4):
            j = (i+1) % 4
            bpeople.lathe(acc, A[i], B[j], [(0, 0.06, 0.06), (1, 0.06, 0.06)], seg=4, cap=False)
            bpeople.lathe(acc, A[j], B[i], [(0, 0.06, 0.06), (1, 0.06, 0.06)], seg=4, cap=False)
    for (zz, w) in ((h*0.78, 9.0), (h*0.93, 6.5)):
        acc.box((x, y, zz), (w, 0.5, 0.4))
    acc.box((x, y, h+1.2), (0.4, 0.4, 2.4))
    return [(x-4.3, y, h*0.78-1.2), (x+4.3, y, h*0.78-1.2), (x-3.1, y, h*0.93-1.2), (x+3.1, y, h*0.93-1.2)]


def catenary(p0, p1, sag, n=24):
    p0, p1 = np.asarray(p0, float), np.asarray(p1, float)
    return [p0+(p1-p0)*t - np.array([0, 0, sag*4*t*(1-t)]) for t in np.linspace(0, 1, n)]


def tube(acc, pts, r):
    for i in range(len(pts)-1):
        bpeople.lathe(acc, pts[i], pts[i+1], [(0, r, r), (1, r, r)], seg=6, cap=False)


P = a.panel
if P == 'districts':
    ground()
    objs = []
    objs += bgeo.building(1, -34.0, 0.0, 18.0, 14.0, 4, 'brick', mode, mats, faces=('s', 'w'), look=look, shop_faces=('s',))[0]
    objs += bgeo.building(2, -13.0, 0.0, 14.0, 14.0, 4, 'plaster', mode, mats, faces=('s', 'w'), look=look, wall_col=BP['plaster_cream'], shutters='#7E9478')[0]
    objs += bgeo.building(3, 1.5, 0.0, 12.0, 14.0, 5, 'plaster', mode, mats, faces=('s', 'w'), look=look, wall_col=BP['plaster_ochre'], shutters='#8C7A6A', seed_off=2)[0]
    objs += bgeo.building(4, 15.5, 0.0, 12.0, 14.0, 4, 'plaster', mode, mats, faces=('s', 'w'), look=look, wall_col=BP['plaster_sage'], shutters='#C8BBA2', seed_off=3)[0]
    objs += bgeo.building(5, 31.0, 0.0, 20.0, 16.0, 6, 'stone', mode, mats, faces=('s', 'w'), look=look)[0]
    objs += bgeo.building(6, 34.0, 4.0, 14.0, 10.0, 2, 'stone', mode, mats, faces=('s', 'w'), look=look, base_z=6*3.1+0.12, seed_off=6)[0]
    for i, x in enumerate((-20.0, 0.0, 22.0)):
        objs += bgeo.tree(mode, mats, x+5.5, -6.0, h=6.5, crown=2.3, look=look, tid=i)
    blib.camera((-30.0, -62.0, 9.0), (6.0, 6.0, 9.0), focal=30.0)
elif P == 'landmarks':
    ground('#7E7886')
    # river under the bridge
    wat = blib.mat_water('water', mode, look)
    w = bgeo.Acc(); w.quad((-400, 20, 0.05), (400, 20, 0.05), (400, 70, 0.05), (-400, 70, 0.05)); w.build('river', wat)
    st = blib.painted('lm_stone', 'stone', dict(c1='#CDBEA6', c2='#BFAF96', bw=1.1, rh=0.5), mode, look)
    cop = blib.painted('copper', 'plain', dict(c='#6E9A88', bscale=0.6, dab=0.1), mode, look)
    # clock tower
    t = bgeo.Acc()
    bgeo.prism(t, bgeo.rrect(-42, -5, -32, 5, 0.6), 0, 46)
    bgeo.prism(t, bgeo.rrect(-42.6, -5.6, -31.4, 5.6, 0.6), 46, 47.2)
    t.build('tower', st, smooth=True)
    pr = bgeo.Acc()
    pr.V += [np.array(p, float) for p in ((-42.8, -5.8, 47.2), (-31.2, -5.8, 47.2), (-31.2, 5.8, 47.2), (-42.8, 5.8, 47.2), (-37, 0, 60))]
    for f in ((0, 1, 4), (1, 2, 4), (2, 3, 4), (3, 0, 4)):
        pr.face(list(f))
    pr.build('spire', cop)
    ck = bgeo.Acc(); bpeople.ellipsoid(ck, (-37, -5.15, 39.0), 2.4, 0.15, 2.4, seg=24, rings=8)
    ck.build('clock', blib.mat_emit('clock', '#F1DDB0'), smooth=True)
    # domed market hall: a rotunda, a dome, a lantern
    rot = bgeo.Acc()
    bgeo.prism(rot, [(-6+11*math.cos(a_), 0+11*math.sin(a_)) for a_ in np.linspace(0, 2*math.pi, 40, endpoint=False)], 0, 13)
    rot.build('rotunda', blib.painted('rot', 'plaster', dict(c=BP['plaster_cream']), mode, look), smooth=True)
    dm = bgeo.Acc(); bpeople.ellipsoid(dm, (-6, 0, 13.0), 11.6, 11.6, 9.0, seg=40, rings=16)
    dm.build('dome', cop, smooth=True)
    ln = bgeo.Acc(); bgeo.prism(ln, [(-6+1.6*math.cos(a_), 1.6*math.sin(a_)) for a_ in np.linspace(0, 2*math.pi, 12, endpoint=False)], 21.5, 25.0)
    ln.build('lantern', st, smooth=True)
    # arched stone bridge over the river (x 10..60)
    br = bgeo.Acc()
    br.box((35, 45, 6.2), (56, 8, 1.2))
    for k in range(3):
        cx = 18 + k*17
        for i in range(12):
            a0, a1 = math.pi*i/12, math.pi*(i+1)/12
            p0 = np.array([cx+7*math.cos(a0), 41.5, 5.6*math.sin(a0)])
            p1 = np.array([cx+7*math.cos(a1), 41.5, 5.6*math.sin(a1)])
            br.box((p0+p1)/2, (np.linalg.norm(p1-p0)+0.2, 7.0, 1.0), R=bpeople.rot_to(np.cross(p1-p0, (0, 1, 0))))
        if k < 2:
            br.box((cx+8.5, 45, 2.8), (3.0, 8, 5.6))
    br.box((35, 41.2, 7.3), (56, 0.4, 1.0)); br.box((35, 48.8, 7.3), (56, 0.4, 1.0))
    br.build('bridge', st)
    blib.camera((-5.0, -128.0, 14.0), (8.0, 20.0, 20.0), focal=28.0)
elif P == 'herblock':
    ground()
    # 6 storeys, floor 3.6 m -> top-floor windows centred 22 m; roof 25.5 m
    objs = bgeo.building(10, -11.0, 0.0, 22.5, 14.0, 6, 'stone', mode, mats, faces=('s', 'w'), look=look, fh=3.95,
                         top_casement=True, skylights=True, wall_col='#D7CDB9')[0]
    for i, x in enumerate((-15.0, 16.0)):
        bgeo.tree(mode, mats, x, -6.0, h=7.0, crown=2.6, look=look, tid=i)
    blib.camera((-28.0, -42.0, 11.0), (2.0, 4.0, 14.0), focal=30.0)
elif P == 'office':
    ground()
    objs = bgeo.building(20, -5.0, 0.0, 9.0, 11.0, 4, 'brick', mode, mats, faces=('e', 's'), look=look, office2017=True,
                         wall_col='#A0563E')[0]
    objs += bgeo.building(21, -5.0, 11.4, 10.0, 12.0, 4, 'plaster', mode, mats, faces=('e',), look=look, wall_col=BP['plaster_cream'])[0]
    objs += bgeo.building(22, -5.0, -12.4, 10.0, 12.0, 5, 'brick', mode, mats, faces=('e',), look=look, wall_col='#86503F', seed_off=4)[0]
    bgeo.lamp_post(mode, mats, 7.5, -3.0, look=look)
    blib.camera((22.0, -18.0, 4.0), (0.0, 4.0, 8.5), focal=28.0)
elif P == 'power':
    ground('#7A7484', 6000)
    hall = bgeo.building(30, -60.0, -20.0, 90.0, 34.0, 1, 'brick', mode, mats, faces=('s', 'e'), look=look, fh=22.0, hall=True,
                         wall_col='#8E5A48')[0]
    stk = blib.painted('stack', 'plain', dict(c='#B8AA9C', bscale=0.3, dab=0.08), mode, look)
    band = blib.painted('stackband', 'plain', dict(c='#8E6A5E', bscale=0.5), mode, look)
    for i in range(4):
        sx = -45 + i*22
        s = bgeo.Acc()
        bpeople.lathe(s, (sx, 30, 0), (sx, 30, 220), [(0, 6.0, 6.0), (1, 4.2, 4.2)], seg=24)
        s.build(f'stack{i}', stk, smooth=True)
        b2 = bgeo.Acc()
        for z in (150, 200):
            bpeople.lathe(b2, (sx, 30, z), (sx, 30, z+6), [(0, 6.0-1.8*z/220+0.1, 6.0-1.8*z/220+0.1), (1, 6.0-1.8*(z+6)/220+0.1, 6.0-1.8*(z+6)/220+0.1)], seg=24)
        b2.build(f'stackb{i}', band, smooth=True)
    py = bgeo.Acc(); wires = bgeo.Acc()
    arms = []
    for k, x in enumerate((70.0, 200.0, 330.0, 460.0)):
        arms.append(pylon(py, x, -40.0 - k*40.0))
    py.build('pylons', blib.painted('steel', 'plain', dict(c='#6E6A78', bscale=2.0), mode, look))
    for k in range(3):
        for j in range(4):
            tube(wires, catenary(arms[k][j], arms[k+1][j], 6.0), 0.12)
    wires.build('wires', blib.mat_emit('wire', '#8C96A8'))
    blib.camera((250.0, -330.0, 40.0), (80.0, 10.0, 85.0), focal=26.0)
elif P == 'streams':
    ground('#7A7484', 6000)
    # left: electron stream: a pylon, wires to a street of lamps; pale blue pulses along the wires
    py = bgeo.Acc(); wires = bgeo.Acc(); pulses = bgeo.Acc()
    A = pylon(py, -120.0, 120.0, h=34.0)
    py.build('pylon', blib.painted('steel', 'plain', dict(c='#6E6A78', bscale=2.0), mode, look))
    posts = [(-60.0+k*16.0, 40.0) for k in range(4)]
    pp = bgeo.Acc()
    for (x, y) in posts:
        bpeople.lathe(pp, (x, y, 0), (x, y, 9.0), [(0, 0.16, 0.16), (1, 0.12, 0.12)], seg=8)
        pp.box((x, y, 9.0), (1.4, 0.2, 0.2))
    pp.build('posts', blib.painted('postw', 'plain', dict(c='#6A5448', bscale=3.0), mode, look))
    prev = A[0]
    for (x, y) in posts:
        c = catenary(prev, (x-0.6, y, 8.9), 1.6 if prev is not A[0] else 4.0)
        tube(wires, c, 0.09)
        for t in (0.35, 0.75):
            q = c[int(t*(len(c)-1))]
            bpeople.ellipsoid(pulses, q, 1.6, 1.6, 0.7, seg=10, rings=6, R=bpeople.rot_to(np.array(c[-1])-np.array(c[0])) @ np.array([[0, 0, 1], [0, 1, 0], [-1, 0, 0]]))
        prev = (x-0.6, y, 8.9)
    wires.build('wires', blib.mat_emit('wire', '#B4C4DC'))
    pulses.build('pulses', blib.mat_emit('pulse', BP['electric'], strength=1.0), smooth=True)
    objs = []
    for i, x in enumerate((-64.0, -40.0)):
        objs += bgeo.building(50+i, x, 48.0, 18.0, 12.0, 4, ('brick', 'plaster')[i], mode, mats, faces=('s',), look=look,
                              wall_col=(None, BP['plaster_cream'])[i], lit_frac=0.7)[0]
    # right: token stream: one cumulus base above, threads to roofs, beads sliding, rooms warming
    pts = bcloud.puffs_cumulus(w=300.0, d=150.0, base=150.0, seed=11.0, tower=False)
    pts = [(x+70.0, y+140.0, z, r) for (x, y, z, r) in pts]
    cl = bcloud.cumulus_mesh('cloud', pts, 150.0, res=7.0, lobe_cell=35.0, lobe_depth=10.0, seed=11.0)
    cl.data.materials.append(bcloud.mat_cloud('cloud', mode, look, scale=0.4, c=dict(dab=14.0, ao_d=20.0)))
    roofs = []
    for i, x in enumerate((22.0, 46.0, 70.0)):
        objs += bgeo.building(60+i, x, 48.0, 18.0, 12.0, 4, ('stone', 'plaster', 'brick')[i], mode, mats, faces=('s',), look=look,
                              wall_col=(None, BP['plaster_rose'], None)[i], lit_frac=0.7)[0]
        for k in range(2):
            roofs.append((x+5+8*k, 54.0, 14.5))
    thr = blib.mat_emit('thread', BP['honey'], alpha=0.35)
    bead = blib.mat_emit('bead', BP['honey'])
    bcloud.rain_threads('rain', [(x, y+0*85, 146.0) for (x, y, z) in roofs], [z for (x, y, z) in roofs], thr, bead, beads=6, width=0.35, bead_r=0.8)
    blib.camera((0.0, -70.0, 18.0), (0.0, 60.0, 40.0), focal=24.0)

cold, warm = blib.render(a.out, P, twice=False)
print('STATS', json.dumps(dict(panel=P, mode=mode, cold_s=round(cold, 2))), flush=True)
