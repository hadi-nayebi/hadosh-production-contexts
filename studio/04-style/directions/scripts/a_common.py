"""Direction A, "Afterglow": light, silhouette and air. Shared look pieces for A's frames.

The look: few strong shapes; everything that faces the camera is in the soft shade of a sunset behind and to the left,
so form is told by value layers and air (haze that warms toward the afterglow), by the rim of light on edges that
face the sun, and by the few warm lit windows. Detail is spent only where light lands. Every surface is pre-lit
emission (no light transport) except the river, which mirrors the sky, lamps and windows (one glossy bounce).
"""
import math
import numpy as np
import bpy
import dlib as D

SUN_B, SUN_E = 255.0, 5.0          # the sun just above the western hills (bearing, elevation)
GLOW_B = 282.0                     # the afterglow's centre (bearing)


def sun_vec():
    b, e = math.radians(SUN_B), math.radians(SUN_E)
    return np.array([math.sin(b) * math.cos(e), math.cos(b) * math.cos(e), math.sin(e)])


PAL = dict(
    zen='#3B3A66', hi='#5F5A8C', mid='#8F83AA', low='#C39FA8', hor='#E7B494', glow='#F6C690',
    haze_cool='#8A82A6', haze_warm='#E0B096',
    shade=['#3E3856', '#463A52', '#393B54', '#43374C', '#4A445E'],     # the five facade families in shade
    sunlit=['#E1A27C', '#D99272', '#C9A07E', '#D68C6C', '#E2B08C'],
    roof='#5C5676', roof_gable='#4E4462', ground='#2E2B3E', quay='#3D3850', water='#5E5A82',
    win='#FFC979', win2='#FFB466', win_tv='#BFD2E8', glass='#3A3552',
    cream='#FCF3E0', honey='#F2B054', honey_hi='#FFD99A',
)


def sky():
    return D.world_gradient([(-5, PAL['hor']), (0, PAL['hor']), (6, PAL['low']), (16, PAL['mid']), (34, PAL['hi']), (70, PAL['zen'])],
                            az=(GLOW_B, 3.0, PAL['glow'], 0.85))


def haze_group(D_m=2200.0, start=60.0, maxf=0.92):
    """node group SF_A_Haze(Color) -> Color: mixes toward the air colour by view distance; the air is warm toward the
    afterglow and cool elsewhere (the colour of the sky at the horizon in that direction)"""
    ng = bpy.data.node_groups.get('A_Haze')
    if ng:
        return ng
    ng = bpy.data.node_groups.new('A_Haze', 'ShaderNodeTree')
    ng.interface.new_socket('Color', in_out='INPUT', socket_type='NodeSocketColor')
    ng.interface.new_socket('Scale', in_out='INPUT', socket_type='NodeSocketFloat').default_value = 1.0
    ng.interface.new_socket('Color', in_out='OUTPUT', socket_type='NodeSocketColor')
    N = ng.nodes; Lk = ng.links.new
    gi = N.new('NodeGroupInput'); go = N.new('NodeGroupOutput')
    cd = N.new('ShaderNodeCameraData')
    sub0 = N.new('ShaderNodeMath'); sub0.operation = 'SUBTRACT'; sub0.inputs[1].default_value = start
    Lk(cd.outputs['View Distance'], sub0.inputs[0])
    sub = N.new('ShaderNodeMath'); sub.operation = 'MAXIMUM'; sub.inputs[1].default_value = 0.0
    Lk(sub0.outputs[0], sub.inputs[0])
    dv = N.new('ShaderNodeMath'); dv.operation = 'DIVIDE'
    Lk(sub.outputs[0], dv.inputs[0]); Lk(gi.outputs['Scale'], dv.inputs[1])
    dv2 = N.new('ShaderNodeMath'); dv2.operation = 'DIVIDE'; dv2.inputs[1].default_value = D_m
    Lk(dv.outputs[0], dv2.inputs[0])
    ex = N.new('ShaderNodeMath'); ex.operation = 'EXPONENT'
    ng_ = N.new('ShaderNodeMath'); ng_.operation = 'MULTIPLY'; ng_.inputs[1].default_value = -1.0
    Lk(dv2.outputs[0], ng_.inputs[0]); Lk(ng_.outputs[0], ex.inputs[0])
    f = N.new('ShaderNodeMath'); f.operation = 'SUBTRACT'; f.inputs[0].default_value = 1.0
    Lk(ex.outputs[0], f.inputs[1])
    fm = N.new('ShaderNodeMath'); fm.operation = 'MULTIPLY'; fm.inputs[1].default_value = maxf
    Lk(f.outputs[0], fm.inputs[0])
    # air colour by the view direction's bearing
    geo = N.new('ShaderNodeNewGeometry')
    neg = N.new('ShaderNodeVectorMath'); neg.operation = 'SCALE'; neg.inputs['Scale'].default_value = -1.0
    Lk(geo.outputs['Incoming'], neg.inputs[0])
    dp = N.new('ShaderNodeVectorMath'); dp.operation = 'DOT_PRODUCT'
    b = math.radians(GLOW_B)
    dp.inputs[1].default_value = (math.sin(b), math.cos(b), 0.0)
    Lk(neg.outputs[0], dp.inputs[0])
    mr = N.new('ShaderNodeMapRange'); mr.inputs[1].default_value = 0.2; mr.inputs[2].default_value = 1.0
    mr.interpolation_type = 'SMOOTHSTEP'
    Lk(dp.outputs['Value'], mr.inputs[0])
    air = N.new('ShaderNodeMix'); air.data_type = 'RGBA'
    air.inputs[6].default_value = D.lin(PAL['haze_cool']); air.inputs[7].default_value = D.lin(PAL['haze_warm'])
    Lk(mr.outputs[0], air.inputs[0])
    mx = N.new('ShaderNodeMix'); mx.data_type = 'RGBA'
    Lk(fm.outputs[0], mx.inputs[0]); Lk(gi.outputs['Color'], mx.inputs[6]); Lk(air.outputs[2], mx.inputs[7])
    Lk(mx.outputs[2], go.inputs[0])
    return ng


