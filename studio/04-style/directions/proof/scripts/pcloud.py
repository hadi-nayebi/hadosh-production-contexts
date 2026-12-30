"""The one cloud, v3 (review-proof-v1 G1): rebuilt from seven large masses carrying one tier of large cauliflower
heads, nothing smaller than 13 % of the cloud's width; a flat base with five broad pouches; the crevices between
heads darkened by a baked occlusion (Cycles AO baked to the mesh once); a soft translucent edge and no specular
rim in the material. Built once and cached (bake/cloud_v3.npz: V, T, H, AO); every frame loads the same mesh.

Design numbers (metres before the locked scale CS = 0.95, about 1.75 km across):
  masses (x, y, height of centre over the base, r): a central tower, four shoulders round it, two low flanks
  heads: on each mass's upper cap, golden-angle placed, 0.42-0.55 of the mass radius, polar 18-62 deg; none under
         r 118 m (diameter 236 m = 13.5 % of the width; the reviewer's floor is 8 %)
"""
import math
import os
import numpy as np
import bpy
import pkit as K

D, L = K.D, K.L

MASSES = [(-60, 20, 540, 450),          # A: the tower (top about 1 km over the base)
          (-470, 250, 290, 330),       # B
          (430, -290, 270, 320),       # C
          (420, 370, 230, 290),        # D
          (-500, -350, 210, 280),      # E
          (-860, 10, 150, 235),        # F: low flank
          (840, 30, 150, 235)]         # G: low flank
HEADS_PER = [7, 4, 4, 3, 3, 2, 2]
POUCHES = [(-520, 0, 420, 14), (-80, 230, 440, 22), (330, -160, 440, 10), (560, 260, 400, 26), (-200, -320, 380, 6)]
MIN_HEAD = 118.0


def heads():
    """each mass is a cauliflower: a core (0.78 r) covered over its upper 115 deg by heads of 0.40-0.55 r (never under
    MIN_HEAD) at 0.80 r from its centre, golden-angle placed and sized by the fixed hash; under it a skirt whose
    equator sits at the base, so the sides come down steeply into the flat base"""
    s = K.CS
    cx, cy = K.CC
    cores = [(cx + a * s, cy + b * s, K.CBASE + z * s, 0.78 * r * s, 0) for (a, b, z, r) in MASSES]
    ga = math.pi * (3 - math.sqrt(5))
    kids = []
    for mi, (a, b, z, r) in enumerate(MASSES):
        rh_mean = max(MIN_HEAD, 0.47 * r)
        cap = 2 * math.pi * (0.8 * r) ** 2 * (1 - math.cos(math.radians(115)))
        nk = int(round(1.25 * cap / (math.pi * rh_mean ** 2)))
        for k in range(nk):
            t = (k + 0.5) / nk
            pol = math.acos(1 - t * (1 - math.cos(math.radians(115))))
            az = k * ga + mi * 2.1 + 0.6
            crown = pol < math.radians(55)
            rr = max(MIN_HEAD, r * ((0.44 + 0.18 * L.h(mi, k, 3.7)) if crown else (0.36 + 0.12 * L.h(mi, k, 3.7))))
            d = r * 0.80
            kz = z + d * math.cos(pol)
            if kz - rr < 0.10 * r:          # (v3.1) no head hangs below the masses' waist: no lip over the base
                continue
            kids.append((cx + (a + d * math.sin(pol) * math.cos(az)) * s, cy + (b + d * math.sin(pol) * math.sin(az)) * s,
                         K.CBASE + kz * s, rr * s, 1))
    feet = [(cx + a * s, cy + b * s, K.CBASE + r * s * 0.07, r * s * 0.7, 0) for (a, b, r, hang) in POUCHES]
    skirts = [(cx + a * s, cy + b * s, K.CBASE + 0.30 * r * s, 0.97 * r * s, 3) for (a, b, z, r) in MASSES]
    H = np.array(cores + kids + feet + skirts, float)
    hang_of = {len(cores) + len(kids) + i: POUCHES[i][3] for i in range(len(POUCHES))}
    return H, hang_of


