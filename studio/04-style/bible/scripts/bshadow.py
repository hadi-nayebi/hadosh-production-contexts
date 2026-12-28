"""Baked key shadows for the painted render rule.

The stage never moves and each act's key direction is fixed, so the key's cast shadows are computed once per asset
and act, not per frame: for every vertex, rays toward the key over its angular size (the afterglow is broad: 10 deg),
a fixed Fibonacci set of directions (deterministic), the fraction that escapes = 'keyvis' (a point attribute).
The painted shader multiplies its key term by it, so cast shadows cost nothing at render time and their edges are
soft and painterly (interpolated over the mesh, about 1 m on facades).
Characters are baked with the stage in stills; in shots they are re-baked per frame (a few thousand vertices).
"""
import math
import numpy as np
import bpy
from mathutils import Vector


def cone_dirs(d, angle_deg, n):
    d = np.asarray(d, float); d /= np.linalg.norm(d)
    h = np.array([0, 0, 1.0]) if abs(d[2]) < 0.9 else np.array([1.0, 0, 0])
    u = np.cross(d, h); u /= np.linalg.norm(u)
    v = np.cross(d, u)
    out = []
    ga = math.pi*(3-math.sqrt(5))
    r0 = math.tan(math.radians(angle_deg/2))
    for i in range(n):
        r = r0*math.sqrt((i+0.5)/n)
        a = i*ga
        q = d + u*r*math.cos(a) + v*r*math.sin(a)
        out.append(q/np.linalg.norm(q))
    return out


def subdivide_long(ob, max_len=1.0):
    """split long edges of large flat faces (ground, pavements) so the baked shadow has resolution"""
    import bmesh
    bm = bmesh.new()
    bm.from_mesh(ob.data)
    for _ in range(8):
        long_e = [e for e in bm.edges if e.calc_length() > max_len]
        if not long_e:
            break
        bmesh.ops.subdivide_edges(bm, edges=long_e, cuts=1, use_grid_fill=True)
    bm.to_mesh(ob.data)
    bm.free()


def bake_keyvis(key_dir, angle_deg=10.0, n=9, exclude=(), only=None, max_dist=400.0):
    sc = bpy.context.scene
    dg = bpy.context.evaluated_depsgraph_get()
    dirs = cone_dirs(key_dir, angle_deg, n)
    total = 0
    for ob in list(sc.objects):
        if ob.type != 'MESH' or ob.name in exclude:
            continue
        me = ob.data
        if 'keyvis' in me.attributes:
            me.attributes.remove(me.attributes['keyvis'])
        at = me.attributes.new('keyvis', 'FLOAT', 'POINT')
        nv = len(me.vertices)
        if only is not None and not only(ob):
            at.data.foreach_set('value', np.ones(nv, np.float32))
            continue
        mw = ob.matrix_world
        nm = mw.to_3x3().inverted().transposed()
        co = np.empty(nv*3); me.vertices.foreach_get('co', co); co = co.reshape(-1, 3)
        no = np.empty(nv*3); me.vertices.foreach_get('normal', no); no = no.reshape(-1, 3)
        vis = np.ones(nv, np.float32)
        for i in range(nv):
            p = mw @ Vector(co[i])
            nn = (nm @ Vector(no[i])).normalized()
            o = p + nn*0.03
            hit = 0
            for d in dirs:
                dv = Vector(d)
                if nn.dot(dv) < -0.2:
                    hit += 1
                    continue
                r = sc.ray_cast(dg, o + dv*0.02, dv, distance=max_dist)
                if r[0]:
                    hit += 1
            vis[i] = 1.0 - hit/len(dirs)
        at.data.foreach_set('value', vis)
        total += nv
    return total


def hemi_dirs(n):
    """cosine-weighted hemisphere around +z (Fibonacci, deterministic)"""
    out = []
    ga = math.pi*(3-math.sqrt(5))
    for i in range(n):
        r = math.sqrt((i+0.5)/n)
        a = i*ga
        out.append((r*math.cos(a), r*math.sin(a), math.sqrt(max(0.0, 1-r*r))))
    return out


def bake_aovis(dist=1.4, n=12, exclude=(), only=None):
    """contact occlusion baked per vertex ('aovis', 1 = open): the fraction of cosine-weighted rays within 'dist'
    that escape. Replaces the per-sample AO node on the static stage."""
    sc = bpy.context.scene
    dg = bpy.context.evaluated_depsgraph_get()
    H = hemi_dirs(n)
    total = 0
    for ob in list(sc.objects):
        if ob.type != 'MESH' or ob.name in exclude:
            continue
        me = ob.data
        if 'aovis' in me.attributes:
            me.attributes.remove(me.attributes['aovis'])
        at = me.attributes.new('aovis', 'FLOAT', 'POINT')
        nv = len(me.vertices)
        if only is not None and not only(ob):
            at.data.foreach_set('value', np.ones(nv, np.float32))
            continue
        mw = ob.matrix_world
        nm = mw.to_3x3().inverted().transposed()
        co = np.empty(nv*3); me.vertices.foreach_get('co', co); co = co.reshape(-1, 3)
        no = np.empty(nv*3); me.vertices.foreach_get('normal', no); no = no.reshape(-1, 3)
        vis = np.ones(nv, np.float32)
        for i in range(nv):
            p = mw @ Vector(co[i])
            z = (nm @ Vector(no[i])).normalized()
            hh = Vector((0, 0, 1)) if abs(z.z) < 0.9 else Vector((1, 0, 0))
            x = z.cross(hh).normalized(); y = z.cross(x)
            o = p + z*0.02
            hit = 0
            for (a, b_, c) in H:
                dv = x*a + y*b_ + z*c
                if sc.ray_cast(dg, o, dv, distance=dist)[0]:
                    hit += 1
            vis[i] = 1.0 - hit/n
        at.data.foreach_set('value', vis)
        total += nv
    return total
