"""Direction B, "Grains": the world is made of the same grains as the tokens.

Method: the frame is built exactly as in direction A (same layout, cameras, people, light design), then every surface
is resampled into grains before the render: each visible triangle gets grains in proportion to its area on screen
(about one grain per 2.2 px^2, so near and far surfaces have the same grain size on screen), each grain takes the
surface's pre-lit colour at its point (barycentric), its radius is 0.8-1.3 px on screen (fixed hash), and the solid
surface is hidden. The tokens stay grains, brighter. Text stays solid type (the one thing that must be read). The
sky stays a smooth gradient, deepened so the grains carry the light.
usage: python3.13 b_wrap.py KF (02|12|20) [pct] [samples]"""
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
spp = sys.argv[3] if len(sys.argv) > 3 else '16'
RHO = float(os.environ.get('B_RHO', '0.3'))       # grains per screen px^2 of visible surface
RPX0, RPX1 = 1.0, 0.7                                # grain radius on screen (px): 1.0-1.7
STATE = {}


def tri_data(ob):
    dg = bpy.context.evaluated_depsgraph_get()
    ev = ob.evaluated_get(dg)
    me = ev.to_mesh()
    me.calc_loop_triangles()
    nv = len(me.vertices)
    if nv == 0 or len(me.loop_triangles) == 0:
        ev.to_mesh_clear(); return None
    V = np.empty(nv * 3, np.float32); me.vertices.foreach_get('co', V); V = V.reshape(-1, 3)
    Nn = np.empty(nv * 3, np.float32); me.vertices.foreach_get('normal', Nn); Nn = Nn.reshape(-1, 3)
    T = np.empty(len(me.loop_triangles) * 3, np.int32); me.loop_triangles.foreach_get('vertices', T); T = T.reshape(-1, 3)
    C = None
    if 'col' in me.attributes and me.attributes['col'].domain == 'POINT':
        C = np.empty(nv * 4, np.float32); me.attributes['col'].data.foreach_get('color', C); C = C.reshape(-1, 4)[:, :3]
    tt = None
    if 't' in me.attributes:
        tt = np.empty(nv, np.float32); me.attributes['t'].data.foreach_get('value', tt)
    M = np.array(ob.matrix_world)
    V = V @ M[:3, :3].T + M[:3, 3]
    Nn = Nn @ np.linalg.inv(M[:3, :3])
    Nn /= np.maximum(np.linalg.norm(Nn, axis=1, keepdims=True), 1e-9)
    ev.to_mesh_clear()
    return V, Nn, T, C, tt


def split_big(V, Nn, T, C, tt, cam, max_px=1500.0, levels=12):
    """midpoint-subdivide triangles whose screen area exceeds max_px (a big ground quad sampled uniformly in world
    space would be sparse near the camera and wasted far away); vertex data interpolated"""
    for _ in range(levels):
        P0, P1, P2 = V[T[:, 0]], V[T[:, 1]], V[T[:, 2]]
        cen = (P0 + P1 + P2) / 3
        z = np.maximum(cam.cam(cen)[:, 2], 0.5)
        area = 0.5 * np.linalg.norm(np.cross(P1 - P0, P2 - P0), axis=1)
        # bound by the nearest vertex depth too (a long triangle reaching the camera)
        zmin = np.maximum(np.minimum.reduce([cam.cam(P0)[:, 2], cam.cam(P1)[:, 2], cam.cam(P2)[:, 2]]), 0.5)
        big = area * (cam.fpx / zmin) ** 2 > max_px
        big &= (cam.cam(P0)[:, 2] > -2000) | (cam.cam(P1)[:, 2] > -2000) | (cam.cam(P2)[:, 2] > -2000)
        if not big.any():
            break
        Tb = T[big]
        nb = len(Tb)
        base = len(V)
        def mid(a, b, X):
            return (X[a] + X[b]) / 2
        m01 = mid(Tb[:, 0], Tb[:, 1], V); m12 = mid(Tb[:, 1], Tb[:, 2], V); m20 = mid(Tb[:, 2], Tb[:, 0], V)
        V = np.concatenate([V, m01, m12, m20])
        Nn = np.concatenate([Nn, mid(Tb[:, 0], Tb[:, 1], Nn), mid(Tb[:, 1], Tb[:, 2], Nn), mid(Tb[:, 2], Tb[:, 0], Nn)])
        if C is not None:
            C = np.concatenate([C, mid(Tb[:, 0], Tb[:, 1], C), mid(Tb[:, 1], Tb[:, 2], C), mid(Tb[:, 2], Tb[:, 0], C)])
        if tt is not None:
            tt = np.concatenate([tt, mid(Tb[:, 0], Tb[:, 1], tt), mid(Tb[:, 1], Tb[:, 2], tt), mid(Tb[:, 2], Tb[:, 0], tt)])
        i01 = base + np.arange(nb); i12 = base + nb + np.arange(nb); i20 = base + 2 * nb + np.arange(nb)
        new = np.concatenate([np.stack([Tb[:, 0], i01, i20], 1), np.stack([i01, Tb[:, 1], i12], 1),
                              np.stack([i20, i12, Tb[:, 2]], 1), np.stack([i01, i12, i20], 1)])
        T = np.concatenate([T[~big], new])
        if len(T) > 6_000_000:
            break
    return V, Nn, T, C, tt


