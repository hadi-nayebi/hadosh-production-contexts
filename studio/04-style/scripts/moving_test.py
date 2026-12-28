"""Quadrillion stage 3: the moving test (review-style-v1 SF1 6; brief item 3).

2.0 s of C1 at 10 fps (0:03.0-0:04.9, 20 frames) through SF1's camera move with the real materials: the underside and
the stage built once for the shot (static in the world, as production builds them), the camera, the hero line and the
rising words updated per frame. Checks:
- swimming surfaces: none by construction (static geometry, per-vertex thickness fixed in the world); inspected on the
  sequence and on a frame-difference strip;
- glyph and mote flicker at 16 spp + OIDN: the same frame rendered with Cycles seeds 0 and 1; a moving element samples
  a fresh noise pattern every frame, so the seed-to-seed difference on its pixels is the flicker it will show;
- crawling thin threads: SF4's rain shafts, the same seed test (sf4 is rendered by moving_test.py threads).
Usage: python3.13 moving_test.py [frames|seeds|f30 i0 i1|layer]

v3 (review-style-v2 section 5): the words are decluttered over each word's whole life (sfchar.rising_words_coherent:
a conflict fades the loser out and back over 0.3 s or more; a word's text never changes); mode f30 renders the move at
30 fps and 1080p at the shot settings (16 spp, no denoiser), with the rising words and motes as their own layer at
64 spp (every other object a holdout, film transparent) composited over the base in linear light; mode 'layer'
measures that layer's flicker (seeds 0 and 1) and cost against words rendered in the base at 16 spp.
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


SLOTS = C.word_slots(Wd.LANES, 0.95)


def rebuild_words(cam, t, coherent=True):
    global wobjs
    for o in wobjs:
        bpy.data.objects.remove(o, do_unlink=True)
    if coherent:
        items = C.rising_words_coherent(cam, t, SLOTS, clear_box=hero_clear(cam))
    else:
        items = C.declutter(cam, C.rising_words(cam, t, Wd.LANES, 0.95, clear_box=hero_clear(cam)))
    wobjs = C.build_words(cam, items, prefix='w%05d' % int(round(t*1000)))
    return len(items)


def render_base_and_words(path_base, path_words, spp_base=16, spp_words=64, seed=0, skip_base=False):
    """the base (everything but the words, 16 spp, no denoiser) and the words layer (words and motes only, every other
    object a holdout, film transparent, spp_words); returns the two render times"""
    names = set(o.name for o in wobjs)
    sc.cycles.use_denoising = False
    sc.cycles.seed = seed
    for o in wobjs:
        o.hide_render = True
    sc.cycles.samples = spp_base
    sc.render.film_transparent = False
    sc.render.filepath = path_base
    tb = 0.0
    if not skip_base:                           # f30w: the base is unchanged by a words-only fix; keep its render
        t0 = time.time(); bpy.ops.render.render(write_still=True); tb = time.time()-t0
    for o in wobjs:
        o.hide_render = False
    hold = []
    for o in sc.objects:
        if o.name not in names and o.type in ('MESH', 'FONT', 'CURVE', 'META') and not o.hide_render:
            o.is_holdout = True; hold.append(o)
    sc.render.film_transparent = True
    sc.render.image_settings.color_mode = 'RGBA'
    sc.cycles.samples = spp_words
    if ADAPT:                                   # holdout pixels converge at once: adaptive sampling spends the samples on glyphs
        sc.cycles.use_adaptive_sampling = True; sc.cycles.adaptive_threshold = 0.01; sc.cycles.adaptive_min_samples = 16
    sc.render.filepath = path_words
    t0 = time.time(); bpy.ops.render.render(write_still=True); tw = time.time()-t0
    sc.cycles.use_adaptive_sampling = False
    for o in hold:
        o.is_holdout = False
    sc.render.film_transparent = False
    sc.render.image_settings.color_mode = 'RGB'
    return tb, tw


def setup_layers(spp_words=64):
    """two view layers: 'base' (everything but the words collection) and 'words' (the words collection; every other
    collection a holdout; its own sample count), joined by an Alpha Over in the compositor"""
    sc.cycles.use_denoising = False
    sc.cycles.samples = 16
    wc = bpy.data.collections.get('WORDS') or bpy.data.collections.new('WORDS')
    if wc.name not in sc.collection.children:
        sc.collection.children.link(wc)
    base = sc.view_layers[0]; base.name = 'base'
    base.layer_collection.children['WORDS'].exclude = True
    vw = sc.view_layers.get('words') or sc.view_layers.new('words')
    vw.samples = spp_words
    vw.use_pass_combined = True
    vw.layer_collection.children['WORDS'].exclude = False
    # everything else in the scene collection: make it a holdout for this layer by moving stage objects into STAGE
    st = bpy.data.collections.get('STAGE') or bpy.data.collections.new('STAGE')
    if st.name not in sc.collection.children:
        sc.collection.children.link(st)
    for o in list(sc.collection.objects):
        if o.type in ('MESH', 'FONT', 'CURVE', 'META'):
            st.objects.link(o); sc.collection.objects.unlink(o)
    vw.layer_collection.children['STAGE'].holdout = True
    sc.render.film_transparent = False
    sc.use_nodes = True
    nt = sc.node_tree
    nt.nodes.clear()
    rb = nt.nodes.new('CompositorNodeRLayers'); rb.layer = 'base'
    rw = nt.nodes.new('CompositorNodeRLayers'); rw.layer = 'words'
    ao = nt.nodes.new('CompositorNodeAlphaOver')
    co = nt.nodes.new('CompositorNodeComposite')
    nt.links.new(rb.outputs['Image'], ao.inputs[1]); nt.links.new(rw.outputs['Image'], ao.inputs[2])
    nt.links.new(ao.outputs['Image'], co.inputs['Image'])


def attach_words():
    wc = bpy.data.collections['WORDS']
    for o in wobjs:
        for c in list(o.users_collection):
            c.objects.unlink(o)
        wc.objects.link(o)


def composite(path_base, path_words, out):
    from PIL import Image
    A = np.asarray(Image.open(path_base).convert('RGB'), np.float32)/255.0
    B = np.asarray(Image.open(path_words).convert('RGBA'), np.float32)/255.0
    lin_ = lambda c: np.where(c <= 0.04045, c/12.92, ((c+0.055)/1.055)**2.4)
    srgb = lambda c: np.where(c <= 0.0031308, c*12.92, 1.055*np.power(np.maximum(c, 0), 1/2.4)-0.055)
    a = B[..., 3:4]
    C_ = lin_(A)*(1-a)+lin_(B[..., :3])*a
    Image.fromarray(np.clip(srgb(C_)*255+0.5, 0, 255).astype(np.uint8)).save(out)


mode = sys.argv[1] if len(sys.argv) > 1 else 'frames'
ADAPT = os.environ.get('ADAPT', '1') == '1'
log = []
if mode in ('f30', 'f30w'):
    OUT = L.OUT+'/frames/move'
    os.makedirs(OUT+'/raw', exist_ok=True)
    i0, i1 = int(sys.argv[2]), int(sys.argv[3])
    for i in range(i0, i1):
        t = 3.0+i/30.0
        t0 = time.time()
        cam = set_cam(t); set_hero(t); n = rebuild_words(cam, t)
        tb, tw = render_base_and_words(f'{OUT}/raw/b{i:03d}.png', f'{OUT}/raw/w{i:03d}.png', skip_base=(mode == 'f30w'))
        composite(f'{OUT}/raw/b{i:03d}.png', f'{OUT}/raw/w{i:03d}.png', f'{OUT}/m{i:03d}.png')
        log.append((i, round(t, 4), n, round(tb, 2), round(tw, 2), round(time.time()-t0, 2)))
        print('frame', log[-1], flush=True)
    with open(f'{OUT}/log_{mode}_{i0:03d}_{i1:03d}.txt', 'w') as f:
        f.write(repr(log))
    raise SystemExit
elif mode == 'layer':                      # flicker and cost: words at 16 spp in the base vs a 64 spp words layer
    OUT = L.OUT+'/frames/move'
    os.makedirs(OUT+'/raw', exist_ok=True)
    t = 4.5
    cam = set_cam(t); set_hero(t); rebuild_words(cam, t)
    sc.cycles.use_denoising = False
    for sd in (0, 1):
        sc.cycles.seed = sd; sc.cycles.samples = 16
        sc.render.filepath = f'{OUT}/raw/l16_{sd}.png'
        t0 = time.time(); bpy.ops.render.render(write_still=True); log.append(('all16', sd, round(time.time()-t0, 2)))
        tb, tw = render_base_and_words(f'{OUT}/raw/lb_{sd}.png', f'{OUT}/raw/lw_{sd}.png', seed=sd)
        composite(f'{OUT}/raw/lb_{sd}.png', f'{OUT}/raw/lw_{sd}.png', f'{OUT}/raw/l64_{sd}.png')
        log.append(('base16+words64', sd, round(tb, 2), round(tw, 2)))
    L.render_mask(f'{OUT}/raw/mask_words_45.png', [o for o in wobjs])
    with open(f'{OUT}/log_layer.txt', 'w') as f:
        f.write(repr(log))
    raise SystemExit
elif mode == 'layer2':                     # the production way: two view layers in one render, the compositor joins them
    OUT = L.OUT+'/frames/move'
    os.makedirs(OUT+'/raw', exist_ok=True)
    t = 4.5
    cam = set_cam(t); set_hero(t); rebuild_words(cam, t)
    setup_layers()
    attach_words()
    for sd in (0, 1):
        sc.cycles.seed = sd
        sc.render.filepath = f'{OUT}/raw/vl64_{sd}.png'
        t0 = time.time(); bpy.ops.render.render(write_still=True); log.append(('viewlayers base16+words64', sd, round(time.time()-t0, 2)))
    bpy.data.scenes[0].view_layers['words'].use = False
    sc.render.filepath = f'{OUT}/raw/vl_base_only.png'
    t0 = time.time(); bpy.ops.render.render(write_still=True); log.append(('base16 only (same scene, warm)', 0, round(time.time()-t0, 2)))
    with open(f'{OUT}/log_layer2.txt', 'w') as f:
        f.write(repr(log))
    raise SystemExit
elif mode == 'mblur':                      # the cost of the 180 deg shutter on one moving frame (C1 at 0:04.0)
    OUT = L.OUT+'/frames/move'
    t = 4.0; fr = 120
    sc.render.fps = 30
    for df in (-1, 0, 1):                  # the camera and the hero line (which tracks the camera) both keyed over the shutter
        set_cam(t+df/30.0); set_hero(t+df/30.0)
        camo.keyframe_insert('location', frame=fr+df); camo.keyframe_insert('rotation_euler', frame=fr+df)
        for prop in ('location', 'rotation_euler', 'scale'):
            hero.keyframe_insert(prop, frame=fr+df)
        hero.data.keyframe_insert('size', frame=fr+df)
    sc.frame_set(fr)
    cam = set_cam(t); set_hero(t); rebuild_words(cam, t)
    camo.animation_data.action and None
    sc.frame_set(fr)
    sc.cycles.use_denoising = False; sc.cycles.samples = 16
    for mb in (False, True, False, True):
        sc.render.use_motion_blur = mb; sc.render.motion_blur_shutter = 0.5
        sc.render.filepath = f'{OUT}/raw/mb_{int(mb)}.png'
        t0 = time.time(); bpy.ops.render.render(write_still=True); log.append(('motion_blur', mb, round(time.time()-t0, 2)))
        print(log[-1], flush=True)
    with open(f'{OUT}/log_mblur.txt', 'w') as f:
        f.write(repr(log))
    raise SystemExit
elif mode == 'frames':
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
