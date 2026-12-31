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
POUCHES4 = [(-420, 60, 360, 90), (180, -120, 400, 110), (560, 220, 300, 80)]   # v4 floor pouches (along, across, width, sag m)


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
    p = f'{K.BAKE}/cloud_v4.npz'
    if os.path.exists(p):
        z = np.load(p)
        return z['V'], z['T'], z['H'], z['AO']
    H, hang_of = heads()
    ob = K.sdf_union_smooth('cloud_build', H[:, :4], voxel, mean_width=2, mean_iter=4)
    V, T, _ = D.mesh_arrays(ob)
    V = V.astype(np.float64)
    # v4 (review-proof-v2 KF02 fix 1: "a cloud sitting on a plate"): no flat floor. Under the condensation level the
    # union's own round undersides (each mass's skirt, the feet) are kept but scaled to a quarter of their depth,
    # with a soft ceiling near SMAX: each mass hangs as its own shallow convex belly (35-75 m), the bellies meet in soft
    # creases, and the outline rounds up into the sides (slope 1 at the level: no corner). Three stated pouches add
    # up to 20 m more sag where the floor is broadest, so it never reads as one scalloped disc.
    d = np.maximum(K.CBASE - V[:, 2], 0.0)
    extra = np.zeros(len(V))
    for (a, b, r, dep) in POUCHES4:
        dd = np.hypot(V[:, 0] - (K.CC[0] + a * K.CS), V[:, 1] - (K.CC[1] + b * K.CS)) / (r * K.CS)
        extra += dep * np.exp(-dd * dd)
    SC = 45.0 * K.CS                                   # the turn-under's radius: a rounded corner, never a crease
    dn = SC * (1 - np.exp(-d / SC)) + d * (0.13 + 0.0012 * extra)
    V[:, 2] = np.where(d > 0, K.CBASE - dn, V[:, 2])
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


