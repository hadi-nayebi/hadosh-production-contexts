"""Colour-script key for Act 3 (1:14-1:21): the night land from high above. The lights follow the land, the coast and
the roads in clusters (towns on the coast and at road junctions, lamps along the roads), never a scatter. Optional
honey points inside the white-blue clusters (the 'cognitive' beat). Positions are designed and hashed, not random.
usage: python3.13 cs_night.py OUT [--honey 0.0] [--res 960 540]"""
import sys, os, math, argparse
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
import bpy
import blib, bgeo, bpeople
from blib import BP, hsh

ap = argparse.ArgumentParser()
ap.add_argument('out')
ap.add_argument('--honey', type=float, default=0.0)
ap.add_argument('--res', type=int, nargs=2, default=(960, 540))
a = ap.parse_args([x for x in sys.argv[1:] if x != '--'])
os.environ.setdefault('ACT', '3')
import acts
look = acts.look(dict(haze_D=60000.0, haze_max=0.75))
sc = blib.new_scene('night', 'cycles', a.res[0], a.res[1])
blib.set_engine(sc, 'paint', spp=16)
acts.sky()


def coast_y(x):
    return 1800.0*math.sin(x/9000.0) + 600.0*math.sin(x/2700.0+1.0) + 250.0*math.sin(x/1100.0+2.0)


# land (north of the coast) and sea, as one grid with a colour by side
n = 220
xs = np.linspace(-60000, 60000, n); ys = np.linspace(-30000, 90000, n)
land, sea = bgeo.Acc(), bgeo.Acc()
for i in range(n-1):
    for j in range(n-1):
        cx, cy = (xs[i]+xs[i+1])/2, (ys[j]+ys[j+1])/2
        acc = land if cy > coast_y(cx) else sea
        acc.quad((xs[i], ys[j], 0), (xs[i+1], ys[j], 0), (xs[i+1], ys[j+1], 0), (xs[i], ys[j+1], 0))
land.build('land', blib.painted('land', 'plain', dict(c='#3E4258', bscale=0.0004, dab=0.10), 'paint', look))
sea.build('sea', blib.mat_emit('sea', '#1C2238'))
# towns: on the coast every ~7 km (sizes by a designed rhythm), inland at road junctions
SIZES = (1.0, 0.5, 0.75, 0.4, 0.9, 0.55, 0.35, 0.8)
towns = []
for k, x in enumerate(np.arange(-56000, 56000, 7000.0)):
    towns.append((x + 1200*hsh(k, 1.0), coast_y(x) + 500, SIZES[k % 8]))
for k, (x, y) in enumerate(((-30000, 12000), (-12000, 18000), (6000, 11000), (24000, 20000), (-44000, 26000), (40000, 30000), (0, 34000))):
    towns.append((x, y, SIZES[(k+3) % 8]*0.8))
roads = [(towns[i], towns[i+1]) for i in range(len(towns)-8)]
inl = towns[-7:]
for k, t in enumerate(inl):                      # each inland town joins the two nearest coast towns
    d = sorted(towns[:-7], key=lambda c: (c[0]-t[0])**2+(c[1]-t[1])**2)
    roads += [(t, d[0]), (t, d[1])]
pts_w, pts_h = bgeo.Acc(), bgeo.Acc()
for k, (x, y, s) in enumerate(towns):
    R = 900.0*s+300.0
    step = 140.0
    for u in np.arange(-R, R, step):
        for v in np.arange(-R, R, step):
            r = math.hypot(u, v)/R
            if r > 1.0 or hsh(k, u, v) > (1.0-r)**0.8*0.85:
                continue
            p = (x+u+40*hsh(u, v, 2.0), y+v+40*hsh(u, v, 3.0), 2.0)
            honey = a.honey > 0 and hsh(k, u, v, 9.0) < a.honey*(1.0-r)
            bpeople.ellipsoid(pts_h if honey else pts_w, p, 85, 85, 12, seg=6, rings=3)
for k, ((x0, y0, _), (x1, y1, _)) in enumerate(roads):
    L = math.hypot(x1-x0, y1-y0)
    for t in np.arange(0.0, 1.0, 420.0/L):
        bpeople.ellipsoid(pts_w, (x0+(x1-x0)*t, y0+(y1-y0)*t, 2.0), 55, 55, 8, seg=6, rings=3)
pts_w.build('lights_white', blib.mat_emit('lw', BP['electric'], strength=2.2))
if pts_h.F:
    pts_h.build('lights_honey', blib.mat_emit('lh', BP['honey'], strength=1.6))
blib.camera((0.0, -42000.0, 30000.0), (0.0, 20000.0, 0.0), focal=30.0)
blib.render(a.out, 'night', twice=False)
