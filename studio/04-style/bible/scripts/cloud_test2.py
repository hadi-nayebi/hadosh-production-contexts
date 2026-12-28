"""cloud TD pass, round 2: one cell built once, rendered from every view the film needs, plus a contact sheet.
usage: python3.13 cloud_test2.py OUTDIR [--res 640 360] [--views face,below,contre,top,under,seed] [--tag t]
"""
import sys, os, time, json, argparse
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
import bpy
import blib
import cloud2

ap = argparse.ArgumentParser()
ap.add_argument('outdir')
ap.add_argument('--res', type=int, nargs=2, default=(640, 360))
ap.add_argument('--views', default='face,below,contre,top,under')
ap.add_argument('--tag', default='t')
ap.add_argument('--spp', type=int, default=16)
ap.add_argument('--layout', default='bank')
a = ap.parse_args([x for x in sys.argv[1:] if x != '--'])
os.makedirs(a.outdir, exist_ok=True)

sc = blib.new_scene('cloudtest', 'cycles', a.res[0], a.res[1])
blib.set_engine(sc, 'paint', spp=a.spp)
import acts
acts.sky()
look = acts.look()
W, base = 800.0, 600.0
views = a.views.split(',')
stats = {}


def build(layout, glow=0.0, pools=()):
    t0 = time.time()
    ms = cloud2.cell_masses(0.0, 0.0, base, W if layout != 'seed' else 340.0, layout)
    hs = cloud2.grow(ms, base, gens=cloud2.GENS)
    ob = cloud2.cloud_mesh('cloud_'+layout, hs, base, pools=pools)
    ob.data.materials.append(cloud2.mat_cloud2('cloud_'+layout, look, glow=glow))
    return ob, len(hs), time.time()-t0


CAMS = dict(
    face=((-250.0, -2800.0, 60.0), (0.0, 0.0, 720.0), 35.0),
    contre=((2500.0, 1300.0, 80.0), (0.0, 0.0, 720.0), 35.0),
    below=((700.0, -1300.0, 20.0), (0.0, 0.0, 640.0), 28.0),
    under=((80.0, -420.0, 2.0), (0.0, 40.0, 600.0), 20.0),
    top=((500.0, -1500.0, 1700.0), (0.0, 0.0, 700.0), 35.0),
    seed=((380.0, -1100.0, 560.0), (0.0, 0.0, 660.0), 35.0),
)
ob = None
if any(v != 'seed' for v in views):
    ob, nh, tb = build(a.layout, pools=[(-210.0, -70.0, 170.0), (95.0, 35.0, 90.0), (250.0, 150.0, 65.0)])
    stats['build'] = dict(heads=nh, verts=len(ob.data.vertices), boundary_edges=ob['boundary_edges'], build_s=round(tb, 2))
for v in views:
    if v == 'seed':
        if ob is not None:
            ob.hide_render = True
        ob2, nh, tb = build('seed', glow=0.30)
        stats['seed_build'] = dict(heads=nh, verts=len(ob2.data.vertices), build_s=round(tb, 2))
    loc, at, f = CAMS[v]
    blib.camera(loc, at, focal=f, name='cam_'+v)
    out = os.path.join(a.outdir, f'{a.tag}_{v}.png')
    cold, _ = blib.render(out, v, twice=False)
    stats[v] = dict(render_s=round(cold, 2), cpu_s=round(blib.LAST_CPU[0], 2))
json.dump(stats, open(os.path.join(a.outdir, f'{a.tag}_stats.json'), 'w'), indent=1)
from PIL import Image
ims = [Image.open(os.path.join(a.outdir, f'{a.tag}_{v}.png')).convert('RGB') for v in views]
cols = 3
w, h = ims[0].size
rows = (len(ims)+cols-1)//cols
sheet = Image.new('RGB', (w*cols, h*rows), (40, 36, 44))
for i, im in enumerate(ims):
    sheet.paste(im, ((i % cols)*w, (i//cols)*h))
sheet.save(os.path.join(a.outdir, f'{a.tag}_sheet.jpg'), quality=90)
print('STATS', json.dumps(stats), flush=True)
