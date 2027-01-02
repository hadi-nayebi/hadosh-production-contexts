"""(pass 3: rewritten, see below) Painted materials for the cast (Cycles, no subsurface): skin with a warm terminator (a thin warm translucent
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


# ---------------------------------------------------------------- pass 3: one style with the sets
# Every character material is now a pre-lit emission through CharPaint (paint_lib.blend), which runs EnvPaint: the
# environment's stroke atlas, its screen-size rule, its painted terminator and its lilac-shadow / peach-lit tints.
# Strokes follow 'stroke_uv' (bake_stroke_uv below: garment and hair flow in metres). Lighting comes from the scene
# rig (env_paint.set_char_rig), the same rule the sets use. Stroke sizes (before the library's x2): skin 11 px (a
# face of 170 px carries ~8 strokes across, as KF01's), cloth 20 px, hair 16 px along the clumps.
import os as _os
_PAINT_LIB = '/home/claude/q4/wt/studio/04-style/environment/blend/paint_lib.blend'


def _char_paint():
    g = bpy.data.node_groups.get('CharPaint')
    if g is not None:
        return g
    with bpy.data.libraries.load(_PAINT_LIB, link=True, relative=True) as (src, dst):
        dst.node_groups = ['CharPaint']
    return bpy.data.node_groups['CharPaint']


def _paint_out(nb, col_socket, stroke_px=20.0, soft=0.14, term=0.35, vj=0.05, hj=3.0, ao_d=0.06, ao=1.0, point=1.0, rim=1.0):
    g = nb.n('ShaderNodeGroup'); g.node_tree = _char_paint()
    for k, v in (('Stroke Px', stroke_px), ('Softness', soft), ('Terminator Strength', term), ('Value Jitter', vj),
                 ('Hue Jitter', hj), ('AO Distance', ao_d), ('AO Amount', ao), ('Point Amount', point), ('Rim Amount', rim)):
        g.inputs[k].default_value = v
    nb.L(col_socket, g.inputs['Base Color'])
    e = nb.n('ShaderNodeEmission')
    nb.L(g.outputs['Color'], e.inputs['Color'])
    nb.L(e.outputs[0], nb.out.inputs['Surface'])
    nb.m['char_paint'] = 1
    return g


def skin_material(name, terminator='#E8603C', spec=0.28, rough=0.55):
    nb = NB(name)
    at = nb.n('ShaderNodeAttribute', _attribute_name='col')
    _paint_out(nb, at.outputs['Color'], stroke_px=14.0, soft=0.22, term=0.55, vj=0.015, hj=2.0, ao_d=0.05)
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
    sock = pm.outputs[2]
    # ribs only at hems, cuffs and collars ('rib' attribute), 7 mm pitch, as a painted value stripe (no all-over knit
    # normal: it read as corduroy and moires in motion; review-lookdev-v2 1.2)
    uvn = nb.n('ShaderNodeUVMap', _uv_map='UVMap')
    sepuv = nb.n('ShaderNodeSeparateXYZ'); nb.L(uvn.outputs['UV'], sepuv.inputs['Vector'])
    ribw = nb.n('ShaderNodeMath', _operation='MULTIPLY'); ribw.inputs[1].default_value = 2 * 3.14159 / 0.007
    nb.L(sepuv.outputs['Y'], ribw.inputs[0])
    sinn = nb.n('ShaderNodeMath', _operation='SINE'); nb.L(ribw.outputs[0], sinn.inputs[0])
    atr = nb.n('ShaderNodeAttribute', _attribute_name='rib', _attribute_type='GEOMETRY')
    rm = nb.n('ShaderNodeMath', _operation='MULTIPLY'); nb.L(sinn.outputs[0], rm.inputs[0]); nb.L(atr.outputs['Fac'], rm.inputs[1])
    rv = nb.n('ShaderNodeMath', _operation='MULTIPLY_ADD'); rv.inputs[1].default_value = 0.07; rv.inputs[2].default_value = 0.96
    nb.L(rm.outputs[0], rv.inputs[0])
    sc = nb.n('ShaderNodeVectorMath', _operation='SCALE'); nb.L(sock, sc.inputs[0]); nb.L(rv.outputs[0], sc.inputs['Scale'])
    _paint_out(nb, sc.outputs[0], stroke_px=20.0, soft=0.12, term=0.30, vj=min(0.07, val_j * 0.5), hj=3.5, ao_d=0.08)
    return nb.m


def hair_material(name, col, hi, cap_dark=0.55):
    nb = NB(name)
    uvn = nb.n('ShaderNodeUVMap', _uv_map='UVMap')
    sep = nb.n('ShaderNodeSeparateXYZ'); nb.L(uvn.outputs['UV'], sep.inputs['Vector'])
    # per clump: value from the fixed clump id, lighter along the clump's crest (v = 0.25 is the outward face
    # of the lens section), darker toward the roots and on the inner layer and cap (depth between clumps)
    base = nb.n('ShaderNodeRGB'); base.outputs[0].default_value = lin(col)
    hic = hexcol(col) * 0.4 + hexcol(hi) * 0.6
    crest = nb.n('ShaderNodeMath', _operation='COSINE')
    cm2 = nb.n('ShaderNodeMath', _operation='MULTIPLY'); cm2.inputs[1].default_value = 2 * 3.14159
    sub = nb.n('ShaderNodeMath', _operation='SUBTRACT'); sub.inputs[1].default_value = 0.25
    nb.L(sep.outputs['Y'], sub.inputs[0]); nb.L(sub.outputs[0], cm2.inputs[0]); nb.L(cm2.outputs[0], crest.inputs[0])
    crr = nb.n('ShaderNodeMapRange', **{'From Min': 0.2, 'From Max': 1.0, 'To Min': 0.0, 'To Max': 1.0})
    nb.L(crest.outputs[0], crr.inputs['Value'])
    mx = nb.n('ShaderNodeMix', _data_type='RGBA'); nb.L(crr.outputs[0], mx.inputs['Factor'])
    nb.L(base.outputs[0], mx.inputs[6]); mx.inputs[7].default_value = (float(hic[0]), float(hic[1]), float(hic[2]), 1.0)
    atc = nb.n('ShaderNodeAttribute', _attribute_name='clump', _attribute_type='GEOMETRY')
    cm = nb.n('ShaderNodeMath', _operation='MULTIPLY_ADD'); cm.inputs[1].default_value = 0.18; cm.inputs[2].default_value = 0.91
    nb.L(atc.outputs['Fac'], cm.inputs[0])
    atl = nb.n('ShaderNodeAttribute', _attribute_name='layer', _attribute_type='GEOMETRY')
    lr = nb.n('ShaderNodeMapRange', **{'From Min': -1.0, 'From Max': 1.0, 'To Min': cap_dark, 'To Max': 1.0})
    lr.clamp = True
    nb.L(atl.outputs['Fac'], lr.inputs['Value'])
    rt = nb.n('ShaderNodeMapRange', **{'From Min': 0.0, 'From Max': 0.30, 'To Min': 0.78, 'To Max': 1.0})
    nb.L(sep.outputs['X'], rt.inputs['Value'])
    v1 = nb.n('ShaderNodeMath', _operation='MULTIPLY'); nb.L(cm.outputs[0], v1.inputs[0]); nb.L(lr.outputs[0], v1.inputs[1])
    v2 = nb.n('ShaderNodeMath', _operation='MULTIPLY'); nb.L(v1.outputs[0], v2.inputs[0]); nb.L(rt.outputs[0], v2.inputs[1])
    scv = nb.n('ShaderNodeVectorMath', _operation='SCALE'); nb.L(mx.outputs[2], scv.inputs[0]); nb.L(v2.outputs[0], scv.inputs['Scale'])
    _paint_out(nb, scv.outputs[0], stroke_px=12.0, soft=0.10, term=0.35, vj=0.09, hj=4.0, ao_d=0.06, rim=1.6)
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
    mr = nb.n('ShaderNodeMapRange', **{'From Min': 0.45, 'From Max': 0.95, 'To Min': 1.08, 'To Max': 0.62})
    nb.L(sep.outputs['Y'], mr.inputs['Value'])
    hsv = nb.n('ShaderNodeHueSaturation'); nb.L(ramp.outputs['Color'], hsv.inputs['Color']); nb.L(mr.outputs[0], hsv.inputs['Value'])
    # eyes: no strokes to speak of (jitter 1 %), very soft light, the lid's shadow by AO
    _paint_out(nb, hsv.outputs['Color'], stroke_px=8.0, soft=0.35, term=0.10, vj=0.01, hj=0.5, ao_d=0.03, rim=0.3)
    return nb.m


def emit_material(name, col, strength):
    nb = NB(name)
    e = nb.n('ShaderNodeEmission', Strength=strength); e.inputs['Color'].default_value = lin(col)
    nb.L(e.outputs[0], nb.out.inputs['Surface'])
    return nb.m


def flat_material(name, col, rough=0.6, metal=0.0, spec=0.3, attr_mix=None):
    nb = NB(name)
    rgb = nb.n('ShaderNodeRGB'); rgb.outputs[0].default_value = lin(col)
    sock = rgb.outputs[0]
    if attr_mix:
        an, c2 = attr_mix
        at = nb.n('ShaderNodeAttribute', _attribute_name=an, _attribute_type='GEOMETRY')
        mx = nb.n('ShaderNodeMix', _data_type='RGBA')
        nb.L(at.outputs['Fac'], mx.inputs['Factor'])
        mx.inputs[6].default_value = lin(col); mx.inputs[7].default_value = lin(c2)
        sock = mx.outputs[2]
    _paint_out(nb, sock, stroke_px=14.0, soft=0.10, term=0.25, vj=0.04, hj=2.0, ao_d=0.04, rim=0.8 if metal < 0.5 else 1.6)
    return nb.m


def lid_material(name, skin, lash):
    nb = NB(name)
    at = nb.n('ShaderNodeAttribute', _attribute_name='lash', _attribute_type='GEOMETRY')
    mx = nb.n('ShaderNodeMix', _data_type='RGBA')
    nb.L(at.outputs['Fac'], mx.inputs['Factor'])
    mx.inputs[6].default_value = lin(skin); mx.inputs[7].default_value = lin(lash)
    _paint_out(nb, mx.outputs[2], stroke_px=11.0, soft=0.20, term=0.5, vj=0.03, hj=2.0, ao_d=0.03)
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
    _paint_out(nb, ramp.outputs['Color'], stroke_px=8.0, soft=0.25, term=0.2, vj=0.02, hj=1.0, ao_d=0.02, rim=0.2)
    return nb.m


def bake_stroke_uv(ob):
    """'stroke_uv' UV layer in metres along each part's flow: the part's own UVs (lofts are already metres; hair
    ribbons are (s, around) and get scaled by their measured Jacobian, so strokes run along the clumps), or, for
    parts with no UVs (head, ears), a cylinder about the part's vertical axis (strokes wrap round the head like a
    painter's cheek strokes)."""
    me = ob.data
    if 'stroke_uv' in me.uv_layers:
        me.uv_layers.remove(me.uv_layers['stroke_uv'])
    V = np.array([v.co[:] for v in me.vertices])
    nl = len(me.loops)
    lv = np.zeros(nl, int); me.loops.foreach_get('vertex_index', lv)
    if 'UVMap' in me.uv_layers and nl:
        uv = np.zeros(nl * 2); me.uv_layers['UVMap'].data.foreach_get('uv', uv); uv = uv.reshape(-1, 2)
        # Jacobian per polygon from its first three corners
        su, sv = [], []
        for p in me.polygons:
            if p.loop_total < 3:
                continue
            i0, i1, i2 = p.loop_start, p.loop_start + 1, p.loop_start + 2
            d1, d2 = V[lv[i1]] - V[lv[i0]], V[lv[i2]] - V[lv[i0]]
            e1, e2 = uv[i1] - uv[i0], uv[i2] - uv[i0]
            det = e1[0] * e2[1] - e1[1] * e2[0]
            if abs(det) < 1e-12:
                continue
            dPdu = (d1 * e2[1] - d2 * e1[1]) / det
            dPdv = (-d1 * e2[0] + d2 * e1[0]) / det
            su.append(np.linalg.norm(dPdu)); sv.append(np.linalg.norm(dPdv))
        su = float(np.median(su)) if su else 1.0
        sv = float(np.median(sv)) if sv else 1.0
        out = uv * np.array([su, sv])
    else:
        c = V.mean(0)
        r = float(np.mean(np.linalg.norm((V - c)[:, :2], axis=1))) + 1e-6
        a = np.unwrap(np.arctan2(V[:, 1] - c[1], V[:, 0] - c[0]))
        vu = np.stack([a * r, V[:, 2]], 1)
        out = vu[lv]
    lay = me.uv_layers.new(name='stroke_uv')
    lay.data.foreach_set('uv', out.astype(np.float32).ravel())
    if 'UVMap' in me.uv_layers:
        me.uv_layers.active = me.uv_layers['UVMap']
        me.uv_layers['UVMap'].active_render = True
