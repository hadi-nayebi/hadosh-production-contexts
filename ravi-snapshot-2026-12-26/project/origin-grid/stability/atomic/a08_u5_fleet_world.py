"""A08 - Unit 5 'Fleet in passage' (wires7.py) as world objects.

Old construction (wires7.py:95-110): every boat (4 wire layers: detail/line/rim/gold, 13 boats = 52 objects
named 'Wire boat | <boat> | <role>') was put at screen(x, y, 1.4) = 1.4 u in front of the lens at a pixel
position, with orientation A @ Q(Y, yaw(x)) @ Q(X, tilt(y)) where yaw/tilt come from the screen position
("compensate perspective at the sides so the hull never turns end-on") and scale = scale*1.4/F.

Measured (u5-camera-existing.json, old-map v7 frames 2177-2630 = base t 66.32-80.24; on the fixed A00c map
the same content is f2122-2539, derived in derive_u5_windows.py and cross-checked at run time): the camera is completely
still for the whole passage (position and rotation ptp 0). So the baked LOCATION keys are already one fixed
straight world path per boat (screen() at fixed depth with a fixed camera = a world line). What is still
camera-derived and changes over time is the ROTATION: each hull yaws as it crosses the frame to cancel
perspective (up to ~22 deg at the side margins), plus a per-row tilt toward the lens (~8 / ~11 deg).

This edit, per boat, from the scene's own keys only (no camera term per frame):
  * location: refit as P0 + s(t) * D, one world line per boat (D shared by all four layers); asserts the
    old keys lie on that line (<=1e-5 u) - if the camera had moved this fails and nothing is saved.
  * rotation: ONE shared world orientation for all 13 boats (the frieze bearing, i.e. the old pose with
    yaw = tilt = 0), constant every frame. No perspective compensation: hulls now show real perspective.
  * scale: one constant world scale per layer (asserted constant already; written constant).
  * colour / alpha keys untouched (visibility timing unchanged).
Asserts on every visible frame: on the line, orientation constant, scale constant, all four layers of a
boat share one location, and the boat's position relative to the camera is NOT constant across the span.
Saves only if every assert passes, to $A_SAVE (refuses to overwrite the input). Report -> reports/A08.json.

Run (one slot session, after A00):
  A_SAVE=<out>.blend ~/workspace/tools/blender-4.3.2/blender -b <Direction-05-Ravi-v7-base or later>.blend \
     -t 2 --python origin-grid/stability/atomic/a08_u5_fleet_world.py
"""
import os, sys, json, time
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

BOATS = ('longship', 'yacht', 'carrack', 'cutter', 'trireme', 'galleon',
         'hovercraft', 'canoe', 'houseboat', 'kayak', 'speedboat', 'coracle', 'runabout')
ROLES = ('detail', 'line', 'rim', 'gold')
LINE_TOL = 1e-5      # world units: old keys must already be a straight world path (static camera)
SHARE_TOL = 1e-6     # four layers of one boat share one location
CAM_VAR_MIN = 1e-3   # position relative to camera must change by at least this over a span


# ---------------- pure numpy core (mock-tested) ----------------
def fit_line(P):
    """P (n,3) -> P0, D (unit), s (n,), max residual."""
    P0 = P.mean(0)
    if len(P) < 2 or np.ptp(P, 0).max() < 1e-12:
        return P0, np.array([1., 0, 0]), np.zeros(len(P)), 0.0
    _, _, vt = np.linalg.svd(P - P0)
    D = vt[0] / np.linalg.norm(vt[0])
    if D[np.argmax(np.abs(D))] < 0: D = -D
    s = (P - P0) @ D
    res = np.linalg.norm(P - (P0 + np.outer(s, D)), axis=1).max()
    return P0, D, s, float(res)


