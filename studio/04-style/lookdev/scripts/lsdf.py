"""Signed-distance toolkit for the people (numpy): primitives, smooth booleans, grids, marching cubes.
Every primitive takes point arrays X, Y, Z (any broadcastable shapes) in metres and returns a distance array."""
import math
import numpy as np


def smin(a, b, k):
    if k <= 0:
        return np.minimum(a, b)
    h = np.clip(k - np.abs(a - b), 0.0, None) / k
    return np.minimum(a, b) - h * h * k * 0.25


def smax(a, b, k):
    return -smin(-a, -b, k)


def sphere(X, Y, Z, c, r):
    return np.sqrt((X - c[0]) ** 2 + (Y - c[1]) ** 2 + (Z - c[2]) ** 2) - r


def ellipsoid(X, Y, Z, c, r, R=None):
    """approximate SDF of an ellipsoid with radii r=(rx,ry,rz), optional rotation R (3x3, local->world)"""
    dx, dy, dz = X - c[0], Y - c[1], Z - c[2]
    if R is not None:
        R = np.asarray(R)
        lx = dx * R[0, 0] + dy * R[1, 0] + dz * R[2, 0]
        ly = dx * R[0, 1] + dy * R[1, 1] + dz * R[2, 1]
        lz = dx * R[0, 2] + dy * R[1, 2] + dz * R[2, 2]
        dx, dy, dz = lx, ly, lz
    k0 = np.sqrt((dx / r[0]) ** 2 + (dy / r[1]) ** 2 + (dz / r[2]) ** 2)
    k1 = np.sqrt((dx / r[0] ** 2) ** 2 + (dy / r[1] ** 2) ** 2 + (dz / r[2] ** 2) ** 2)
    return k0 * (k0 - 1.0) / np.maximum(k1, 1e-9)


def capsule(X, Y, Z, a, b, ra, rb=None):
    """round cone from a (radius ra) to b (radius rb)"""
    rb = ra if rb is None else rb
    a = np.asarray(a, float); b = np.asarray(b, float)
    ba = b - a
    L2 = float(ba @ ba)
    px, py, pz = X - a[0], Y - a[1], Z - a[2]
    t = np.clip((px * ba[0] + py * ba[1] + pz * ba[2]) / max(L2, 1e-12), 0.0, 1.0)
    dx, dy, dz = px - ba[0] * t, py - ba[1] * t, pz - ba[2] * t
    return np.sqrt(dx * dx + dy * dy + dz * dz) - (ra + (rb - ra) * t)


def capsule_t(X, Y, Z, a, b):
    """parameter along a segment and the distance to its axis (for folds)"""
    a = np.asarray(a, float); b = np.asarray(b, float)
    ba = b - a
    L2 = float(ba @ ba)
    px, py, pz = X - a[0], Y - a[1], Z - a[2]
    t = (px * ba[0] + py * ba[1] + pz * ba[2]) / max(L2, 1e-12)
    tc = np.clip(t, 0.0, 1.0)
    dx, dy, dz = px - ba[0] * tc, py - ba[1] * tc, pz - ba[2] * tc
    return t, (dx, dy, dz)


def chain(X, Y, Z, pts, radii, k=0.0):
    d = None
    for i in range(len(pts) - 1):
        di = capsule(X, Y, Z, pts[i], pts[i + 1], radii[i], radii[i + 1])
        d = di if d is None else smin(d, di, k)
    return d


def rbox(X, Y, Z, c, half, r, R=None):
    """rounded box (half extents, corner radius r), optional rotation R local->world"""
    dx, dy, dz = X - c[0], Y - c[1], Z - c[2]
    if R is not None:
        R = np.asarray(R)
        lx = dx * R[0, 0] + dy * R[1, 0] + dz * R[2, 0]
        ly = dx * R[0, 1] + dy * R[1, 1] + dz * R[2, 1]
        lz = dx * R[0, 2] + dy * R[1, 2] + dz * R[2, 2]
        dx, dy, dz = lx, ly, lz
    qx = np.abs(dx) - (half[0] - r); qy = np.abs(dy) - (half[1] - r); qz = np.abs(dz) - (half[2] - r)
    out = np.sqrt(np.maximum(qx, 0) ** 2 + np.maximum(qy, 0) ** 2 + np.maximum(qz, 0) ** 2)
    ins = np.minimum(np.maximum(qx, np.maximum(qy, qz)), 0.0)
    return out + ins - r


