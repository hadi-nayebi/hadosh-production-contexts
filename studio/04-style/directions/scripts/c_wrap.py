"""Direction C, "Miniature": the world as a lit model set, shot with a macro lens.

Method: the frame is built from the same layout as A and B (same cameras, people, objects), then every surface gets a
physical material (painted plaster, terracotta, slate, matte clay for people, cotton for the cloud, resin water that
truly reflects), the set is lit by real lights (a low warm sun with true cast shadows, the dusk sky, the room lamps as
real point lights) with two diffuse bounces, near buildings get rounded edges (a bevel, as a model maker sands them),
and the lens is given the shallow depth of field of a macro shot (tilt-shift: the focus plane through the subject,
near and far melt), which is what makes a set read as a miniature. Text and tokens stay emissive.
usage: python3.13 c_wrap.py KF (02|12|20) [pct] [samples]"""
import sys
import os
import math
import time
import runpy
import numpy as np
import bpy
import dlib as D
import dlayout as L

KF = sys.argv[1]
pct = sys.argv[2] if len(sys.argv) > 2 else '100'
spp = sys.argv[3] if len(sys.argv) > 3 else '32'
STATE = {}


def principled(name, col=None, attr=None, rough=0.75, sheen=0.0, sss=0.0, emit=None, emit_k=0.0, spec=0.3, coat=0.0):
    m = bpy.data.materials.new(name)
    nt = D.nodes(m); N = nt.nodes; Lk = nt.links.new
    b = N.new('ShaderNodeBsdfPrincipled')
    if attr:
        at = N.new('ShaderNodeAttribute'); at.attribute_name = attr
        Lk(at.outputs['Color'], b.inputs['Base Color'])
    else:
        b.inputs['Base Color'].default_value = D.lin(col) if isinstance(col, str) else tuple(col) + (1,)
    b.inputs['Roughness'].default_value = rough
    for k, v in (('Sheen Weight', sheen), ('Subsurface Weight', sss), ('Specular IOR Level', spec), ('Coat Weight', coat)):
        if k in b.inputs:
            b.inputs[k].default_value = v
    if emit is not None and 'Emission Color' in b.inputs:
        b.inputs['Emission Color'].default_value = D.lin(emit)
        b.inputs['Emission Strength'].default_value = emit_k
    o = N.new('ShaderNodeOutputMaterial'); Lk(b.outputs[0], o.inputs['Surface'])
    return m


def resin(name, tint='#2A3A5A', rough=0.04):
    m = bpy.data.materials.new(name)
    nt = D.nodes(m); N = nt.nodes; Lk = nt.links.new
    b = N.new('ShaderNodeBsdfPrincipled')
    b.inputs['Base Color'].default_value = D.lin(tint)
    b.inputs['Roughness'].default_value = rough
    b.inputs['Specular IOR Level'].default_value = 0.8
    if 'Coat Weight' in b.inputs:
        b.inputs['Coat Weight'].default_value = 0.6
    o = N.new('ShaderNodeOutputMaterial'); Lk(b.outputs[0], o.inputs['Surface'])
    return m


def emissive_from(m):
    """keep an emissive A material as it is (windows, lamps, motes, thread, text, screens)"""
    return m


def sun(bearing, elev, strength, col, angle=2.0):
    ld = bpy.data.lights.new('sun', 'SUN'); ld.energy = strength; ld.color = D.lin(col)[:3]
    ld.angle = math.radians(angle)
    ob = bpy.data.objects.new('sun', ld); bpy.context.scene.collection.objects.link(ob)
    b, e = math.radians(bearing), math.radians(elev)
    d = np.array([math.sin(b) * math.cos(e), math.cos(b) * math.cos(e), math.sin(e)])   # toward the sun
    from mathutils import Vector
    ob.rotation_euler = Vector(tuple(-d)).to_track_quat('-Z', 'Y').to_euler()
    return ob


def point(loc, power, col, radius=0.1, name='pl'):
    ld = bpy.data.lights.new(name, 'POINT'); ld.energy = power; ld.color = D.lin(col)[:3]; ld.shadow_soft_size = radius
    ob = bpy.data.objects.new(name, ld); ob.location = tuple(loc); bpy.context.scene.collection.objects.link(ob)
    return ob


def area(loc, target, size, power, col, name='al'):
    ld = bpy.data.lights.new(name, 'AREA'); ld.energy = power; ld.color = D.lin(col)[:3]; ld.size = size
    ob = bpy.data.objects.new(name, ld); ob.location = tuple(loc); bpy.context.scene.collection.objects.link(ob)
    from mathutils import Vector
    ob.rotation_euler = (Vector(tuple(target)) - Vector(tuple(loc))).to_track_quat('-Z', 'Y').to_euler()
    return ob


