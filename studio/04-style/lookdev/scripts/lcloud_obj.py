"""The cloud as a Blender object: the baked hull (domain) + the pre-lit volume material reading the atlas.

The shader per sample: object position -> grid -> two atlas taps (z slices) mixed -> signed distance, sun, sky,
ground; a fine noise octave (28 m) moves the distance near the edge (the wisps a grid cannot hold); density from the
distance; colour = shade + sky fill x sky + ground bounce x ground + key x sun x phase (forward scattering: edges
toward the light glow, the silver lining); emission = colour x extinction, absorption = extinction. Haze by view
distance (the look's A_Haze group). No lights, no scattering: deterministic but for the anti-aliasing samples.
"""
import math
import os
import sys
import numpy as np
import bpy

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import lcloud as LC  # noqa: E402

STUDIO = '/home/claude/q4/wt/studio'
for p in (STUDIO + '/04-style/directions/scripts', STUDIO + '/04-style/bible/scripts', STUDIO + '/05-keyframes/scripts',
          STUDIO + '/04-style/scripts'):
    if p not in sys.path:
        sys.path.insert(0, p)
import dlib as D  # noqa: E402
import a_common as A  # noqa: E402

# act palettes (linear later): shade, sky fill, ground bounce, key; strengths
ACTS = {
    # v2 (01-01) painted ramps; keys v1 kept below as dusk_v1 / night_v1 for the comparison sheet
    'dusk': dict(ramp=[(0.0, '#5E4C7E'), (0.22, '#866C94'), (0.42, '#AC849E'), (0.60, '#C8929F'), (0.76, '#E4A49C'),
                       (0.90, '#F6BE9E'), (1.0, '#FCDBAF')],
                 ground='#C8907E', k_sky=0.7, k_ground=0.42, k_key=1.25, g=0.55, fwd=1.6, sun=LC.SUN_DUSK,
                 atlas='dusk', tone=1.0),
    'night': dict(ramp=[(0.0, '#1C1E3C'), (0.35, '#2C3260'), (0.70, '#4A5488'), (1.0, '#7A86BC')],
                  ground='#B07858', k_sky=0.40, k_ground=0.55, k_key=1.2, g=0.45, fwd=0.8, sun=LC.MOON,
                  atlas='night', tone=1.0),
    # act 1 dusk: backlit by the low afterglow (key 255), lavender sky above, warm city/sea bounce below
    'dusk_v1': dict(shade='#3C3662', sky='#ACA6DC', ground='#A07888', key='#FFCDA2', k_shade=1.0, k_sky=0.58,
                 k_ground=0.22, k_key=3.0, g=0.62, fwd=1.6, sun=LC.SUN_DUSK, atlas='dusk'),
    # night: moonlight from the south-east, cool; the city's warm light on the base; a faint honey glow within
    'night_v1': dict(shade='#141630', sky='#323C66', ground='#A06A52', key='#AEBCE6', k_shade=1.0, k_sky=0.55,
                  k_ground=0.42, k_key=1.35, g=0.45, fwd=0.8, sun=LC.MOON, atlas='night', exposure=0.55),
}


def _img(act):
    name = 'cloud_atlas_' + act
    im = bpy.data.images.get(name)
    if im is None:
        im = bpy.data.images.load(os.path.join(LC.BAKE, 'cloud_%s.exr' % act))
        im.name = name
        im.colorspace_settings.name = 'Non-Color'
        im.alpha_mode = 'CHANNEL_PACKED'
    return im


