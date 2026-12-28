"""Render-rule test: the same small scene under each render rule, timed at 1920x1080 on the 4-core CPU.

Scene: an old-town street corner at dusk running north to the quay; brick and plaster blocks with real openings,
cobbles, a lamp, quay trees, the river, the far bank with a clock tower, one cumulus of the token cloud over the
far bank, one person on the pavement looking up from her phone, one rising word ("is it open?") over the roadway.

usage: python3.13 rr_test.py MODE OUT [--spp N] [--denoise] [--kuwahara] [--res W H] [--once] [--save BLEND]
MODE: emit | real | eevee | paint | toon
"""
import sys
import os
import math
import argparse
import json
import time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
import bpy
import blib
import bgeo
import bpeople
import bcloud
from blib import BP

ap = argparse.ArgumentParser()
ap.add_argument('mode')
ap.add_argument('out')
ap.add_argument('--spp', type=int, default=16)
ap.add_argument('--denoise', action='store_true')
ap.add_argument('--kuwahara', type=float, default=0.0)
ap.add_argument('--res', type=int, nargs=2, default=(1920, 1080))
ap.add_argument('--once', action='store_true')
ap.add_argument('--save', default='')
ap.add_argument('--cam', default='corner')
ap.add_argument('--flat-tex', action='store_true')
ap.add_argument('--image-tex', action='store_true')
ap.add_argument('--aovis', action='store_true')
ap.add_argument('--ao', type=int, default=8)
ap.add_argument('--keyvis', action='store_true')
ap.add_argument('--no-cloud', action='store_true')
a = ap.parse_args([x for x in sys.argv[1:] if x != '--'])

mode = a.mode
blib.FLAT_TEX = 'image' if a.image_tex else a.flat_tex
look = dict(blib.LOOK_DUSK, ao_samples=(0 if a.aovis else a.ao), keyvis=a.keyvis, aovis=a.aovis)
t_build = time.time()
sc = blib.new_scene('rr_'+mode, 'eevee' if mode == 'eevee' else 'cycles', a.res[0], a.res[1])
blib.set_engine(sc, mode, spp=a.spp, denoise=a.denoise)
blib.sky_world(blib.SKY_DUSK_W, blib.SKY_DUSK_E, light_k=(0.9 if mode == 'real' else (0.0 if mode != 'eevee' else 0.0)),
               west=(-0.86, -0.38))
if mode in ('real', 'toon', 'eevee'):
    blib.key_lamp(look, strength=(3.4 if mode == 'real' else math.pi), angle_deg=10.0)

mats = {}
objs = []
if a.cam == 'corner':
    blib.camera((3.3, -8.6, 1.5), (-1.2, 30.0, 8.6), focal=24.0)
# ---- streets: the north-south street to the quay, a cross lane at y 12-18
objs += bgeo.street(mode, mats, -5.5, 5.5, -30.0, 27.0, pave_w=2.0, look=look)
# ---- east side (lit by the afterglow from the west): brick, then ochre plaster on the corner
objs += bgeo.building(1, 5.5, -30.0, 13.0, 20.0, 4, 'brick', mode, mats, faces=('w',), look=look, shop_faces=('w',))[0]
objs += bgeo.building(2, 5.5, -10.0, 13.0, 22.5, 5, 'plaster', mode, mats, faces=('w', 'n'), look=look, wall_col=BP['plaster_ochre'])[0]
# ---- west side (in shade): cream plaster, sage plaster
objs += bgeo.building(3, -18.5, -30.0, 13.0, 19.0, 4, 'plaster', mode, mats, faces=('e',), look=look, wall_col=BP['plaster_cream'], seed_off=3)[0]
objs += bgeo.building(4, -18.5, -11.0, 13.0, 23.5, 3, 'brick', mode, mats, faces=('e', 'n'), look=look, wall_col='#8E5848', seed_off=5)[0]
# ---- the quay: embankment, parapet, promenade trees
q = bgeo.Acc()
q.box((0.0, 31.0, -1.2), (80.0, 8.0, 2.6))       # promenade slab (top at 0.1)
q.box((0.0, 35.2, -1.0), (80.0, 0.5, 2.4))        # quay wall edge
q.box((0.0, 35.0, 0.55), (80.0, 0.45, 0.9))       # parapet
for x in np.arange(-38, 39, 4.0):
    q.box((x, 35.0, 1.05), (0.55, 0.55, 0.15))