def bake_ao(V, T, dist=160.0, samples=64):
    """Cycles AO baked to the mesh's vertices (once): 1 open, 0 enclosed; the crevices between heads"""
    sc = bpy.context.scene
    ob = D.mesh('cloud_aobake', V, T, smooth=True)
    m = bpy.data.materials.new('aob'); m.use_nodes = True
    ob.data.materials.append(m)
    ca = ob.data.color_attributes.new('aoc', 'FLOAT_COLOR', 'POINT')
    ob.data.color_attributes.active_color = ca
    for o in sc.objects:
        o.select_set(False)
    bpy.context.view_layer.objects.active = ob
    ob.select_set(True)
    sc.render.engine = 'CYCLES'
    sc.cycles.samples = samples
    sc.world = sc.world or bpy.data.worlds.new('w')
    sc.world.light_settings.distance = dist
    sc.render.bake.target = 'VERTEX_COLORS'
    bpy.ops.object.bake(type='AO')
    a = np.empty(len(ob.data.vertices) * 4, np.float32)
    ob.data.color_attributes['aoc'].data.foreach_get('color', a)
    ao = a.reshape(-1, 4)[:, 0].copy()
    bpy.data.objects.remove(ob)
    return ao


def mesh_arrays(voxel=11.0):
    p = f'{K.BAKE}/cloud_v3.npz'
    if os.path.exists(p):
        z = np.load(p)
        return z['V'], z['T'], z['H'], z['AO']
    H, hang_of = heads()
    ob = K.sdf_union_smooth('cloud_build', H[:, :4], voxel, mean_width=2, mean_iter=4)
    V, T, _ = D.mesh_arrays(ob)
    V = V.astype(np.float64)
    hang = np.zeros(len(V))
    for i, hd in hang_of.items():
        x, y, z, r, _ = H[i]
        dd = np.hypot(V[:, 0] - x, V[:, 1] - y) / r
        hang += hd * K.CS * np.exp(-2.2 * dd * dd)
    d = np.minimum(V[:, 2] - K.CBASE, 0.0)
    Bk = 25.0
    V[:, 2] = np.where(d < 0, K.CBASE + K.SQUASH * d - (1 - K.SQUASH) * Bk * (1 - np.exp(d / Bk)), V[:, 2])
    depth = np.clip((K.CBASE - V[:, 2]) / 50.0, 0, 1)
    V[:, 2] -= hang * depth * 0.30
    # one underside: everything under the level is pulled onto a single shallow dome (no stacked ledges where squashed
    # masses overlapped): z = base - sag * (1 - (r/R)^2), R the footprint radius
    rr = np.hypot((V[:, 0] - K.CC[0]) / (900 * K.CS), (V[:, 1] - K.CC[1]) / (760 * K.CS))
    # one flat, very slightly domed floor for every mass (v3.1: the per-pouch hang and the 10 % of each skirt's depth
    # that the floor kept left a stack of plates at different depths under the cloud, read from the street)
    floor = K.CBASE - 8.0 * np.clip(1 - rr * rr, 0, 1)
    under = V[:, 2] < K.CBASE
    V[:, 2] = np.where(under, floor + (V[:, 2] - floor) * 0.015, V[:, 2])
    bpy.data.objects.remove(ob)
    ao = bake_ao(V.astype(np.float32), T)
    np.savez_compressed(p, V=V.astype(np.float32), T=T.astype(np.int32), H=H.astype(np.float32), AO=ao.astype(np.float32))
    return V.astype(np.float32), T.astype(np.int32), H.astype(np.float32), ao.astype(np.float32)


