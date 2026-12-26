"""Pure numpy core for A09 / C4-photos: photo prints get a real world spot (no bpy, mock-tested).

Method (Hadi 15:18/15:21 world rule; Ravi's objective call 15:41):
  An old print is camera-pinned: its world matrix M_old(f) = Cam(f) @ R(f), with R(f) its authored
  camera-relative motion (grow, slide, retreat). The new print is built ONCE with the camera frozen at
  the shot's main key f_ref:   M_new(f) = Cam(f_ref) @ R(f).
  Cam(f_ref) is one constant matrix, so there is no per-frame camera term. At f_ref the picture is
  identical; wherever the camera equals Cam(f_ref) it is identical; when the camera moves the print
  stays put in the world (real parallax).
  Optional depth move (push to a physical surface): uniform scaling about the f_ref camera centre by s
  keeps every pixel at f_ref (perspective projection is invariant to scaling about the eye).
Matrices are 4x4 numpy arrays (Blender matrix_world layout: column vectors, translation in [:3,3]).
"""
import numpy as np

def inv(M):
    return np.linalg.inv(np.asarray(M, float))

def frozen(cam_ref, cam_f, M_old_f):
    """World matrix of the print at frame f with the camera frozen at f_ref."""
    return np.asarray(cam_ref, float) @ inv(cam_f) @ np.asarray(M_old_f, float)

def scale_about(M, eye, s):
    """Uniform scale of a world matrix about a point (the f_ref eye). Keeps f_ref projection."""
    S = np.eye(4); S[:3, :3] *= s; S[:3, 3] = np.asarray(eye, float) * (1 - s)
    return S @ np.asarray(M, float)

def project(cam, p, F, w=1280, h=720):
    """Pixel of world point p for a Blender camera matrix (looks down -Z, +Y up)."""
    d = inv(cam) @ np.r_[np.asarray(p, float), 1.0]
    z = -d[2]
    return np.array([w / 2 + F * d[0] / z, h / 2 - F * d[1] / z]), z

def same_pose(A, B, tol=1e-7):
    return float(np.abs(np.asarray(A, float) - np.asarray(B, float)).max()) <= tol

def decompose(M):
    """loc, rotation matrix (orthonormal), per-axis scale."""
    M = np.asarray(M, float); loc = M[:3, 3].copy(); A = M[:3, :3]
    sc = np.linalg.norm(A, axis=0); R = A / np.where(sc < 1e-30, 1, sc)
    return loc, R, sc

def surface_scale(depths_hit, d_now, margin=0.01, floor=1.0):
    """Scale factor that moves a camera-facing print back to just in front of the nearest physical
    surface along its own pixel rays at f_ref. Never moves it closer than now (s >= floor):
    a surface closer than the print means the print already stood in front of it.
    depths_hit: view depths of ray hits (None/inf = miss). Returns (s, reason)."""
    hits = [d for d in depths_hit if d is not None and np.isfinite(d)]
    if not hits:
        return floor, 'no surface behind the print along its rays: kept at authored depth'
    target = min(hits) * (1 - margin)
    if target <= d_now * floor:
        return floor, f'nearest surface {min(hits):.4f} is not behind the print ({d_now:.4f}): kept'
    return target / d_now, f'pushed to {target:.4f} (nearest surface {min(hits):.4f}, margin {margin:.0%})'

def check_world_constant(Ms, scales_expected=None, tol=1e-6):
    """Every frame's location and rotation identical; scale may only follow the authored keys.
    Returns worst location delta, worst rotation delta (matrix max-abs)."""
    l0, R0, _ = decompose(Ms[0]); wl = wr = 0.0
    for i, M in enumerate(Ms):
        l, R, sc = decompose(M)
        wl = max(wl, float(np.abs(l - l0).max())); wr = max(wr, float(np.abs(R - R0).max()))
        if scales_expected is not None:
            assert np.allclose(sc, scales_expected[i], rtol=1e-5, atol=1e-12), ('scale off keys', i)
    assert wl <= tol and wr <= tol, ('print moves in the world', wl, wr)
    return wl, wr

def rides_camera(cams, Ms, tol=1e-6):
    """True if the camera-relative transform is constant over frames (pinned to the lens)."""
    rel = [inv(c) @ M for c, M in zip(cams, Ms)]
    return all(same_pose(rel[0], r, tol) for r in rel)

def camera_moves(cams, tol=1e-7):
    return not all(same_pose(cams[0], c, tol) for c in cams)

def changed_frames(frames, cams, cam_ref, visible, tol=1e-7):
    """Frames whose picture can change: print visible and camera differs from Cam(f_ref)."""
    return [int(f) for f, c, v in zip(frames, cams, visible) if v and not same_pose(c, cam_ref, tol)]

def runs(fs):
    """[1,2,3,7,8] -> [(1,3),(7,8)]"""
    out = []
    for f in fs:
        if out and f == out[-1][1] + 1: out[-1][1] = f
        else: out.append([f, f])
    return [tuple(r) for r in out]
