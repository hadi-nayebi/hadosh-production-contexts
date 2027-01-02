"""The near quay set (KF36 spirit) from the kit, rendered in two passes and composited:
  pass 1  the reflection: the camera mirrored through the water plane (z -> -z, pitch -> -pitch), the water and the
          promenade hidden, half resolution; flipped vertically it is exactly the mirrored view (no ray-traced gloss)
  pass 2  the frame: every surface pre-lit emission (EnvPaint), the water a stroked dark lilac base (object index 1)
  comp    reflection x2 -> flip -> ripple displacement (horizontal bands thinning toward the far bank, amplitude
          growing toward the camera) -> 35 % darker, toward the water's lilac -> warm vertical streaks under every
          lamp and lit window (Glare streaks at 90 deg) -> over the water by its ID mask -> Fog Glow on lanterns and
          windows (threshold 1.0, size 6: a 20 px glow) -> Kuwahara 5.
Layout (metres, x east along the river, y north; quay top z 2): hero mansard block on the right (58 m, 6 floors
+ mansard, balconies with flowers, flower boxes), a brick block and a pale block stepping back on the left behind a
row of trees and lamps, a domed tower and far blocks behind, the cloud (linked cloud_v2) top left.
python3.13 env_quay.py [--pct 100] [--nofinish] [--save]"""
import os
import sys
import math
import time
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import env_common as E  # noqa: E402
import env_kit as K  # noqa: E402
import env_paint as EP  # noqa: E402
import bpy  # noqa: E402

pct = int(sys.argv[sys.argv.index('--pct') + 1]) if '--pct' in sys.argv else 100
h = EP.h
CAM = dict(pos=(12.0, -58.0, 2.3), target=(-4.0, 16.0, 10.6), lens=28.0)
T0 = time.time()


KEY3 = (235.0, 6.0)      # pass 3 (review 3.1): a low warm sun raking from camera-left (SW, 6 deg), not the flat 250/25


def build_set():
    M = K.materials(key=KEY3)
    # the low key's colour: #FFB58A on the lit side of every kit material, the shadow side kept lilac
    for m in M.values():
        g = m.node_tree.nodes.get(m.get('paint_group', '')) if m.node_tree else None
        if g is not None and 'Lit Tint' in g.inputs and not g.inputs['Lit Tint'].is_linked:
            lt = g.inputs['Lit Tint'].default_value
            g.inputs['Lit Tint'].default_value = (lt[0] * 1.06, lt[1] * 0.97, lt[2] * 0.86, 1.0)
    kit = K.Kit(M)
    # pass 3 hero block (KF36, review 3.1): 9 bays by 5 floors, pitch 4.2 m, then a plainer neighbour to x = 62
    x1h, eave = kit.hero_facade(1, 4.0, 16.5, 2.0, nb=9, floors=5, pitch=4.2, fl_h=3.75, lit_p=0.45, depth=16.0)
    kit.facade(5, x1h + 0.6, 66.0, 17.5, 2.0, 5, pitch=3.6, lit_p=0.38, mat='pale', shutters=True, dormer_every=3,
               boxes={(1, 1), (2, 3)}, depth=16.0, fl_h=3.6, gf_h=4.8)
    # left neighbour: brick, set back 13.5 m behind a small planted square, 7 floors, flat top with a cornice
    kit.facade(2, -30.0, 2.5, 30.0, 2.0, 7, pitch=2.9, lit_p=0.22, mat='brick', mansard=False, depth=20.0,
               cap_floors=(), shutters=False, attic_h=2.8)
    # the pale block further back, shutters, mansard
    kit.facade(3, -78.0, -32.0, 44.0, 2.0, 6, pitch=3.0, lit_p=0.20, mat='pale', shutters=True, dormer_every=3,
               boxes={(1, 4), (2, 8), (1, 10)}, depth=16.0)
    # the domed tower behind (KF36's dome): a 16 m front, 9 floors, drum and dome above
    top = kit.facade(4, -26.0, -10.0, 118.0, 2.0, 9, pitch=2.7, lit_p=0.45, mat='pale', mansard=False, depth=16.0)
    far = []
    # far blocks (rule: 7 fronts on a line 190-260 m back, heights stepping 5-8 floors by the hash)
    for i in range(7):
        x0 = -150.0 + i * 38.0
        fl = 5 + int(h(i, 8.8) * 4)
        kit.facade(10 + i, x0, x0 + 34.0, 190.0 + 12.0 * h(i, 2.1), 2.0, fl, pitch=3.0, lit_p=0.30,
                   mat=('brick2', 'pale', 'wall')[i % 3], mansard=(i % 2 == 0), depth=14.0, cap_floors=())
    # quay, lamps, trees
    kit.quay(-260.0, 260.0, y_back=16.5)
    for x in np.arange(-72.0, 62.0, 16.0):
        kit.lamp(float(x), 1.9, 2.0)
    pts = []
    for i, x in enumerate(np.arange(-70.0, -2.0, 11.0)):
        # pass 3: every third tree the tall species (design 4), so the row is not one silhouette repeated
        pts += kit.tree(float(x) + 5.5, 9.5, 2.0, 4 if i % 3 == 2 else i % 4, 0.92 + 0.16 * h(i, 6.6))
    obs = kit.build('quay')
    crown = K.crown_object('quay_crowns', pts, M['leaf'])
    # dome: drum (16-gon) and a hemisphere on the tower
    dome(-18.0, 126.0, top, M)
    return kit, obs + [crown]