def soft_normals(V, Nn, H, k=6.0, w_mesh=0.45):
    """each vertex's normal blended from its nearest heads' sphere normals (softmin by signed distance) and the mesh
    normal: every head is shaded as its own round form (the cauliflower read), crevices keep the mesh's turn"""
    d = np.linalg.norm(V[:, None, :] - H[None, :, :3], axis=-1)
    sd = (d - H[None, :, 3]) / H[None, :, 3]
    w = np.exp(-k * (sd - sd.min(1, keepdims=True)))
    dirs = (V[:, None, :] - H[None, :, :3]) / np.maximum(d[..., None], 1e-6)
    nb = (w[..., None] * dirs).sum(1)
    nb /= np.maximum(np.linalg.norm(nb, axis=1, keepdims=True), 1e-6)
    n = (1 - w_mesh) * nb + w_mesh * Nn
    return n / np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-6)


def dusk_colours(V, Nn, H, AO, sun, lit='#FFEAD0', warm='#EE9A88', shade='#625890', crev='#2E2856', base='#3A3062',
                 sky='#C8C4E6'):
    """per-vertex dusk light (linear): the sky fill from above makes the crown light and the base dark (value by
    height and by up-facing), the low sun warms the heads that face it (a wrapped Lambert on each head's own normal),
    the baked occlusion darkens the crevices; one warm terminator band; nothing view dependent here"""
    n = soft_normals(V, Nn, H[H[:, 4] < 2])
    hgt = np.clip((V[:, 2] - K.CBASE) / 820.0, 0, 1)
    up = np.clip(n[:, 2], 0, 1)
    # the shade: cool, darker low in the cloud, lifted by the sky on up-facing crowns
    col = D.lin3(shade)[None] * (0.70 + 0.30 * hgt[:, None]) + D.lin3(base)[None] * ((1 - hgt) * 0.30)[:, None]
    col = col + (D.lin3(sky) - D.lin3(shade))[None] * (up ** 3 * (0.3 + 0.7 * hgt) * 0.55)[:, None]
    # the key: a painted terminator (narrow band), each head lit on its own round form
    ndl = n @ sun
    x = np.clip((ndl + 0.12) / 0.45, 0, 1); lam = x * x * (3 - 2 * x)
    col = col * (1 - lam[:, None]) + D.lin3(lit)[None] * lam[:, None] * (0.85 + 0.25 * hgt[:, None])
    term = np.exp(-((ndl + 0.02) / 0.13) ** 2) * (0.35 + 0.65 * hgt)
    col = col + (D.lin3(warm) - col) * (term * 0.45)[:, None]
    down = np.clip(-Nn[:, 2], 0, 1) ** 2
    col = col * (1 - down[:, None]) + D.lin3(base)[None] * down[:, None]
    occ = np.clip((AO - 0.30) / 0.65, 0, 1)
    col = col * (0.45 + 0.55 * occ)[:, None] + (D.lin3(crev) * 0.5)[None] * ((1 - occ) * 0.4)[:, None]
    return col.astype(np.float32)