def bevel_near(ob, cam, maxd, width, segs=2):
    """round the edges of the buildings near the camera (split the city object: near part bevelled)"""
    mod = ob.modifiers.new('bevel', 'BEVEL'); mod.width = width; mod.segments = segs; mod.limit_method = 'ANGLE'
    mod.angle_limit = math.radians(40)
    mod.harden_normals = False
    return mod


_render, _save, _log, _bloom = D.render, D.save_blend, D.log, D.bloom
BLOOM_ARGS = {}


def bloom_patch(**kw):
    BLOOM_ARGS.update(kw)


def cam_from_scene():
    co = bpy.context.scene.camera
    M = np.array(co.matrix_world)
    pos = M[:3, 3]; fwd = -M[:3, 2]
    b = math.degrees(math.atan2(fwd[0], fwd[1])); p = math.degrees(math.asin(max(-1, min(1, fwd[2]))))
    return D.Cam(pos, b, p, co.data.lens), co


def render_patch(path, twice=False):
    sc = bpy.context.scene
    STATE['g'] = sys._getframe(1).f_globals
    t0 = time.time()
    STATE['setup']()
    # type, tokens, threads and lit windows are light, not props: they cast no shadow and are not mirrored
    for ob in sc.objects:
        if ob.type == 'FONT' or ob.name.startswith(('words', 'line', 'trail', 'voice', 'motes', 'th', 'lamps', 'lights', 'windows', 'her_wins')):
            ob.visible_shadow = False
            if ob.type == 'FONT' or ob.name.startswith(('words', 'line', 'trail', 'voice')):
                ob.visible_glossy = False
    STATE['setup_s'] = round(time.time() - t0, 1)
    sc.cycles.diffuse_bounces = STATE.get('diffuse', 2)
    sc.cycles.glossy_bounces = 1
    sc.cycles.max_bounces = 4
    sc.cycles.samples = int(spp)
    kw = dict(BLOOM_ARGS); kw.update(STATE.get('bloom', {}))
    _bloom(**kw)
    out = f'{D.DIR}/renders/C_KF{KF}.png' if pct == '100' else f'/tmp/dirs/C_KF{KF}_{pct}_' + os.environ.get('TAG', 'x') + '.png'
    r = _render(out)
    print('CINFO', dict(setup_s=STATE['setup_s'], render=r, spp=spp))
    return r


def log_patch(path, d):
    d2 = {}
    for k_, v in d.items():
        v = dict(v); v['setup_s'] = STATE.get('setup_s'); v['spp'] = int(spp)
        v['render'] = STATE.get('render', v.get('render'))
        d2['C' + k_[1:]] = v
    _log(path, d2)


def save_patch(path):
    _save(path.replace('/A_KF', '/C_KF'))


D.render, D.save_blend, D.log, D.bloom = render_patch, save_patch, log_patch, bloom_patch


def assign(ob, m):
    ob.data.materials.clear()
    ob.data.materials.append(m)


def dusk_world(k=1.0):
    D.world_gradient([(-5, '#6A5A6A'), (0, '#C9A08E'), (6, '#B49CB2'), (16, '#8E88B4'), (34, '#6A6A9E'), (70, '#4A4A80')],
                     strength=k, az=(282.0, 3.0, '#F2C08E', 0.8))


