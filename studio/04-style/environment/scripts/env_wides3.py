"""Far city wides, pass 3 (review-lookdev-v2 section 4): env_city.py's build, patched here.

  horizon   the hard straight seam came from the 40 km land plane's far edge, fully hazed to one flat lilac, meeting
            the peach sky. Three fixes, each with its reason: (1) the land plane grows to 400 km so its edge sits at
            the true horizon; (2) the bottom 15 % of the sky takes a pink-peach band whose value matches the hazed
            land and hill tops (within 3 %), so there is no value step to read as a ruler line; (3) two tall hill
            card layers (9 km, 450 m; 14 km, 800 m) at two values break the line with silhouettes, and the comp
            blends a 50 px band across the horizon row (vertical blur, gaussian mask) so no edge stays ruled.
  sky       3-5 long painted strata (KF02, KF20): bands at fixed elevations (5, 9, 14, 21 deg), 1.0-2.6 deg wide,
            broken along the azimuth by slow value noise into long strokes, lilac above and rose below, at 30-45 %.
  far cards everything beyond 2 km is rendered ONCE per camera as a far plate (camera clip start 2 km, the sky
            transparent) and laid on a camera-facing card 2.05 km out; each frame then renders only the near 2 km
            (camera clip end 2.1 km) with the card and the live sky. The plate stays valid for small camera moves
            (parallax is right at the card's distance); a new plate per shot.
python3.13 env_wides3.py --panel kf16|kf31 [--pct 100] [--noplate]"""
import math
import os
import sys
import time
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import env_common as E  # noqa: E402
import env_paint as EP  # noqa: E402
import env_city as EC  # noqa: E402
import bpy  # noqa: E402

S = E.S
FAR = 2000.0
HILLS = [  # (centre, normal toward the city, width, height, seed): two tall layers behind the old cards
    ((-9500.0, 300.0, -2.0), (1, 0.02), 26000.0, 600.0, 31),
    ((-14500.0, -600.0, -2.0), (1, -0.03), 40000.0, 1060.0, 32),
    ((-2500.0, 9500.0, -2.0), (0.05, -1), 26000.0, 600.0, 33),
    ((-2500.0, -9500.0, -2.0), (0.0, 1), 26000.0, 600.0, 34),
]


def hill_image(path, seed, W=4096, H=512):
    """one ridge layer per card (the value set by the card's depth: the nearer layer one step darker), 6 px soft top,
    strokes from the atlas laid along the ridge"""
    xs = np.arange(W, dtype=np.float32)
    y = np.arange(H, dtype=np.float32)[:, None]
    near = seed in (31, 33, 34)
    cell = 340.0 if near else 520.0
    ridge = (0.40 - 0.22 * (EP.noise1(xs / cell + seed * 2.3, seed) - 0.5) * 2.0
             - 0.06 * (EP.noise1(xs / (cell * 0.3) + seed, seed + 1.0) - 0.5)) * H
    a = np.clip((y - ridge[None, :]) / 6.0, 0, 1)
    c = np.array((0.60, 0.53, 0.68) if near else (0.70, 0.62, 0.76), np.float32)
    from PIL import Image
    at = np.asarray(Image.open(EP.ATLAS).convert('RGB').resize((1024, 1024)), np.float32) / 255.0
    yy, xx = np.mgrid[0:H, 0:W]
    sv = at[(yy * 5) % 1024, (xx * 2) % 1024, 0] - 0.5
    rgb = c[None, None, :] * (1.0 + 0.10 * sv)[..., None]
    rgb = np.where(rgb <= 0.04045, rgb / 12.92, ((rgb + 0.055) / 1.055) ** 2.4)
    rgba = np.concatenate([rgb, a[..., None]], -1).astype(np.float32)
    im = bpy.data.images.new('hill_%d' % seed, W, H, alpha=True, float_buffer=True)
    im.pixels.foreach_set(rgba[::-1].ravel())
    im.filepath_raw = path
    im.file_format = 'OPEN_EXR'
    im.save()
    return im


def hill_cards():
    orig = EC.card_image
    EC.card_image = hill_image
    obs = EC.painted_cards([(c, n, w, ht / 0.75, sd) for (c, n, w, ht, sd) in HILLS])
    EC.card_image = orig
    for ob in obs:
        ob.name = 'hill_' + ob.name
    return obs