def mat_prelit(name, attr='col', strength=1.0, haze_scale=1.0, const=None):
    """emission of a per-corner colour attribute (or a constant), passed through the haze"""
    m = bpy.data.materials.new(name)
    nt = D.nodes(m)
    if const is None:
        at = nt.nodes.new('ShaderNodeAttribute'); at.attribute_name = attr; at.attribute_type = 'GEOMETRY'
        src = at.outputs['Color']
    else:
        rgb = nt.nodes.new('ShaderNodeRGB'); rgb.outputs[0].default_value = D.lin(const) if isinstance(const, str) else const
        src = rgb.outputs[0]
    hz = nt.nodes.new('ShaderNodeGroup'); hz.node_tree = haze_group()
    hz.inputs['Scale'].default_value = haze_scale
    nt.links.new(src, hz.inputs['Color'])
    e = nt.nodes.new('ShaderNodeEmission'); e.inputs['Strength'].default_value = strength
    nt.links.new(hz.outputs[0], e.inputs['Color'])
    o = nt.nodes.new('ShaderNodeOutputMaterial'); nt.links.new(e.outputs[0], o.inputs['Surface'])
    return m


def mat_glow(name, col, strength=3.0, haze=True, haze_scale=1.0):
    m = bpy.data.materials.new(name)
    nt = D.nodes(m)
    rgb = nt.nodes.new('ShaderNodeRGB'); rgb.outputs[0].default_value = D.lin(col)
    src = rgb.outputs[0]
    if haze:
        hz = nt.nodes.new('ShaderNodeGroup'); hz.node_tree = haze_group(); hz.inputs['Scale'].default_value = haze_scale
        nt.links.new(src, hz.inputs['Color']); src = hz.outputs[0]
    e = nt.nodes.new('ShaderNodeEmission'); e.inputs['Strength'].default_value = strength
    nt.links.new(src, e.inputs['Color'])
    o = nt.nodes.new('ShaderNodeOutputMaterial'); nt.links.new(e.outputs[0], o.inputs['Surface'])
    return m


