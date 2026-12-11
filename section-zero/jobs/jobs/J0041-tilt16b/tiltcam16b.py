# J0041 (99156251): ONE physical camera for the B021 tilt, derived (not guessed).
#
# World = the calibrated workshop world of cam.py (b009-assets, Ravi's re-implementation of the 1D package's camera):
#   table plane z=0, wide workshop photo = pose(0) view of it; tray = Stoneware-Tray.blend mesh scaled by K_TRAY=0.6145
#   about the table point under push-camera centre (193.006, 326.637) at pose 55 (exactly what the scene's tray-pass does:
#   "the tray at ONE physical size (0.6145 of the camera stills' tray) ... fixed on the table").
# Screen = 1280x720 film px. The 1D shot (B010-B021) = pose 55 seen through the push camera A: screen = X0 + S*q.
# Tilt camera K(p), p in [0, P_END]: pinhole that
#   - at p=0 IS the 1D shot camera (A o pose55) -> still 0 matches the 1D frame by construction;
#   - follows ChatGPT's tilt path (build.py, read not run): push pose ci = 55 - 39p, tray box centre c(p) and width
#     lerp(871,1027,p), plus reframe.py's stretch (sx = 1+.065p, sy = 1+.16p about (170,680)) -- but as a REAL camera:
#     the stretch is absorbed by an orbit of the eye about the tray centre (extra pitch delta) + focal + lens shift,
#     solved per p so the tray's screen box equals the old path's (continuous ci, no rounding -> no shimmer).
#   - room, book, guide and tray are all seen through this same K(p): nothing can slide or change size against anything.
import math, sys
import numpy as np
sys.path.insert(0, '/home/hatch/workspace/section-zero/polish/b009-assets')
from cam import pose, plane_point, project
S = 1.627339; X0 = np.array([-121.08, -204.9122])          # push camera hold (cameras.push tracks at 38.9667+)
K_TRAY = 0.6145; PUSH_C = (193.006, 326.637)
P_END = None                                             # set below: p of old still 76 (end of tilt-pose)
def ease(t): t = min(1, max(0, t)); return t * t * (3 - 2 * t)
def p_old(k):                                            # old views index k (still N = k+8) -> path parameter p
    return ease(((k + 8) / 30 - .25) / 2.37)
P_END = p_old(68)
P0 = p_old(0.4)                                          # J0033 hold pose
TRAY = np.load('/home/hatch/workspace/section-zero/polish/plans/jobs/J0041-tilt16b/work/tray_verts.npy').astype(float)
CW = np.array(plane_point(pose(55), PUSH_C[0], PUSH_C[1], 0))   # table point the tray is scaled about
TRAY_S = CW + (TRAY - CW) * K_TRAY; TRAY_S[:, 2] = TRAY[:, 2] * K_TRAY
TRAY_C = np.array([TRAY_S[:, 0].mean(), TRAY_S[:, 1].mean(), 0.0])
def proj(K, P):
    P = np.atleast_2d(P); d = P - K['E']; s, c = math.sin(K['th']), math.cos(K['th'])
    Z = d[:, 1] * c - d[:, 2] * s
    return np.stack([K['u0'] + K['F'] * d[:, 0] / Z, K['v0'] - K['F'] * (d[:, 1] * s + d[:, 2] * c) / Z], 1)
def ray_table(K, u, v):   # screen px -> table point z=0
    s, c = math.sin(K['th']), math.cos(K['th']); x = (u - K['u0']) / K['F']; y = (K['v0'] - v) / K['F']
    r = np.stack([x, c + s * y, -s + c * y], -1); t = -K['E'][2] / r[..., 2]
    return K['E'][:2] + r[..., :2] * t[..., None]
def cam_from_pose(i):
    c = pose(i); return dict(E=np.array(c['eye'], float), th=c['pitch'], F=c['f'], u0=640.0, v0=360.0 + c['verticalShift'])