def mat_kind(m):
    if m is None or not m.use_nodes:
        return ('const', np.array([0.5, 0.5, 0.5]), 1.0)
    nt = m.node_tree
    names = [n.bl_idname for n in nt.nodes]
    strength = 1.0
    for n in nt.nodes:
        if n.bl_idname == 'ShaderNodeEmission' and not n.inputs['Strength'].is_linked:
            strength = n.inputs['Strength'].default_value
    if any(('Glossy' in n.name) or ('Anisotropic' in n.bl_idname) or ('Glossy' in n.bl_idname) for n in nt.nodes):
        return ('water', None, 1.0)
    for n in nt.nodes:
        if n.bl_idname == 'ShaderNodeAttribute' and n.attribute_name == 't':
            col = None
            for e in nt.nodes:
                if e.bl_idname == 'ShaderNodeEmission':
                    col = np.array(e.inputs['Color'].default_value[:3])
            st = 3.0
            for e in nt.nodes:
                if e.bl_idname == 'ShaderNodeMath' and e.operation == 'MULTIPLY' and not e.inputs[1].is_linked:
                    st = e.inputs[1].default_value
            return ('thread', col, st)
    for n in nt.nodes:
        if n.bl_idname == 'ShaderNodeAttribute' and n.attribute_name == 'col':
            return ('attr', None, strength)
    for n in nt.nodes:
        if n.bl_idname == 'ShaderNodeRGB':
            return ('const', np.array(n.outputs[0].default_value[:3]), strength)
    for n in nt.nodes:
        if n.bl_idname == 'ShaderNodeEmission':
            return ('const', np.array(n.inputs['Color'].default_value[:3]), strength)
    return ('const', np.array([0.5, 0.5, 0.5]), 1.0)


def grain_material(name, strength, haze=True):
    m = bpy.data.materials.new(name)
    nt = D.nodes(m); N = nt.nodes; Lk = nt.links.new
    at = N.new('ShaderNodeAttribute'); at.attribute_name = 'col'
    src = at.outputs['Color']
    if haze and bpy.data.node_groups.get('A_Haze'):
        hz = N.new('ShaderNodeGroup'); hz.node_tree = bpy.data.node_groups['A_Haze']
        Lk(src, hz.inputs['Color']); src = hz.outputs[0]
        if 'Scale' in hz.inputs:
            hz.inputs['Scale'].default_value = STATE.get('haze_scale', 1.0)
    e = N.new('ShaderNodeEmission'); e.inputs['Strength'].default_value = strength
    Lk(src, e.inputs['Color'])
    o = N.new('ShaderNodeOutputMaterial'); Lk(e.outputs[0], o.inputs['Surface'])
    return m


