"""Pre-lit shading for people and props (the render rule: light computed once per vertex, emission at render).

Per vertex: albedo x (ambient x AO + sum over the motivated lamps of colour x power / d^2 x wrap-lambert x
visibility) + a warm terminator on skin (light scattered under the skin) + a painted rim from the rim lamp's side +
a hair sheen band. Visibility and AO by ray casts against everything in the set (mathutils BVH), soft by a fixed
stratified disc of samples per lamp (no random generator). The material is emission of the vertex colour, hazed.
Meshes are dense (1.2-4 mm voxels), so per-vertex light is smooth at film scale."""
import math
import numpy as np
import bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree

import lscene as S

PARTS = []


def lin3(h):
    c = S.D.lin(h)
    return np.array(c[:3], np.float32)


def add_part(name, V, T, albedo, kind='cloth', mat=None, xform=None, smooth=True, coll=None, uv=None, image=None, cell=None):
    V = np.asarray(V, np.float32)
    if xform is not None:
        o, R = xform
        V = (V @ np.asarray(R, np.float32).T + np.asarray(o, np.float32)).astype(np.float32)
    me = bpy.data.meshes.new(name)
    me.vertices.add(len(V)); me.vertices.foreach_set('co', V.ravel())
    me.loops.add(T.size); me.loops.foreach_set('vertex_index', np.asarray(T, np.int32).ravel())
    me.polygons.add(len(T)); me.polygons.foreach_set('loop_start', np.arange(0, T.size, 3, dtype=np.int32))
    me.update()
    if smooth:
        me.polygons.foreach_set('use_smooth', np.ones(len(T), bool))
        me.update()
    ob = bpy.data.objects.new(name, me)
    (coll or bpy.context.scene.collection).objects.link(ob)
    alb = np.asarray(albedo, np.float32)
    if alb.ndim == 1:
        alb = np.broadcast_to(alb, (len(V), 3)).copy()
    if uv is not None:
        ul = me.uv_layers.new(name='UVMap')
        loops = np.asarray(T, np.int32).ravel()
        ul.data.foreach_set('uv', np.asarray(uv, np.float32)[loops].ravel())
    d = dict(ob=ob, alb=alb, kind=kind, name=name, image=image)
    if cell is not None:
        d['cell'] = cell
    PARTS.append(d)
    return ob


def _normals(me):
    n = np.empty(len(me.vertices) * 3, np.float32)
    me.vertex_normals.foreach_get('vector', n)
    return n.reshape(-1, 3)


def _co(me):
    v = np.empty(len(me.vertices) * 3, np.float32)
    me.vertices.foreach_get('co', v)
    return v.reshape(-1, 3)


def build_bvh(extra=(), skip_kinds=()):
    Vs, Ts, off = [], [], 0
    obs = [p['ob'] for p in PARTS if p['kind'] not in skip_kinds] + list(extra)
    for ob in obs:
        me = ob.data
        M = np.array(ob.matrix_world, np.float32)
        V = _co(me) @ M[:3, :3].T + M[:3, 3]
        me.calc_loop_triangles()
        T = np.empty(len(me.loop_triangles) * 3, np.int32)
        me.loop_triangles.foreach_get('vertices', T)
        Vs.append(V); Ts.append(T.reshape(-1, 3) + off)
        off += len(V)
    V = np.concatenate(Vs); T = np.concatenate(Ts)
    return BVHTree.FromPolygons(V.tolist(), T.tolist(), all_triangles=True, epsilon=0.0)


def disc_samples(n):
    ga = math.pi * (3 - math.sqrt(5))
    return [(math.sqrt((i + 0.5) / n) * math.cos(i * ga), math.sqrt((i + 0.5) / n) * math.sin(i * ga)) for i in range(n)]


HEMI = None


def hemi_dirs(n=10):
    out = []
    ga = math.pi * (3 - math.sqrt(5))
    for i in range(n):
        u = (i + 0.5) / n
        r = math.sqrt(u); th = i * ga
        out.append((r * math.cos(th), r * math.sin(th), math.sqrt(max(0.0, 1 - u))))
    return np.array(out)


