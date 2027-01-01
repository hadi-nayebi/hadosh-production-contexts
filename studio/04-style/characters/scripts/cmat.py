"""Painted materials for the cast (Cycles, no subsurface): skin with a warm terminator (a thin warm translucent
lobe) and painted cheek/lip colours from vertex colours; fabric with brush strokes built in the material
(elongated Voronoi dabs along the garment's UV flow, small hue/value shifts, ragged by noise) plus knit ribs;
hair with clump streaks and an anisotropic highlight along each clump; eyes with iris rings and catchlights."""
import bpy
import numpy as np
from ccore import hexcol


def lin(h):
    c = hexcol(h)
    return (float(c[0]), float(c[1]), float(c[2]), 1.0)


class NB:
    def __init__(self, name):
        self.m = bpy.data.materials.new(name)
        self.m.use_nodes = True
        self.t = self.m.node_tree
        self.t.nodes.clear()
        self.out = self.n('ShaderNodeOutputMaterial')
        self.x = 0

    def n(self, kind, **inputs):
        nd = self.t.nodes.new(kind)
        for k, v in inputs.items():
            if k.startswith('_'):
                setattr(nd, k[1:], v)
            else:
                nd.inputs[k].default_value = v
        return nd

    def L(self, a, b):
        self.t.links.new(a, b)


def _stroke_color(nb, base_socket, scale=(28.0, 70.0), hue_j=0.022, val_j=0.14, uv='UVMap', blotch=0.06):
    """Returns a colour socket: base colour with painted dabs (cells elongated along UV u)."""
    uvn = nb.n('ShaderNodeUVMap', _uv_map=uv)
    noise = nb.n('ShaderNodeTexNoise', Scale=90.0, Detail=2.0)
    nb.L(uvn.outputs['UV'], noise.inputs['Vector'])
    mix = nb.n('ShaderNodeVectorMath', _operation='MULTIPLY_ADD')
    mix.inputs[1].default_value = (0.004, 0.004, 0.0)
    nb.L(noise.outputs['Color'], mix.inputs[0])
    nb.L(uvn.outputs['UV'], mix.inputs[2])
    mp = nb.n('ShaderNodeMapping')
    mp.inputs['Scale'].default_value = (scale[0], scale[1], 1.0)
    nb.L(mix.outputs['Vector'], mp.inputs['Vector'])
    vor = nb.n('ShaderNodeTexVoronoi', Scale=1.0)
    nb.L(mp.outputs['Vector'], vor.inputs['Vector'])
    sep = nb.n('ShaderNodeSeparateColor')
    nb.L(vor.outputs['Color'], sep.inputs['Color'])
    # hue = 0.5 + (g - 0.5) * hue_j ; value = 1 + (r - 0.5) * val_j
    hmath = nb.n('ShaderNodeMath', _operation='MULTIPLY_ADD')
    hmath.inputs[1].default_value = hue_j; hmath.inputs[2].default_value = 0.5 - 0.5 * hue_j
    nb.L(sep.outputs['Green'], hmath.inputs[0])
    vmath = nb.n('ShaderNodeMath', _operation='MULTIPLY_ADD')
    vmath.inputs[1].default_value = val_j; vmath.inputs[2].default_value = 1.0 - 0.5 * val_j
    nb.L(sep.outputs['Red'], vmath.inputs[0])
    # large painted blotches (generated coords so they stick to the deforming mesh)
    tc = nb.n('ShaderNodeTexCoord')
    bl = nb.n('ShaderNodeTexNoise', Scale=6.0, Detail=1.0)
    nb.L(tc.outputs['Generated'], bl.inputs['Vector'])
    bmath = nb.n('ShaderNodeMath', _operation='MULTIPLY_ADD')
    bmath.inputs[1].default_value = blotch * 2; bmath.inputs[2].default_value = 1.0 - blotch
    nb.L(bl.outputs['Fac'], bmath.inputs[0])
    v2 = nb.n('ShaderNodeMath', _operation='MULTIPLY')
    nb.L(vmath.outputs[0], v2.inputs[0]); nb.L(bmath.outputs[0], v2.inputs[1])
    hsv = nb.n('ShaderNodeHueSaturation')
    nb.L(hmath.outputs[0], hsv.inputs['Hue'])
    nb.L(v2.outputs[0], hsv.inputs['Value'])
    nb.L(base_socket, hsv.inputs['Color'])
    return hsv.outputs['Color'], vor