def dome(x, y, z, M):
    import bmesh
    bm = bmesh.new()
    r = 6.5
    bmesh.ops.create_cone(bm, cap_ends=True, segments=16, radius1=r, radius2=r, depth=4.0,
                          matrix=__import__('mathutils').Matrix.Translation((x, y, z + 2.0)))
    me = bpy.data.meshes.new('drum'); bm.to_mesh(me); bm.free()
    me.materials.append(M['pale'])
    ob = bpy.data.objects.new('drum', me); bpy.context.scene.collection.objects.link(ob)
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=24, v_segments=12, radius=r * 0.95)
    for v in bm.verts:
        if v.co.z < 0:
            v.co.z = 0.0
        v.co.x += x; v.co.y += y; v.co.z = v.co.z * 1.1 + z + 4.0
    me = bpy.data.meshes.new('dome'); bm.to_mesh(me); bm.free()
    me.shade_smooth()
    me.materials.append(M['slate'])
    ob = bpy.data.objects.new('dome', me); bpy.context.scene.collection.objects.link(ob)
    # lantern and spire
    E.D.mesh('spire', np.array([(x - 0.6, y - 0.6, z + 10.8), (x + 0.6, y - 0.6, z + 10.8), (x + 0.6, y + 0.6, z + 10.8),
                                (x - 0.6, y + 0.6, z + 10.8), (x, y, z + 15.0)]),
             [[0, 1, 4], [1, 2, 4], [2, 3, 4], [3, 0, 4]], mat=M['iron'])


def water():
    m = E.paint_mat('water', '#5A527E', up=(0.0, 1.0, 0.0), Light_Mul=0.0, Light_Add=0.40, Value_Jitter=0.08,
                    Stroke_Px=30.0)
    ob = E.D.mesh('water', np.array([(-900, -900, 0.0), (900, -900, 0.0), (900, -0.0, 0.0), (-900, -0.0, 0.0)]),
                  [[0, 1, 2, 3]], mat=m)
    ob.pass_index = 1
    return ob


def link_cloud(pos):
    path = os.path.join(E.BLEND, 'cloud_v2.blend')
    with bpy.data.libraries.load(path, link=True) as (src, dst):
        dst.objects = ['cloud_v2']
    ob = dst.objects[0]
    bpy.context.scene.collection.objects.link(ob)
    # a linked object keeps its library location; place it with a parented empty (shots move the cloud this way)
    emp = bpy.data.objects.new('cloud_place', None)
    bpy.context.scene.collection.objects.link(emp)
    ob_i = ob
    emp.location = (pos[0] - ob.location.x, pos[1] - ob.location.y, 0.0)
    ob_i.parent = emp
    return ob_i