def mat_water(name, tint='#5E5A82', rough=0.06, mix_e=0.25):
    """the river: a dark mirror (glossy, one bounce) mixed with a little of its own tint"""
    m = bpy.data.materials.new(name)
    nt = D.nodes(m)
    gl = nt.nodes.new('ShaderNodeBsdfGlossy'); gl.inputs['Roughness'].default_value = rough
    gl.inputs['Color'].default_value = (0.85, 0.82, 0.9, 1)
    lw = nt.nodes.new('ShaderNodeLayerWeight'); lw.inputs['Blend'].default_value = 0.35
    e = nt.nodes.new('ShaderNodeEmission'); e.inputs['Color'].default_value = D.lin(tint); e.inputs['Strength'].default_value = 1.0
    mx = nt.nodes.new('ShaderNodeMixShader')
    inv = nt.nodes.new('ShaderNodeMath'); inv.operation = 'SUBTRACT'; inv.inputs[0].default_value = 1.0
    nt.links.new(lw.outputs['Fresnel'], inv.inputs[1])
    mm = nt.nodes.new('ShaderNodeMath'); mm.operation = 'MULTIPLY'; mm.inputs[1].default_value = mix_e
    nt.links.new(inv.outputs[0], mm.inputs[0])
    nt.links.new(mm.outputs[0], mx.inputs[0]); nt.links.new(gl.outputs[0], mx.inputs[1]); nt.links.new(e.outputs[0], mx.inputs[2])
    o = nt.nodes.new('ShaderNodeOutputMaterial'); nt.links.new(mx.outputs[0], o.inputs['Surface'])
    return m


def mat_cloud(name, edge=0.22, rim_col='#FFD39A', rim_k=2.2):
    """the hero cloud: baked per-vertex light (col) as emission, the silver lining (a gold rim where the surface turns
    away from the camera on the side toward the low sun: shader-side, so it follows the camera), a soft silhouette
    (transparent at grazing angles) and the haze; the honey glow is in col"""
    m = bpy.data.materials.new(name)
    nt = D.nodes(m); Lk = nt.links.new; N = nt.nodes
    at = N.new('ShaderNodeAttribute'); at.attribute_name = 'col'
    geo = N.new('ShaderNodeNewGeometry')
    S = sun_vec()
    neg = N.new('ShaderNodeVectorMath'); neg.operation = 'SCALE'; neg.inputs['Scale'].default_value = -1.0
    Lk(geo.outputs['Incoming'], neg.inputs[0])
    vb = N.new('ShaderNodeVectorMath'); vb.operation = 'DOT_PRODUCT'; vb.inputs[1].default_value = tuple(S)
    Lk(neg.outputs[0], vb.inputs[0])
    vbm = N.new('ShaderNodeMapRange'); vbm.inputs[1].default_value = -0.2; vbm.inputs[2].default_value = 1.0
    Lk(vb.outputs['Value'], vbm.inputs[0])
    nsd = N.new('ShaderNodeVectorMath'); nsd.operation = 'DOT_PRODUCT'; nsd.inputs[1].default_value = tuple(S)
    Lk(geo.outputs['Normal'], nsd.inputs[0])
    nsm = N.new('ShaderNodeMapRange'); nsm.inputs[1].default_value = -0.35; nsm.inputs[2].default_value = 0.6
    Lk(nsd.outputs['Value'], nsm.inputs[0])
    lw = N.new('ShaderNodeLayerWeight'); lw.inputs['Blend'].default_value = 0.5
    pw = N.new('ShaderNodeMath'); pw.operation = 'POWER'; pw.inputs[1].default_value = 2.2
    Lk(lw.outputs['Facing'], pw.inputs[0])
    m1 = N.new('ShaderNodeMath'); m1.operation = 'MULTIPLY'; Lk(pw.outputs[0], m1.inputs[0]); Lk(vbm.outputs[0], m1.inputs[1])
    m2 = N.new('ShaderNodeMath'); m2.operation = 'MULTIPLY'; Lk(m1.outputs[0], m2.inputs[0]); Lk(nsm.outputs[0], m2.inputs[1])
    sz = N.new('ShaderNodeSeparateXYZ'); Lk(geo.outputs['Normal'], sz.inputs[0])
    dm = N.new('ShaderNodeMapRange'); dm.inputs[1].default_value = -0.9; dm.inputs[2].default_value = -0.5
    Lk(sz.outputs[2], dm.inputs[0])
    m2b = N.new('ShaderNodeMath'); m2b.operation = 'MULTIPLY'; Lk(m2.outputs[0], m2b.inputs[0]); Lk(dm.outputs[0], m2b.inputs[1])
    m3 = N.new('ShaderNodeMath'); m3.operation = 'MULTIPLY'; m3.inputs[1].default_value = rim_k; Lk(m2b.outputs[0], m3.inputs[0])
    rim = N.new('ShaderNodeMix'); rim.data_type = 'RGBA'; rim.blend_type = 'ADD'
    Lk(m3.outputs[0], rim.inputs[0]); Lk(at.outputs['Color'], rim.inputs[6]); rim.inputs[7].default_value = D.lin(rim_col)
    hz = N.new('ShaderNodeGroup'); hz.node_tree = haze_group(); hz.inputs['Scale'].default_value = 3.2
    Lk(rim.outputs[2], hz.inputs['Color'])
    e = N.new('ShaderNodeEmission'); Lk(hz.outputs[0], e.inputs['Color'])
    tr = N.new('ShaderNodeBsdfTransparent')
    mr = N.new('ShaderNodeMapRange'); mr.inputs[1].default_value = 1.0 - edge; mr.inputs[2].default_value = 1.0
    mr.interpolation_type = 'SMOOTHSTEP'
    Lk(lw.outputs['Facing'], mr.inputs[0])
    # the flat base is never see-through (seen at a grazing angle from the street it would turn to sky)
    em = N.new('ShaderNodeMath'); em.operation = 'MULTIPLY'; Lk(mr.outputs[0], em.inputs[0]); Lk(dm.outputs[0], em.inputs[1])
    mx = N.new('ShaderNodeMixShader')
    Lk(em.outputs[0], mx.inputs[0]); Lk(e.outputs[0], mx.inputs[1]); Lk(tr.outputs[0], mx.inputs[2])
    o = N.new('ShaderNodeOutputMaterial'); Lk(mx.outputs[0], o.inputs['Surface'])
    return m