def torus(X, Y, Z, c, R_, r, Rm=None):
    """torus in the local xy plane (axis local z), rotation Rm local->world"""
    dx, dy, dz = X - c[0], Y - c[1], Z - c[2]
    if Rm is not None:
        Rm = np.asarray(Rm)
        lx = dx * Rm[0, 0] + dy * Rm[1, 0] + dz * Rm[2, 0]
        ly = dx * Rm[0, 1] + dy * Rm[1, 1] + dz * Rm[2, 1]
        lz = dx * Rm[0, 2] + dy * Rm[1, 2] + dz * Rm[2, 2]
        dx, dy, dz = lx, ly, lz
    q = np.sqrt(dx * dx + dy * dy) - R_
    return np.sqrt(q * q + dz * dz) - r


def plane(X, Y, Z, p, n):
    """signed distance to a plane through p with normal n (positive on the normal's side)"""
    n = np.asarray(n, float); n = n / np.linalg.norm(n)
    return (X - p[0]) * n[0] + (Y - p[1]) * n[1] + (Z - p[2]) * n[2]


def rot(axis, deg):
    a = np.asarray(axis, float); a = a / np.linalg.norm(a)
    t = math.radians(deg)
    c, s = math.cos(t), math.sin(t)
    x, y, z = a
    return np.array([[c + x * x * (1 - c), x * y * (1 - c) - z * s, x * z * (1 - c) + y * s],
                     [y * x * (1 - c) + z * s, c + y * y * (1 - c), y * z * (1 - c) - x * s],
                     [z * x * (1 - c) - y * s, z * y * (1 - c) + x * s, c + z * z * (1 - c)]])


def euler(yaw=0.0, pitch=0.0, roll=0.0):
    """yaw about z, then pitch about x (positive = nose down... we use: positive pitch tips forward/down), roll about y"""
    return rot((0, 0, 1), yaw) @ rot((1, 0, 0), -pitch) @ rot((0, 1, 0), roll)


class Grid:
    def __init__(self, lo, hi, vox):
        self.lo = np.asarray(lo, float); self.hi = np.asarray(hi, float); self.vox = vox
        self.xs = np.arange(self.lo[0], self.hi[0] + vox, vox, dtype=np.float32)
        self.ys = np.arange(self.lo[1], self.hi[1] + vox, vox, dtype=np.float32)
        self.zs = np.arange(self.lo[2], self.hi[2] + vox, vox, dtype=np.float32)
        self.X = self.xs[:, None, None]; self.Y = self.ys[None, :, None]; self.Z = self.zs[None, None, :]

    def full(self, a):
        return np.broadcast_to(a, (len(self.xs), len(self.ys), len(self.zs))).astype(np.float32)


def mesh_from(grid, F, level=0.0):
    from skimage.measure import marching_cubes
    F = np.asarray(F, np.float32)
    F = np.pad(F, 1, constant_values=1.0)
    if F.min() > level:
        return np.zeros((0, 3), np.float32), np.zeros((0, 3), np.int32)
    V, T, Nm, _ = marching_cubes(F, level=level, spacing=(grid.vox,) * 3)
    V = V - grid.vox + grid.lo[None, :]
    a, b, c = V[T[:, 0]], V[T[:, 1]], V[T[:, 2]]
    fn = np.cross(b - a, c - a)
    if (fn * Nm[T[:, 0]]).sum() > 0:
        T = T[:, ::-1]
    return V.astype(np.float32), np.ascontiguousarray(T.astype(np.int32))


def bbox_union(*bbs, pad=0.02):
    lo = np.min([b[0] for b in bbs], axis=0) - pad
    hi = np.max([b[1] for b in bbs], axis=0) + pad
    return lo, hi