def sky_strata_and_band(band_col='#C9A3B8'):
    """insert before EnvPaintSky: the pink-peach horizon band (bottom 15 % of the sky, value-matched) and 4 strata"""
    w = bpy.context.scene.world
    nt = w.node_tree; N = nt.nodes
    b = EP.NB(nt)
    g = [n for n in N if n.type == 'GROUP' and n.node_tree and n.node_tree.name.startswith('EnvPaintSky')]
    bg = [n for n in N if n.type == 'BACKGROUND'][0]
    tgt = g[0].inputs['Color'] if g else bg.inputs['Color']
    col = tgt.links[0].from_socket
    tc = N.new('ShaderNodeTexCoord')
    d = b.vmath('NORMALIZE', tc.outputs['Generated'])
    x, y, z = b.sep(d)[0], b.sep(d)[1], b.sep(d)[2]
    el = b.math('MULTIPLY', b.math('ARCSINE', z), 57.29578)
    az = b.math('ARCTAN2', x, y)
    # strata: (elevation deg, half width deg, colour, strength); broken along azimuth by noise 0.35-0.75
    for k, (e0, hw, hx, st) in enumerate(((5.0, 0.6, '#E0A8B0', 0.40), (9.0, 1.0, '#C898B4', 0.38),
                                          (14.0, 1.3, '#A890BC', 0.34), (21.0, 0.9, '#9C88BC', 0.30))):
        t = b.math('DIVIDE', b.math('SUBTRACT', el, e0 + 0.9 * k * 0.0), hw)
        prof = b.math('EXPONENT', b.math('MULTIPLY', b.math('MULTIPLY', t, t), -1.0))
        nz = N.new('ShaderNodeTexNoise'); nz.noise_dimensions = '2D'
        nz.inputs['Scale'].default_value = 1.0; nz.inputs['Detail'].default_value = 2.0
        nt.links.new(b.comb(b.math('MULTIPLY', az, 2.2 + 0.7 * k), float(k) * 3.7), nz.inputs['Vector'])
        brk = b.maprange(nz.outputs['Fac'], 0.38, 0.62)
        col = b.mix(b.math('MULTIPLY', b.math('MULTIPLY', prof, brk), st), col, E.lin(hx))
    # the horizon band: bottom 15 % of the visible sky (0 - 7 deg), value-matched pink-peach
    k = b.maprange(el, 7.0, -0.5, 0.0, 0.85)
    col = b.mix(k, col, E.lin(band_col))
    nt.links.new(col, tgt)


def horizon_blend(ng, sock, row, px=50.0):
    """mix a vertically blurred copy in a gaussian band (sigma px/2) round the horizon row"""
    sc = bpy.context.scene
    N, L = ng.nodes, ng.links.new
    w = sc.render.resolution_x * sc.render.resolution_percentage // 100
    hh = sc.render.resolution_y * sc.render.resolution_percentage // 100
    bl = N.new('CompositorNodeBlur'); bl.inputs['Size'].default_value = (0.0, px * w / 1920.0)
    bl.inputs['Type'].default_value = 'Gaussian'
    L(sock, bl.inputs['Image'])
    name = 'hband_%d_%d_%d' % (w, hh, row)
    im = bpy.data.images.get(name)
    if im is None:
        yy = np.arange(hh, dtype=np.float32)
        m = np.exp(-((yy - row) / (px * w / 1920.0 * 0.7)) ** 2)
        px_ = np.ones((hh, 4, 4), np.float32); px_[:, :, :3] = m[:, None, None]
        im = bpy.data.images.new(name, 4, hh, alpha=False, float_buffer=True)
        im.colorspace_settings.name = 'Non-Color'
        im.pixels.foreach_set(px_[::-1].ravel())
    mi = N.new('CompositorNodeImage'); mi.image = im
    msc = N.new('CompositorNodeScale'); msc.inputs['Type'].default_value = 'Render Size'
    msc.inputs['Frame Type'].default_value = 'Stretch'
    L(mi.outputs['Image'], msc.inputs['Image'])
    sep = N.new('CompositorNodeSeparateColor'); L(msc.outputs[0], sep.inputs['Image'])
    mx = N.new('ShaderNodeMix'); mx.data_type = 'RGBA'
    L(sep.outputs[0], mx.inputs[0]); L(sock, mx.inputs[6]); L(bl.outputs[0], mx.inputs[7])
    return mx.outputs[2]


def far_card(cam_ob, plate_path, dist=FAR + 50.0):
    """a camera-facing card at `dist`, exactly filling the frustum, textured with the far plate (alpha = plate)"""
    cd = cam_ob.data
    sc = bpy.context.scene
    aspect = sc.render.resolution_y / sc.render.resolution_x
    half_w = dist * (cd.sensor_width / 2.0) / cd.lens
    half_h = half_w * aspect
    me = bpy.data.meshes.new('far_card')
    me.from_pydata([(-half_w, -half_h, -dist), (half_w, -half_h, -dist), (half_w, half_h, -dist), (-half_w, half_h, -dist)],
                   [], [[0, 1, 2, 3]])
    ul = me.uv_layers.new(); ul.data.foreach_set('uv', [0, 0, 1, 0, 1, 1, 0, 1])
    ob = bpy.data.objects.new('far_card', me)
    sc.collection.objects.link(ob)
    ob.matrix_world = cam_ob.matrix_world.copy()
    m = bpy.data.materials.new('far_card'); m.use_nodes = True
    nt = m.node_tree; N = nt.nodes; N.clear()
    it = N.new('ShaderNodeTexImage'); it.image = bpy.data.images.load(plate_path); it.extension = 'EXTEND'
    em = N.new('ShaderNodeEmission'); nt.links.new(it.outputs['Color'], em.inputs['Color'])
    tr = N.new('ShaderNodeBsdfTransparent')
    mx = N.new('ShaderNodeMixShader'); nt.links.new(it.outputs['Alpha'], mx.inputs[0])
    nt.links.new(tr.outputs[0], mx.inputs[1]); nt.links.new(em.outputs[0], mx.inputs[2])
    o = N.new('ShaderNodeOutputMaterial'); nt.links.new(mx.outputs[0], o.inputs['Surface'])
    me.materials.append(m)
    ob.visible_shadow = False
    ob.pass_index = 0
    return ob