def quat_to_mat(q):
    w, x, y, z = q / np.linalg.norm(q)
    return np.array([[1-2*(y*y+z*z), 2*(x*y-w*z), 2*(x*z+w*y)],
                     [2*(x*y+w*z), 1-2*(x*x+z*z), 2*(y*z-w*x)],
                     [2*(x*z-w*y), 2*(y*z+w*x), 1-2*(x*x+y*y)]])


def cam_space(cam_pos, cam_q, p):
    return quat_to_mat(cam_q).T @ (p - cam_pos)


def plan_boat(loc_by_role, vis_by_role, cam_pos, cam_q):
    """loc_by_role: role -> (n,3) locations; vis_by_role: role -> (n,) bool.
    Returns new location (n,3) per role and a report; raises AssertionError on any failure."""
    roles = [r for r in loc_by_role if vis_by_role[r].any()]
    assert roles, 'boat never visible'
    vis = np.zeros_like(vis_by_role[roles[0]])
    for r in roles: vis |= vis_by_role[r]
    idx = np.flatnonzero(vis)
    ref = loc_by_role[roles[0]]
    for r in roles[1:]:
        both = vis_by_role[r] & vis_by_role[roles[0]]
        if both.any():
            d = np.linalg.norm(loc_by_role[r][both] - ref[both], axis=1).max()
            assert d <= SHARE_TOL, f'layers {roles[0]}/{r} not co-located ({d:.2e})'
    # one location per frame from whichever layer is visible
    P = np.empty((len(idx), 3))
    for k, i in enumerate(idx):
        r = next(r for r in roles if vis_by_role[r][i])
        P[k] = loc_by_role[r][i]
    P0, D, s, res = fit_line(P)
    assert res <= LINE_TOL, f'old path is not one world line (residual {res:.2e} u): camera moved? not saved'
    newP = P0 + np.outer(s, D)
    rel = np.array([cam_space(cam_pos[i], cam_q[i], newP[k]) for k, i in enumerate(idx)])
    var = float(np.ptp(rel, 0).max())
    assert var >= CAM_VAR_MIN, f'position relative to camera constant over span ({var:.2e}) - lens-pinned'
    out = {}
    for r, L in loc_by_role.items():
        L2 = L.copy(); L2[idx] = newP; out[r] = L2
    return out, dict(P0=P0.tolist(), D=D.tolist(), travel=float(np.ptp(s)), line_residual=res,
                     cam_rel_variation=var, frames=[int(idx[0]), int(idx[-1])], visible_frames=int(len(idx)))