def mat_cloud(name, edge=0.34, edge_col='#F4E6EE', edge_k=0.30, haze_scale=9.0, haze=True):
    """emission of the baked col; at the silhouette a soft translucent edge: over a broad grazing band the colour lifts
    a little toward edge_col (light through thin cloud) and the surface turns transparent (no hard outline, no
    specular-looking rim: nothing depends on the sun's direction here); the base is never see-through"""
    m = bpy.data.materials.new(name)
    nt = D.nodes(m); N = nt.nodes; Lk = nt.links.new
    at = N.new('ShaderNodeAttribute'); at.attribute_name = 'col'
    geo = N.new('ShaderNodeNewGeometry')
    lw = N.new('ShaderNodeLayerWeight'); lw.inputs['Blend'].default_value = 0.5
    fac = lw.outputs['Facing']                         # 0 facing the camera, 1 grazing
    lift = N.new('ShaderNodeMapRange'); lift.inputs[1].default_value = 0.62; lift.inputs[2].default_value = 1.0
    lift.interpolation_type = 'SMOOTHSTEP'; Lk(fac, lift.inputs[0])
    nzs = N.new('ShaderNodeSeparateXYZ'); Lk(geo.outputs['Normal'], nzs.inputs[0])
    upm = N.new('ShaderNodeMapRange'); upm.inputs[1].default_value = -0.6; upm.inputs[2].default_value = 0.0; Lk(nzs.outputs[2], upm.inputs[0])
    lk0 = N.new('ShaderNodeMath'); lk0.operation = 'MULTIPLY'; Lk(lift.outputs[0], lk0.inputs[0]); Lk(upm.outputs[0], lk0.inputs[1])
    lk = N.new('ShaderNodeMath'); lk.operation = 'MULTIPLY'; lk.inputs[1].default_value = edge_k; Lk(lk0.outputs[0], lk.inputs[0])
    mx_c = N.new('ShaderNodeMix'); mx_c.data_type = 'RGBA'
    Lk(lk.outputs[0], mx_c.inputs[0]); Lk(at.outputs['Color'], mx_c.inputs[6]); mx_c.inputs[7].default_value = D.lin(edge_col)
    src = mx_c.outputs[2]
    if haze:
        hz = N.new('ShaderNodeGroup'); hz.node_tree = K.A.haze_group(); hz.inputs['Scale'].default_value = haze_scale
        Lk(src, hz.inputs['Color']); src = hz.outputs[0]
    e = N.new('ShaderNodeEmission'); Lk(src, e.inputs['Color'])
    tr = N.new('ShaderNodeBsdfTransparent')
    mr = N.new('ShaderNodeMapRange'); mr.inputs[1].default_value = 1.0 - edge; mr.inputs[2].default_value = 1.0
    mr.interpolation_type = 'SMOOTHERSTEP'; Lk(fac, mr.inputs[0])
    sz = N.new('ShaderNodeSeparateXYZ'); Lk(geo.outputs['Normal'], sz.inputs[0])
    dm = N.new('ShaderNodeMapRange'); dm.inputs[1].default_value = -0.9; dm.inputs[2].default_value = -0.5
    Lk(sz.outputs[2], dm.inputs[0])
    em = N.new('ShaderNodeMath'); em.operation = 'MULTIPLY'; Lk(mr.outputs[0], em.inputs[0]); Lk(dm.outputs[0], em.inputs[1])
    mx = N.new('ShaderNodeMixShader')
    Lk(em.outputs[0], mx.inputs[0]); Lk(e.outputs[0], mx.inputs[1]); Lk(tr.outputs[0], mx.inputs[2])
    o = N.new('ShaderNodeOutputMaterial'); Lk(mx.outputs[0], o.inputs['Surface'])
    return m


def cloud_object(mat, name='cloud', offset=(0.0, 0.0, 0.0)):
    V, T, H, AO = mesh_arrays()
    ob = D.mesh(name, V + np.asarray(offset, np.float32), T, mat=mat, smooth=True)
    return ob, H, AO


def cloud_key(bearing=205.0, elev=24.0):
    """the cloud's painted key (the bible: the cloud is re-lit per act): from the afterglow's side of the frame, swung
    south to bearing 205 and raised to 24 deg, so from the city (KF02 looks along bearing 286) it side-lights the cloud
    from screen left and from above: every head has a lit and a shaded half (the cumulus read). The true sun (255,
    5 deg) would backlight it from the city: one flat shade with a bright rim, the 'putty' of v1."""
    b = math.radians(bearing); e = math.radians(elev)
    return np.array([math.sin(b) * math.cos(e), math.cos(b) * math.cos(e), math.sin(e)])


def dusk_cloud(name='cloud', sun=None, **kw):
    """the dusk cloud of act 1 (KF02): mesh, colours, material"""
    sun = cloud_key() if sun is None else sun
    ob, H, AO = cloud_object(mat_cloud(name + '_m'), name)
    V, _, Nn = D.mesh_arrays(ob)
    D.set_pattr(ob, 'col', dusk_colours(V, Nn, H, AO, sun, **kw))
    return ob, H, AO