def ripple_image(w, hgt, horizon_row):
    """displacement for the reflection (pixels): horizontal ripple bands whose height grows from 1.5 px at the far
    bank to 14 px at the bottom edge (perspective), offset in y by up to 0.35 band and in x by up to 2 px; value
    noise on a lattice, no random generator"""
    y, x = np.mgrid[0:hgt, 0:w].astype(np.float32)
    d = np.clip(y - horizon_row, 0, None)           # rows below the horizon (image rows run top-down)
    band = 1.5 + 0.06 * d * (1080.0 / hgt)
    band = band * (hgt / 1080.0)
    gy = d / band
    iy = np.floor(gy)
    ph = EP.hv(iy, 3.1) * 50.0
    gx = (x + ph * band) / (band * 14.0)
    n1 = EP.noise1(gx, iy * 1.37 + 0.5)
    n2 = EP.noise1(gx * 2.3, iy * 2.11 + 1.5)
    dy = (n1 - 0.5) * 1.2 * band + (n2 - 0.5) * band * 0.4
    # horizontal shifts per band, constant along most of the band (low frequency): the reflection breaks into
    # offset dashes like KF36's water, without shearing into diagonals
    dx = (EP.hv(iy, 7.3) - 0.5) * 2.4 * band + (EP.noise1(gx * 0.25, iy * 1.91 + 7.0) - 0.5) * 1.2 * band
    # per band and along it: how much reflection vs the stroked water base (smoothstepped value noise 0.1-0.9),
    # so the reflection reads as broken dashes with dark water between
    m0 = EP.noise1(gx * 1.1, iy * 0.73 + 11.0)
    m0 = np.clip((m0 - 0.35) / 0.45, 0, 1)
    mixk = 0.06 + 0.60 * m0 * m0 * (3 - 2 * m0)
    dy[d <= 0] = 0
    dx[d <= 0] = 0
    path = os.path.join(E.BAKE, 'ripple_%dx%d_%d.exr' % (w, hgt, horizon_row))
    im = bpy.data.images.new('ripple', w, hgt, alpha=True, float_buffer=True)
    px = np.stack([dx, -dy, mixk, np.ones_like(dx)], -1)[::-1]   # Blender rows bottom-up; +y up
    im.pixels.foreach_set(px.astype(np.float32).ravel())
    im.filepath_raw = path
    im.file_format = 'OPEN_EXR'
    im.save()
    return im


OVERSCAN = 1.1


def lr_grade_image():
    im = bpy.data.images.get('lr_grade')
    if im:
        return im
    x = np.linspace(0, 1, 64)
    a = np.array([1.06, 0.99, 0.90]); b_ = np.array([0.93, 0.95, 1.05])
    t = x * x * (3 - 2 * x)
    row = a[None, :] * (1 - t[:, None]) + b_[None, :] * t[:, None]
    px = np.ones((4, 64, 4), np.float32); px[:, :, :3] = row[None]
    im = bpy.data.images.new('lr_grade', 64, 4, alpha=False, float_buffer=True)
    im.colorspace_settings.name = 'Non-Color'
    im.pixels.foreach_set(px.ravel())
    return im


def sky_band(world=None):
    """pass 3 (review 3.1): a pink band in the bottom 20 % of the sky: #F2A8A8 mixed in at up to 45 % from the
    horizon to 9 deg, before the painted sky strokes"""
    w = world or bpy.context.scene.world
    nt = w.node_tree; Nn = nt.nodes
    b = EP.NB(nt)
    bg = [n for n in Nn if n.type == 'BACKGROUND'][0]
    # find the colour feeding EnvPaintSky (or the background)
    g = [n for n in Nn if n.type == 'GROUP' and n.node_tree and n.node_tree.name.startswith('EnvPaintSky')]
    tgt = g[0].inputs['Color'] if g else bg.inputs['Color']
    src = tgt.links[0].from_socket
    tc = Nn.new('ShaderNodeTexCoord')
    z = b.sep(b.vmath('NORMALIZE', tc.outputs['Generated']))[2]
    k = b.maprange(z, 0.16, 0.0, 0.0, 0.45)
    col = b.mix(k, src, E.lin('#F2A8A8'))
    nt.links.new(col, tgt)


def mirror_camera(c):
    pos = (c.pos[0], c.pos[1], -c.pos[2])
    mc = E.D.Cam(pos, c.bearing, -c.pitch, c.lens)
    return mc