def dusk_colours(V, Nn, H, AO, sun, lit='#FFEAD0', warm='#EE9A88', shade='#6E6496', crev='#7A5C86', base='#3A3062',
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
    # proof v4 (review-proof-v3 fix 2 / item 5: "a clay or meringue sculpture"): the terminator twice as broad (a matte,
    # vapour turn, no narrow band that reads as a glossy highlight), the lit side a step lower and the warm band weaker
    x = np.clip((ndl + 0.30) / 0.90, 0, 1); lam = x * x * (3 - 2 * x)
    col = col * (1 - lam[:, None]) + D.lin3(lit)[None] * lam[:, None] * (0.80 + 0.18 * hgt[:, None])
    term = np.exp(-((ndl + 0.02) / 0.26) ** 2) * (0.35 + 0.65 * hgt)
    col = col + (D.lin3(warm) - col) * (term * 0.28)[:, None]
    down = np.clip(-Nn[:, 2], 0, 1) ** 2
    # v4: the floor graded lighter toward the afterglow (the low sun's side, bearing 255) and its pouches' rims lifted by
    # the sky they turn toward, so the underside reads as soft pouches, not one dark disc
    sxy = np.array([math.sin(math.radians(255.0)), math.cos(math.radians(255.0))])
    tow = np.clip(((V[:, 0] - K.CC[0]) * sxy[0] + (V[:, 1] - K.CC[1]) * sxy[1]) / (850.0 * K.CS), -1, 1)
    fl = D.lin3(base)[None] * (1.0 + 0.55 * np.clip(tow, 0, 1)[:, None] - 0.12 * np.clip(-tow, 0, 1)[:, None])
    col = col * (1 - down[:, None]) + fl * down[:, None]
    # proof v4: the crevices at most 25 % darker than the lobes round them (v3: down to 45 %, dark purple), and tinted
    # a warm violet (light scattered inside the cloud), not a near-black purple
    occ = np.clip((AO - 0.30) / 0.65, 0, 1)
    col = col * (0.75 + 0.25 * occ)[:, None]
    col = col + (D.lin3(crev) - col) * ((1 - occ) * 0.18)[:, None]
    return col.astype(np.float32)


def mat_cloud(name, edge=0.40, edge_col='#F4E6EE', edge_k=0.0, haze_scale=9.0, haze=True):
    """emission of the baked col; at the silhouette a soft translucent edge: over a broad grazing band the surface turns
    transparent (no hard outline); the base is never see-through.
    proof v4 (item 5): the rim lift off (edge_k 0: v3's lift toward a pale edge colour at grazing angles read as a
    sheen); the band 0.40 (a wider band only gave 3-5 px on screen and drew dark arcs where inner lobes thinned): the
    10-20 px soft edge is set in pixels in the compositor (pkit.feather_cloud)"""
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


# ======================================================================== v4.1 (review-proof-v4 item 2)
# "a sharp clay sculpture slightly out of focus": v4's softness was a compositor blur of the outline only, every inner
# lobe edge stayed crisp; and the lobes were lit from the upper left and front while the sun sits low behind the city.
# v4.1: (a) the edge is in the surface: each point turns transparent toward its own silhouette over a band set in
# PIXELS from its own lobe's radius on screen (attribute 'cb', the |N.I| at which it is fully opaque), so outer and
# inner lobe edges soften alike (a front lobe's edge shows the lobe behind it through it); back faces are fully
# transparent (the edge's ray passes through the skin to whatever lies behind: sky, or the next lobe); no compositor
# feather. (b) the light: the low sun behind the city backlights the cloud: a warm peach rim on the edges that turn
# toward it (lower and sun-side edges, light through the thin vapour), a cool lavender top from the sky, the body a
# soft violet lifted by the dusk sky dome, the floor lifted by the afterglow and the city (no more than 25 % darker
# than the lit lobes).

SUN41 = (255.0, 5.0)        # the scene's sun (a_common SUN_B / SUN_E): bearing, elevation


def _dir(bearing, elev):
    b = math.radians(bearing); e = math.radians(elev)
    return np.array([math.sin(b) * math.cos(e), math.cos(b) * math.cos(e), math.sin(e)])


def lobe_radius(V, H, k=6.0):
    """each point's own lobe radius (m): the softmin-weighted radius of its nearest heads (as soft_normals)"""
    d = np.linalg.norm(V[:, None, :] - H[None, :, :3], axis=-1)
    sd = (d - H[None, :, 3]) / H[None, :, 3]
    w = np.exp(-k * (sd - sd.min(1, keepdims=True)))
    return (w * H[None, :, 3]).sum(1) / w.sum(1)


def edge_band(V, H, cam_pos, fpx, band_px):
    """'cb' per point: the |N.I| above which the surface is opaque, so that the transparent band at its silhouette is
    band_px wide on screen for a lobe of its own radius at its own distance (sphere: px from the rim
    = R (1 - sqrt(1 - x^2)) at |N.I| = x)"""
    R = lobe_radius(V, H) * fpx / np.maximum(np.linalg.norm(V - np.asarray(cam_pos)[None], axis=1), 1.0)
    q = np.clip(1.0 - band_px / np.maximum(R, band_px * 1.05), 0.0, 1.0)
    return np.sqrt(1.0 - q * q).astype(np.float32), R


def backlit_colours(V, Nn, H, AO, sun=None, top='#D2CAEE', body='#685C90', sky_lo='#B98AA6', warm='#F4AA8C',
                    floor='#88709A', glow='#D69486', warm_k=0.55):
    """per-vertex dusk light (linear) for the backlit cloud: no light faces the camera head-on. The sky dome lights
    each head from above (cool lavender top, a broad wrapped turn so each head keeps a lit crown and a softer belly:
    the cauliflower read stays); the bright western sky, low and behind, warms the sun-side flanks; the afterglow
    and the city lift the floor (warm mauve, lighter toward the sun); the baked occlusion keeps the crevices at most
    25 % darker"""
    sun = _dir(*SUN41) if sun is None else sun
    n = soft_normals(V, Nn, H[H[:, 4] < 2])
    hgt = np.clip((V[:, 2] - K.CBASE) / 820.0, 0, 1)
    up = n[:, 2]
    # the dome: wrapped Lambert from straight up, a broad soft turn
    x = np.clip((up + 0.55) / 1.40, 0, 1); dome = x * x * (3 - 2 * x)
    col = D.lin3(body)[None] * (0.82 + 0.18 * hgt[:, None])
    col = col + (D.lin3(top) - col) * (dome ** 1.4 * (0.70 + 0.30 * hgt))[:, None]
    # the low western sky behind: sun-side flanks warm (wrapped, horizontal component of the sun direction)
    sh = sun.copy(); sh[2] = 0.0; sh /= np.linalg.norm(sh)
    side = np.clip((n @ sh + 0.15) / 1.15, 0, 1) ** 1.5
    col = col + (D.lin3(warm) - col) * (side * warm_k * (1 - 0.5 * np.clip(up, 0, 1)))[:, None]
    # the lower body: the warm sky low behind it (between the body and the floor)
    low = np.clip(1.0 - hgt / 0.35, 0, 1) * np.clip(1.0 - up, 0, 1) * 0.5
    col = col + (D.lin3(sky_lo) - col) * (low * 0.35)[:, None]
    # the floor: lifted by the afterglow and the city glow, lighter toward the sun
    down = np.clip(-Nn[:, 2], 0, 1) ** 2
    sxy = sh[:2]
    tow = np.clip(((V[:, 0] - K.CC[0]) * sxy[0] + (V[:, 1] - K.CC[1]) * sxy[1]) / (850.0 * K.CS), -1, 1)
    fl = D.lin3(floor)[None] + (D.lin3(glow) - D.lin3(floor))[None] * (0.45 * np.clip(tow, 0, 1))[:, None]
    col = col * (1 - down[:, None]) + fl * down[:, None]
    occ = np.clip((AO - 0.30) / 0.65, 0, 1)
    col = col * (0.78 + 0.22 * occ)[:, None]
    return col.astype(np.float32), n.astype(np.float32)


def mat_cloud41(name, sun=None, rim_col='#FFC29A', rim_k=1.0, rim_lo=0.35, rim_in=0.35, rim_out=2.4, top_rim_col=None, haze_scale=9.0, haze=True,
                floor_solid=True):
    """emission of 'col'; transparency toward each point's own silhouette over its pixel band ('cb'); back faces fully
    transparent; a warm rim in the same band on the edges that turn toward the low sun (the screen-projected sun side
    and the lower edges: rim_lo weights the lower edges against the top); the floor (n_z under -0.5) never see-through"""
    sun = _dir(*SUN41) if sun is None else np.asarray(sun, float)
    m = bpy.data.materials.new(name)
    nt = D.nodes(m); N = nt.nodes; Lk = nt.links.new

    def mth(op, a, b=None, c=None, clamp=False):
        n_ = N.new('ShaderNodeMath'); n_.operation = op; n_.use_clamp = clamp
        for i, v in enumerate((a, b, c)):
            if v is None:
                continue
            if isinstance(v, (int, float)):
                n_.inputs[i].default_value = float(v)
            else:
                Lk(v, n_.inputs[i])
        return n_.outputs[0]

    def vm(op, a, b):
        n_ = N.new('ShaderNodeVectorMath'); n_.operation = op
        for i, v in enumerate((a, b)):
            if isinstance(v, (tuple, list, np.ndarray)):
                n_.inputs[i].default_value = tuple(float(q) for q in v)
            else:
                Lk(v, n_.inputs[i])
        return n_.outputs['Value'] if op == 'DOT_PRODUCT' else n_.outputs[0]

    def smooth(e0, e1, x):
        n_ = N.new('ShaderNodeMapRange'); n_.interpolation_type = 'SMOOTHSTEP'
        for i, v in ((1, e0), (2, e1)):
            if isinstance(v, (int, float)):
                n_.inputs[i].default_value = float(v)
            else:
                Lk(v, n_.inputs[i])
        Lk(x, n_.inputs[0])
        return n_.outputs[0]
    at = N.new('ShaderNodeAttribute'); at.attribute_name = 'col'
    acb = N.new('ShaderNodeAttribute'); acb.attribute_name = 'cb'
    asn = N.new('ShaderNodeAttribute'); asn.attribute_name = 'sn'
    geo = N.new('ShaderNodeNewGeometry')
    ndi = mth('ABSOLUTE', vm('DOT_PRODUCT', geo.outputs['Normal'], geo.outputs['Incoming']))
    alpha = smooth(0.0, acb.outputs['Fac'], ndi)                                     # 0 at the silhouette, 1 inside its band
    # the warm rim: in a band a little wider than the alpha's, on the sun's side of each lobe (soft normal toward the
    # sun's direction, which lies behind the cloud: at the silhouette that is the sun's side on screen) and low
    band = mth('SUBTRACT', 1.0, smooth(mth('MULTIPLY', acb.outputs['Fac'], rim_in), mth('MULTIPLY', acb.outputs['Fac'], rim_out, clamp=True), ndi))
    sn = vm('NORMALIZE', asn.outputs['Vector'], (0, 0, 0))
    toward = mth('MULTIPLY_ADD', vm('DOT_PRODUCT', sn, tuple(sun)), 0.7, 0.45)
    toward = mth('MINIMUM', mth('MAXIMUM', toward, 0.0), 1.0)
    szn = N.new('ShaderNodeSeparateXYZ'); Lk(sn, szn.inputs[0])
    lowk = mth('SUBTRACT', 1.0, mth('MULTIPLY', mth('MAXIMUM', szn.outputs[2], 0.0), 1.0 - rim_lo))
    aou = N.new('ShaderNodeAttribute'); aou.attribute_name = 'outer'
    rimw = mth('MULTIPLY', mth('MULTIPLY', mth('MULTIPLY', mth('MULTIPLY', band, toward), lowk), aou.outputs['Fac']), rim_k, clamp=True)
    # inner edges: the lobe's colour fades into the lobe behind it ('bcol') over its own band; outer edges thin out
    abc = N.new('ShaderNodeAttribute'); abc.attribute_name = 'bcol'
    inner_w = mth('MULTIPLY', mth('SUBTRACT', 1.0, alpha), mth('SUBTRACT', 1.0, aou.outputs['Fac']))
    mx_b = N.new('ShaderNodeMix'); mx_b.data_type = 'RGBA'
    Lk(inner_w, mx_b.inputs[0]); Lk(at.outputs['Color'], mx_b.inputs[6]); Lk(abc.outputs['Color'], mx_b.inputs[7])
    alpha = mth('ADD', mth('MULTIPLY', alpha, aou.outputs['Fac']), mth('SUBTRACT', 1.0, aou.outputs['Fac']))
    mx_c = N.new('ShaderNodeMix'); mx_c.data_type = 'RGBA'
    Lk(rimw, mx_c.inputs[0]); Lk(mx_b.outputs[2], mx_c.inputs[6]); mx_c.inputs[7].default_value = D.lin(rim_col)
    src = mx_c.outputs[2]
    if haze:
        hz = N.new('ShaderNodeGroup'); hz.node_tree = K.A.haze_group(); hz.inputs['Scale'].default_value = haze_scale
        Lk(src, hz.inputs['Color']); src = hz.outputs[0]
    e = N.new('ShaderNodeEmission'); Lk(src, e.inputs['Color'])
    tr = N.new('ShaderNodeBsdfTransparent')
    if floor_solid:
        sz = N.new('ShaderNodeSeparateXYZ'); Lk(geo.outputs['Normal'], sz.inputs[0])
        solid = smooth(-0.5, -0.85, sz.outputs[2])                                   # 1 on the floor proper
        alpha = mth('MAXIMUM', alpha, solid)
    # only the first surface the camera ray meets may thin out: behind a front lobe's edge the ray crosses that lobe's
    # back face (transparent) and must stop on the next front face (the lobe behind, opaque); without this the lobe
    # behind, itself near grazing in its crevice, let the sky through as thin bright lines (v4.1 first test)
    lp = N.new('ShaderNodeLightPath')
    later = mth('GREATER_THAN', lp.outputs['Transparent Depth'], 0.5)
    alpha = mth('MAXIMUM', alpha, later)
    alpha = mth('MULTIPLY', alpha, mth('SUBTRACT', 1.0, geo.outputs['Backfacing']))
    if os.environ.get('PCLDBG') == 'opaque':
        alpha = mth('ADD', 1.0, 0.0)
    elif os.environ.get('PCLDBG') == 'rim':
        Lk(rimw, e.inputs['Strength'])
    mx = N.new('ShaderNodeMixShader')
    Lk(alpha, mx.inputs[0]); Lk(tr.outputs[0], mx.inputs[1]); Lk(e.outputs[0], mx.inputs[2])
    o = N.new('ShaderNodeOutputMaterial'); Lk(mx.outputs[0], o.inputs['Surface'])
    return m


def outer_weight(V, T, cam, band_px, W=1920, Hh=1080, pad=400):
    """'outer' per point: 1 where the point lies on screen within about two bands of the cloud's own outline (the
    rasterised projection of its triangles), 0 deeper inside: the warm rim of light through thin vapour belongs to
    the outer edge (sky behind it), never to an inner lobe's edge seen against the cloud (v4.1 first test: thin warm
    lines in the crevices)"""
    from PIL import Image, ImageDraw
    from scipy.ndimage import distance_transform_edt, map_coordinates
    u, v, z = cam.px(V)
    ok = z > 0
    im = Image.new('L', (W + 2 * pad, Hh + 2 * pad), 0); dr = ImageDraw.Draw(im)
    U = u + pad; Vv = v + pad
    for t in T:
        if ok[t].all():
            dr.polygon([(float(U[i]), float(Vv[i])) for i in t], fill=255)
    M = np.asarray(im) > 0
    dist = distance_transform_edt(M)
    if os.environ.get('PCLDBG'):
        Image.fromarray((np.clip(dist, 0, 255)).astype(np.uint8)).save('/tmp/pf/outer_dist.png')
        print('OUTERDBG', len(T), int(ok.sum()), len(V), float(u.min()), float(u.max()), float(v.min()), float(v.max()))
    d = map_coordinates(dist, [Vv, U], order=1, mode='nearest')
    x = np.clip((d - 0.5 * band_px) / (0.9 * band_px), 0, 1)
    return (1.0 - x * x * (3 - 2 * x)).astype(np.float32)


def behind_colours(ob, col, cam, band_px, step=2.0):
    """'bcol' per point: the colour of the cloud surface seen just outside this point's own lobe on screen (one
    band beyond it, along its normal projected to the screen). In the merged cloud a ray through a front lobe's thin
    edge runs on inside the solid (the lobe behind is part of the same body), so an inner edge cannot be made soft by
    transparency (first test: the sky showed through as bright lines); instead each inner edge fades, over its own
    band, into the colour of the lobe it lies over: a soft vapour edge, set in 3D by each lobe's own facing.
    The visible colour is read by casting the camera's rays at the cloud every `step` px (object ray casts, the
    cloud alone), each hit's colour interpolated from its triangle's corners."""
    from scipy.ndimage import gaussian_filter, map_coordinates, distance_transform_edt
    V, T, Nn = D.mesh_arrays(ob)
    u, v, z = cam.px(V)
    x0, x1 = max(0, int(u.min()) - 4), min(D.W, int(u.max()) + 5)
    y0, y1 = max(0, int(v.min()) - 4), min(D.H, int(v.max()) + 5)
    xs = np.arange(x0, x1, step); ys = np.arange(y0, y1, step)
    Mi = np.array(ob.matrix_world.inverted())
    C = np.zeros((len(ys), len(xs), 3), np.float32); hit = np.zeros((len(ys), len(xs)), bool)
    o_loc = Mi[:3, :3] @ np.asarray(cam.pos) + Mi[:3, 3]
    from mathutils import Vector
    for j, yy in enumerate(ys):
        for i, xx in enumerate(xs):
            d = Mi[:3, :3] @ cam.ray(float(xx), float(yy))
            h, loc, nrm, fi = ob.ray_cast(Vector(o_loc), Vector(d))
            if not h:
                continue
            t = T[fi]; P = V[t]
            # barycentric weights of loc in the triangle
            a, b_, c_ = P[0], P[1], P[2]; pp = np.array(loc)
            v0, v1, v2 = b_ - a, c_ - a, pp - a
            d00, d01, d11, d20, d21 = v0 @ v0, v0 @ v1, v1 @ v1, v2 @ v0, v2 @ v1
            den = d00 * d11 - d01 * d01
            if abs(den) < 1e-12:
                continue
            w1 = (d11 * d20 - d01 * d21) / den; w2 = (d00 * d21 - d01 * d20) / den
            C[j, i] = col[t[0]] * (1 - w1 - w2) + col[t[1]] * w1 + col[t[2]] * w2
            hit[j, i] = True
    # carry the nearest hit's colour a little outside the cloud (samples falling just off the outline)
    idx = distance_transform_edt(~hit, return_distances=False, return_indices=True)
    C = C[idx[0], idx[1]]
    C = np.stack([gaussian_filter(C[..., k], 0.8) for k in range(3)], -1)
    R = np.array(cam.right); U = np.array(cam.up)
    ns = np.stack([Nn @ R, -(Nn @ U)], 1)
    ns /= np.maximum(np.linalg.norm(ns, axis=1, keepdims=True), 1e-6)
    su = u + ns[:, 0] * band_px * 1.25; sv = v + ns[:, 1] * band_px * 1.25
    gi = (su - x0) / step; gj = (sv - y0) / step
    bc = np.stack([map_coordinates(C[..., k], [gj, gi], order=1, mode='nearest') for k in range(3)], 1)
    return bc.astype(np.float32), float(hit.mean())


def cloud41(name, cam_pos, fpx, band_px, offset=(0.0, 0.0, 0.0), colours=None, mat_kw=None, col_kw=None, cam=None, xform=None, hscale=1.0):
    """the v4.1 cloud: mesh (cached), the backlit colours (or colours(V_local, Nn, H, AO) -> (col, soft normals)), the
    per-point pixel edge band for this camera, the v4.1 material. xform (optional): local -> world for the points (a
    shot's placement and scale; head radii scaled by hscale). Returns (ob, H, AO, info)."""
    off = np.asarray(offset, np.float32)
    if xform is None:
        ob, H, AO = cloud_object(mat_cloud41(name + '_m', **(mat_kw or {})), name, offset=off)
        V, _, Nn = D.mesh_arrays(ob)
        Vl = V - off
    else:
        V0, T0, H, AO = mesh_arrays()
        ob = D.mesh(name, xform(V0).astype(np.float32), T0, mat=mat_cloud41(name + '_m', **(mat_kw or {})), smooth=True)
        V, _, Nn = D.mesh_arrays(ob)
        Vl = V0
    if colours is None:
        col, sn = backlit_colours(Vl, Nn, H, AO, **(col_kw or {}))
    else:
        col, sn = colours(Vl, Nn, H, AO)
    D.set_pattr(ob, 'col', col)
    D.set_pattr(ob, 'sn', sn)
    Hw = H.copy()
    if xform is None:
        Hw[:, :3] += off
    else:
        Hw[:, :3] = xform(H[:, :3]); Hw[:, 3] *= hscale
    cb, Rpx = edge_band(V, Hw, cam_pos, fpx, band_px)
    D.set_pattr(ob, 'cb', cb)
    Vw_, Tw_, _ = D.mesh_arrays(ob)
    D.set_pattr(ob, 'outer', outer_weight(Vw_, Tw_, cam, band_px) if cam is not None else np.ones(len(V), np.float32))
    if cam is not None and colours is None:
        # the light through the thin outer vapour, broader than the shader's rim: outer zone, low and sun side
        ow = np.asarray([a.value for a in ob.data.attributes['outer'].data])
        sh = _dir(*SUN41); sh[2] = 0.0; sh /= np.linalg.norm(sh)
        sside = np.clip((sn @ sh + 0.35) / 1.0, 0, 1)
        lowz = np.clip(1.0 - (Vl[:, 2] - K.CBASE) / 520.0, 0, 1)
        gw = ow * sside * (0.35 + 0.65 * lowz) * 0.55
        col = (col + (D.lin3('#F2A88A')[None] - col) * gw[:, None]).astype(np.float32)
        D.set_pattr(ob, 'col', col) if 'col' not in ob.data.attributes else ob.data.attributes['col'].data.foreach_set('color', np.concatenate([col, np.ones((len(col), 1), np.float32)], 1).ravel())
    if cam is not None:
        bc, _hs = behind_colours(ob, col, cam, band_px)
    else:
        bc = col
    D.set_pattr(ob, 'bcol', bc)
    _ou = np.asarray([a.value for a in ob.data.attributes['outer'].data])
    return ob, H, AO, dict(outer_share=round(float((_ou > 0.5).mean()), 3), lobe_radius_px=[round(float(np.percentile(Rpx, q)), 1) for q in (5, 50, 95)], band_px=band_px)
