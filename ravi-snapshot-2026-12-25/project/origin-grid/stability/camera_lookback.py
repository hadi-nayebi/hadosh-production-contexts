"""Unit 5 look-back camera path (J57b, Dec 24 2026; Hadi 15:02/15:04 grid stability).

Problem: the old move (f2984-3112) turned the camera 90 deg while the distant
(common-origin) grid was visible, so its world-fixed lines rotated ~90 deg on
screen and passed edge-on (8 deg). A world-fixed grid's on-screen line angles
are set by camera orientation; no path can turn 90 deg and keep them within
10 deg. So the move is partitioned, beats and 3,236-frame timing unchanged:

  f2972-2984  hold the wide side pose S (distant grid full, edge-on 71.5 deg)
  f2984-3075  SLIDE to the hub with orientation held exactly at S, reusing the
              proven two-way slide positions (old f1615-1716 retimed). The
              distant grid exits frame left by ~f3030; its visible lines stay
              at 83-87 / 176-180 deg. Dashed straight lines come in as the
              shafts bunch; curved lines + local grid build at the hub.
  f3075-3123  TURN begins slowly: 8 deg of the 112.7 deg S->landed rotation
              while the distant grid finishes dissolving (C3 leave f3123).
              Line rotation <=10 deg total, <=0.5 deg/frame, edge-on >=15 deg.
  f3123-3236  TURN completes to the landed pose exactly (Unit 6 start frame,
              shared world transform O/AX via J57c). Distant grid alpha is 0
              before it re-enters frame. Local grid rotates with the turn as
              "the shafts line up" (words f3189+); velocity eases to 0 at
              f3236 so the 5->6 join is still.

Pure Python (numpy only). apply_to_camera() is the only Blender-touching part
and imports nothing; J57 calls it in the build, this module edits no scene.
"""
import json, math
from pathlib import Path
import numpy as np

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]

# --- world frame: the one FILM_FRAME (kit/film_frame.py). FA-J33: this used
# to recompute u5geom's camera-derived TURN (Unit4-end camera x plate3^-1),
# tilting the frame 55.8 deg off world Z. Axes are now the film axes; O/FAR
# are the hub positions from origin-grid/stability/FILM-FRAME-JOIN.json.
import sys as _sys
_sys.path.insert(0, str(ROOT / 'kit'))
from film_frame import FILM_X, FILM_Y, FILM_Z

def world_frame():
    O = np.array([3.792702198, 2.224240541, 1.026971817])   # local hub
    d4 = np.array([-1.0, -1.0, 1.0]); d4 /= np.linalg.norm(d4)
    FAR = O - 1.023 * d4                                    # distant hub (FA-J3)
    AX = [np.array(a, float) for a in (FILM_X, FILM_Y, FILM_Z)]
    return O, FAR, AX

O, FAR, AX = world_frame()
FX = 1280 * 35.0 / 36.0                          # lens 35 mm, sensor 36 mm

# --- key frames (new v7 timing, 3,236 f; beats unchanged) ---
F_HOLD, F_SLIDE0, F_SLIDE1 = 2972, 2984, 3075   # C3 appear / slide / LM appear
F_DISSOLVE, F_END = 3123, 3236                   # C3 leave / Unit 6 start
TURN_AT_DISSOLVE_DEG = 8.0                       # of 112.7 total; <=10 limit
SLOPE_AT_DISSOLVE = 0.45                         # deg/frame, C1-continuous

import os as _os
# A00r: CAM_JSON selects the camera dump (default: the old base149 dump). The fixed-map base dump is
# u5-camera-v7fixed.json; its windows (slide_src etc.) come from derive_u5_windows.py -> u5-windows-v7fixed.json.
_FIXED = HERE/'u5-camera-v7fixed.json'   # A00r: once A00 has dumped the fixed base, it is the default
CAM_JSON = Path(_os.environ.get('CAM_JSON', str(_FIXED if _FIXED.exists() else HERE/'u5-camera-existing.json')))
_WIN = HERE/'u5-windows-v7fixed.json'
WINDOWS = (json.loads(_WIN.read_text()) if CAM_JSON.name == 'u5-camera-v7fixed.json' and _WIN.exists() else None)
SLIDE_SRC = tuple(WINDOWS['slide_src']) if WINDOWS else (1615, 1716)   # inclusive

def _existing():
    d = json.loads(CAM_JSON.read_text())
    return {int(k): np.array(v, float) for k, v in d['frames'].items()}