if 'pave' in mats:
    objs.append(q.build('quay', mats['pave']))
for i, x in enumerate((-12.0, 9.0, 21.0)):
    objs += bgeo.tree(mode, mats, x, 32.5, h=7.5, crown=2.8, look=look, tid=i)
objs += bgeo.lamp_post(mode, mats, 4.5, 4.0, look=look)
objs += bgeo.lamp_post(mode, mats, -4.5, 30.5, look=look)
# ---- the river and the far bank (lower detail, hazed)
wat = blib.mat_water('water', mode, look)
w = bgeo.Acc(); w.quad((-3000, 35.4, -0.6), (3000, 35.4, -0.6), (3000, 600, -0.6), (-3000, 600, -0.6))
objs.append(w.build('river', wat))
far_look = dict(look, haze_D=230.0, haze_max=0.80)
fb = [(-160, 6, 'plaster', BP['plaster_rose']), (-128, 5, 'plaster', BP['plaster_cream']), (-100, 7, 'stone', None),
      (-64, 5, 'brick', None), (-40, 6, 'plaster', BP['plaster_sage']), (-12, 5, 'plaster', BP['plaster_ochre']),
      (14, 6, 'stone', None), (46, 5, 'brick', '#8E5848'), (72, 6, 'plaster', BP['plaster_cream']), (100, 5, 'plaster', BP['plaster_rose'])]
mats_far = {}
for i, (x, fl, st, wc) in enumerate(fb):
    objs += bgeo.building(20+i, x, 205.0, 25.0, 16.0, fl, st, mode, mats_far, faces=('s',), look=far_look, wall_col=wc, r=0.5, seed_off=i)[0]
for k in list(mats_far):
    mats_far[k].name = 'far_'+mats_far[k].name
gb = bgeo.Acc(); gb.box((0, 203.0, -0.5), (900, 8, 1.4))
objs.append(gb.build('far_quay', blib.painted('far_pave', 'plain', dict(c=BP['pave']), mode, far_look)))
# the landmark: a clock tower (stone) with a copper-green pyramid roof
t = bgeo.Acc()
bgeo.prism(t, bgeo.rrect(-36, 222, -26, 232, 0.6), 0, 46)
bgeo.prism(t, bgeo.rrect(-36.6, 221.4, -25.4, 232.6, 0.6), 46, 47.2)
if 'tower' not in mats:
    mats['tower'] = blib.painted('tower', 'stone', dict(c1='#CDBEA6', c2='#BFAF96', bw=1.1, rh=0.5), mode, far_look)
    mats['copper'] = blib.painted('copper', 'plain', dict(c='#6E9A88', bscale=0.5, dab=0.1), mode, far_look)
    mats['clock'] = blib.mat_emit('clockface', '#F1DDB0')
objs.append(t.build('tower', mats['tower'], smooth=True))
pr = bgeo.Acc()
pr.V += [np.array(p, float) for p in ((-36.8, 221.2, 47.2), (-25.2, 221.2, 47.2), (-25.2, 232.8, 47.2), (-36.8, 232.8, 47.2), (-31, 227, 60))]
for f in ((0, 1, 4), (1, 2, 4), (2, 3, 4), (3, 0, 4)):
    pr.face(list(f))
objs.append(pr.build('spire', mats['copper']))
ck = bgeo.Acc()
import bpeople as _bp
_bp.ellipsoid(ck, (-31, 221.85, 39.0), 2.4, 0.15, 2.4, seg=24, rings=8)
objs.append(ck.build('clock', mats['clock'], smooth=True))

