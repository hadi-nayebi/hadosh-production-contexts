"""Far city wides v3 (review-lookdev-v1 section 3, wides): lookdev's procedural city kept (layout, 19 building types,
landmarks, trees, river) and patched here without touching lookdev's files:
  roofs     within 800 m of the shot's camera at most 30 % flat roofs (the rest turn into the district's pitched type:
            old O2 eave gable, mid M1 mansard, new N5 modern mansard; rule h(bid, 12.3) < 0.70); every remaining flat
            roof gets furniture: a parapet, a stair house, and in the new town a water tank on legs (bid rule)
  lights    lit windows x 1.8 emission; the neighbourhood field sharpened (0 to 2.6 x, smoothstep 0.45-0.62), so
            light gathers in a few warm quarters with dark blocks between, and Fog Glow (threshold 1.0, size 6) makes
            each cluster glow
  strokes   every emission material gets EnvStrokes + EnvJitter before its Emission (value +-7 %, hue +-4 deg)
  bands     the depth pass maps to 4 stepped value bands (near 0, mid 40 %, far 70 %, horizon 90 % toward #9C8FB5),
            soft steps, the sky, the cloud (index 2) and lit windows kept out
  horizon   lookdev's rectangular skyline cards replaced by painted 2.5D cards: 3 layers of soft hills (value noise
            ridges), a few far domes and spires at fixed places, stroked, a soft alpha edge, no rectangles
  cloud     cloud_v2 linked from blend/cloud_v2.blend (at its one place CC), not the marched volume
python3.13 env_city.py --panel kf16|kf31 [--pct 100]"""
import os
import sys
import math
import time
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import env_common as E  # noqa: E402
import env_paint as EP  # noqa: E402
import bpy  # noqa: E402
import lcity as LCY  # noqa: E402

S = E.S
h = LCY.h
G = LCY.G
CAMP = np.zeros(3)
NEAR = 800.0


