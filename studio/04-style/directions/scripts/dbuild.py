"""Visual directions: shared builders on top of dlayout (Blender side). Each direction colours/shades the results its
own way; the geometry is the same, so the comparison is about the look, not the layout."""
import math
import numpy as np
import bpy
import dlib as D
import dlayout as L


def frustum_keep(cam, P, margin=0.25, maxd=1e9):
    u, v, z = cam.px(P)
    return (z > 1.0) & (u > -margin * D.W) & (u < (1 + margin) * D.W) & (v > -margin * D.H) & (v < (1 + margin) * D.H) & (z < maxd)


def city_arrays(B):
    """all buildings -> V (n,3), F (list of lists), kind (str per face), bid (per face)"""
    V, F, K, I = [], [], [], []
    for i, b in enumerate(B):
        v, f, k = L.building_mesh(b)
        o = len(V)
        V.extend(v)
        F.extend([[o + j for j in ff] for ff in f])
        K.extend(k)
        I.extend([i] * len(f))
    return np.array(V, np.float32), F, np.array(K), np.array(I)


def face_normals(V, F):
    N = np.zeros((len(F), 3), np.float32)
    C = np.zeros((len(F), 3), np.float32)
    for j, f in enumerate(F):
        p = V[f]
        n = np.cross(p[1] - p[0], p[2] - p[0])
        N[j] = n / max(np.linalg.norm(n), 1e-9)
        C[j] = p.mean(0)
    return N, C


def tri_faces(F):
    """fan-triangulate mixed polygons -> (m,3) and the source face index"""
    T, S = [], []
    for j, f in enumerate(F):
        for k in range(1, len(f) - 1):
            T.append((f[0], f[k], f[k + 1])); S.append(j)
    return np.array(T, np.int64), np.array(S)


def cloud_obj(name, heads, base, voxel=10.0, fillet=0, mat=None, c=None):
    ob = D.sdf_union(name, heads[:, :4], voxel, fillet=fillet, zcut=base, mat=mat, c=c)
    return ob


def figure_obj(name, spheres, voxel=0.006, mat=None, c=None, fillet=2):
    return D.sdf_union(name, spheres, voxel, fillet=fillet, mat=mat, c=c)


def box(name, centre, size, rotz=0.0, mat=None, c=None):
    cx, cy, cz = centre
    sx, sy, sz = np.asarray(size) / 2
    V = np.array([[-sx, -sy, -sz], [sx, -sy, -sz], [sx, sy, -sz], [-sx, sy, -sz], [-sx, -sy, sz], [sx, -sy, sz], [sx, sy, sz], [-sx, sy, sz]])
    a = math.radians(rotz)
    R = np.array([[math.cos(a), -math.sin(a), 0], [math.sin(a), math.cos(a), 0], [0, 0, 1]])
    V = V @ R.T + np.array([cx, cy, cz])
    F = [[0, 3, 2, 1], [4, 5, 6, 7], [0, 1, 5, 4], [1, 2, 6, 5], [2, 3, 7, 6], [3, 0, 4, 7]]
    return D.mesh(name, V, F, mat=mat, c=c)


def bezier(P0, P1, P2, P3, n):
    t = np.linspace(0, 1, n)[:, None]
    return ((1 - t) ** 3) * P0 + 3 * ((1 - t) ** 2) * t * P1 + 3 * (1 - t) * t * t * P2 + t ** 3 * P3