def convert(cam, rho=RHO, skip=()):
    sc = bpy.context.scene
    obs = [o for o in sc.objects if o.type == 'MESH' and o.visible_get() and not o.hide_render and o.name not in skip]
    total = 0
    for ob in obs:
        if any(m.type == 'NODES' for m in ob.modifiers):
            continue                                   # already grains (motes, lamps, lights)
        mats = [s.material for s in ob.material_slots]
        kind, ccol, st = mat_kind(mats[0] if mats else None)
        if os.environ.get('BDEBUG'):
            print('KIND', ob.name, kind, mats[0].name if mats and mats[0] else None)
        td = tri_data(ob)
        if td is None:
            continue
        V, Nn, T, C, tt = td
        V, Nn, T, C, tt = split_big(V, Nn, T, C, tt, cam)
        P0, P1, P2 = V[T[:, 0]], V[T[:, 1]], V[T[:, 2]]
        cen = (P0 + P1 + P2) / 3
        fn = np.cross(P1 - P0, P2 - P0)
        area = 0.5 * np.linalg.norm(fn, axis=1)
        fn = fn / np.maximum(2 * area[:, None], 1e-12)
        vd = cen - cam.pos
        dist = np.linalg.norm(vd, axis=1)
        vd /= np.maximum(dist[:, None], 1e-9)
        cosf = np.abs(np.sum(fn * vd, 1))
        z = cam.cam(cen)[:, 2]
        u, v, _ = cam.px(cen)
        vis = (z > 0.5) & (u > -200) & (u < D.W + 200) & (v > -200) & (v < D.H + 200)
        if kind not in ('thread',):
            vis &= (np.sum(fn * vd, 1) < 0.05) | (cosf < 0.2)     # front faces (two-sided where grazing)
        pxa = area * (cam.fpx / np.maximum(z, 0.5)) ** 2 * np.maximum(cosf, 0.25)
        want = np.where(vis, pxa * rho, 0.0)
        if kind == 'thread':
            want = np.where(vis, area * (cam.fpx / np.maximum(z, 0.5)) ** 2 * 0.22, 0.0)
        want = np.minimum(want, 4000.0)
        frac = (np.sin(np.arange(len(T)) * 12.9898 + len(T) * 0.37) * 43758.5453) % 1.0
        n = np.floor(want + frac).astype(np.int64)
        tot = int(n.sum())
        if tot == 0:
            ob.hide_render = True
            continue
        tri = np.repeat(np.arange(len(T)), n)
        k = np.arange(tot)
        # hashed barycentrics (a fixed hash, not a lattice: a low-discrepancy lattice drew moire hatching)
        kk = (k + total).astype(np.float64)
        a = (np.sin(kk * 12.9898 + 4.1) * 43758.5453) % 1.0
        b = (np.sin(kk * 78.233 + 1.7) * 24634.6345) % 1.0
        fl = a + b > 1
        a[fl], b[fl] = 1 - a[fl], 1 - b[fl]
        w0 = 1 - a - b
        P = P0[tri] * w0[:, None] + P1[tri] * a[:, None] + P2[tri] * b[:, None]
        zz = cam.cam(P)[:, 2]
        rpx = RPX0 + RPX1 * ((np.sin(k * 3.7 + 1.3) * 43758.5453) % 1.0)
        rad = np.maximum(zz, 0.3) * rpx / cam.fpx
        if kind == 'attr' and C is not None:
            col = C[T[tri, 0]] * w0[:, None] + C[T[tri, 1]] * a[:, None] + C[T[tri, 2]] * b[:, None]
            if STATE.get('rim') and ob.name in STATE['rim']:
                nrm = Nn[T[tri, 0]] * w0[:, None] + Nn[T[tri, 1]] * a[:, None] + Nn[T[tri, 2]] * b[:, None]
                nrm /= np.maximum(np.linalg.norm(nrm, axis=1, keepdims=True), 1e-9)
                col = col + STATE['rim'][ob.name](P, nrm)
        elif kind == 'thread':
            tv = tt[T[tri, 0]] * w0 + tt[T[tri, 1]] * a + tt[T[tri, 2]] * b if tt is not None else np.ones(tot)
            col = (ccol if ccol is not None else np.array([1.0, 0.8, 0.5]))[None] * (np.clip(tv / 0.35, 0, 1) * st / 1.6)[:, None]
            rad = rad * (1.6 + 1.2 * np.clip(tv, 0, 1))
        elif kind == 'water':
            col = STATE['water'](P)
        else:
            col = np.broadcast_to(ccol, (tot, 3)).copy()
        jit = 0.78 + 0.44 * ((np.sin(kk * 39.425 + 0.3) * 17853.1) % 1.0) ** 1.5
        col = col * jit[:, None]
        mat = grain_material('g_' + ob.name, st if kind in ('attr', 'const') else 1.0, haze=(kind not in ('thread', 'water')))
        D.points('G_' + ob.name, P, rad, mat, attrs={'col': col.astype(np.float32)})
        ob.hide_render = True
        total += tot
    return total