# ------------------------------------------------------------------ KF02: the model city at dusk
def setup02():
    sc = bpy.context.scene
    cam, co = cam_from_scene()
    dusk_world(0.55)
    sun(284.0, 10.0, 6.5, '#FFC48A', angle=1.5)
    M = {
        'city': principled('c_city', attr='alb', rough=0.85),
        'ground': principled('c_ground', '#4A4A52', rough=0.95),
        'quays': principled('c_quay', '#8E8578', rough=0.9),
        'trees': principled('c_trees', '#5E7A4A', rough=0.9, sheen=0.6),
        'her': principled('c_her', '#3A4A5A', rough=0.8),
        'cloud': None,
    }
    for ob in list(sc.objects):
        if ob.type != 'MESH':
            continue
        n = ob.name
        if n == 'city':
            m = M['city']
            nt = m.node_tree
            bv = nt.nodes.new('ShaderNodeBevel'); bv.inputs['Radius'].default_value = 0.45; bv.samples = 4
            nt.links.new(bv.outputs['Normal'], nt.nodes['Principled BSDF'].inputs['Normal'])
            assign(ob, m)
        elif n in ('river', 'sea'):
            assign(ob, resin('c_water', '#3A4A6A', 0.03))
        elif n in ('ground', 'quays', 'trees', 'her'):
            assign(ob, M[n])
        elif n in ('nave', 'ctower', 'hall', 'lantern'):
            assign(ob, principled('c_stone', '#CFC2A8', rough=0.85))
        elif n in ('spire', 'dome'):
            assign(ob, principled('c_copper', '#6E9A86', rough=0.6))
        elif n == 'cloud':
            # cotton wool: white, very rough, sheen; the honey glow from within kept as emission at the base pools
            at_col = None
            m = bpy.data.materials.new('c_cotton'); nt = D.nodes(m); N = nt.nodes; Lk = nt.links.new
            b = N.new('ShaderNodeBsdfPrincipled'); b.inputs['Base Color'].default_value = D.lin('#F4EEF2'); b.inputs['Roughness'].default_value = 1.0
            b.inputs['Sheen Weight'].default_value = 1.0; b.inputs['Sheen Tint'].default_value = (1.0, 0.9, 0.85, 1)
            if 'Subsurface Weight' in b.inputs:
                b.inputs['Subsurface Weight'].default_value = 0.0
            at = N.new('ShaderNodeAttribute'); at.attribute_name = 'glow'
            b.inputs['Emission Color'].default_value = D.lin('#F6A848')
            Lk(at.outputs['Fac'], b.inputs['Emission Strength'])
            o = N.new('ShaderNodeOutputMaterial'); Lk(b.outputs[0], o.inputs['Surface'])
            assign(ob, m)
            me = ob.data
            V = np.empty(len(me.vertices) * 3, np.float32); me.vertices.foreach_get('co', V); V = V.reshape(-1, 3)
            base = V[:, 2].min()
            cc = V[:, :2].mean(0)
            g = np.exp(-((np.hypot(V[:, 0] - cc[0], V[:, 1] - cc[1]) / 600.0) ** 2)) * np.exp(-(V[:, 2] - base) / 90.0) * 0.7
            D.set_pattr(ob, 'glow', g)
        elif n in ('her_room', 'opening'):
            assign(ob, principled('c_room', '#E8C9A0', rough=0.9, emit='#FFB868', emit_k=1.2))
        elif n in ('rv',) or n.startswith('rv'):
            assign(ob, principled('c_rev', '#3E3A44', rough=0.9))
        elif n == 'her_wins':
            pass                                        # emissive windows on her block (lit flats + dark glass)
    # tilt-shift: focus on her line / window, a macro aperture
    tl = np.array([-6.0, 55.0 - 15.0, 26.6])
    fd = float(cam.cam(tl)[2])
    co.data.dof.use_dof = True
    co.data.dof.focus_distance = fd
    co.data.dof.aperture_fstop = float(os.environ.get('C_FSTOP', '0.07'))
    co.data.dof.aperture_blades = 0