def comp_before(sc, mirror_path):
    """the 'before' comp: lookdev v1's river (a clean mirror, 15 % darker), no strokes, no filter"""
    ng = E.comp_tree(sc)
    N, L = ng.nodes, ng.links.new
    rl = N.new('CompositorNodeRLayers')
    mi = N.new('CompositorNodeImage'); mi.image = bpy.data.images.load(mirror_path)
    sca = N.new('CompositorNodeScale'); sca.inputs['Type'].default_value = 'Render Size'
    L(mi.outputs['Image'], sca.inputs['Image'])
    fl = N.new('CompositorNodeFlip'); fl.inputs['Flip Y'].default_value = True
    L(sca.outputs[0], fl.inputs['Image'])
    dark = N.new('ShaderNodeMix'); dark.data_type = 'RGBA'; dark.blend_type = 'MULTIPLY'
    dark.inputs[0].default_value = 1.0; L(fl.outputs[0], dark.inputs[6]); dark.inputs[7].default_value = (0.85, 0.85, 0.9, 1.0)
    idm = N.new('CompositorNodeIDMask'); idm.inputs['Index'].default_value = 1
    L(rl.outputs['Object Index'] if 'Object Index' in rl.outputs else rl.outputs['IndexOB'], idm.inputs['ID value'])
    over = N.new('ShaderNodeMix'); over.data_type = 'RGBA'
    L(idm.outputs['Alpha'], over.inputs[0]); L(rl.outputs['Image'], over.inputs[6]); L(dark.outputs[2], over.inputs[7])
    go = N.new('NodeGroupOutput'); L(over.outputs[2], go.inputs[0])