def mat_cloud(act='dusk', name=None, haze=True, haze_scale=9.0, edge_noise=9.0, exposure=1.0):
    P = ACTS[act]
    meta = np.load(os.path.join(LC.BAKE, 'cloud_meta.npz'))
    nx, ny, nz = len(meta['xs']), len(meta['ys']), len(meta['zs'])
    cols, tw, th, W, H = int(meta['cols']), int(meta['tw']), int(meta['th']), int(meta['W']), int(meta['H'])
    m = bpy.data.materials.new(name or ('cloud_vol_' + act))
    m.use_nodes = True
    nt = m.node_tree
    N, Lk = nt.nodes, nt.links.new
    N.clear()

    def math_(op, a, b=None, clamp=False):
        n = N.new('ShaderNodeMath'); n.operation = op; n.use_clamp = clamp
        for i, v in enumerate((a, b)):
            if v is None:
                continue
            if isinstance(v, (int, float)):
                n.inputs[i].default_value = v
            else:
                Lk(v, n.inputs[i])
        return n.outputs[0]

    tc = N.new('ShaderNodeTexCoord')
    sep = N.new('ShaderNodeSeparateXYZ'); Lk(tc.outputs['Object'], sep.inputs[0])
    gx = math_('DIVIDE', math_('SUBTRACT', sep.outputs[0], LC.X0), LC.VOX)
    gy = math_('DIVIDE', math_('SUBTRACT', sep.outputs[1], LC.Y0), LC.VOX)
    gz = math_('DIVIDE', math_('SUBTRACT', sep.outputs[2], LC.Z0), LC.VOX)
    gx = math_('MINIMUM', math_('MAXIMUM', gx, 0.0), nx - 1.0)
    gy = math_('MINIMUM', math_('MAXIMUM', gy, 0.0), ny - 1.0)
    gzc = math_('MINIMUM', math_('MAXIMUM', gz, 0.0), nz - 1.001)
    k0 = math_('FLOOR', gzc)
    f = math_('SUBTRACT', gzc, k0)
    img = _img(P['atlas'])

    def tap(k):
        col = math_('FLOOR', math_('MODULO', math_('ADD', k, 0.25), cols))
        row = math_('FLOOR', math_('DIVIDE', math_('ADD', k, 0.25), cols))
        u = math_('DIVIDE', math_('ADD', math_('ADD', math_('MULTIPLY', col, tw), gx), 1.5), W)
        r = math_('ADD', math_('ADD', math_('MULTIPLY', row, th), gy), 1.5)
        v = math_('SUBTRACT', 1.0, math_('DIVIDE', r, H))
        cmb = N.new('ShaderNodeCombineXYZ'); Lk(u, cmb.inputs[0]); Lk(v, cmb.inputs[1])
        it = N.new('ShaderNodeTexImage'); it.image = img; it.interpolation = 'Linear'; it.extension = 'EXTEND'
        Lk(cmb.outputs[0], it.inputs[0])
        return it
    t0 = tap(k0)
    t1 = tap(math_('ADD', k0, 1.0))
    mixc = N.new('ShaderNodeMix'); mixc.data_type = 'RGBA'
    Lk(f, mixc.inputs[0]); Lk(t0.outputs['Color'], mixc.inputs[6]); Lk(t1.outputs['Color'], mixc.inputs[7])
    mixa = math_('ADD', math_('MULTIPLY', t0.outputs['Alpha'], math_('SUBTRACT', 1.0, f)), math_('MULTIPLY', t1.outputs['Alpha'], f))
    sc = N.new('ShaderNodeSeparateColor'); Lk(mixc.outputs[2], sc.inputs[0])
    sdf = math_('MULTIPLY', math_('SUBTRACT', sc.outputs[0], 0.5), 300.0)
    sun, sky, gnd = sc.outputs[1], sc.outputs[2], mixa
    # density ramp: soft and ragged at the floor, crisper on the crown (lcloud.edge_w)
    wz = math_('ADD', LC.EDGE_LO, math_('MULTIPLY', math_('DIVIDE', math_('SUBTRACT', sep.outputs[2], LC.CBASE), 700.0, clamp=True),
                                         LC.EDGE_HI - LC.EDGE_LO))
    rho = math_('DIVIDE', math_('SUBTRACT', 12.0, sdf), wz, clamp=True)
    ext = math_('MULTIPLY', rho, LC.SIGMA)
    # phase: forward scattering toward the key (mu = cos between the light's travel and the way to the eye)
    ld = LC.dvec(*P['sun'])
    geo = N.new('ShaderNodeNewGeometry')
    dp = N.new('ShaderNodeVectorMath'); dp.operation = 'DOT_PRODUCT'
    Lk(geo.outputs['Incoming'], dp.inputs[0]); dp.inputs[1].default_value = tuple(-ld)
    mu = dp.outputs['Value']
    g = P['g']
    den = math_('POWER', math_('SUBTRACT', 1.0 + g * g, math_('MULTIPLY', mu, 2.0 * g)), 1.5)
    hg = math_('DIVIDE', 1.0 - g * g, den)                    # x 4 pi: 1 = isotropic
    phase = math_('ADD', 0.55, math_('MULTIPLY', math_('MINIMUM', hg, 6.0), 0.45 * P['fwd'] / 1.6))

    def colnode(hexc, k):
        c = D.lin(hexc)
        return (c[0] * k, c[1] * k, c[2] * k, 1.0)

    def scale_col(colv, fac):
        vm = N.new('ShaderNodeVectorMath'); vm.operation = 'SCALE'
        vm.inputs[0].default_value = colv[:3]
        Lk(fac, vm.inputs['Scale'])
        return vm.outputs[0]

    def add(a, b):
        vm = N.new('ShaderNodeVectorMath'); vm.operation = 'ADD'
        Lk(a, vm.inputs[0]); Lk(b, vm.inputs[1])
        return vm.outputs[0]
    if P.get('ramp'):
        # v2 painted model: the key's light (sun x phase) indexes a painter's ramp sampled from the concept clouds
        # (KF07, KF36 luminance percentiles: mauve shadow -> rose -> peach -> cream); the open sky lifts crevices a
        # little; the city/sea bounce warms the base. What you see at full opacity IS the ramp colour (emission and
        # absorption share one extinction), so the palette is painted, not emergent.
        kv = math_('MULTIPLY', math_('MULTIPLY', sun, phase), P['k_key'], clamp=True)
        cr = N.new('ShaderNodeValToRGB')
        els = cr.color_ramp.elements
        stops = P['ramp']
        els[0].position, els[0].color = stops[0][0], D.lin(stops[0][1])
        els[1].position, els[1].color = stops[-1][0], D.lin(stops[-1][1])
        for pos, hx in stops[1:-1]:
            e = els.new(pos); e.color = D.lin(hx)
        cr.color_ramp.interpolation = 'B_SPLINE'
        Lk(kv, cr.inputs[0])
        lift = math_('ADD', 1.0 - 0.5 * P['k_sky'], math_('MULTIPLY', sky, P['k_sky']))
        vl = N.new('ShaderNodeVectorMath'); vl.operation = 'SCALE'; Lk(cr.outputs[0], vl.inputs[0]); Lk(lift, vl.inputs['Scale'])
        c_gnd = scale_col(colnode(P['ground'], P['k_ground']), math_('MULTIPLY', gnd, math_('SUBTRACT', 1.0, kv)))
        col = add(vl.outputs[0], c_gnd)
    else:
        c_shade = scale_col(colnode(P['shade'], P['k_shade']), math_('ADD', 0.0, 1.0))
        c_sky = scale_col(colnode(P['sky'], P['k_sky']), sky)
        c_gnd = scale_col(colnode(P['ground'], P['k_ground']), gnd)
        c_key = scale_col(colnode(P['key'], P['k_key']), math_('MULTIPLY', sun, phase))
        col = add(add(c_shade, c_sky), add(c_gnd, c_key))
    # the painter's height key: the foot band sits a value lower than the crowns (base 0.74 -> 1.0 by 380 m up)
    hk = math_('ADD', 0.74, math_('MULTIPLY', math_('DIVIDE', math_('SUBTRACT', sep.outputs[2], LC.CBASE), 380.0, clamp=True), 0.26))
    vh = N.new('ShaderNodeVectorMath'); vh.operation = 'SCALE'; Lk(col, vh.inputs[0]); Lk(hk, vh.inputs['Scale'])
    col = vh.outputs[0]
    # tone: the painted model is additive; compress the top so lit crowns stay in the palette (no clipping white)
    vmx = N.new('ShaderNodeVectorMath'); vmx.operation = 'SCALE'; vmx.inputs['Scale'].default_value = P.get('tone', 0.62) * exposure * P.get('exposure', 1.0)
    Lk(col, vmx.inputs[0])
    col = vmx.outputs[0]
    if haze:
        hz = nt.nodes.new('ShaderNodeGroup'); hz.node_tree = A.haze_group()
        hz.inputs['Scale'].default_value = haze_scale
        Lk(col, hz.inputs['Color'])
        col = hz.outputs['Color']
    em = N.new('ShaderNodeEmission'); Lk(col, em.inputs['Color']); Lk(ext, em.inputs['Strength'])
    ab = N.new('ShaderNodeVolumeAbsorption'); ab.inputs['Color'].default_value = (0.0, 0.0, 0.0, 1.0)
    Lk(ext, ab.inputs['Density'])
    ad = N.new('ShaderNodeAddShader'); Lk(em.outputs[0], ad.inputs[0]); Lk(ab.outputs[0], ad.inputs[1])
    out = N.new('ShaderNodeOutputMaterial'); Lk(ad.outputs[0], out.inputs['Volume'])
    try:
        m.cycles.volume_interpolation = 'LINEAR'
        m.cycles.homogeneous_volume = False
    except Exception:
        pass
    return m