def building(m, b, bid):
    """lookdev lcity.building with two rules added (see the module notes): flat-roof cap near the camera, roof
    furniture on the flat roofs left"""
    d = b['dist']
    x0, x1, y0, y1 = b['x0'], b['x1'], b['y0'], b['y1']
    near = math.hypot((x0 + x1) / 2 - CAMP[0], (y0 + y1) / 2 - CAMP[1]) < NEAR
    orig = LCY.h
    hv = h(bid * 0.13, 3.3)
    if d == 'mid':
        t = ['M1', 'M1', 'M3', 'M4', 'M2', 'M5', 'M1'][int(hv * 7) % 7]
    elif d == 'new':
        t = ['N1', 'N2', 'N3', 'N4', 'N5', 'N3', 'N2'][int(hv * 7) % 7]
    else:
        w = x1 - x0
        t = 'O1' if (w < 10.5 and hv < 0.55) else ('O3' if hv < 0.66 else ('O4' if hv < 0.78 else ('O5' if hv < 0.86 else 'O2')))
    flat = t in ('M2', 'M5', 'O5', 'N1', 'N2', 'N3', 'N4')
    if near and flat and h(bid, 12.3) < 0.70 and d == 'new':
        # new town near the camera: a third keep the modern mansard (N5), two thirds take a pitched plaster roof
        # (eave gable M3 or hipped M4, by h(bid, 12.9)); lcity's N5 alone still reads as a flat box from 150 m up
        u = h(bid, 12.9)
        want = 'N5' if u < 0.34 else ('M3' if u < 0.67 else 'M4')
        b2 = dict(b, dist='new' if want == 'N5' else 'mid')
        lst = ['N1', 'N2', 'N3', 'N4', 'N5', 'N3', 'N2'] if want == 'N5' else ['M1', 'M1', 'M3', 'M4', 'M2', 'M5', 'M1']
        k = 0
        while True:
            k += 1
            if lst[int(h(bid * 0.13 + k * 17.0, 3.3) * 7) % 7] == want or k > 200:
                break
        shift = k * 17.0

        def h3(*a):
            if len(a) == 2 and a[1] == 3.3 and abs(a[0] - bid * 0.13) < 1e-9:
                return orig(a[0] + shift, 3.3)
            return orig(*a)
        LCY.h = h3
        try:
            LCY.building_orig(m, b2, bid)
        finally:
            LCY.h = orig
        return
    if near and flat and h(bid, 12.3) < 0.70:
        # re-roll the type hash so lcity's own chooser lands on the pitched type of the district
        k = 0
        while True:
            k += 1
            hv2 = h(bid * 0.13 + k * 17.0, 3.3)
            if d == 'mid':
                tt = ['M1', 'M1', 'M3', 'M4', 'M2', 'M5', 'M1'][int(hv2 * 7) % 7]
            elif d == 'new':
                tt = ['N1', 'N2', 'N3', 'N4', 'N5', 'N3', 'N2'][int(hv2 * 7) % 7]
            else:
                tt = 'O5' if 0.78 <= hv2 < 0.86 else 'O2'
            if tt not in ('M2', 'M5', 'O5', 'N1', 'N2', 'N3', 'N4') or k > 60:
                break
        shift = k * 17.0

        def h2(*a):
            if len(a) == 2 and a[1] == 3.3 and abs(a[0] - bid * 0.13) < 1e-9:
                return orig(a[0] + shift, 3.3)
            return orig(*a)
        LCY.h = h2
        try:
            LCY.building_orig(m, b, bid)
        finally:
            LCY.h = orig
        return
    n0 = len(m.V)
    LCY.building_orig(m, b, bid)
    if flat:
        # furniture on a flat roof: parapet ring (0.9 m), stair house (50 %), water tank on legs (new town, 40 %)
        st = b['st']
        # eave height is not returned by lcity; the roof poly sits at the eave: find it from the storeys as lcity does
        zs_ = np.round(np.array([v[2] for v in m.V[n0:]], np.float32), 2)
        zs_ = zs_[zs_ > 3.0]
        if len(zs_) == 0:
            return
        vals, cnt = np.unique(zs_, return_counts=True)
        zt = float(vals[np.argmax(cnt)])     # the eave: the height most vertices of this building share
        trim = LCY.PAL[d]['trim']
        w, dd = x1 - x0, y1 - y0
        if w > 6 and dd > 6:
            for (a0, a1, b0, b1) in ((x0, x1, y0, y0 + 0.35), (x0, x1, y1 - 0.35, y1), (x0, x0 + 0.35, y0, y1), (x1 - 0.35, x1, y0, y1)):
                m.box(a0, a1, b0, b1, zt, zt + 0.9, trim, kind=2.0, bid=float(bid))
            if d == 'new' and h(bid, 13.1) < 0.4:
                tx, ty = x0 + w * 0.7, y0 + dd * 0.35
                m.box(tx - 1.3, tx + 1.3, ty - 1.3, ty + 1.3, zt + 2.2, zt + 4.6, '#7A6E78', kind=2.0, bid=float(bid))
                m.box(tx - 1.0, tx + 1.0, ty - 1.0, ty + 1.0, zt, zt + 2.2, '#5E5466', kind=2.0, bid=float(bid))


def sharpen_lights(mat, k_emit=1.8):
    N = mat.node_tree.nodes
    for n in N:
        if n.type == 'MAP_RANGE' and abs(n.inputs[3].default_value - 0.3) < 1e-6 and abs(n.inputs[4].default_value - 2.0) < 1e-6:
            n.inputs[1].default_value = 0.45
            n.inputs[2].default_value = 0.62
            n.inputs[3].default_value = 0.0
            n.inputs[4].default_value = 2.6
        if n.type == 'MIX' and n.data_type == 'VECTOR':
            for i in (4, 5):
                s = n.inputs[i]
                if not s.is_linked:
                    v = s.default_value
                    if v[0] > 1.2:      # the lit window colours (win_lit x lit_k): 1.8 x brighter
                        s.default_value = (v[0] * k_emit, v[1] * k_emit, v[2] * k_emit)