# ---------------- bpy wrapper ----------------
def main():
    import bpy
    import bpy_tracks as bt
    T0 = time.time()
    src = bpy.data.filepath
    out = os.environ.get('A_SAVE', '')
    assert out, 'set A_SAVE=<output .blend>'
    assert os.path.abspath(out) != os.path.abspath(src), 'refusing to overwrite the input scene'
    fr = bt.frames()
    cam_pos, cam_q, F = bt.cam_track(fr)
    # Shared frieze bearing = the old pose with yaw = tilt = 0, which in stage.put is A = the camera
    # orientation of this (static) shot. Read ONCE as a world constant; asserted static over the passage.
    report = dict(job='A08', source=src, boats={}, skipped=[])
    objs = {}
    for b in BOATS:
        for r in ROLES:
            o = bpy.data.objects.get(f'Wire boat | {b} | {r}')
            if o is None: report['skipped'].append(f'{b}|{r}'); continue
            objs[(b, r)] = bt.ob(o.name)
    assert objs, 'no fleet objects found'
    tracks = {k: bt.read_all(o, fr) for k, o in objs.items()}
    vis_all = np.zeros(len(fr), bool)
    for tr in tracks.values(): vis_all |= bt.visible(tr)
    win = np.flatnonzero(vis_all)
    i0, i1 = int(win[0]), int(win[-1])
    cam_ptp = float(max(np.ptp(cam_pos[i0:i1+1], 0).max(), np.ptp(cam_q[i0:i1+1], 0).max()))
    assert cam_ptp < 1e-9, f'camera moves during the passage ({cam_ptp:.2e}); frieze bearing undefined, not saved'
    Qw = cam_q[i0] / np.linalg.norm(cam_q[i0])
    report.update(window=[int(fr[i0]), int(fr[i1])], camera_static=True, shared_quat=Qw.tolist())
    # A00r: the window is read from visibility at run time; cross-check it against the window derived on the
    # fixed A00c map (same base content t 66.32-80.24 s; derive_u5_windows.py). A big mismatch = wrong base.
    _wp = os.environ.get('U5_WINDOWS', os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'u5-windows-v7fixed.json'))
    if os.path.exists(_wp):
        _exp = json.load(open(_wp))['A08']
        report['derived_window'] = _exp
        assert abs(int(fr[i0]) - _exp[0]) <= 3 and abs(int(fr[i1]) - _exp[1]) <= 3, \
            f'fleet window {[int(fr[i0]), int(fr[i1])]} != derived {_exp} (stale base on the sagged map?)'
    else:
        report['derived_window'] = None; print('A08 note: no u5-windows-v7fixed.json, window not cross-checked')
    old_rot_dev = 0.0
    for b in BOATS:
        keys = [(b, r) for r in ROLES if (b, r) in objs]
        if not keys: continue
        locs = {r: tracks[(b, r)]['location'] for (_, r) in keys}
        vis = {r: bt.visible(tracks[(b, r)]) for (_, r) in keys}
        newloc, rep = plan_boat(locs, vis, cam_pos, cam_q)
        for (_, r) in keys:
            o = objs[(b, r)]; tr = tracks[(b, r)]; v = vis[r]
            sc = tr['scale'][v]
            assert np.ptp(sc, 0).max() <= 1e-9 * max(1., abs(sc).max()), f'{o.name} scale varies'
            q = tr['rotation_quaternion']
            ang = np.degrees(2*np.arccos(np.clip(np.abs((q[v] / np.linalg.norm(q[v], axis=1, keepdims=True)) @ Qw), 0, 1)))
            old_rot_dev = max(old_rot_dev, float(ang.max()))
            bt.write(o, 'location', fr, newloc[r])
            bt.write(o, 'rotation_quaternion', fr, np.tile(Qw, (len(fr), 1)))
            bt.write(o, 'scale', fr, np.tile(sc[0], (len(fr), 1)))
        # read back and assert every visible frame
        for (_, r) in keys:
            o = objs[(b, r)]; v = vis[r]
            L = bt.read(o, 'location', fr)[v]; Q = bt.read(o, 'rotation_quaternion', fr)[v]
            S = bt.read(o, 'scale', fr)[v]
            P0, D = np.array(rep['P0']), np.array(rep['D'])
            res = np.linalg.norm(np.cross(L - P0, D), axis=1).max()
            assert res <= 1e-6, f'{o.name} off its world line after write ({res:.2e})'
            assert np.abs(Q - Qw).max() <= 1e-7, f'{o.name} orientation not constant'
            assert np.ptp(S, 0).max() <= 1e-9, f'{o.name} scale not constant'
        report['boats'][b] = rep
    report['old_rotation_deviation_deg_max'] = old_rot_dev   # how far the old screen-compensated poses were from the shared bearing
    report['minutes'] = round((time.time() - T0) / 60, 2)
    bpy.ops.wm.save_as_mainfile(filepath=out, copy=False)
    report['saved'] = out; report['result'] = 'PASS'
    os.makedirs(bt.REPORTS, exist_ok=True)
    (bt.REPORTS / 'A08.json').write_text(json.dumps(report, indent=1))
    print('A08 REPORT', json.dumps(dict(result='PASS', window=report['window'], boats=len(report['boats']),
          skipped=report['skipped'], old_rot_dev_deg=round(old_rot_dev, 2), minutes=report['minutes'])))


if __name__ == '__main__' and 'bpy' in sys.modules or os.environ.get('A08_RUN') == '1':
    main()