def comp(sc, mirror_path, horizon_row, finish=True):
    ng = E.comp_tree(sc)
    N, L = ng.nodes, ng.links.new
    rl = N.new('CompositorNodeRLayers')
    mi = N.new('CompositorNodeImage'); mi.image = bpy.data.images.load(mirror_path)
    w = sc.render.resolution_x * sc.render.resolution_percentage // 100
    hh = sc.render.resolution_y * sc.render.resolution_percentage // 100
    sca = N.new('CompositorNodeScale')
    if OVERSCAN > 1.0:
        # pass 3: the mirror pass is rendered with 10 % overscan at half size; x2 brings it to the frame's pixel
        # scale, centred, so the ripple displacement never pulls pixels from outside the image (the dark
        # rectangle at the bottom-left of the water, review 3.2)
        sca.inputs['Type'].default_value = 'Relative'
        sca.inputs['X'].default_value = 2.0; sca.inputs['Y'].default_value = 2.0
    else:
        sca.inputs['Type'].default_value = 'Render Size'
        sca.inputs['Frame Type'].default_value = 'Stretch'
    L(mi.outputs['Image'], sca.inputs['Image'])
    fl = N.new('CompositorNodeFlip'); fl.inputs['Flip Y'].default_value = True; fl.inputs['Flip X'].default_value = False
    L(sca.outputs[0], fl.inputs['Image'])
    rp = N.new('CompositorNodeImage'); rp.image = ripple_image(int(round(w * OVERSCAN)), int(round(hh * OVERSCAN)),
                                                              horizon_row + int(round(hh * (OVERSCAN - 1) / 2)))
    dp = N.new('CompositorNodeDisplace')
    L(fl.outputs[0], dp.inputs['Image']); L(rp.outputs['Image'], dp.inputs['Displacement'])
    # rippled water stretches reflections vertically: blur 0 x 7 px
    vb = N.new('CompositorNodeBlur'); vb.inputs['Size'].default_value = (0.0, 7.0 * w / 1920.0)
    vb.inputs['Type'].default_value = 'Fast Gaussian'
    L(dp.outputs[0], vb.inputs['Image'])
    # darker and toward the water colour
    # pass 3: reflected greens (trees) 50 % less saturated, the whole reflection 40 % less
    dsat = N.new('CompositorNodeHueSat'); dsat.inputs['Saturation'].default_value = 0.6
    L(vb.outputs[0], dsat.inputs['Image'])
    dark = N.new('ShaderNodeMix'); dark.data_type = 'RGBA'; dark.blend_type = 'MULTIPLY'
    dark.inputs[0].default_value = 1.0; L(dsat.outputs[0], dark.inputs[6]); dark.inputs[7].default_value = (0.55, 0.52, 0.70, 1.0)
    # warm streaks from the bright parts (lamps, lit windows) of the reflection
    gl = N.new('CompositorNodeGlare'); gl.inputs['Type'].default_value = 'Streaks'
    gl.inputs['Threshold'].default_value = 0.55; gl.inputs['Streaks'].default_value = 2
    gl.inputs['Streaks Angle'].default_value = math.radians(90.0); gl.inputs['Fade'].default_value = 0.96
    gl.inputs['Strength'].default_value = 1.0; gl.inputs['Quality'].default_value = 'Medium'
    L(dp.outputs[0], gl.inputs['Image'])
    add = N.new('ShaderNodeMix'); add.data_type = 'RGBA'; add.blend_type = 'ADD'; add.inputs[0].default_value = 0.9
    L(dark.outputs[2], add.inputs[6]); L(gl.outputs['Glare'], add.inputs[7])
    # light columns: the highlights of the reflection (lamps, lit windows) stretched 45 px down and up, broken by
    # the ripple bands into dashes: KF36's warm streaks under every light
    hl = N.new('CompositorNodeGlare'); hl.inputs['Type'].default_value = 'Bloom'
    hl.inputs['Threshold'].default_value = 0.7; hl.inputs['Size'].default_value = 1; hl.inputs['Strength'].default_value = 0.0
    L(fl.outputs[0], hl.inputs['Image'])
    # pass 3 (review 3.2): each highlight stretched ~10-14x vertically (150 px from a 10-15 px window), gain raised
    # so the column keeps about 70 % of its source value, broken into dashes by the ripple bands below
    colb = N.new('CompositorNodeBlur'); colb.inputs['Size'].default_value = (2.0 * w / 1920.0, 150.0 * w / 1920.0)
    colb.inputs['Type'].default_value = 'Fast Gaussian'
    L(hl.outputs['Highlights'], colb.inputs['Image'])
    sepm = N.new('CompositorNodeSeparateColor'); L(rp.outputs['Image'], sepm.inputs['Image'])
    dash = N.new('ShaderNodeMix'); dash.data_type = 'RGBA'; dash.blend_type = 'MULTIPLY'; dash.inputs[0].default_value = 1.0
    L(colb.outputs[0], dash.inputs[6]); L(sepm.outputs[2], dash.inputs[7])
    warm = N.new('ShaderNodeMix'); warm.data_type = 'RGBA'; warm.blend_type = 'MULTIPLY'; warm.inputs[0].default_value = 1.0
    L(dash.outputs[2], warm.inputs[6]); warm.inputs[7].default_value = (7.5, 5.0, 2.6, 1.0)
    # on the water: stroked water base and reflection by the band mask
    sepb = N.new('CompositorNodeSeparateColor'); L(rp.outputs['Image'], sepb.inputs['Image'])
    wmix = N.new('ShaderNodeMix'); wmix.data_type = 'RGBA'
    L(sepb.outputs[2], wmix.inputs[0])
    L(rl.outputs['Image'], wmix.inputs[6]); L(add.outputs[2], wmix.inputs[7])
    idm = N.new('CompositorNodeIDMask'); idm.inputs['Index'].default_value = 1; idm.inputs['Anti-Alias'].default_value = True
    L(rl.outputs['Object Index'] if 'Object Index' in rl.outputs else rl.outputs['IndexOB'], idm.inputs['ID value'])
    wadd = N.new('ShaderNodeMix'); wadd.data_type = 'RGBA'; wadd.blend_type = 'ADD'; wadd.inputs[0].default_value = 1.0
    L(wmix.outputs[2], wadd.inputs[6]); L(warm.outputs[2], wadd.inputs[7])
    over = N.new('ShaderNodeMix'); over.data_type = 'RGBA'
    L(idm.outputs['Alpha'], over.inputs[0]); L(rl.outputs['Image'], over.inputs[6]); L(wadd.outputs[2], over.inputs[7])
    # glow on lanterns and windows
    fg = N.new('CompositorNodeGlare'); fg.inputs['Type'].default_value = 'Fog Glow'
    fg.inputs['Threshold'].default_value = 0.80; fg.inputs['Size'].default_value = 7; fg.inputs['Strength'].default_value = 0.9
    L(over.outputs[2], fg.inputs['Image'])
    out = fg.outputs['Image']
    # pass 3 (review 3.1): the low key warms the left of the frame and the right falls into lilac: a horizontal
    # grade, (1.06, 0.99, 0.90) at the left edge to (0.93, 0.95, 1.05) at the right
    gimg = N.new('CompositorNodeImage'); gimg.image = lr_grade_image()
    gsc = N.new('CompositorNodeScale'); gsc.inputs['Type'].default_value = 'Render Size'
    gsc.inputs['Frame Type'].default_value = 'Stretch'
    L(gimg.outputs['Image'], gsc.inputs['Image'])
    gm = N.new('ShaderNodeMix'); gm.data_type = 'RGBA'; gm.blend_type = 'MULTIPLY'; gm.inputs[0].default_value = 1.0
    L(out, gm.inputs[6]); L(gsc.outputs[0], gm.inputs[7])
    out = gm.outputs[2]
    if finish:
        out = E.paint_finish(ng, out, 4.0)
    go = N.new('NodeGroupOutput'); L(out, go.inputs[0])
    return ng