def light(lamps, cam_pos, amb=('#6A5E7E', 0.55), ao_dist=0.10, ao_n=12, vis_n=5, rim=None, sheen=None, haze=20.0,
          extra_occluders=(), skip_vis=False, stride=1, cell=0.004):
    """compute and assign the pre-lit colour on every registered part"""
    # v2: light sources never occlude light: bulbs, glowing shades and screens are left out of the ray-cast scene
    # (v1 bug: each lamp's position sat inside its own bulb sphere, so every visibility ray toward a floor or desk lamp
    # hit the bulb first and the lamp lit nothing but through wrap: dim rooms; the desk lamp's shade also cut a hard
    # band across her eyes)
    bvh_all = build_bvh(extra_occluders, skip_kinds=('glow', 'screen', 'lamp'))
    # v2 painted rule: hair never shadows the face or eyes (a fringe's cast shadow read as a dark visor across her
    # eyes; the concept faces are lit evenly under the fringe); skin and eyes are traced against a scene without hair
    bvh_nohair = build_bvh(extra_occluders, skip_kinds=('hair', 'glow', 'screen', 'lamp'))
    amb_c = lin3(amb[0]) * amb[1]
    H = hemi_dirs(ao_n)
    for p in PARTS:
        ob = p['ob']; me = ob.data
        M = np.array(ob.matrix_world, np.float32)
        P = _co(me) @ M[:3, :3].T + M[:3, 3]
        N = _normals(me) @ M[:3, :3].T
        N /= np.maximum(np.linalg.norm(N, axis=1, keepdims=True), 1e-9)
        if p.get('twosided'):
            # thin quads (walls, floors, pages, boards) are lit on the side the camera sees
            Vc = np.asarray(cam_pos, np.float32)[None, :] - P
            N = np.where(((N * Vc).sum(1) < 0)[:, None], -N, N)
        nv = len(P)
        kind = p['kind']
        bvh = bvh_nohair if kind in ('skin', 'eye_white') else bvh_all
        emissive = kind in ('screen', 'glow', 'lamp')
        if emissive:
            col = p['alb']
            _assign(ob, col, haze, emissive=True)
            continue
        # light is computed on one vertex per `cell` (then spread by inverse-distance over 6 neighbours: smooth)
        idx = _cells(P, p.get('cell', cell))
        # AO
        ao = np.ones(nv, np.float32)
        if ao_n and not skip_vis:
            # tangent frames
            for vi in idx:
                n = N[vi]
                t1 = np.cross(n, (0.0, 0.0, 1.0) if abs(n[2]) < 0.9 else (1.0, 0.0, 0.0)); t1 /= np.linalg.norm(t1)
                t2 = np.cross(n, t1)
                o = Vector(P[vi] + n * 0.0025)
                hit = 0.0
                rotk = (vi * 0.618) % 1.0 * 2 * math.pi
                c, s = math.cos(rotk), math.sin(rotk)
                for (hx, hy, hz) in H:
                    dx, dy = hx * c - hy * s, hx * s + hy * c
                    d = t1 * dx + t2 * dy + n * hz
                    r = bvh.ray_cast(o, Vector(d), ao_dist)
                    if r[0] is not None:
                        hit += 1.0 - r[3] / ao_dist
                ao[vi] = 1.0 - hit / len(H)
            ao = _fill(ao, idx, P)
        tot = amb_c[None, :] * (0.55 + 0.45 * ao[:, None])
        warm = np.zeros((nv, 3), np.float32)
        for L in lamps:
            lc = lin3(L['col']) * L['power']
            if L.get('kind', 'point') == 'dir':
                Ld = np.asarray(L['dir'], np.float32); Ld /= np.linalg.norm(Ld)
                Lv = np.broadcast_to(Ld, P.shape)
                fall = np.ones(nv, np.float32)
                dist = np.full(nv, 50.0, np.float32)
            else:
                D_ = np.asarray(L['pos'], np.float32)[None, :] - P
                dist = np.linalg.norm(D_, axis=1)
                Lv = D_ / np.maximum(dist[:, None], 1e-6)
                fall = 1.0 / np.maximum(dist * dist, L.get('near', 0.25) ** 2)
            ndl = (N * Lv).sum(1)
            w = L.get('wrap', 0.35) * (0.2 if kind == 'prop' else 1.0)
            wl = np.clip((ndl + w) / (1 + w), 0, 1)
            lam = np.clip(ndl, 0, 1)
            vis = np.ones(nv, np.float32)
            if not skip_vis and L.get('shadow', True):
                samples = disc_samples(vis_n)
                rad = L.get('radius', 0.1)
                for vi in idx:
                    if wl[vi] <= 0.0:
                        vis[vi] = 0.0
                        continue
                    o = P[vi] + N[vi] * 0.003
                    if L.get('kind', 'point') == 'dir':
                        tgt0 = o + Lv[vi] * 30.0
                    else:
                        tgt0 = np.asarray(L['pos'], np.float32)
                    ax = tgt0 - o; dl = np.linalg.norm(ax); ax /= max(dl, 1e-9)
                    u1 = np.cross(ax, (0.0, 0.0, 1.0) if abs(ax[2]) < 0.9 else (1.0, 0.0, 0.0)); u1 /= np.linalg.norm(u1)
                    u2 = np.cross(ax, u1)
                    acc = 0.0
                    for (sx, sy) in samples:
                        t = tgt0 + (u1 * sx + u2 * sy) * rad
                        dv = t - o; dd = np.linalg.norm(dv)
                        r = bvh.ray_cast(Vector(o), Vector(dv / dd), dd - 0.01)
                        if r[0] is None:
                            acc += 1.0
                    vis[vi] = acc / len(samples)
                vis = _fill(vis, idx, P)
            contrib = lc[None, :] * (wl * fall * vis)[:, None]
            tot += contrib
            if kind == 'skin':
                warm += lc[None, :] * ((wl - lam) * fall * vis)[:, None]
        col = p['alb'] * tot
        if kind == 'skin':
            col += p['alb'] * warm * lin3('#FF8E6E')[None, :] * 0.55
        V = np.asarray(cam_pos, np.float32)[None, :] - P
        V /= np.maximum(np.linalg.norm(V, axis=1, keepdims=True), 1e-9)
        ndv = np.clip((N * V).sum(1), 0, 1)
        if rim is not None:
            rd = np.asarray(rim['dir'], np.float32); rd /= np.linalg.norm(rd)
            rr = np.clip((N * rd[None, :]).sum(1) + 0.25, 0, 1) * (1.0 - ndv) ** 3
            col += lin3(rim['col'])[None, :] * (rim['k'] * rr)[:, None] * (0.4 + 0.6 * p['alb'].mean(1, keepdims=True) / 0.5)
        if kind == 'hair' and sheen is not None:
            # a soft anisotropic-looking band: where the half vector is close to the normal
            Ld = np.asarray(sheen['dir'], np.float32); Ld /= np.linalg.norm(Ld)
            Hh = Ld[None, :] + V; Hh /= np.maximum(np.linalg.norm(Hh, axis=1, keepdims=True), 1e-9)
            nh = np.clip((N * Hh).sum(1), 0, 1)
            col += lin3(sheen['col'])[None, :] * (sheen['k'] * nh ** 18)[:, None]
        if kind == 'eye_white':
            col = np.maximum(col, p['alb'] * 0.18)
        p['col'] = col
        _assign(ob, col, haze, image=p.get('image'))