def paint_existing(mat, lens, px=22.0, vj=0.07):
    """insert EnvStrokes + EnvJitter in front of a material's Emission (skip image cards and glows)"""
    nt = mat.node_tree
    if nt is None:
        return
    ems = [n for n in nt.nodes if n.type == 'EMISSION' and n.inputs['Color'].is_linked]
    for em in ems:
        src = em.inputs['Color'].links[0].from_socket
        sg = nt.nodes.new('ShaderNodeGroup'); sg.node_tree = EP.env_strokes_group()
        sg.inputs['Stroke Px'].default_value = px
        sg.inputs['Lens'].default_value = lens
        jg = nt.nodes.new('ShaderNodeGroup'); jg.node_tree = EP.env_jitter_group()
        jg.inputs['Value Jitter'].default_value = vj
        jg.inputs['Hue Jitter'].default_value = 4.0
        jg.inputs['Tooth'].default_value = 0.0
        nt.links.new(src, jg.inputs['Color'])
        for k in ('Value', 'Hue', 'Bristle'):
            nt.links.new(sg.outputs[k], jg.inputs[k])
        nt.links.new(jg.outputs['Color'], em.inputs['Color'])


def card_image(path, seed, W=4096, H=640):
    """a painted horizon card (RGBA, linear): 3 hill layers, ridge = smooth value noise (cells 260/150/90 px),
    back layer lightest; far domes and spires at fixed fractions of the width on the front layer; strokes from the
    atlas; alpha edge 3 px; warm light specks in 5 small clusters on the front layer"""
    y, x = np.mgrid[0:H, 0:W].astype(np.float32)
    rgba = np.zeros((H, W, 4), np.float32)
    cols = [(0.72, 0.64, 0.76), (0.64, 0.57, 0.70), (0.57, 0.50, 0.64)]     # back -> front (display values)
    for L, (cell, base, amp) in enumerate(((260.0, 0.50, 0.22), (150.0, 0.62, 0.16), (90.0, 0.74, 0.10))):
        xs = np.arange(W, dtype=np.float32)
        ridge = (base - amp * (EP.noise1(xs / cell + seed * 3.1 + L * 11.0, L + seed) - 0.5) * 2.0
                 - 0.05 * (EP.noise1(xs / (cell * 0.37) + L * 5.0, L + seed + 2.0) - 0.5)) * H
        if L == 2:
            # far domes and spires: 4 landmarks at fixed places (rule: fractions 0.18, 0.41, 0.63, 0.86 of the width)
            for j, f in enumerate((0.18, 0.41, 0.63, 0.86)):
                cx = f * W + (h(seed, j) - 0.5) * 120
                if j % 2 == 0:
                    r = 26.0
                    dome = np.where(np.abs(xs - cx) < r, ridge[np.clip(int(cx), 0, W - 1)] - 40 - np.sqrt(np.clip(r * r - (xs - cx) ** 2, 0, None)), H)
                    drum = np.where(np.abs(xs - cx) < r * 0.9, ridge[np.clip(int(cx), 0, W - 1)] - 40, H)
                    ridge = np.minimum(ridge, np.minimum(dome, drum))
                else:
                    sp = np.where(np.abs(xs - cx) < 14, ridge[np.clip(int(cx), 0, W - 1)] - 30 - 90 * (1 - np.abs(xs - cx) / 14), H)
                    ridge = np.minimum(ridge, sp)
        a = np.clip((y - ridge[None, :]) / 3.0, 0, 1)
        c = np.array(cols[L], np.float32)
        # strokes: the atlas's value channel, laid horizontally, 60 px strokes
        lay = a[..., None] * c[None, None, :]
        rgba[..., :3] = rgba[..., :3] * (1 - a[..., None]) + lay
        rgba[..., 3] = np.maximum(rgba[..., 3], a)
    from PIL import Image
    at = np.asarray(Image.open(EP.ATLAS).convert('RGB').resize((1024, 1024)), np.float32) / 255.0
    tu = (x * 2.0).astype(np.int64) % 1024
    tv = (y * 6.0).astype(np.int64) % 1024
    sv = at[tv, tu, 0] - 0.5
    rgba[..., :3] *= (1.0 + 0.12 * sv)[..., None]
    # light clusters on the front layer
    for j in range(5):
        cx = (0.1 + 0.2 * j + 0.08 * h(seed, j, 2.0)) * W
        for k in range(14):
            px = int(cx + (h(seed, j, k) - 0.5) * 160)
            py = int(0.80 * H + (h(seed, j, k, 3.0) - 0.5) * 60)
            if 0 <= px < W - 3 and 0 <= py < H - 3:
                rgba[py:py + 3, px:px + 3, :3] = (1.0, 0.78, 0.50)
    rgba[..., :3] = np.where(rgba[..., :3] <= 0.04045, rgba[..., :3] / 12.92, ((rgba[..., :3] + 0.055) / 1.055) ** 2.4)
    im = bpy.data.images.new('card_%d' % seed, W, H, alpha=True, float_buffer=True)
    im.pixels.foreach_set(rgba[::-1].astype(np.float32).ravel())
    im.filepath_raw = path
    im.file_format = 'OPEN_EXR'
    im.save()
    return im