# ------------------------------------------------------------------ run A's frame with the render replaced
_render, _save, _log, _bloom = D.render, D.save_blend, D.log, D.bloom
BLOOM_ARGS = {}


def bloom_patch(**kw):
    BLOOM_ARGS.update(kw)


def render_patch(path, twice=False):
    sc = bpy.context.scene
    cam = STATE['cam']()
    t0 = time.time()
    n = convert(cam)
    STATE['grains'] = n
    if STATE.get('extra'):
        STATE['extra']()
    STATE['convert_s'] = round(time.time() - t0, 1)
    if STATE.get('world'):
        STATE['world']()
    kw = dict(BLOOM_ARGS); kw.update(STATE.get('bloom', {}))
    _bloom(**kw)
    out = f'{D.DIR}/renders/B_KF{KF}.png' if pct == '100' else f'/tmp/dirs/B_KF{KF}_{pct}_' + os.environ.get('TAG', 'x') + '.png'
    r = _render(out)
    print('BINFO', dict(grains=n, convert_s=STATE['convert_s'], render=r))
    return r


def log_patch(path, d):
    d2 = {}
    for k_, v in d.items():
        v = dict(v); v['grains'] = STATE.get('grains'); v['convert_s'] = STATE.get('convert_s')
        d2['B' + k_[1:]] = v
    _log(path, d2)


def save_patch(path):
    """the grains (millions of points) are made from the set by convert() at render time: the saved .blend keeps the
    set and its materials (under 90 MB) with the grain recipe noted on the scene"""
    sc = bpy.context.scene
    for ob in list(sc.objects):
        if ob.name.startswith('G_') or ob.name == 'reflect':
            bpy.data.objects.remove(ob, do_unlink=True)
        elif ob.type == 'MESH':
            ob.hide_render = False
    sc['grains_recipe'] = 'b_wrap.convert(): rho %.2f grains/px^2, radius %.1f-%.1f px, made at render time' % (RHO, RPX0, RPX0 + RPX1)
    for me in list(bpy.data.meshes):
        if me.users == 0:
            bpy.data.meshes.remove(me)
    _save(path.replace('/A_KF', '/B_KF'))


D.render, D.save_blend, D.log, D.bloom = render_patch, save_patch, log_patch, bloom_patch

# per-frame settings (the deepened sky, the water as grains, the cloud's rim kept as grain colour)
import a_common as A  # noqa: E402


def cam_from_scene():
    co = bpy.context.scene.camera
    M = np.array(co.matrix_world)
    pos = M[:3, 3]; fwd = -M[:3, 2]
    b = math.degrees(math.atan2(fwd[0], fwd[1])); p = math.degrees(math.asin(max(-1, min(1, fwd[2]))))
    return D.Cam(pos, b, p, co.data.lens)


STATE['cam'] = cam_from_scene


def deep_sky_dusk():
    D.world_gradient([(-5, '#5A3E52'), (0, '#8A5A60'), (4, '#6A4A6A'), (12, '#3E3460'), (30, '#22204A'), (70, '#141432')],
                     az=(282.0, 3.0, '#C98466', 0.7))


def water_dusk(P):
    cam = STATE['cam']()
    z = cam.cam(P)[:, 2]
    f = np.clip((np.log10(np.maximum(z, 1)) - 1.7) / 1.9, 0, 1) ** 1.6
    return (D.lin3('#1A1630')[None] * (1 - f[:, None]) + D.lin3('#A06A62')[None] * f[:, None])