# ---- the cloud: one cumulus of the token deck over the far bank (base 600 m)
P = bcloud.puffs_cumulus(w=760.0, d=400.0, base=600.0, seed=2.0, tower=False, n_heads=(6, 12, 14))
P = [(x-380.0, y+1700.0, z, r) for (x, y, z, r) in P]
if not a.no_cloud:
    cl = bcloud.cumulus_mesh('cloud', P, 600.0, res=12.0, lobe_cell=70.0, lobe_depth=30.0, seed=2.0, disp=1.15)
    cl.data.materials.append(bcloud.mat_cloud('cloud', mode, look))
    objs.append(cl)

# ---- the person, looking up from her phone; the word rising from the phone over the roadway
bpeople.person('her', 'lookup', 'curious', origin=(4.1, -1.4, 0.14), yaw_deg=-28.0, mode=mode, look=look)
txt = blib.mat_emit('word', BP['cream_light'])
from sflib import text_obj
em = 0.50     # 0.50 m at 9.6 m depth, 24 mm: em 66.7 px (>= 63); set against the shaded brick between floors 1 and 2
text_obj('word', 'is it open?', 'lora', em, (-2.2, 0.4, 2.86), (1, 0, 0), (0, 0, 1), txt)
bpy.data.objects['word'].rotation_euler[2] = math.radians(-12)
bpy.data.objects['word'].rotation_euler[0] = math.radians(90)

# ---- the painterly variant: anisotropic Kuwahara in the compositor
if a.kuwahara > 0:
    sc.use_nodes = True if hasattr(sc, 'use_nodes') else None
    try:
        ng = bpy.data.node_groups.new('comp', 'CompositorNodeTree')
        sc.compositing_node_group = ng
        rl = ng.nodes.new('CompositorNodeRLayers')
        kw = ng.nodes.new('CompositorNodeKuwahara')
        for k, v in (('Size', a.kuwahara), ('Uniformity', 4), ('Sharpness', 0.5), ('Eccentricity', 1.0)):
            try:
                kw.inputs[k].default_value = v
            except Exception:
                pass
        try:
            kw.variation = 'ANISOTROPIC'
        except Exception:
            pass
        out = ng.nodes.new('NodeGroupOutput')
        ng.interface.new_socket('Image', in_out='OUTPUT', socket_type='NodeSocketColor')
        ng.links.new(rl.outputs['Image'], kw.inputs['Image'])
        ng.links.new(kw.outputs['Image'], out.inputs[0])
    except Exception as e:
        print('KUWAHARA SETUP FAILED', e)
        raise

if a.keyvis:
    import bshadow
    tk = time.time()
    for ob in list(bpy.context.scene.objects):
        if ob.type == 'MESH' and ob.name in ('road', 'pave', 'kerb', 'quay', 'river'):
            bshadow.subdivide_long(ob, 1.0 if ob.name != 'river' else 50.0)
    nv = bshadow.bake_keyvis(look['key_dir'], 10.0, 9, exclude=('cloud', 'river'))
    print('KEYVIS', nv, 'verts', round(time.time()-tk, 1), 's', flush=True)
if a.aovis:
    import bshadow
    tk = time.time()
    nv = bshadow.bake_aovis(1.4, 12, exclude=('cloud', 'river', 'word'), only=lambda ob: not (ob.name.startswith('b2') and not ob.name.startswith('b2_')))
    print('AOVIS', nv, 'verts', round(time.time()-tk, 1), 's', flush=True)
t_build = time.time()-t_build
cold, warm = blib.render(a.out, mode, twice=not a.once)
stats = dict(cpu_quiet_s=None if blib.LAST_CPU[0] is None else round(blib.LAST_CPU[0], 2), mode=mode, spp=a.spp, denoise=a.denoise, kuwahara=a.kuwahara, res=a.res, build_s=round(t_build, 2),
             cold_s=round(cold, 2), warm_s=None if warm is None else round(warm, 2))
print('STATS', json.dumps(stats), flush=True)
with open(a.out.replace('.png', '.json'), 'w') as f:
    json.dump(stats, f)
if a.save:
    blib.save_blend(a.save)