def cloud_light(V, Nn, heads, base, glow_pools=(), sun=None):
    """per-vertex cloud colour (linear), a painter's sunset cumulus: warm gold where the low sun reaches, a saturated
    rose band at the terminator, cool lavender in the cloud's own shade, a darker violet underside lifted by honey
    glow from within (the token source)"""
    S = sun_vec() if sun is None else sun
    big = heads[heads[:, 4] == 0]
    d = np.linalg.norm(V[:, None, :] - big[None, :, :3], axis=-1)
    sd = (d - big[None, :, 3]) / big[None, :, 3]
    w = np.exp(-5.0 * (sd - sd.min(1, keepdims=True)))
    dirs = (V[:, None, :] - big[None, :, :3]) / np.maximum(d[..., None], 1e-6)
    nb = (w[..., None] * dirs).sum(1)
    nb /= np.maximum(np.linalg.norm(nb, axis=1, keepdims=True), 1e-6)
    n = 0.35 * nb + 0.65 * Nn
    n /= np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-6)
    ndl = n @ S
    lam = np.clip((ndl + 0.15) / 1.15, 0, 1)
    lam = lam * lam * (3 - 2 * lam)
    term = np.exp(-((ndl - 0.02) / 0.16) ** 2)              # the terminator band
    hgt = np.clip((V[:, 2] - base) / 800.0, 0, 1)
    sky = np.clip(n[:, 2], 0, 1)
    lit = D.lin3('#FFE2BE') * 1.25
    rose = D.lin3('#F09A86')
    shade = D.lin3('#7C6FA2')
    under = D.lin3('#4A4170')
    col = under[None] * (1 - hgt[:, None] ** 0.5) + shade[None] * (hgt[:, None] ** 0.5)
    col = col + (D.lin3('#B7AACF') - shade)[None] * (sky ** 1.5)[:, None] * 0.6
    col = col * (1 - lam[:, None]) + lit[None] * lam[:, None]
    col = col + (rose - col) * (term * 0.55 * (0.4 + 0.6 * hgt))[:, None]
    gl = np.zeros(len(V))
    for (px, py, pr, k) in glow_pools:
        r = np.hypot(V[:, 0] - px, V[:, 1] - py) / pr
        gl += k * np.exp(-r ** 2) * np.exp(-np.clip(V[:, 2] - base, 0, None) / 150.0)
    gl = np.clip(gl, 0, 1.2)
    down = np.clip(-Nn[:, 2], 0, 1)
    side = 1.0 - down ** 2                                   # the glow shows on the foot's flanks, not as a lit plate
    # the underside: one soft value from a darker heart to a lighter, warmer rim (it reads as a rounded mass seen from
    # below, never a plate); the heart is the footprint's centre
    c0 = heads[heads[:, 4] == 0][:, :2].mean(0)
    rr = np.hypot((V[:, 0] - c0[0]) / 900.0, (V[:, 1] - c0[1]) / 480.0)
    heart = np.clip(1.0 - rr, 0, 1) ** 0.8
    ucol = D.lin3('#352E56')[None] * heart[:, None] + D.lin3('#5E4F7C')[None] * (1 - heart[:, None])
    wd = down[:, None] ** 2
    col = col * (1 - wd) + ucol * wd
    col = col + D.lin3('#F7A845')[None] * (gl * (0.25 + 0.75 * side))[:, None] * 0.9
    return col.astype(np.float32)