def tube(name, pts, radius, mat, seg=8, c=None):
    """a round tube along a polyline (radius scalar or per point)"""
    pts = np.asarray(pts, float)
    n = len(pts)
    R = np.broadcast_to(np.asarray(radius, float), (n,))
    T = np.gradient(pts, axis=0)
    T /= np.maximum(np.linalg.norm(T, axis=1, keepdims=True), 1e-9)
    up = np.array([0, 0, 1.0])
    V, F = [], []
    for i in range(n):
        a = np.cross(T[i], up)
        if np.linalg.norm(a) < 1e-6:
            a = np.cross(T[i], np.array([1.0, 0, 0]))
        a /= np.linalg.norm(a)
        b = np.cross(T[i], a)
        for k in range(seg):
            th = 2 * math.pi * k / seg
            V.append(pts[i] + R[i] * (math.cos(th) * a + math.sin(th) * b))
    for i in range(n - 1):
        for k in range(seg):
            k2 = (k + 1) % seg
            F.append([i * seg + k, i * seg + k2, (i + 1) * seg + k2, (i + 1) * seg + k])
    ob = D.mesh(name, np.array(V), F, mat=mat, c=c, smooth=True)
    return ob


def text_aligned(name, body, cam, loc, em_px, mat, fkey='lora', c=None, tilt=0.0):
    """must-read text facing the camera (no foreshortening), em set in px from the camera geometry"""
    em_m = D.em_for(cam, loc, em_px)
    u = cam.right.copy(); v = cam.up.copy()
    if tilt:
        a = math.radians(tilt)
        u, v = u * math.cos(a) + v * math.sin(a), -u * math.sin(a) + v * math.cos(a)
    ob = D.text(name, body, em_m, loc, u, v, mat, fkey=fkey, c=c)
    return ob, em_m


def text_bbox(cam, ob):
    """the text object's projected glyph box (px, 1920x1080): from its evaluated curve -> mesh"""
    dg = bpy.context.evaluated_depsgraph_get()
    ev = ob.evaluated_get(dg)
    me = ev.to_mesh()
    P = np.array([ob.matrix_world @ v.co for v in me.vertices])
    ev.to_mesh_clear()
    u, v, z = cam.px(P)
    return [int(u.min()), int(v.min()), int(u.max()) + 1, int(v.max()) + 1]


def lathe(name, prof, cx, cy, seg=24, mat=None, c=None, z0=0.0):
    """a solid of revolution from profile [(r, z)...] bottom to top, closed at the top"""
    V, F = [], []
    n = len(prof)
    for (r, z) in prof:
        for k in range(seg):
            a = 2 * math.pi * k / seg
            V.append((cx + r * math.cos(a), cy + r * math.sin(a), z0 + z))
    for i in range(n - 1):
        for k in range(seg):
            k2 = (k + 1) % seg
            F.append([i * seg + k, i * seg + k2, (i + 1) * seg + k2, (i + 1) * seg + k])
    V.append((cx, cy, z0 + prof[-1][1]))
    for k in range(seg):
        F.append([(n - 1) * seg + k, (n - 1) * seg + (k + 1) % seg, len(V) - 1])
    return D.mesh(name, np.array(V), F, mat=mat, c=c, smooth=True)


def landmark_objs(mat_body, mat_roof, c=None):
    """the old town's church (nave, tower, spire) and the mid city's market hall dome"""
    import dlayout as L
    sx, sy = L.G.SPIRE
    box(name='nave', centre=(sx + 22, sy, 9), size=(40, 14, 18), mat=mat_body, c=c)
    box(name='ctower', centre=(sx, sy, 17), size=(9, 9, 34), mat=mat_body, c=c)
    lathe('spire', [(6.4, 0), (0.3, 36)], sx, sy, seg=8, mat=mat_roof, c=c, z0=34)
    dx, dy = L.G.DOME
    box(name='hall', centre=(dx, dy, 10), size=(46, 46, 20), mat=mat_body, c=c)
    prof = [(16, 0), (16, 8)] + [(16 * math.cos(t), 8 + 15 * math.sin(t)) for t in np.linspace(0.1, math.pi / 2 - 0.12, 7)]
    lathe('dome', prof, dx, dy, seg=28, mat=mat_roof, c=c, z0=20)
    lathe('lantern', [(2.4, 0), (2.4, 4), (0.2, 8)], dx, dy, seg=10, mat=mat_body, c=c, z0=43)
