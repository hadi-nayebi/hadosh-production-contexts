"""Cloud v2 object and material (from bake/cloud_v2.npz). Saved as blend/cloud_v2.blend (object 'cloud_v2', materials
'cloud_v2_dusk' and 'cloud_v2_night', the ramp image packed) so shots link one asset.

Material (emission, the film's pre-lit rule):
  t' = t + 0.10 (stroke - 0.5) x 2            strokes break the light term, so value steps follow the dabs
  colour = ramp(t')                           a LUT interpolated in Oklab (no step passes through olive/green):
           dusk  lilac base #6F5F93 (L 0.40) -> lilac #8C7AAE -> rose #D99AA5 -> peach #F3B99E -> cream #FFE6C6 (L 0.9)
           night #1E2242 -> #2E3564 -> #4C5790 -> #8090C4
  rim    = cream x 0.55 x (1 - facing)^4 x clamp(0.3 + 0.7 n.key): a thin bright edge on each sunward lobe and scallop
  under  = night only: the city's warm glow on the flat base
  jitter = EnvJitter (value +-5 %, hue +-4 deg, bristles, canvas tooth)
  haze   = the look's haze group at scale 9 (as lookdev's cloud)
  alpha  = smoothstep(0.02, 0.20 + 0.12 (stroke - 0.5) x 2, facing): a soft rim 2-4 px wide whose edge follows the
           dabs (the ragged, stroked silhouettes of KF07/KF36), instead of a marched volume shell."""
import math
import os
import sys
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import env_common as E  # noqa: E402
import bpy  # noqa: E402

NPZ = os.path.join(E.BAKE, 'cloud_v2.npz')
CC = (-3150.0, 900.0)
RAMPS = {
    # pass 3 (review 2.3): shadows move from blue (#6A5A8E) to mauve-rose (#8E7BA6 .. #A48AAE)
    'dusk': [(0.0, '#7C6A9C'), (0.20, '#8E7BA6'), (0.32, '#A48AAE'), (0.42, '#D99AA5'), (0.55, '#F0B4A8'),
             (0.70, '#FAD2B6'), (0.88, '#FFE8CA'), (1.0, '#FFF0D8')],
    # pass 3 (review 2.2): the night shadow side lifted to #5E5A86 so it stops reading as stone
    'night': [(0.0, '#46466E'), (0.30, '#5E5A86'), (0.70, '#7480B4'), (1.0, '#9CA8DA')],
}


def srgb_to_lin(c):
    c = np.asarray(c, float)
    return np.where(c <= 0.04045, c / 12.92, ((c + 0.055) / 1.055) ** 2.4)


def lin_to_oklab(c):
    l = 0.4122214708 * c[..., 0] + 0.5363325363 * c[..., 1] + 0.0514459929 * c[..., 2]
    m = 0.2119034982 * c[..., 0] + 0.6806995451 * c[..., 1] + 0.1073969566 * c[..., 2]
    s = 0.0883024619 * c[..., 0] + 0.2817188376 * c[..., 1] + 0.6299787005 * c[..., 2]
    l, m, s = np.cbrt(l), np.cbrt(m), np.cbrt(s)
    return np.stack([0.2104542553 * l + 0.7936177850 * m - 0.0040720468 * s,
                     1.9779984951 * l - 2.4285922050 * m + 0.4505937099 * s,
                     0.0259040371 * l + 0.7827717662 * m - 0.8086757660 * s], -1)


def oklab_to_lin(L):
    l = L[..., 0] + 0.3963377774 * L[..., 1] + 0.2158037573 * L[..., 2]
    m = L[..., 0] - 0.1055613458 * L[..., 1] - 0.0638541728 * L[..., 2]
    s = L[..., 0] - 0.0894841775 * L[..., 1] - 1.2914855480 * L[..., 2]
    l, m, s = l ** 3, m ** 3, s ** 3
    return np.stack([4.0767416621 * l - 3.3077115913 * m + 0.2309699292 * s,
                     -1.2684380046 * l + 2.6097574011 * m - 0.3413193965 * s,
                     -0.0041960863 * l - 0.7034186147 * m + 1.7076147010 * s], -1)


def ramp_lut(stops, n=256):
    pos = np.array([p for p, _ in stops])
    cols = np.array([[int(hx[1 + 2 * i:3 + 2 * i], 16) / 255.0 for i in range(3)] for _, hx in stops])
    lab = lin_to_oklab(srgb_to_lin(cols))
    x = np.linspace(0, 1, n)
    out = np.stack([np.interp(x, pos, lab[:, k]) for k in range(3)], -1)
    return np.clip(oklab_to_lin(out), 0, 1)


