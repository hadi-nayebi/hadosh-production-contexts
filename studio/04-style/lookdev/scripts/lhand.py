"""Hands that can hold things: a soft palm, four fingers of three phalanges and an opposable thumb, built as one
smooth signed-distance shape (1.2 mm voxels) and posed per grip.

Hand frame (a right hand; the left is mirrored in x): origin at the wrist joint, +y toward the fingers, +z the back
of the hand, the thumb on -x. Sizes are a stylised adult hand, a little large and soft (the look's 'large hands'):
palm 80 x 84 mm, fingers 9-10 mm round, so a grip reads at 120-200 px faces (hands then 40-70 px long).
A grip = per finger (spread, MCP, PIP, DIP flexion, deg) and a thumb (abduct, oppose, flex1, flex2).
"""
import math
import numpy as np
import lsdf as SD

# finger bases (x, y, z) in the hand frame, lengths of the three phalanges, radii at base and tip
FINGERS = {
    'index': ((-0.026, 0.083, 0.001), (0.031, 0.022, 0.019), 0.0094, 0.0082),
    'middle': ((-0.009, 0.087, 0.002), (0.034, 0.024, 0.020), 0.0097, 0.0084),
    'ring': ((0.008, 0.084, 0.001), (0.031, 0.022, 0.019), 0.0093, 0.0081),
    'pinky': ((0.024, 0.076, -0.001), (0.024, 0.018, 0.016), 0.0083, 0.0072),
}
THUMB_BASE = (-0.026, 0.020, -0.006)
THUMB_LEN = (0.032, 0.026, 0.021)
THUMB_R = (0.0130, 0.0108, 0.0096)

GRIPS = {
    # name: ({finger: (spread, mcp, pip, dip)}, thumb (abduct, oppose, flex1, flex2))
    'relaxed': ({'index': (-4, 18, 28, 12), 'middle': (0, 22, 32, 14), 'ring': (3, 26, 36, 16), 'pinky': (7, 30, 40, 18)},
                (18, 25, 12, 10)),
    'type': ({'index': (-3, 22, 48, 22), 'middle': (0, 24, 50, 22), 'ring': (3, 26, 50, 22), 'pinky': (6, 28, 52, 22)},
             (14, 35, 18, 12)),
    'phone': ({'index': (-2, 55, 55, 25), 'middle': (0, 62, 58, 25), 'ring': (2, 68, 60, 25), 'pinky': (5, 72, 62, 25)},
              (10, 62, 20, 14)),
    'pinch': ({'index': (-2, 32, 30, 12), 'middle': (1, 42, 40, 18), 'ring': (3, 60, 70, 30), 'pinky': (6, 66, 72, 30)},
              (12, 62, 22, 18)),
    'marker': ({'index': (-1, 36, 38, 16), 'middle': (2, 46, 50, 22), 'ring': (4, 72, 85, 35), 'pinky': (7, 76, 88, 35)},
               (14, 66, 22, 20)),
    'flat': ({'index': (-6, 6, 8, 4), 'middle': (-1, 5, 6, 3), 'ring': (4, 6, 8, 4), 'pinky': (9, 8, 10, 5)},
             (40, 12, 6, 4)),
    'rest': ({'index': (-3, 12, 18, 8), 'middle': (0, 14, 20, 9), 'ring': (3, 16, 22, 10), 'pinky': (6, 18, 26, 12)},
             (22, 18, 8, 6)),
}


def finger_chain(name, spread, mcp, pip, dip):
    base, lens, r0, r1 = FINGERS[name]
    d = np.array([0.0, 1.0, 0.0])
    R = SD.rot((0, 0, 1), -spread)          # spread about the palm normal (+ toward the pinky side)
    pts = [np.array(base)]
    radii = [r0]
    Racc = R
    for i, (L, ang) in enumerate(zip(lens, (mcp, pip, dip))):
        Racc = Racc @ SD.rot((1, 0, 0), -ang)     # flex toward the palm (-z)
        pts.append(pts[-1] + Racc @ d * L)
        radii.append(r0 + (r1 - r0) * (i + 1) / 3.0)
    return pts, radii


def thumb_chain(abduct, oppose, f1, f2):
    d0 = np.array([-0.55, 0.74, -0.38]); d0 /= np.linalg.norm(d0)
    R = SD.rot((0, 0, 1), abduct) @ SD.rot((0, 1, 0), oppose)
    d1 = R @ d0
    ax = np.cross(d1, np.array([0.0, 0.0, 1.0])); ax /= max(np.linalg.norm(ax), 1e-9)
    pts = [np.array(THUMB_BASE)]
    pts.append(pts[-1] + d1 * THUMB_LEN[0])
    d2 = SD.rot(ax, -f1) @ d1
    pts.append(pts[-1] + d2 * THUMB_LEN[1])
    d3 = SD.rot(ax, -f1 - f2) @ d1
    pts.append(pts[-1] + d3 * THUMB_LEN[2])
    return pts, list(THUMB_R) + [THUMB_R[-1] * 0.92]


def hand_sdf(X, Y, Z, grip, scale=1.0):
    g, th = GRIPS[grip] if isinstance(grip, str) else grip
    s = scale
    X, Y, Z = X / s, Y / s, Z / s
    # palm: a soft tapered pad, a little thicker at the heel; knuckle line rounded
    d = SD.rbox(X, Y, Z, (0.0, 0.046, -0.002), (0.034, 0.040, 0.0125), 0.011)
    d = SD.smin(d, SD.ellipsoid(X, Y, Z, (-0.010, 0.020, -0.007), (0.026, 0.024, 0.014)), 0.012)   # thenar pad
    d = SD.smin(d, SD.ellipsoid(X, Y, Z, (0.018, 0.026, -0.006), (0.020, 0.026, 0.012)), 0.010)    # heel
    # wrist stub (into the cuff)
    d = SD.smin(d, SD.capsule(X, Y, Z, (0.0, -0.040, 0.0), (0.0, 0.010, -0.001), 0.024, 0.027), 0.016)
    for name in ('index', 'middle', 'ring', 'pinky'):
        sp, a, b, c = g[name]
        pts, radii = finger_chain(name, sp, a, b, c)
        # each phalanx a separate capsule, small blends: knuckles read, fingers stay apart
        fd = SD.chain(X, Y, Z, pts, radii, k=0.003)
        d = SD.smin(d, fd, 0.007)
    tp, tr = thumb_chain(*th)
    d = SD.smin(d, SD.chain(X, Y, Z, tp, tr, k=0.004), 0.012)
    return d * s


def hand_mesh(grip, side='R', scale=1.0, vox=0.0012):
    lo = np.array([-0.115, -0.045, -0.115]) * scale
    hi = np.array([0.065, 0.190, 0.045]) * scale
    G = SD.Grid(lo, hi, vox * scale)
    F = hand_sdf(G.X, G.Y, G.Z, grip, scale)
    V, T = SD.mesh_from(G, F)
    if side == 'L':
        V = V.copy(); V[:, 0] *= -1.0
        T = T[:, ::-1].copy()
    return V, T


def frame(origin, fwd, back):
    """hand frame matrix columns (x, y=fwd, z=back) from a finger direction and a back-of-hand normal"""
    y = np.asarray(fwd, float); y /= np.linalg.norm(y)
    z = np.asarray(back, float); z = z - y * (z @ y); z /= np.linalg.norm(z)
    x = np.cross(y, z)
    return np.asarray(origin, float), np.stack([x, y, z], axis=1)