def skin_material(name, terminator='#E8603C', spec=0.28, rough=0.55):
    nb = NB(name)
    at = nb.n('ShaderNodeAttribute', _attribute_name='col')
    tc = nb.n('ShaderNodeTexCoord')
    noi = nb.n('ShaderNodeTexNoise', Scale=14.0, Detail=1.0)
    nb.L(tc.outputs['Generated'], noi.inputs['Vector'])
    mm = nb.n('ShaderNodeMath', _operation='MULTIPLY_ADD')
    mm.inputs[1].default_value = 0.08; mm.inputs[2].default_value = 0.96
    nb.L(noi.outputs['Fac'], mm.inputs[0])
    hsv = nb.n('ShaderNodeHueSaturation')
    nb.L(at.outputs['Color'], hsv.inputs['Color'])
    nb.L(mm.outputs[0], hsv.inputs['Value'])
    p = nb.n('ShaderNodeBsdfPrincipled')
    p.inputs['Roughness'].default_value = rough
    p.inputs['Specular IOR Level'].default_value = spec
    p.inputs['Diffuse Roughness'].default_value = 0.45
    p.inputs['Sheen Weight'].default_value = 0.25
    p.inputs['Sheen Roughness'].default_value = 0.6
    p.inputs['Sheen Tint'].default_value = lin('#FFD2B8')
    nb.L(hsv.outputs['Color'], p.inputs['Base Color'])
    tr = nb.n('ShaderNodeBsdfTranslucent')
    tr.inputs['Color'].default_value = lin(terminator)
    ms = nb.n('ShaderNodeMixShader', Fac=0.13)
    nb.L(p.outputs[0], ms.inputs[1]); nb.L(tr.outputs[0], ms.inputs[2])
    nb.L(ms.outputs[0], nb.out.inputs['Surface'])
    return nb.m