def ramp_image():
    im = bpy.data.images.get('cloud_ramp')
    if im:
        return im
    d, nn = ramp_lut(RAMPS['dusk']), ramp_lut(RAMPS['night'])
    px = np.ones((2, 256, 4), np.float32)
    px[0, :, :3] = d       # row 0 (bottom) dusk
    px[1, :, :3] = nn      # row 1 night
    im = bpy.data.images.new('cloud_ramp', 256, 2, alpha=False, float_buffer=True)
    im.colorspace_settings.name = 'Linear Rec.709'
    im.pixels.foreach_set(px.ravel())
    im.pack()
    return im


def mat_cloud_v2(act='dusk', lens=28.0, stroke_px=40.0):
    name = 'cloud_v2_' + act
    m = bpy.data.materials.get(name)
    if m:
        return m
    import env_paint as EP
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree; N = nt.nodes; N.clear()
    b = EP.NB(nt)
    night = act == 'night'
    geo = N.new('ShaderNodeNewGeometry')
    at = N.new('ShaderNodeAttribute'); at.attribute_name = 'paint_tn' if night else 'paint_t'
    au = N.new('ShaderNodeAttribute'); au.attribute_name = 'under'
    sg = N.new('ShaderNodeGroup'); sg.node_tree = EP.env_strokes_group(); sg.name = 'strokes'
    sg.inputs['Use Stroke UV'].default_value = 1.0
    sg.inputs['Stroke Px'].default_value = stroke_px
    sg.inputs['Lens'].default_value = lens
    sv = sg.outputs['Value']
    tq = b.math('ADD', at.outputs['Fac'], b.math('MULTIPLY', b.math('SUBTRACT', sv, 0.5), 0.14), clamp=True)
    tq = b.math('ADD', b.math('MULTIPLY', tq, 254.0 / 256.0), 1.0 / 256.0)
    uv = b.comb(tq, 0.75 if night else 0.25, 0.0)
    im = ramp_image()
    tex = N.new('ShaderNodeTexImage'); tex.image = im; tex.interpolation = 'Linear'; tex.extension = 'EXTEND'
    nt.links.new(uv, tex.inputs['Vector'])
    col = tex.outputs['Color']
    facing = b.math('ABSOLUTE', b.vmath('DOT_PRODUCT', geo.outputs['Normal'], geo.outputs['Incoming']))
    key = E.dvec(215.0, 38.0) if not night else E.dvec(150.0, 38.0)
    ndk = b.vmath('DOT_PRODUCT', geo.outputs['Normal'], key)
    rimk = b.math('MULTIPLY', b.math('POWER', b.math('SUBTRACT', 1.0, facing), 4.0),
                  b.math('MULTIPLY', b.math('ADD', 0.3, b.math('MULTIPLY', ndk, 0.7), clamp=True), 0.55 if not night else 0.55))
    rimc = E.lin('#FFE6C4' if not night else '#B8C4F0')     # pass 3: a cool moon rim at night
    rim = b.vmath('SCALE', b.comb(rimc[0], rimc[1], rimc[2]), scale=rimk)
    col = b.mix(1.0, col, rim, 'ADD')
    if night:
        uc = E.lin('#B07858')
        col = b.mix(1.0, col, b.vmath('SCALE', b.comb(uc[0], uc[1], uc[2]), scale=b.math('MULTIPLY', au.outputs['Fac'], 0.45)), 'ADD')
    jg = N.new('ShaderNodeGroup'); jg.node_tree = EP.env_jitter_group()
    nt.links.new(col, jg.inputs['Color']); nt.links.new(sv, jg.inputs['Value'])
    nt.links.new(sg.outputs['Hue'], jg.inputs['Hue']); nt.links.new(sg.outputs['Bristle'], jg.inputs['Bristle'])
    jg.inputs['Value Jitter'].default_value = 0.035
    jg.inputs['Hue Jitter'].default_value = 4.0
    jg.inputs['Bristle Amount'].default_value = 0.04
    jg.inputs['Tooth'].default_value = 0.10
    hz = N.new('ShaderNodeGroup'); hz.node_tree = E.A.haze_group(); hz.inputs['Scale'].default_value = 9.0
    el = b.sep(b.vmath('NORMALIZE', b.vmath('SCALE', geo.outputs['Incoming'], scale=-1.0)))[2]
    elk = b.maprange(b.math('MULTIPLY', el, -1.0), -0.02, 0.45)       # Incoming points to the camera: flip
    skyc = b.mix(elk, E.lin('#E6B0A8') if not night else E.lin('#2C3058'), E.lin('#9384B8') if not night else E.lin('#20244A'))
    shk = b.math('ADD', b.math('MULTIPLY', b.maprange(at.outputs['Fac'], 0.15, 0.55, 0.20, 0.0), 1.0),
                 b.math('MULTIPLY', b.math('SUBTRACT', 1.0, facing), 0.12))
    colsk = b.mix(shk, jg.outputs['Color'], skyc)
    nt.links.new(colsk, hz.inputs['Color'])
    em = N.new('ShaderNodeEmission'); nt.links.new(hz.outputs['Color'], em.inputs['Color'])
    # pass 3 (review 2.2): vapour, not a cutout. (a) the rim widens to 8-14 px at 1080p on the big lobes
    # (facing ~ sqrt(2 d / R): d = 12 px on a 150 px lobe is facing 0.40), ragged by the strokes; (b) the bottom
    # 60 m fade to 55 % alpha; (c) wisps (attribute 'wisp') at 45 %; (d) 20 % of the sky colour behind mixed into
    # the shadow side (and 12 % into the rim): the sky seen along the view ray, peach low, lilac higher
    hi = b.math('ADD', 0.44, b.math('MULTIPLY', b.math('SUBTRACT', sv, 0.5), 0.30))
    alpha = b.maprange(facing, 0.03, hi)
    tcx = N.new('ShaderNodeTexCoord')
    zl = b.sep(tcx.outputs['Object'])[2]
    basek = b.maprange(zl, 420.0, 480.0, 0.55, 1.0)
    aw = N.new('ShaderNodeAttribute'); aw.attribute_name = 'wisp'
    wk = b.math('SUBTRACT', 1.0, b.math('MULTIPLY', aw.outputs['Fac'], 0.55))
    alpha = b.math('MULTIPLY', b.math('MULTIPLY', alpha, basek), wk)
    tr = N.new('ShaderNodeBsdfTransparent')
    mx = N.new('ShaderNodeMixShader')
    nt.links.new(alpha, mx.inputs[0]); nt.links.new(tr.outputs[0], mx.inputs[1]); nt.links.new(em.outputs[0], mx.inputs[2])
    o = N.new('ShaderNodeOutputMaterial'); nt.links.new(mx.outputs[0], o.inputs['Surface'])
    return m


