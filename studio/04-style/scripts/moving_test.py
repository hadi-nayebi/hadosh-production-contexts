"""Quadrillion stage 3: the moving test (review-style-v1 SF1 6; brief item 3).

2.0 s of C1 at 10 fps (0:03.0-0:04.9, 20 frames) through SF1's camera move with the real materials: the underside and
the stage built once for the shot (static in the world, as production builds them), the camera, the hero line and the
rising words updated per frame. Checks:
- swimming surfaces: none by construction (static geometry, per-vertex thickness fixed in the world); inspected on the
  sequence and on a frame-difference strip;
- glyph and mote flicker at 16 spp + OIDN: the same frame rendered with Cycles seeds 0 and 1; a moving element samples
  a fresh noise pattern every frame, so the seed-to-seed difference on its pixels is the flicker it will show;
- crawling thin threads: SF4's rain shafts, the same seed test (sf4 is rendered by moving_test.py threads).
Usage: python3.13 moving_test.py [frames|seeds]
"""
import sys
import os
import math
import time
import runpy
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
os.environ['SF_BUILD_ONLY'] = '1'
os.environ['SF_UNDER_R0'] = '300'
g = runpy.run_path(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'sf1_hero.py'))
import bpy
import sflib as L
import sfchar as C
import campath
import world as Wd
import c1_c2 as P12
from mathutils import Matrix

OUT = '/tmp/sf/move'
os.makedirs(OUT, exist_ok=True)
sc = bpy.context.scene
camo = sc.camera
hero = g['hero']
wobjs = g['wobjs']
m_hero = g['m_hero']


def set_cam(t):
    p, pitch, yaw, f = campath.cam_at(t)
    cam = L.Cam(p, pitch, yaw, f)
    camo.data.lens = f
    R, U, F = cam.right, cam.up, cam.fwd
    camo.matrix_world = Matrix(((R[0], U[0], -F[0], p[0]), (R[1], U[1], -F[1], p[1]), (R[2], U[2], -F[2], p[2]), (0, 0, 0, 1)))
    return cam


def set_hero(t):
    h = P12.h(t)
    em_m = h/45.0/1.28
    hero.data.size = em_m*L.em_factor('lora')
    hero.location = (Wd.XW, 0.0, min(h, 600.0-0.55*h/45.0))


def hero_clear(cam):
    bpy.context.view_layer.update()
    dg = bpy.context.evaluated_depsgraph_get()
    ev = hero.evaluated_get(dg)
    me = ev.to_mesh()
    vv = np.array([ev.matrix_world @ v.co for v in me.vertices])
    ev.to_mesh_clear()
    sx, sy, sz = cam.px(vv)
    em_px = hero.data.size/L.em_factor('lora')*cam.fpx/float(np.mean(sz))
    return (float(sx.min())-em_px, float(sy.min())-em_px, float(sx.max())+em_px, float(sy.max())+em_px)


def rebuild_words(cam, t):
    global wobjs
    for o in wobjs:
        bpy.data.objects.remove(o, do_unlink=True)
    items = C.declutter(cam, C.rising_words(cam, t, Wd.LANES, 0.95, clear_box=hero_clear(cam)))
    wobjs = C.build_words(cam, items, prefix='w%04d' % int(t*100))
    return len(items)


mode = sys.argv[1] if len(sys.argv) > 1 else 'frames'
log = []
if mode == 'frames':
    for i in range(20):
        t = 3.0+0.1*i
        t0 = time.time()
        cam = set_cam(t); set_hero(t); n = rebuild_words(cam, t)
        sc.render.filepath = f'{OUT}/f{i:02d}.png'
        bpy.ops.render.render(write_still=True)
        log.append((round(t, 2), n, round(time.time()-t0, 1)))
        print('frame', i, log[-1], flush=True)
elif mode == 'options':                 # the words' flicker at 32 spp, and at 16 spp without the denoiser
    t = 4.5
    cam = set_cam(t); set_hero(t); rebuild_words(cam, t)
    for tag, spp, dn in (('s32', 32, True), ('nodn', 16, False)):
        sc.cycles.samples = spp; sc.cycles.use_denoising = dn
        for sd in (0, 1):
            sc.cycles.seed = sd
            sc.render.filepath = f'{OUT}/opt_{tag}_{sd}.png'
            t0 = time.time(); bpy.ops.render.render(write_still=True); log.append((tag, sd, round(time.time()-t0, 1)))
    L.render_mask(f'{OUT}/mask_words_opt.png', [o for o in wobjs])
elif mode == 'options2':                # no denoiser at 32 and 64 spp: time and flicker
    t = 4.5
    cam = set_cam(t); set_hero(t); rebuild_words(cam, t)
    sc.cycles.use_denoising = False
    for tag, spp in (('nd32', 32), ('nd64', 64)):
        sc.cycles.samples = spp
        for sd in (0, 1):
            sc.cycles.seed = sd
            sc.render.filepath = f'{OUT}/opt_{tag}_{sd}.png'
            t0 = time.time(); bpy.ops.render.render(write_still=True); log.append((tag, sd, round(time.time()-t0, 1)))
    sc.cycles.samples = 16; sc.cycles.use_denoising = True
    for sd in (0, 1):                       # the reference: 16 spp + OIDN, timed the same way
        sc.cycles.seed = sd
        sc.render.filepath = f'{OUT}/opt_dn16_{sd}.png'
        t0 = time.time(); bpy.ops.render.render(write_still=True); log.append(('dn16', sd, round(time.time()-t0, 1)))
elif mode == 'seeds':
    for t in (3.5, 4.5):
        cam = set_cam(t); set_hero(t); rebuild_words(cam, t)
        for sd in (0, 1):
            sc.cycles.seed = sd
            sc.render.filepath = f'{OUT}/seed_{int(t*10)}_{sd}.png'
            bpy.ops.render.render(write_still=True)
        # masks: the words and motes, the hero line, the underside
        L.render_mask(f'{OUT}/mask_words_{int(t*10)}.png', [o for o in wobjs])
        L.render_mask(f'{OUT}/mask_hero_{int(t*10)}.png', [hero])
        L.render_mask(f'{OUT}/mask_under_{int(t*10)}.png', [bpy.data.objects['deck_underside']])
        sc.cycles.seed = 0
with open(f'{OUT}/log_{mode}.txt', 'w') as f:
    f.write(repr(log))