def painted_cards(cards):
    obs = []
    for i, (c, n, w, ht, seed) in enumerate(cards):
        p = os.path.join(E.BAKE, 'hcard_%d.exr' % seed)
        im = bpy.data.images.load(p) if os.path.exists(p) else card_image(p, seed)
        m = bpy.data.materials.new('hcard_%d' % i); m.use_nodes = True
        nt = m.node_tree; N = nt.nodes; N.clear()
        it = N.new('ShaderNodeTexImage'); it.image = im; it.interpolation = 'Linear'; it.extension = 'EXTEND'
        hz = N.new('ShaderNodeGroup'); hz.node_tree = S.A.haze_group(); hz.inputs['Scale'].default_value = 1.1
        nt.links.new(it.outputs['Color'], hz.inputs['Color'])
        em = N.new('ShaderNodeEmission'); nt.links.new(hz.outputs['Color'], em.inputs['Color'])
        tr = N.new('ShaderNodeBsdfTransparent')
        mx = N.new('ShaderNodeMixShader'); nt.links.new(it.outputs['Alpha'], mx.inputs[0])
        nt.links.new(tr.outputs[0], mx.inputs[1]); nt.links.new(em.outputs[0], mx.inputs[2])
        o = N.new('ShaderNodeOutputMaterial'); nt.links.new(mx.outputs[0], o.inputs['Surface'])
        n = np.array([n[0], n[1], 0.0]); n /= np.linalg.norm(n)
        u = np.array([n[1], -n[0], 0.0])
        c = np.asarray(c, float)
        V = [c - u * w / 2, c + u * w / 2, c + u * w / 2 + (0, 0, ht * 0.75), c - u * w / 2 + (0, 0, ht * 0.75)]
        me = bpy.data.meshes.new('hcard_%d' % i)
        me.from_pydata([tuple(v) for v in V], [], [[0, 1, 2, 3]])
        ul = me.uv_layers.new(); ul.data.foreach_set('uv', [0, 0, 1, 0, 1, 1, 0, 1])
        ob = bpy.data.objects.new('hcard_%d' % i, me); bpy.context.scene.collection.objects.link(ob)
        me.materials.append(m)
        obs.append(ob)
    return obs