def _slerp_R(R0, R1, t):
    """Rotation slerp via axis-angle of R0^T R1 (constant axis, exact ends)."""
    D = R0.T @ R1
    ang = math.acos(max(-1.0, min(1.0, (np.trace(D) - 1) / 2)))
    if ang < 1e-9:
        return R0.copy(), 0.0
    axis = np.array([D[2,1]-D[1,2], D[0,2]-D[2,0], D[1,0]-D[0,1]])
    axis /= (2 * math.sin(ang))
    a = ang * t
    K = np.array([[0, -axis[2], axis[1]], [axis[2], 0, -axis[0]],
                  [-axis[1], axis[0], 0]])
    return R0 @ (np.eye(3) + math.sin(a)*K + (1-math.cos(a))*(K@K)), math.degrees(ang)

def _hermite(f, f0, f1, y0, y1, m0, m1):
    """Cubic Hermite in frame units; m = dy/dframe at the ends."""
    h = f1 - f0; u = (f - f0) / h
    return ((2*u**3-3*u**2+1)*y0 + (u**3-2*u**2+u)*h*m0
            + (-2*u**3+3*u**2)*y1 + (u**3-u**2)*h*m1)

def build_path(existing=None):
    """Return {frame: 4x4 camera matrix} for f2972..3236."""
    F = existing if existing is not None else _existing()
    S = F[F_HOLD]                                # wide side pose
    landed = F[F_END]                            # == Unit 6 start pose
    slide_src = [F[f][:3, 3] for f in range(SLIDE_SRC[0], SLIDE_SRC[1] + 1)]  # two-way slide (A00r: derived)
    P1 = slide_src[-1]                           # hub slide-end position
    _, total_deg = _slerp_R(S[:3, :3], landed[:3, :3], 1.0)
    path = {}
    for f in range(F_HOLD, F_END + 1):
        M = np.eye(4)
        if f <= F_SLIDE0:
            M[:] = S
        elif f <= F_SLIDE1:
            # retime 101 source frames onto 91; orientation exactly S
            u = (f - F_SLIDE0) / (F_SLIDE1 - F_SLIDE0) * (len(slide_src) - 1)
            i = min(int(u), len(slide_src) - 2); t = u - i
            M[:3, :3] = S[:3, :3]
            M[:3, 3] = slide_src[i] * (1 - t) + slide_src[i+1] * t
        else:
            if f <= F_DISSOLVE:
                deg = _hermite(f, F_SLIDE1, F_DISSOLVE, 0.0,
                               TURN_AT_DISSOLVE_DEG, 0.0, SLOPE_AT_DISSOLVE)
            else:
                deg = _hermite(f, F_DISSOLVE, F_END, TURN_AT_DISSOLVE_DEG,
                               total_deg, SLOPE_AT_DISSOLVE, 0.0)
            frac = deg / total_deg
            # position orbits the hub O (radius P1->landed); orientation is
            # piecewise slerp through a look-at-O keyframe at frac=0.5, else
            # the shortest-arc slerp swings the hub out of frame (y to 732).
            a, b = P1 - O, landed[:3, 3] - O
            d = a * (1 - frac) + b * frac; d /= np.linalg.norm(d)
            M[:3, 3] = O + d * (np.linalg.norm(a) * (1 - frac)
                                + np.linalg.norm(b) * frac)
            M[:3, :3] = _turn_orientation(S, landed, P1, frac, total_deg)
        path[f] = M
    path[F_END] = landed.copy()                  # exact, no float drift
    return path

def _lookat(pos, target, up_ref):
    z = -(target - pos) / np.linalg.norm(target - pos)
    x = np.cross(up_ref, z); x /= np.linalg.norm(x)
    return np.column_stack([x, np.cross(z, x), z])

def _turn_orientation(S, landed, P1, frac, total_deg):
    a, b = P1 - O, landed[:3, 3] - O
    d = a * 0.5 + b * 0.5; d /= np.linalg.norm(d)
    mid_pos = O + d * (np.linalg.norm(a) + np.linalg.norm(b)) / 2
    mid = _lookat(mid_pos, O, S[:3, 1] * 0.5 + landed[:3, 1] * 0.5)
    slow = _slerp_R(S[:3, :3], landed[:3, :3],
                    TURN_AT_DISSOLVE_DEG / total_deg)[0]
    keys = [(0.0, S[:3, :3]), (TURN_AT_DISSOLVE_DEG / total_deg, slow),
            (0.5, mid), (1.0, landed[:3, :3])]
    for (f0, R0), (f1, R1) in zip(keys, keys[1:]):
        if f0 <= frac <= f1:
            return _slerp_R(R0, R1, (frac - f0) / (f1 - f0))[0]
    return landed[:3, :3].copy()

