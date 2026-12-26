"""Shared plain-Python helpers for Unit 1 FIX2 proofs (no Blender).
- Blender-equivalent F-curve evaluation (Bezier with handle correction, linear, constant; constant extrapolation)
- Track To (-Z, up Y, world Z up) rotation, XYZ euler, camera projection 1280x720, 35 mm / 36 mm sensor (AUTO fit)
Method sources: Blender 4.3 source blenkernel/intern/fcurve.cc (fcurve_eval_keyframes, BKE_fcurve_correct_bezpart,
findzero via cubic solve); Track To constraint (manual: Constraints > Tracking > Track To);
camera projection = BKE_camera_params (sensor fit AUTO uses the larger image dimension)."""
import math
import numpy as np


def correct_bezpart(v1, v2, v3, v4):
    """Blender BKE_fcurve_correct_bezpart: clamp handles so x(t) stays monotonic."""
    h1 = [v1[0] - v2[0], v1[1] - v2[1]]
    h2 = [v4[0] - v3[0], v4[1] - v3[1]]
    length = v4[0] - v1[0]
    len1 = abs(h1[0]); len2 = abs(h2[0])
    if len1 + len2 == 0:
        return v2, v3
    if len1 + len2 > length:
        fac = length / (len1 + len2)
        v2 = [v1[0] - fac * h1[0], v1[1] - fac * h1[1]]
        v3 = [v4[0] - fac * h2[0], v4[1] - fac * h2[1]]
    return v2, v3


def _bez(p0, p1, p2, p3, t):
    mt = 1 - t
    return mt * mt * mt * p0 + 3 * mt * mt * t * p1 + 3 * mt * t * t * p2 + t * t * t * p3


def eval_fcurve(keys, f):
    """keys: [[x,y,ipo,hlx,hly,hrx,hry,...]] ipo 0 CONSTANT 1 LINEAR 2 BEZIER (Blender BEZT_IPO_*)."""
    if f <= keys[0][0]:
        return keys[0][1]
    if f >= keys[-1][0]:
        return keys[-1][1]
    lo, hi = 0, len(keys) - 1
    while hi - lo > 1:
        m = (lo + hi) // 2
        if keys[m][0] <= f:
            lo = m
        else:
            hi = m
    a, b = keys[lo], keys[hi]
    if f == a[0]:
        return a[1]
    ipo = a[2]
    if ipo == 0:
        return a[1]
    if ipo == 1:
        return a[1] + (b[1] - a[1]) * (f - a[0]) / (b[0] - a[0])
    v1 = [a[0], a[1]]; v2 = [a[5], a[6]]; v3 = [b[3], b[4]]; v4 = [b[0], b[1]]
    v2, v3 = correct_bezpart(v1, v2, v3, v4)
    lo_t, hi_t = 0.0, 1.0
    for _ in range(60):  # x(t) monotonic after correction -> bisection is exact to float precision
        mid = (lo_t + hi_t) / 2
        if _bez(v1[0], v2[0], v3[0], v4[0], mid) < f:
            lo_t = mid
        else:
            hi_t = mid
    t = (lo_t + hi_t) / 2
    return _bez(v1[1], v2[1], v3[1], v4[1], t)


def hermite_keys(fn, dfn, frames):
    """Bezier keys whose handles sit at 1/3 of each neighbouring interval (x) with slope dfn: x(t) is linear,
    so each segment is the exact cubic Hermite through value + slope at both ends (Blender FREE/ALIGNED handles)."""
    keys = []
    for i, f in enumerate(frames):
        y = fn(f); dy = dfn(f)
        hl = (frames[i] - frames[i - 1]) / 3 if i > 0 else 1.0
        hr = (frames[i + 1] - frames[i]) / 3 if i < len(frames) - 1 else 1.0
        keys.append([f, y, 2, f - hl, y - dy * hl, f + hr, y + dy * hr, 0])
    return keys


def track_matrix(cam, aim):
    fwd = aim - cam; fwd = fwd / np.linalg.norm(fwd); z = -fwd
    up = np.array([0, 0, 1.0]); x = np.cross(up, z); x /= np.linalg.norm(x); y = np.cross(z, x)
    return np.stack([x, y, z], 1)


def euler_xyz_matrix(e):
    cx, sx = math.cos(e[0]), math.sin(e[0]); cy, sy = math.cos(e[1]), math.sin(e[1]); cz, sz = math.cos(e[2]), math.sin(e[2])
    Rx = np.array([[1, 0, 0], [0, cx, -sx], [0, sx, cx]]); Ry = np.array([[cy, 0, sy], [0, 1, 0], [-sy, 0, cy]])
    Rz = np.array([[cz, -sz, 0], [sz, cz, 0], [0, 0, 1]])
    return Rz @ Ry @ Rx


def project(R, cam, pts, W=1280, H=720, lens=35.0, sensor=36.0):
    """Returns pixel coords (N,2) and depth (N,) for world points pts (N,3)."""
    rel = (pts - cam) @ R  # camera space (columns of R are camera axes)
    depth = -rel[:, 2]
    fpx = lens / sensor * max(W, H)
    px = W / 2 + fpx * rel[:, 0] / depth
    py = H / 2 - fpx * rel[:, 1] / depth
    return np.stack([px, py], 1), depth