def set_lens(lens):
    for m in bpy.data.materials:
        if m.node_tree and 'strokes' in m.node_tree.nodes:
            m.node_tree.nodes['strokes'].inputs['Lens'].default_value = lens


def cloud_object(act='dusk', lens=28.0):
    z = np.load(NPZ)
    V, T = z['V'], z['T']
    me = bpy.data.meshes.new('cloud_v2')
    me.vertices.add(len(V)); me.vertices.foreach_set('co', V.ravel())
    me.loops.add(T.size); me.loops.foreach_set('vertex_index', T.ravel())
    me.polygons.add(len(T)); me.polygons.foreach_set('loop_start', (np.arange(len(T)) * 3).astype(np.int32))
    me.update(calc_edges=True)
    for nm, key in (('paint_t', 't'), ('paint_tn', 'tn'), ('under', 'under')) + ((('wisp', 'wisp'),) if 'wisp' in z.files else ()):
        a = me.attributes.new(nm, 'FLOAT', 'POINT'); a.data.foreach_set('value', z[key])
    uv = np.stack([z['su'], z['sv'], np.zeros_like(z['su'])], -1).astype(np.float32)
    a = me.attributes.new('stroke_uv', 'FLOAT_VECTOR', 'POINT'); a.data.foreach_set('vector', uv.ravel())
    me.shade_smooth()
    me.normals_split_custom_set_from_vertices([tuple(n) for n in z['N']])
    ob = bpy.data.objects.new('cloud_v2', me)
    ob.location = (CC[0], CC[1], 0.0)
    bpy.context.scene.collection.objects.link(ob)
    me.materials.append(mat_cloud_v2('dusk', lens))
    me.materials.append(mat_cloud_v2('night', lens))
    if act == 'night':
        for p in me.polygons:
            pass
        me.polygons.foreach_set('material_index', np.ones(len(T), np.int32))
    return ob


if __name__ == '__main__':
    bpy.ops.wm.read_factory_settings(use_empty=True)
    ob = cloud_object('dusk')
    # atomic save (the layout worker links this file)
    tmp = os.path.join(E.BLEND, 'cloud_v2_tmp.blend')
    E.save_blend(tmp)
    os.replace(tmp, os.path.join(E.BLEND, 'cloud_v2.blend'))