def setup12():
    sc = bpy.context.scene
    cam, co = cam_from_scene()
    dusk_world(0.6)
    g = STATE['g']
    FY, FL, NX = g['FY'], g['FL'], g['NX']
    LAMP_N, LAMP_H = g['LAMP_N'], g['LAMP_H']
    wall = principled('c_wall', '#C9A48A', rough=0.9)
    # plaster: a fine bump, as a model maker's painted card
    nt = wall.node_tree
    tx = nt.nodes.new('ShaderNodeTexNoise'); tx.inputs['Scale'].default_value = 60.0; tx.inputs['Detail'].default_value = 6.0
    bp = nt.nodes.new('ShaderNodeBump'); bp.inputs['Strength'].default_value = 0.25; bp.inputs['Distance'].default_value = 0.004
    nt.links.new(tx.outputs['Fac'], bp.inputs['Height']); nt.links.new(bp.outputs['Normal'], nt.nodes['Principled BSDF'].inputs['Normal'])
    trim = principled('c_trim', '#E6D6BE', rough=0.85)
    for ob in list(sc.objects):
        if ob.type != 'MESH':
            continue
        n = ob.name
        if n == 'wall':
            assign(ob, wall)
        elif n == 'trim':
            assign(ob, trim)
        elif n == 'rooms':
            assign(ob, principled('c_rooms', '#E8D2B0', rough=0.9))
        elif n.startswith(('cupboard', 'shelf', 'pot')):
            assign(ob, principled('c_wood', '#8A5A3A', rough=0.7))
        elif n.startswith('plant'):
            assign(ob, principled('c_plant', '#4E7A44', rough=0.8))
        elif n.startswith('picture'):
            assign(ob, principled('c_pic', '#3E6A8A', rough=0.6))
        elif n.startswith(('lf', 'lfv', 'hf', 'hfv')) or n in ('lf', 'hf'):
            assign(ob, principled('c_frame', '#F0EADC', rough=0.6))
        elif n.startswith('leafg') or n == 'herglass':
            gm = bpy.data.materials.new('c_glass'); nt = D.nodes(gm)
            gl = nt.nodes.new('ShaderNodeBsdfGlossy'); gl.inputs['Roughness'].default_value = 0.05
            tr = nt.nodes.new('ShaderNodeBsdfTransparent')
            lw = nt.nodes.new('ShaderNodeLayerWeight'); lw.inputs['Blend'].default_value = 0.25
            mx = nt.nodes.new('ShaderNodeMixShader'); nt.links.new(lw.outputs['Fresnel'], mx.inputs[0])
            nt.links.new(tr.outputs[0], mx.inputs[1]); nt.links.new(gl.outputs[0], mx.inputs[2])
            o = nt.nodes.new('ShaderNodeOutputMaterial'); nt.links.new(mx.outputs[0], o.inputs['Surface'])
            assign(ob, gm)
        elif n.startswith(('rail', 'bal', 'rs')):
            assign(ob, principled('c_iron', '#2E3440', rough=0.45))
        elif n.startswith('slab'):
            assign(ob, trim)
        elif n.startswith(('pipe', 'clip')):
            assign(ob, principled('c_pipe', '#5A6066', rough=0.5))
        elif n.startswith('wbox'):
            assign(ob, principled('c_wbox', '#6A4A3A', rough=0.8))
        elif n.startswith('desk'):
            assign(ob, principled('c_desk', '#9A6A44', rough=0.7))
        elif n.startswith('lampstem'):
            assign(ob, principled('c_stem', '#2A2A2E', rough=0.4))
        elif n == 'neighbour' or n == 'her':
            lab_col = {'skin': '#B07A5A', 'torso': '#D46A4E' if n == 'neighbour' else '#5E8A6E', 'legs': '#3A4660', 'shoes': '#2A2224', 'hair': '#2E2220'}
            ob.data.materials.clear()
            for kname in ('skin', 'torso', 'legs', 'shoes', 'hair'):
                ob.data.materials.append(principled('c_%s_%s' % (n, kname), lab_col[kname], rough=0.85, sheen=0.3 if kname in ('torso', 'legs') else 0.0))
            if n == 'neighbour':
                bd, hr, _, _, lab = L.figure('phone', at=(NX + 0.22, FY + 0.12, FL), facing=200.0, mirror=True, part=True)
            else:
                bd, hr, _, _, lab = L.figure('sit', at=(0.2, FY + 1.5, FL), facing=-90.0, part=True)
            S = np.concatenate([bd, hr]); lab = np.concatenate([lab, np.array(['hair'] * len(hr))])
            names = ['skin', 'torso', 'legs', 'shoes', 'hair']
            pc = np.empty(len(ob.data.polygons) * 3, np.float32); ob.data.polygons.foreach_get('center', pc); pc = pc.reshape(-1, 3)
            dd = np.linalg.norm(pc[:, None, :] - S[None, :, :3], axis=-1) - S[None, :, 3]
            near = np.argmin(dd, axis=1)
            idx = np.array([names.index(lab[i]) for i in near], np.int32)
            ob.data.polygons.foreach_set('material_index', idx)
    # lights: the neighbour's lamp (a real bulb in its shade), her laptop, the dusk fill from the river side
    point(LAMP_N + np.array([0, 0, 0.02]), 90.0, '#FFC27A', radius=0.12, name='lampN')
    area(LAMP_H + np.array([0.0, -0.05, 0.25]), LAMP_H + np.array([0.0, 1.0, 0.5]), 0.3, 6.0, '#BFD4F2', name='laptop')
    area(cam.pos + np.array([3.0, -2.0, 4.0]), np.array([NX, FY, FL + 1.5]), 6.0, 450.0, '#B8B0D8', name='skyfill')
    tl = np.array([NX + 0.15, FY - 0.55, FL + 3.0])
    co.data.dof.use_dof = True
    co.data.dof.focus_distance = float(cam.cam(np.array([NX + 0.1, FY + 0.1, FL + 1.5]))[2])
    co.data.dof.aperture_fstop = float(os.environ.get('C_FSTOP', '0.35'))