def cloth_material(name, col, under_col=None, knit=True, sheen=0.5, rough=0.88, stroke_scale=(28.0, 70.0),
                   val_j=0.14, placket_dark=0.82):
    nb = NB(name)
    base = nb.n('ShaderNodeRGB'); base.outputs[0].default_value = lin(col)
    sock = base.outputs[0]
    if under_col:
        atu0 = nb.n('ShaderNodeAttribute', _attribute_name='vsd', _attribute_type='GEOMETRY')
        atu = nb.n('ShaderNodeMapRange', **{'From Min': 9.996, 'From Max': 10.004, 'To Min': 0.0, 'To Max': 1.0})
        atu.clamp = True
        nb.L(atu0.outputs['Fac'], atu.inputs['Value'])
        atu.outputs[0].name  # Result
        ub = nb.n('ShaderNodeRGB'); ub.outputs[0].default_value = lin(under_col)
        mx = nb.n('ShaderNodeMix', _data_type='RGBA')
        nb.L(atu.outputs[0], mx.inputs['Factor'])
        nb.L(sock, mx.inputs[6]); nb.L(ub.outputs[0], mx.inputs[7])
        sock = mx.outputs[2]
    atp = nb.n('ShaderNodeAttribute', _attribute_name='placket', _attribute_type='GEOMETRY')
    pm = nb.n('ShaderNodeMix', _data_type='RGBA')
    nb.L(atp.outputs['Fac'], pm.inputs['Factor'])
    nb.L(sock, pm.inputs[6])
    dk = nb.n('ShaderNodeMix', _data_type='RGBA', Factor=1.0 - placket_dark)
    nb.L(sock, dk.inputs[6]); dk.inputs[7].default_value = (0, 0, 0, 1)
    nb.L(dk.outputs[2], pm.inputs[7])
    colsock, vor = _stroke_color(nb, pm.outputs[2], scale=stroke_scale, val_j=val_j)
    p = nb.n('ShaderNodeBsdfPrincipled')
    p.inputs['Roughness'].default_value = rough
    p.inputs['Specular IOR Level'].default_value = 0.2
    p.inputs['Diffuse Roughness'].default_value = 0.6
    p.inputs['Sheen Weight'].default_value = sheen
    p.inputs['Sheen Roughness'].default_value = 0.5
    p.inputs['Sheen Tint'].default_value = (1, 0.92, 0.85, 1)
    nb.L(colsock, p.inputs['Base Color'])
    # bump: stroke dabs everywhere (painted relief), ribs where 'rib' (knit bands)
    uvn = nb.n('ShaderNodeUVMap', _uv_map='UVMap')
    sepuv = nb.n('ShaderNodeSeparateXYZ')
    nb.L(uvn.outputs['UV'], sepuv.inputs['Vector'])
    ribw = nb.n('ShaderNodeMath', _operation='MULTIPLY', )
    ribw.inputs[1].default_value = 2 * 3.14159 / 0.0065
    nb.L(sepuv.outputs['Y'], ribw.inputs[0])
    sinn = nb.n('ShaderNodeMath', _operation='SINE')
    nb.L(ribw.outputs[0], sinn.inputs[0])
    atr = nb.n('ShaderNodeAttribute', _attribute_name='rib', _attribute_type='GEOMETRY')
    rm = nb.n('ShaderNodeMath', _operation='MULTIPLY')
    nb.L(sinn.outputs[0], rm.inputs[0]); nb.L(atr.outputs['Fac'], rm.inputs[1])
    add = nb.n('ShaderNodeMath', _operation='MULTIPLY_ADD')
    add.inputs[1].default_value = 0.35
    nb.L(vor.outputs['Distance'], add.inputs[0]); nb.L(rm.outputs[0], add.inputs[2])
    if knit:
        # knit courses: fine horizontal ridges across the garment (every 7 mm along u)
        kw = nb.n('ShaderNodeMath', _operation='MULTIPLY'); kw.inputs[1].default_value = 2 * 3.14159 / 0.007
        nb.L(sepuv.outputs['X'], kw.inputs[0])
        ks = nb.n('ShaderNodeMath', _operation='SINE'); nb.L(kw.outputs[0], ks.inputs[0])
        ka = nb.n('ShaderNodeMath', _operation='MULTIPLY_ADD'); ka.inputs[1].default_value = 0.25
        nb.L(ks.outputs[0], ka.inputs[0]); nb.L(add.outputs[0], ka.inputs[2])
        add = ka
    bump = nb.n('ShaderNodeBump', Strength=0.25, Distance=0.002)
    nb.L(add.outputs[0], bump.inputs['Height'])
    nb.L(bump.outputs['Normal'], p.inputs['Normal'])
    nb.L(p.outputs[0], nb.out.inputs['Surface'])
    return nb.m