def park_fixes():
    """review 3.3: the park path 3 x wider (6.6 m) with a warm gravel edge; the lawn gets a second, larger mottle
    (two scales, +-8 % value) so it stops reading as one flat plane"""
    ob = bpy.data.objects.get('path')
    if ob:
        V = np.array([v.co[:] for v in ob.data.vertices])
        for i in range(0, len(V), 2):
            c = (V[i] + V[i + 1]) / 2
            V[i] = c + (V[i] - c) * 3.0
            V[i + 1] = c + (V[i + 1] - c) * 3.0
        ob.data.vertices.foreach_set('co', V.ravel().astype(np.float32))
        m = ob.data.materials[0]
        for n in m.node_tree.nodes:
            if n.type == 'RGB':
                n.outputs[0].default_value = E.lin('#A8907E')
    lw = bpy.data.materials.get('lawn')
    if lw:
        nt = lw.node_tree
        em = [n for n in nt.nodes if n.type == 'EMISSION'][0]
        src = em.inputs['Color'].links[0].from_socket
        geo = nt.nodes.new('ShaderNodeNewGeometry')
        nz = nt.nodes.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = 1.0 / 90.0; nz.inputs['Detail'].default_value = 2.0
        nt.links.new(geo.outputs['Position'], nz.inputs['Vector'])
        mr = nt.nodes.new('ShaderNodeMapRange'); mr.inputs[3].default_value = 0.92; mr.inputs[4].default_value = 1.08
        nt.links.new(nz.outputs['Fac'], mr.inputs[0])
        sc_ = nt.nodes.new('ShaderNodeVectorMath'); sc_.operation = 'SCALE'
        nt.links.new(src, sc_.inputs[0]); nt.links.new(mr.outputs[0], sc_.inputs['Scale'])
        nt.links.new(sc_.outputs['Vector'], em.inputs['Color'])


def link_cloud():
    path = os.path.join(E.BLEND, 'cloud_v2.blend')
    with bpy.data.libraries.load(path, link=True) as (src, dst):
        dst.objects = ['cloud_v2']
    ob = dst.objects[0]
    bpy.context.scene.collection.objects.link(ob)
    ob.pass_index = 2
    return ob


def bands_comp(sc, d=(700.0, 1500.0, 3000.0), col='#9C8FB5', finish=True):
    ng = E.comp_tree(sc)
    N, L = ng.nodes, ng.links.new
    rl = N.new('CompositorNodeRLayers')

    def M(op, a, b=None):
        n = N.new('ShaderNodeMath'); n.operation = op
        for i, v in enumerate((a, b)):
            if v is None:
                continue
            if isinstance(v, (int, float)):
                n.inputs[i].default_value = v
            else:
                L(v, n.inputs[i])
        return n.outputs[0]

    def step(z, edge, frac):
        n = N.new('ShaderNodeMapRange'); n.interpolation_type = 'SMOOTHSTEP'
        L(z, n.inputs[0]); n.inputs[1].default_value = edge * 0.92; n.inputs[2].default_value = edge * 1.08
        n.inputs[3].default_value = 0.0; n.inputs[4].default_value = frac
        return n.outputs[0]
    z = rl.outputs['Depth']
    tot = M('ADD', M('ADD', step(z, d[0], 0.40), step(z, d[1], 0.30)), step(z, d[2], 0.20))
    notsky = M('LESS_THAN', z, 60000.0)
    idm = N.new('CompositorNodeIDMask'); idm.inputs['Index'].default_value = 2
    L(rl.outputs['Object Index'], idm.inputs['ID value'])
    notcloud = M('SUBTRACT', 1.0, idm.outputs['Alpha'])
    bw = N.new('CompositorNodeRGBToBW'); L(rl.outputs['Image'], bw.inputs[0])
    notlight = N.new('ShaderNodeMapRange'); L(bw.outputs[0], notlight.inputs[0])
    notlight.inputs[1].default_value = 0.75; notlight.inputs[2].default_value = 1.2
    notlight.inputs[3].default_value = 1.0; notlight.inputs[4].default_value = 0.35
    fac = M('MULTIPLY', M('MULTIPLY', M('MULTIPLY', tot, notsky), notcloud), notlight.outputs[0])
    mx = N.new('ShaderNodeMix'); mx.data_type = 'RGBA'
    L(fac, mx.inputs[0]); L(rl.outputs['Image'], mx.inputs[6]); mx.inputs[7].default_value = E.lin(col)
    fg = N.new('CompositorNodeGlare'); fg.inputs['Type'].default_value = 'Fog Glow'
    fg.inputs['Threshold'].default_value = 1.0; fg.inputs['Size'].default_value = 6; fg.inputs['Strength'].default_value = 0.7
    L(mx.outputs[2], fg.inputs['Image'])
    out = E.paint_finish(ng, fg.outputs['Image'], 4.0) if finish else fg.outputs['Image']
    go = N.new('NodeGroupOutput'); L(out, go.inputs[0])