def mat_core(vol_mat, name='cloud_core'):
    """the core's faces: an opaque black surface (behind optical depth 8 its light is under 0.03 %: nothing lost)
    carrying the same volume (so the shell's march is closed correctly)"""
    m = vol_mat.copy(); m.name = name
    nt = m.node_tree
    out = [n for n in nt.nodes if n.type == 'OUTPUT_MATERIAL'][0]
    em = nt.nodes.new('ShaderNodeEmission'); em.inputs['Color'].default_value = (0.0, 0.0, 0.0, 1.0)
    nt.links.new(em.outputs[0], out.inputs['Surface'])
    return m


def cloud_object(act='dusk', name='cloud', offset=(0.0, 0.0, 0.0), mat=None, core=False, **kw):
    meta = np.load(os.path.join(LC.BAKE, 'cloud_meta.npz'))
    V, T = meta['V'], meta['T']
    nfo = len(T)
    if 'Vi' in meta.files and core:
        T = np.concatenate([T, meta['Ti'] + len(V)])
        V = np.concatenate([V, meta['Vi']])
    me = bpy.data.meshes.new(name)
    me.vertices.add(len(V)); me.vertices.foreach_set('co', V.ravel())
    me.loops.add(T.size); me.loops.foreach_set('vertex_index', T.ravel())
    me.polygons.add(len(T)); me.polygons.foreach_set('loop_start', np.arange(0, T.size, 3))
    me.update(); me.validate()
    ob = bpy.data.objects.new(name, me)
    ob.location = (LC.CC[0] + offset[0], LC.CC[1] + offset[1], offset[2])
    bpy.context.scene.collection.objects.link(ob)
    vm = mat or mat_cloud(act, **kw)
    me.materials.append(vm)
    if core and len(T) > nfo:
        me.materials.append(mat_core(vm))
        mi = np.zeros(len(T), np.int32); mi[nfo:] = 1
        me.polygons.foreach_set('material_index', mi)
    try:
        ob.visible_shadow = False
    except Exception:
        pass
    return ob