def quat_wxyz(R):
    t = np.trace(R)
    if t > 0:
        s = math.sqrt(t + 1) * 2
        q = [s/4, (R[2,1]-R[1,2])/s, (R[0,2]-R[2,0])/s, (R[1,0]-R[0,1])/s]
    else:
        i = int(np.argmax(np.diag(R))); j, k = (i+1) % 3, (i+2) % 3
        s = math.sqrt(1 + R[i,i] - R[j,j] - R[k,k]) * 2
        q = [0, 0, 0, 0]; q[0] = (R[k,j]-R[j,k])/s; q[i+1] = s/4
        q[j+1] = (R[j,i]+R[i,j])/s; q[k+1] = (R[k,i]+R[i,k])/s
    q = np.array(q); return (q / np.linalg.norm(q)).tolist()

def project(M, p):
    d = M[:3, :3].T @ (np.asarray(p, float) - M[:3, 3])
    return np.array([640 + FX*d[0]/-d[2], 360 - FX*d[1]/-d[2]]), -d[2]

def metrics(M, origin, LC=0.307):
    """On-screen line angles (vanishing + visible clipped), edge-on, origin px."""
    vanish = []
    for ax in AX[:2]:
        v = M[:3, :3].T @ ax
        vanish.append(math.degrees(math.atan2(v[1], v[0])) % 180)
    ray = np.asarray(origin, float) - M[:3, 3]; ray /= np.linalg.norm(ray)
    edge = math.degrees(math.asin(min(1.0, abs(ray @ AX[2]))))
    visible = []
    for ai in range(2):
        angs = []
        for k in np.linspace(-1, 1, 9):
            c = np.asarray(origin, float) + AX[1-ai] * k * LC
            pts = []
            for t in np.linspace(-1, 1, 41):
                p, dep = project(M, c + AX[ai] * t * LC)
                if dep > 0.02 and 0 <= p[0] < 1280 and 0 <= p[1] < 720:
                    pts.append(p)
            if len(pts) >= 2 and np.linalg.norm(pts[-1]-pts[0]) > 30:
                v = pts[-1] - pts[0]
                angs.append(math.degrees(math.atan2(-v[1], v[0])) % 180)
        visible.append(angs)
    px, dep = project(M, origin)
    return dict(vanish=vanish, edge=edge, visible=visible, px=px, depth=dep)

def apply_to_camera(cam, path=None):
    """Blender: key location + quaternion for every path frame. J57 calls this
    in the build (after clearing old camera keys in f2972-3236); no scene is
    touched by importing or running this module outside Blender."""
    path = path if path is not None else build_path()
    cam.rotation_mode = 'QUATERNION'
    for f, M in sorted(path.items()):
        cam.location = tuple(M[:3, 3])
        cam.rotation_quaternion = quat_wxyz(M[:3, :3])
        cam.keyframe_insert('location', frame=f)
        cam.keyframe_insert('rotation_quaternion', frame=f)

if __name__ == '__main__':
    path = build_path()
    out = dict(
        job='J57b', frames=[F_HOLD, F_END], timing_total=3236,
        O=O.tolist(), FAR=FAR.tolist(), AX=[a.tolist() for a in AX],
        keys=dict(hold=[F_HOLD, F_SLIDE0], slide=[F_SLIDE0, F_SLIDE1],
                  slow_turn=[F_SLIDE1, F_DISSOLVE], turn=[F_DISSOLVE, F_END]),
        path={str(f): dict(pos=[round(v, 6) for v in M[:3, 3]],
                           quat_wxyz=[round(v, 6) for v in quat_wxyz(M[:3, :3])])
              for f, M in sorted(path.items())})
    _name = 'camera-lookback-v7fixed.json' if WINDOWS else 'camera-lookback.json'   # A00r: never overwrite the old path
    (HERE/_name).write_text(json.dumps(out, indent=1))
    print('wrote', _name, len(path), 'frames, camera', CAM_JSON.name, 'slide_src', SLIDE_SRC)