def hair_material(name, col, hi, cap_dark=0.55):
    nb = NB(name)
    uvn = nb.n('ShaderNodeUVMap', _uv_map='UVMap')
    sep = nb.n('ShaderNodeSeparateXYZ'); nb.L(uvn.outputs['UV'], sep.inputs['Vector'])
    # strand streaks across each clump (bands in v, wobbling along u)
    comb = nb.n('ShaderNodeCombineXYZ')
    m1 = nb.n('ShaderNodeMath', _operation='MULTIPLY'); m1.inputs[1].default_value = 1.5
    nb.L(sep.outputs['X'], m1.inputs[0])
    m2 = nb.n('ShaderNodeMath', _operation='MULTIPLY'); m2.inputs[1].default_value = 9.0
    nb.L(sep.outputs['Y'], m2.inputs[0])
    nb.L(m1.outputs[0], comb.inputs['X']); nb.L(m2.outputs[0], comb.inputs['Y'])
    atc = nb.n('ShaderNodeAttribute', _attribute_name='clump', _attribute_type='GEOMETRY')
    nb.L(atc.outputs['Fac'], comb.inputs['Z'])
    noi = nb.n('ShaderNodeTexNoise', Scale=3.0, Detail=3.0, Distortion=0.6)
    nb.L(comb.outputs['Vector'], noi.inputs['Vector'])
    ramp = nb.n('ShaderNodeValToRGB')
    ramp.color_ramp.elements[0].position = 0.3; ramp.color_ramp.elements[0].color = lin(col)
    ramp.color_ramp.elements[1].position = 0.75
    hc = hexcol(col) * 0.72 + hexcol(hi) * 0.28
    ramp.color_ramp.elements[1].color = (float(hc[0]), float(hc[1]), float(hc[2]), 1)
    nb.L(noi.outputs['Fac'], ramp.inputs['Fac'])
    # per clump value shift and layer darkening (inner layer and cap darker: depth between clumps)
    cm = nb.n('ShaderNodeMath', _operation='MULTIPLY_ADD'); cm.inputs[1].default_value = 0.22; cm.inputs[2].default_value = 0.89
    nb.L(atc.outputs['Fac'], cm.inputs[0])
    atl = nb.n('ShaderNodeAttribute', _attribute_name='layer', _attribute_type='GEOMETRY')
    lr = nb.n('ShaderNodeMapRange', **{'From Min': -1.0, 'From Max': 1.0, 'To Min': cap_dark, 'To Max': 1.0})
    lr.clamp = True
    nb.L(atl.outputs['Fac'], lr.inputs['Value'])
    # darker toward the clump roots (painted depth)
    rt = nb.n('ShaderNodeMapRange', **{'From Min': 0.0, 'From Max': 0.35, 'To Min': 0.72, 'To Max': 1.0})
    nb.L(sep.outputs['X'], rt.inputs['Value'])
    v1 = nb.n('ShaderNodeMath', _operation='MULTIPLY'); nb.L(cm.outputs[0], v1.inputs[0]); nb.L(lr.outputs[0], v1.inputs[1])
    v2 = nb.n('ShaderNodeMath', _operation='MULTIPLY'); nb.L(v1.outputs[0], v2.inputs[0]); nb.L(rt.outputs[0], v2.inputs[1])
    hsv = nb.n('ShaderNodeHueSaturation'); nb.L(ramp.outputs['Color'], hsv.inputs['Color']); nb.L(v2.outputs[0], hsv.inputs['Value'])
    p = nb.n('ShaderNodeBsdfPrincipled')
    p.inputs['Roughness'].default_value = 0.5
    p.inputs['Specular IOR Level'].default_value = 0.32
    p.inputs['Specular Tint'].default_value = lin(hi)
    p.inputs['Anisotropic'].default_value = 0.75
    p.inputs['Diffuse Roughness'].default_value = 0.3
    p.inputs['Sheen Weight'].default_value = 0.12
    p.inputs['Sheen Tint'].default_value = lin(hi)
    tan = nb.n('ShaderNodeTangent', _direction_type='UV_MAP', _uv_map='UVMap')
    nb.L(tan.outputs['Tangent'], p.inputs['Tangent'])
    nb.L(hsv.outputs['Color'], p.inputs['Base Color'])
    bump = nb.n('ShaderNodeBump', Strength=0.35, Distance=0.002)
    nb.L(noi.outputs['Fac'], bump.inputs['Height'])
    nb.L(bump.outputs['Normal'], p.inputs['Normal'])
    nb.L(p.outputs[0], nb.out.inputs['Surface'])
    return nb.m


def eye_material(name, iris, iris_lo=None, sclera='#F2ECE4'):
    nb = NB(name)
    uvn = nb.n('ShaderNodeUVMap', _uv_map='UVMap')
    sep = nb.n('ShaderNodeSeparateXYZ'); nb.L(uvn.outputs['UV'], sep.inputs['Vector'])
    ramp = nb.n('ShaderNodeValToRGB')
    el = ramp.color_ramp.elements
    el[0].position = 0.0; el[0].color = lin('#140C0A')
    el[1].position = 1.0; el[1].color = lin(sclera)
    ic = hexcol(iris); ilo = hexcol(iris_lo) if iris_lo else ic * 1.6
    stops = [(0.085, lin('#140C0A')), (0.10, tuple(ic * 0.7) + (1,)), (0.15, tuple(np.clip(ilo, 0, 1)) + (1,)),
             (0.192, tuple(ic) + (1,)), (0.206, tuple(ic * 0.45) + (1,)), (0.222, lin(sclera))]
    for pos, c in stops:
        e = ramp.color_ramp.elements.new(pos); e.color = c
    nb.L(sep.outputs['X'], ramp.inputs['Fac'])
    # top of the eye darker (lid shadow), iris lighter at the bottom (painted)
    mr = nb.n('ShaderNodeMapRange', **{'From Min': 0.45, 'From Max': 0.95, 'To Min': 1.08, 'To Max': 0.62})
    nb.L(sep.outputs['Y'], mr.inputs['Value'])
    hsv = nb.n('ShaderNodeHueSaturation'); nb.L(ramp.outputs['Color'], hsv.inputs['Color']); nb.L(mr.outputs[0], hsv.inputs['Value'])
    p = nb.n('ShaderNodeBsdfPrincipled')
    p.inputs['Roughness'].default_value = 0.35
    p.inputs['Specular IOR Level'].default_value = 0.5
    p.inputs['Coat Weight'].default_value = 0.6
    p.inputs['Coat Roughness'].default_value = 0.08
    nb.L(hsv.outputs['Color'], p.inputs['Base Color'])
    nb.L(p.outputs[0], nb.out.inputs['Surface'])
    return nb.m