def lamp_reflections():
    """the river's reflections, drawn as grains: under each embankment lamp a vertical streak on the water (the lamp's
    mirror image stretched by the ripples), brightest near the lamp's mirror point"""
    sc = bpy.context.scene
    cam = STATE['cam']()
    lam = sc.objects.get('lamps')
    if lam is None:
        return
    me = lam.data
    Pl = np.empty(len(me.vertices) * 3, np.float32); me.vertices.foreach_get('co', Pl); Pl = Pl.reshape(-1, 3)
    out, cols = [], []
    for i, p in enumerate(Pl):
        for k in range(18):
            q = np.array([p[0], p[1], 0.4 - (p[2] - 0.4) * (0.6 + 1.6 * (k / 17.0))])
            d = q - cam.pos
            t = (0.4 - cam.pos[2]) / d[2]
            if t <= 0:
                continue
            w = cam.pos + d * t
            w[0] += (np.sin(i * 7.1 + k * 3.3) * 0.5) * 0.6
            out.append(w); cols.append(D.lin3('#FFC27A') * (1.6 * (1 - k / 18.0) ** 1.5))
    if out:
        out = np.array(out)
        z = cam.cam(out)[:, 2]
        D.points('reflect', out, z * 1.3 / cam.fpx, grain_material('g_reflect', 2.0), attrs={'col': np.array(cols, np.float32)})


def water_night(P):
    cam = STATE['cam']()
    z = cam.cam(P)[:, 2]
    f = np.clip((np.log10(np.maximum(z, 1)) - 4.0) / 1.5, 0, 1)
    return D.lin3('#0C0E1E')[None] * (1 - f[:, None]) + D.lin3('#5A3E4E')[None] * f[:, None]


def cloud_rim(P, nrm):
    cam = STATE['cam']()
    vd = P - cam.pos; vd /= np.linalg.norm(vd, axis=1, keepdims=True)
    S = A.sun_vec()
    facing = np.clip(1 - np.abs(np.sum(nrm * vd, 1)), 0, 1)
    back = np.clip((vd @ S + 0.2) / 1.2, 0, 1)
    ns = np.clip((nrm @ S + 0.35) / 0.95, 0, 1)
    dm = np.clip((nrm[:, 2] + 0.9) / 0.4, 0, 1)
    return D.lin3('#FFD39A')[None] * (facing ** 2.2 * back * ns * dm * 2.2)[:, None]


if KF == '02':
    STATE['world'] = deep_sky_dusk
    STATE['water'] = water_dusk
    STATE['rim'] = {'cloud': cloud_rim}
    STATE['extra'] = lamp_reflections
    STATE['bloom'] = dict(threshold=0.75, size=7, strength=0.8)
elif KF == '12':
    STATE['world'] = deep_sky_dusk
    STATE['water'] = water_dusk
    STATE['bloom'] = dict(threshold=0.8, size=6, strength=0.6)
else:
    def night_world():
        D.world_gradient([(-8, '#121220'), (-3.0, '#151424'), (-2.4, '#5A3E52'), (-1.6, '#C98A70'), (0.5, '#8E5E6E'), (4, '#43395E'), (12, '#22234A'), (40, '#12142E'), (80, '#0C0E24')],
                         az=(300.0, 2.5, '#E9A070', 0.55))
    STATE['world'] = night_world
    STATE['water'] = water_night

    def lift_lights():
        """grains of land are spheres about 1.3 px across on screen: lift the electric lights above them (2.5 grain
        radii) so the land's own grains do not bury the light"""
        ob = bpy.context.scene.objects.get('lights')
        cam = STATE['cam']()
        me = ob.data
        P = np.empty(len(me.vertices) * 3, np.float32); me.vertices.foreach_get('co', P); P = P.reshape(-1, 3)
        z = np.linalg.norm(P - cam.pos, axis=1)
        P[:, 2] += z * 2.5 * 1.35 / cam.fpx
        me.vertices.foreach_set('co', P.ravel()); me.update()
    STATE['extra'] = lift_lights
    STATE['bloom'] = dict(threshold=0.55, size=7, strength=0.9)

sys.argv = ['a_kf%s.py' % KF, pct, spp]
runpy.run_path(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'a_kf%s.py' % KF), run_name='__main__')