def to_screen(Kq): return dict(Kq, F=Kq['F'] * S, u0=X0[0] + S * Kq['u0'], v0=X0[1] + S * Kq['v0'])
def to_q(K): return dict(K, F=K['F'] / S, u0=(K['u0'] - X0[0]) / S, v0=(K['v0'] - X0[1]) / S)
SUB = TRAY[::2]
def target_box(p):
    ci = 55 - 39 * p; b = proj(cam_from_pose(ci), SUB); w, h = b.max(0) - b.min(0)
    z = (871 + (1027 - 871) * p) / (w + 3.0)             # ChatGPT's zoom used the rendered box (mesh box + ~3 px AA)
    cx, cy = 698 + (682 - 698) * p, 366 + (461 - 366) * p
    sx, sy = 1 + .065 * p, 1 + .16 * p
    # old view boxes are RENDER boxes (mesh box + ~1.5 px AA each side in x, ~1.25 in y); our target is the mesh box
    return np.array([170 + (cx - 170) * sx, 680 + (cy - 680) * sy, (w + 3.0) * z * sx - 3.0, (h + 2.5) * z * sy - 2.5])
def orbit(K, d):
    E = K['E'] - TRAY_C; cy, sy_ = math.cos(d), math.sin(d)
    E2 = np.array([E[0], E[1] * cy + E[2] * sy_, -E[1] * sy_ + E[2] * cy]) + TRAY_C
    return dict(K, E=E2, th=K['th'] + d)
K_1D = to_screen(cam_from_pose(55))
DELTA_END = None
def solve(p, delta=None):
    """K(p): orbit by delta(p) = DELTA_END * smoothstep(p/P_END) (the only part of ChatGPT's reframe stretch a real camera
    can reproduce near the end of the move is ~2 deg of extra pitch; near overhead the stretch is unphysical), then focal +
    lens shift so the tray's screen box has the old path's centre and width (exact) - height follows physically."""
    ci = 55 - 39 * p; base = cam_from_pose(ci); t = target_box(p); TS = TRAY_S[::2]
    d = DELTA_END * ease(p / P_END) if delta is None else delta
    K = orbit(base, d); K1 = dict(K, F=1.0, u0=0.0, v0=0.0); n = proj(K1, TS)
    lo, hi = n.min(0), n.max(0); F = t[2] / (hi[0] - lo[0])
    K.update(F=F, u0=t[0] - F * (lo[0] + hi[0]) / 2, v0=t[1] - F * (lo[1] + hi[1]) / 2)
    K['delta'] = d; K['p'] = p; K['ci'] = ci; K['err'] = F * (hi[1] - lo[1]) - t[3]
    return K
def _end_delta():
    a, b = 0.0, 0.2
    for _ in range(60):
        m = (a + b) / 2
        if solve(P_END, m)['err'] < 0: a = m
        else: b = m
    return (a + b) / 2
DELTA_END = _end_delta()
_K0 = solve(0.0)
def K_of(p):
    """final tilt camera: solve(p) with the tiny p=0 residual vs the 1D camera (<0.4 px) faded out over the move,
    so still 0 IS the 1D shot camera exactly."""
    K = solve(p); w = 1 - ease(p / P_END)
    K['F'] *= (K_1D['F'] / _K0['F']) ** w; K['u0'] += (K_1D['u0'] - _K0['u0']) * w; K['v0'] += (K_1D['v0'] - _K0['v0']) * w
    return K
if __name__ == '__main__':
    print('P_END', P_END, 'P0', P0, 'CW', CW, 'TRAY_C', TRAY_C)
    print('1D tray screen box', proj(K_1D, TRAY_S).min(0), proj(K_1D, TRAY_S).max(0))
    for p in [0, .1, .25, .5, .75, .9, P_END]:
        K = K_of(p); b = proj(K, TRAY_S)
        print(round(p, 4), 'delta deg %.3f' % math.degrees(K['delta']), 'F %.1f' % K['F'], 'u0 %.1f v0 %.1f' % (K['u0'], K['v0']),
              'box', b.min(0).round(1), (b.max(0) - b.min(0)).round(1), 'err %.3f' % K['err'])
    print('K_1D', K_1D['F'], K_1D['u0'], K_1D['v0'])