def emit_material(name, col, strength):
    nb = NB(name)
    e = nb.n('ShaderNodeEmission', Strength=strength); e.inputs['Color'].default_value = lin(col)
    nb.L(e.outputs[0], nb.out.inputs['Surface'])
    return nb.m


def flat_material(name, col, rough=0.6, metal=0.0, spec=0.3, attr_mix=None):
    nb = NB(name)
    p = nb.n('ShaderNodeBsdfPrincipled')
    p.inputs['Base Color'].default_value = lin(col)
    p.inputs['Roughness'].default_value = rough
    p.inputs['Metallic'].default_value = metal
    p.inputs['Specular IOR Level'].default_value = spec
    if attr_mix:
        an, c2 = attr_mix
        at = nb.n('ShaderNodeAttribute', _attribute_name=an, _attribute_type='GEOMETRY')
        mx = nb.n('ShaderNodeMix', _data_type='RGBA')
        nb.L(at.outputs['Fac'], mx.inputs['Factor'])
        mx.inputs[6].default_value = lin(col); mx.inputs[7].default_value = lin(c2)
        nb.L(mx.outputs[2], p.inputs['Base Color'])
    nb.L(p.outputs[0], nb.out.inputs['Surface'])
    return nb.m


def lid_material(name, skin, lash):
    nb = NB(name)
    at = nb.n('ShaderNodeAttribute', _attribute_name='lash', _attribute_type='GEOMETRY')
    mx = nb.n('ShaderNodeMix', _data_type='RGBA')
    nb.L(at.outputs['Fac'], mx.inputs['Factor'])
    mx.inputs[6].default_value = lin(skin); mx.inputs[7].default_value = lin(lash)
    p = nb.n('ShaderNodeBsdfPrincipled')
    p.inputs['Roughness'].default_value = 0.6; p.inputs['Specular IOR Level'].default_value = 0.2
    nb.L(mx.outputs[2], p.inputs['Base Color'])
    tr = nb.n('ShaderNodeBsdfTranslucent'); tr.inputs['Color'].default_value = lin('#E8603C')
    ms = nb.n('ShaderNodeMixShader', Fac=0.1)
    nb.L(p.outputs[0], ms.inputs[1]); nb.L(tr.outputs[0], ms.inputs[2])
    nb.L(ms.outputs[0], nb.out.inputs['Surface'])
    return nb.m


def mouth_material(name):
    nb = NB(name)
    uvn = nb.n('ShaderNodeUVMap', _uv_map='UVMap')
    sep = nb.n('ShaderNodeSeparateXYZ'); nb.L(uvn.outputs['UV'], sep.inputs['Vector'])
    ramp = nb.n('ShaderNodeValToRGB')
    el = ramp.color_ramp.elements
    el[0].position = 0.0; el[0].color = lin('#8A3A44')
    el[1].position = 0.55; el[1].color = lin('#4A1A20')
    e = ramp.color_ramp.elements.new(1.0); e.color = lin('#3A1418')
    nb.L(sep.outputs['Y'], ramp.inputs['Fac'])
    p = nb.n('ShaderNodeBsdfPrincipled')
    p.inputs['Roughness'].default_value = 0.5; p.inputs['Specular IOR Level'].default_value = 0.3
    nb.L(ramp.outputs['Color'], p.inputs['Base Color'])
    nb.L(p.outputs[0], nb.out.inputs['Surface'])
    return nb.m