def main():
    panel = sys.argv[sys.argv.index('--panel') + 1]
    pct = int(sys.argv[sys.argv.index('--pct') + 1]) if '--pct' in sys.argv else 100
    use_plate = '--noplate' not in sys.argv
    sys.path.insert(0, S.STUDIO + '/05-keyframes/scripts')
    import keys4
    k = keys4.BY_ID[16 if panel == 'kf16' else 31]
    EC.CAMP[:] = k['pos']
    T0 = time.time()
    sc = E.scene('wides_' + panel, spp=16, pct=pct)
    sc.view_layers[0].use_pass_object_index = True
    sc.view_layers[0].use_pass_z = True
    sc.cycles.glossy_bounces = 1
    sc.cycles.max_bounces = 2
    sky_strata_and_band()
    LC = EC.LCY
    LC.building_orig = LC.building
    LC.building = EC.building
    # the land plane: 400 km (its edge at the true horizon, not a ruler line 20 km out)
    orig_plane = S.plane

    def big_plane(name, z, size, mat, centre=(0.0, 0.0)):
        return orig_plane(name, z, 400000.0 if name == 'land' else size, mat, centre)
    S.plane = big_plane
    LC.S.plane = big_plane
    mat = LC.mat_city(lit_k=1.75)
    EC.sharpen_lights(mat)
    obs, n = LC.build_buildings(mat)
    LC.landmarks(mat)
    LC.build_trees(mat)
    qm = LC.ground_and_water()
    LC.bridges(qm)
    qm.obj('quays', mat)
    EC.painted_cards(EC.CARDS)
    hill_cards()
    EC.park_fixes()
    EC.link_cloud()
    c = S.D.Cam(k['pos'], k['bearing'], k['pitch'], k['lens'])
    S.D.camera(c, clip=(0.5, 4.0e5))
    cam_ob = sc.camera
    for m in list(bpy.data.materials):
        if m.name.startswith(('hcard', 'cloud_v2', 'hill')) or m.library is not None:
            continue
        EC.paint_existing(m, k['lens'])
    build_s = time.time() - T0
    print('BUILD %.1f s, %d buildings' % (build_s, n), flush=True)
    fpx = c.fpx * pct / 100.0
    row = int(round(sc.render.resolution_y * pct / 100.0 / 2 + math.tan(math.radians(c.pitch)) * fpx))
    t_plate = 0.0
    EC.bands_comp(sc, EC.PANEL_BANDS[panel], finish=False)
    if use_plate:
        # pass A: the far plate (beyond 2 km, sky transparent), once per camera
        cam_ob.data.clip_start = FAR
        # the plate goes through the same value-band comp (so the far bands and the cloud's exclusion are right);
        # in the frame the card is index 2, excluded from the bands like the cloud
        sc.render.film_transparent = True
        sc.render.use_compositing = True
        plate = os.path.join(E.FRAMES, 'far_plate_%s.exr' % panel)
        sc.render.image_settings.file_format = 'OPEN_EXR'
        sc.render.image_settings.color_mode = 'RGBA'
        t_plate = E.render(plate, label='wides_%s_farplate' % panel)
        sc.render.image_settings.file_format = 'PNG'
        sc.render.image_settings.color_mode = 'RGB'
        sc.render.film_transparent = False
        cam_ob.data.clip_start = 0.5
        cam_ob.data.clip_end = FAR + 100.0
        fc = far_card(cam_ob, plate)
        fc.pass_index = 2
        # the cloud is in the plate; the far geometry stays in the file but is culled by the clip
    ng = sc.compositing_node_group
    go = [nn for nn in ng.nodes if nn.type == 'GROUP_OUTPUT'][0]
    src = go.inputs[0].links[0].from_socket
    ng.links.remove(go.inputs[0].links[0])
    out = horizon_blend(ng, src, row)
    out = E.paint_finish(ng, out, 4.0)
    ng.links.new(out, go.inputs[0])
    sc.render.use_compositing = True
    outp = os.path.join(E.RENDERS, 'wides3_%s.png' % panel)
    t_near = E.render(outp, label='wides3_%s_frame' % panel)
    print('WIDES %s plate %.1f s (once per shot) + frame %.1f s' % (panel, t_plate, t_near), flush=True)


if __name__ == '__main__':
    main()