def setup20():
    sc = bpy.context.scene
    cam, co = cam_from_scene()
    D.world_gradient([(-8, '#0E1020'), (-2.0, '#3A2E44'), (0.5, '#7A5468'), (4, '#3A3458'), (14, '#1E2044'), (60, '#0C0E24')],
                     strength=0.45, az=(300.0, 2.5, '#C98A6A', 0.5))
    sun(150.0, 22.0, 0.3, '#9AB0E8', angle=3.0)          # a cool moon-like key from behind the camera
    cp = cam.pos
    lo = sc.objects.get('lights')
    if lo is not None:                                     # the bulbs sit on the exaggerated relief
        me = lo.data
        P = np.empty(len(me.vertices) * 3, np.float32); me.vertices.foreach_get('co', P); P = P.reshape(-1, 3)
        cv = ((P[:, 0] - cp[0]) ** 2 + (P[:, 1] - cp[1]) ** 2) / (2 * L.R_EARTH)
        hh = L.terrain(P[:, 0], P[:, 1])
        dist = np.linalg.norm(P - cp, axis=1)
        P[:, 2] = hh * 4.0 - cv + dist * 0.6 / cam.fpx + 6.0
        me.vertices.foreach_set('co', P.ravel()); me.update()
    for ob in list(sc.objects):
        if ob.type != 'MESH':
            continue
        n = ob.name
        if n == 'terrain':
            assign(ob, principled('c_felt', attr='alb', rough=1.0, sheen=0.8))
            # exaggerate the relief x4 (a model maker's relief map)
            me = ob.data
            V = np.empty(len(me.vertices) * 3, np.float32); me.vertices.foreach_get('co', V); V = V.reshape(-1, 3)
            cp = cam.pos
            curv = ((V[:, 0] - cp[0]) ** 2 + (V[:, 1] - cp[1]) ** 2) / (2 * L.R_EARTH)
            h = V[:, 2] + curv
            V[:, 2] = np.where(h > 0, h * 4.0, h) - curv
            me.vertices.foreach_set('co', V.ravel()); me.update()
        elif n in ('sea', 'rivers'):
            assign(ob, resin('c_resin', '#1A2A48', 0.05))
        elif n == 'cloud':
            m = bpy.data.materials.new('c_cotton'); nt = D.nodes(m); N = nt.nodes; Lk = nt.links.new
            b = N.new('ShaderNodeBsdfPrincipled'); b.inputs['Base Color'].default_value = D.lin('#E8E4F0'); b.inputs['Roughness'].default_value = 1.0
            b.inputs['Sheen Weight'].default_value = 1.0
            at = N.new('ShaderNodeAttribute'); at.attribute_name = 'glow'
            b.inputs['Emission Color'].default_value = D.lin('#F6A848'); Lk(at.outputs['Fac'], b.inputs['Emission Strength'])
            o = N.new('ShaderNodeOutputMaterial'); Lk(b.outputs[0], o.inputs['Surface'])
            assign(ob, m)
            me = ob.data
            V = np.empty(len(me.vertices) * 3, np.float32); me.vertices.foreach_get('co', V); V = V.reshape(-1, 3)
            base = V[:, 2].min(); cc = V[:, :2].mean(0)
            g = np.exp(-((np.hypot(V[:, 0] - cc[0], V[:, 1] - cc[1]) / 700.0) ** 2)) * np.exp(-(V[:, 2] - base) / 150.0) * 4.0
            D.set_pattr(ob, 'glow', g)
            # the cloud rides above the exaggerated relief
            ob.location.z += 3.0 * float(L.terrain(np.array([cc[0]]), np.array([cc[1]]))[0])
    tl = np.array([-700.0, 200.0, 0.0])
    co.data.dof.use_dof = True
    co.data.dof.focus_distance = float(cam.cam(tl)[2])
    co.data.dof.aperture_fstop = float(os.environ.get('C_FSTOP', '0.0005'))


if KF == '02':
    STATE['setup'] = setup02
    STATE['bloom'] = dict(threshold=1.0, size=6, strength=0.4)
elif KF == '12':
    STATE['setup'] = setup12
    STATE['bloom'] = dict(threshold=1.2, size=6, strength=0.3)
else:
    STATE['setup'] = setup20
    STATE['bloom'] = dict(threshold=0.8, size=7, strength=0.8)
    STATE['diffuse'] = 1

sys.argv = ['a_kf%s.py' % KF, pct, spp]
runpy.run_path(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'a_kf%s.py' % KF), run_name='__main__')