def mat_thread(name, col, strength=4.0):
    """a thread of light: emission fading in along its length (attribute t: 0 at the window, 1 at the cloud)"""
    m = bpy.data.materials.new(name)
    nt = D.nodes(m); N = nt.nodes; Lk = nt.links.new
    at = N.new('ShaderNodeAttribute'); at.attribute_name = 't'
    mr = N.new('ShaderNodeMapRange'); mr.inputs[1].default_value = 0.0; mr.inputs[2].default_value = 0.35
    mr.interpolation_type = 'SMOOTHSTEP'; Lk(at.outputs['Fac'], mr.inputs[0])
    e = N.new('ShaderNodeEmission'); e.inputs['Color'].default_value = D.lin(col)
    sm = N.new('ShaderNodeMath'); sm.operation = 'MULTIPLY'; sm.inputs[1].default_value = strength
    Lk(mr.outputs[0], sm.inputs[0]); Lk(sm.outputs[0], e.inputs['Strength'])
    tr = N.new('ShaderNodeBsdfTransparent')
    mx = N.new('ShaderNodeMixShader')
    Lk(mr.outputs[0], mx.inputs[0]); Lk(tr.outputs[0], mx.inputs[1]); Lk(e.outputs[0], mx.inputs[2])
    o = N.new('ShaderNodeOutputMaterial'); Lk(mx.outputs[0], o.inputs['Surface'])
    return m


def mat_glow_w(name, col, strength=3.0, haze_scale=1.0):
    """a glow whose strength is scaled by the per-point attribute w"""
    m = bpy.data.materials.new(name)
    nt = D.nodes(m); N = nt.nodes; Lk = nt.links.new
    rgb = N.new('ShaderNodeRGB'); rgb.outputs[0].default_value = D.lin(col)
    hz = N.new('ShaderNodeGroup'); hz.node_tree = haze_group(); hz.inputs['Scale'].default_value = haze_scale
    Lk(rgb.outputs[0], hz.inputs['Color'])
    at = N.new('ShaderNodeAttribute'); at.attribute_name = 'w'
    sm = N.new('ShaderNodeMath'); sm.operation = 'MULTIPLY'; sm.inputs[1].default_value = strength
    Lk(at.outputs['Fac'], sm.inputs[0])
    e = N.new('ShaderNodeEmission'); Lk(hz.outputs[0], e.inputs['Color']); e.inputs['Strength'].default_value = strength
    tr = N.new('ShaderNodeBsdfTransparent')
    mx = N.new('ShaderNodeMixShader'); Lk(at.outputs['Fac'], mx.inputs[0]); Lk(tr.outputs[0], mx.inputs[1]); Lk(e.outputs[0], mx.inputs[2])
    o = N.new('ShaderNodeOutputMaterial'); Lk(mx.outputs[0], o.inputs['Surface'])
    return m
