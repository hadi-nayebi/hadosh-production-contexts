"""cloud TD pass: the deck over the city seen from the street (the client's picture). Deck only, no city, so the
cloud read and its cost are judged alone. usage: python3.13 deck_test.py OUTDIR [--res 960 540] [--tag a]"""
import sys, os, time, json, argparse
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
import bpy
import blib
import cloud2

ap = argparse.ArgumentParser()
ap.add_argument('outdir')
ap.add_argument('--res', type=int, nargs=2, default=(960, 540))
ap.add_argument('--tag', default='a')
ap.add_argument('--views', default='street,up')
ap.add_argument('--x1', type=float, default=7000.0)
a = ap.parse_args([x for x in sys.argv[1:] if x != '--'])
os.makedirs(a.outdir, exist_ok=True)
sc = blib.new_scene('decktest', 'cycles', a.res[0], a.res[1])
blib.set_engine(sc, 'paint', spp=16)
blib.sky_world(blib.SKY_DUSK_W, blib.SKY_DUSK_E, light_k=0.0, west=(-0.86, -0.38))
cam = np.array([3.3, -8.6, 1.5])
t0 = time.time()
pools = [(-260.0, 1150.0, 150.0), (420.0, 1650.0, 120.0), (-60.0, 2500.0, 170.0)]
obs, st = cloud2.build_deck(cam if a.x1 > 6000 else np.array([3800.0, -600.0, 40.0]), -7000.0, a.x1, 250.0, 16000.0, pools_at=pools if a.x1 > 6000 else ())
tb = time.time()-t0
# a dark ground plane to the horizon (the city's place), so the haze and horizon read
g = bpy.data.meshes.new('ground'); g.from_pydata([(-4e4, -2e3, 0), (4e4, -2e3, 0), (4e4, 4e4, 0), (-4e4, 4e4, 0)], [], [(0, 1, 2, 3)])
go = bpy.data.objects.new('ground', g); sc.collection.objects.link(go)
g.materials.append(blib.mat_emit('ground', '#4A4258'))
stats = dict(build_s=round(tb, 1), bands=st)
CAMS = dict(cliff=((3800.0, -600.0, 40.0), (-600.0, 900.0, 640.0), 28.0), street=((3.3, -8.6, 1.5), (-1.2, 30.0, 10.6), 24.0), up=((3.3, -8.6, 1.5), (-20.0, 30.0, 45.0), 20.0))
for v in a.views.split(','):
    loc, at, f = CAMS[v]
    blib.camera(loc, at, focal=f, name='cam_'+v)
    out = os.path.join(a.outdir, f'{a.tag}_{v}.png')
    cold, _ = blib.render(out, v, twice=False)
    stats[v] = dict(render_s=round(cold, 2), cpu_s=round(blib.LAST_CPU[0], 2))
json.dump(stats, open(os.path.join(a.outdir, f'{a.tag}_stats.json'), 'w'), indent=1)
print('STATS', json.dumps(stats), flush=True)