def _cells(P, cell):
    k = np.floor(P / cell).astype(np.int64)
    key = (k[:, 0] * 73856093) ^ (k[:, 1] * 19349663) ^ (k[:, 2] * 83492791)
    _, idx = np.unique(key, return_index=True)
    return np.sort(idx)


def _fill(vals, idx, P):
    """spread the cell samples to every vertex (inverse distance over 6 neighbours)"""
    from scipy.spatial import cKDTree
    tr = cKDTree(P[idx])
    d, j = tr.query(P, k=min(6, len(idx)))
    w = 1.0 / np.maximum(d, 1e-5)
    return ((vals[idx][j] * w).sum(1) / w.sum(1)).astype(np.float32)


_MATS = {}


def _assign(ob, col, haze, emissive=False, image=None):
    me = ob.data
    a = me.color_attributes.new('col', 'FLOAT_COLOR', 'POINT')
    c4 = np.concatenate([np.asarray(col, np.float32), np.ones((len(col), 1), np.float32)], 1)
    a.data.foreach_set('color', c4.ravel())
    if image is not None:
        m = bpy.data.materials.new('prelit_tex_' + ob.name); m.use_nodes = True
        nt = m.node_tree; N = nt.nodes; N.clear()
        at = N.new('ShaderNodeAttribute'); at.attribute_name = 'col'; at.attribute_type = 'GEOMETRY'
        it = N.new('ShaderNodeTexImage'); it.image = bpy.data.images.load(image) if isinstance(image, str) else image
        it.interpolation = 'Cubic'
        mu = N.new('ShaderNodeMix'); mu.data_type = 'RGBA'; mu.blend_type = 'MULTIPLY'; mu.inputs[0].default_value = 1.0
        nt.links.new(at.outputs['Color'], mu.inputs[6])
        # the back of a printed sheet is plain paper (never mirrored print)
        bf = N.new('ShaderNodeNewGeometry')
        pm = N.new('ShaderNodeMix'); pm.data_type = 'RGBA'
        nt.links.new(bf.outputs['Backfacing'], pm.inputs[0]); nt.links.new(it.outputs['Color'], pm.inputs[6])
        pm.inputs[7].default_value = (0.86, 0.82, 0.76, 1.0)
        nt.links.new(pm.outputs[2], mu.inputs[7])
        em = N.new('ShaderNodeEmission')
        nt.links.new(mu.outputs[2], em.inputs['Color'])
        o = N.new('ShaderNodeOutputMaterial'); nt.links.new(em.outputs[0], o.inputs['Surface'])
        me.materials.clear(); me.materials.append(m)
        return
    key = (haze, emissive)
    m = _MATS.get(key)
    if m is None:
        m = bpy.data.materials.new('prelit_%s_%s' % (haze, emissive)); m.use_nodes = True
        nt = m.node_tree; N = nt.nodes; N.clear()
        at = N.new('ShaderNodeAttribute'); at.attribute_name = 'col'; at.attribute_type = 'GEOMETRY'
        em = N.new('ShaderNodeEmission')
        if haze:
            hz = N.new('ShaderNodeGroup'); hz.node_tree = S.A.haze_group(); hz.inputs['Scale'].default_value = haze
            nt.links.new(at.outputs['Color'], hz.inputs['Color']); nt.links.new(hz.outputs['Color'], em.inputs['Color'])
        else:
            nt.links.new(at.outputs['Color'], em.inputs['Color'])
        o = N.new('ShaderNodeOutputMaterial'); nt.links.new(em.outputs[0], o.inputs['Surface'])
        _MATS[key] = m
    me.materials.clear(); me.materials.append(m)