def main():
    sc = E.scene('quay', spp=16, pct=pct, paint_sky=os.environ.get('ENV_FLAT') != '1')
    sc.view_layers[0].use_pass_object_index = True
    kit, obs = build_set()
    wob = water()
    if os.environ.get('ENV_FLAT') != '1':
        sky_band()
    c = E.S.look_cam(CAM['pos'], CAM['target'], CAM['lens'])
    cam_ob = sc.camera
    cld = link_cloud((CAM['pos'][0] + 3600 * math.sin(math.radians(318)), CAM['pos'][1] + 3600 * math.cos(math.radians(318))))
    build_s = time.time() - T0
    print('BUILD %.1f s, objects %d' % (build_s, len(bpy.data.objects)), flush=True)
    # the horizon row in this camera (pitch up): rows below it are water
    fpx = c.fpx * pct / 100.0
    hrow = int(round(sc.render.resolution_y * pct / 100.0 / 2 + math.tan(math.radians(c.pitch)) * fpx))
    # pass 1: reflection, half resolution
    hide = [o for o in bpy.data.objects if o.name in ('water',) or o.name.endswith('_pave')]
    for o in hide:
        o.hide_render = True
    mc = mirror_camera(c)
    R = c.right
    U, F = mc.up, mc.fwd
    from mathutils import Matrix
    cam_ob.matrix_world = Matrix(((R[0], U[0], -F[0], mc.pos[0]), (R[1], U[1], -F[1], mc.pos[1]),
                                  (R[2], U[2], -F[2], mc.pos[2]), (0, 0, 0, 1)))
    keep_pct = sc.render.resolution_percentage
    sc.render.resolution_percentage = max(1, keep_pct // 2)
    rx0, ry0, sw0 = sc.render.resolution_x, sc.render.resolution_y, cam_ob.data.sensor_width
    sc.render.resolution_x, sc.render.resolution_y = int(round(rx0 * OVERSCAN)), int(round(ry0 * OVERSCAN))
    cam_ob.data.sensor_width = sw0 * OVERSCAN
    sc.render.use_compositing = False
    mpath = os.path.join(E.FRAMES, 'quay_mirror.png')
    sfx = '_before' if os.environ.get('ENV_FLAT') == '1' else ''
    t_m = E.render(mpath, label='quay_mirror_pass' + sfx)
    for o in hide:
        o.hide_render = False
    sc.render.resolution_x, sc.render.resolution_y = rx0, ry0
    cam_ob.data.sensor_width = sw0
    sc.render.resolution_percentage = keep_pct
    cam_ob.matrix_world = Matrix(((c.right[0], c.up[0], -c.fwd[0], c.pos[0]), (c.right[1], c.up[1], -c.fwd[1], c.pos[1]),
                                  (c.right[2], c.up[2], -c.fwd[2], c.pos[2]), (0, 0, 0, 1)))
    before = os.environ.get('ENV_FLAT') == '1'
    if before:
        comp_before(sc, mpath)
    else:
        comp(sc, mpath, hrow, finish='--nofinish' not in sys.argv)
    out = os.path.join(E.RENDERS, 'quay_before.png' if before else 'quay.png')
    t_f = E.render(out, label='quay_frame_pass' + sfx)
    print('QUAY total render %.1f s (mirror %.1f + frame+comp %.1f), build %.1f s' % (t_m + t_f, t_m, t_f, build_s), flush=True)
    if '--save' in sys.argv:
        sc.render.use_compositing = True
        E.save_blend(os.path.join(E.BLEND, 'quay_set.blend'))


if __name__ == '__main__':
    main()