CARDS = [
    ((-3500.0, 0.0, -2.0), (1, 0), 7000.0, 120.0, 21),
    ((-5400.0, 600.0, -2.0), (1, -0.1), 9000.0, 150.0, 22),
    ((-7800.0, -400.0, -2.0), (1, 0.05), 13000.0, 190.0, 23),
    ((-1300.0, 2400.0, -2.0), (0, -1), 6000.0, 110.0, 24),
    ((-1800.0, 4300.0, -2.0), (0.1, -1), 9000.0, 150.0, 25),
    ((-1300.0, -2400.0, -2.0), (0, 1), 6000.0, 110.0, 26),
]
PANEL_BANDS = {'kf16': (700.0, 1500.0, 3000.0), 'kf31': (420.0, 950.0, 2000.0)}


def main():
    panel = sys.argv[sys.argv.index('--panel') + 1]
    pct = int(sys.argv[sys.argv.index('--pct') + 1]) if '--pct' in sys.argv else 100
    sys.path.insert(0, S.STUDIO + '/05-keyframes/scripts')
    import keys4
    k = keys4.BY_ID[16 if panel == 'kf16' else 31]
    CAMP[:] = k['pos']
    T0 = time.time()
    sc = E.scene('city_' + panel, spp=16, pct=pct)
    sc.view_layers[0].use_pass_object_index = True
    sc.view_layers[0].use_pass_z = True
    sc.cycles.glossy_bounces = 1
    sc.cycles.max_bounces = 2
    LCY.building_orig = LCY.building
    LCY.building = building
    mat = LCY.mat_city(lit_k=1.75)
    sharpen_lights(mat)
    obs, n = LCY.build_buildings(mat)
    LCY.landmarks(mat)
    LCY.build_trees(mat)
    qm = LCY.ground_and_water()
    LCY.bridges(qm)
    qm.obj('quays', mat)
    painted_cards(CARDS)
    park_fixes()
    link_cloud()
    c = S.D.Cam(k['pos'], k['bearing'], k['pitch'], k['lens'])
    S.D.camera(c, clip=(0.5, 4.0e5))
    for m in list(bpy.data.materials):
        if m.name.startswith(('hcard', 'cloud_v2')) or m.library is not None:
            continue
        paint_existing(m, k['lens'])
    bands_comp(sc, PANEL_BANDS[panel], finish='--nofinish' not in sys.argv)
    build_s = time.time() - T0
    print('BUILD %.1f s, %d buildings' % (build_s, n), flush=True)
    out = os.path.join(E.RENDERS, 'city_%s.png' % panel)
    E.render(out, label='city_' + panel)
    if '--save' in sys.argv and panel == 'kf16':
        # a whole saved wide is 175 MB (13,600 buildings with per-face attributes), over the 90 MB asset limit, so
        # the city stays a script asset (lcity + this file) and city_look.blend keeps only its look: the patched
        # city material, the painted horizon cards and the compositor's band tree, for shots to link
        for ob in list(bpy.data.objects):
            if not ob.name.startswith('hcard') and ob.type == 'MESH':
                bpy.data.objects.remove(ob)
        mat.use_fake_user = True
        sc.use_fake_user = True
        for im in bpy.data.images:
            if im.name.startswith('card_') and im.library is None:
                im.pack()
        E.save_blend(os.path.join(E.BLEND, 'city_look.blend'))


if __name__ == '__main__':
    main()
