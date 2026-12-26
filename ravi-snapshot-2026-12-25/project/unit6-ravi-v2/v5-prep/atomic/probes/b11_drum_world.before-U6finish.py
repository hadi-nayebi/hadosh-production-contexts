"""B11 (Unit 6): the three speed/property drums become one world instrument.

Before: build.py measures() put every drum part with stage.screen(x, y, z), i.e. at a fixed pixel a fixed
distance (z ~0.9-1.2 u) in front of the lens, re-placed every frame. The camera dollies 1.70 u forward
(t 24.79-25.72 s, D4 6.28 -> 0.73*D4) while the drums are on, so the drums rode the camera.

After: one similarity map, taken at the reference camera (B11r default: first visible still frame after the
dolly ends; B11_REF=<frame> overrides):
    p'(f) = C_ref + k * R_ref R_f^-1 (p(f) - C(f))      q'(f) = R_ref R_f^-1 q(f)      s'(f) = k * s(f)
  * At the reference frame every part lands on the same pixel at the same on-screen size (k is a pure
    scale about the lens centre), so the drums frame exactly as now at the main camera key.
  * The drums' own authored motion relative to the old camera (words rolling on the cylinder, lamps, glaze)
    is kept; the camera's motion is removed, so when the camera dollies the drums stay put in the world.
  * k places the instrument at a world depth from scene meaning: B11_DEPTH=scene (default) puts the drum
    centre at the depth of the boatness point M (the hologram the drums measure); B11_DEPTH=<number> sets
    a world depth in units at the reference frame.
Asserts (save only on PASS, never over the input):
  * rim / housing / well / lamp parts: world location, rotation and scale constant over every visible frame
    (they were authored still relative to the lens, so in the world they must be still);
  * every part at the reference frame projects to its old pixel within 0.01 px with the same size ratio 1;
  * drum centre in front of the camera on every visible frame (depth > 0.05 u);
  * the instrument's camera-relative position changes when the camera moves (not riding the lens).
Report: reports/B11.json with the changed frame window, k, depth, and per-frame fraction of the rims in frame.
Run (slot): B_SAVE=<out>.blend blender -b Direction-06-Ravi-v5.blend -t 2 --python b11_drum_world.py
"""
import os, sys, json, time
from pathlib import Path
HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parents[2] / 'origin-grid/stability/atomic')]
import numpy as np
import bpy
import bpy_tracks as T

PREFIX = ('Drum 1 ', 'Drum 2 ', 'Drum 3 ')
STILL = ('rim', 'housing', 'well', 'lamp')          # parts authored still relative to the lens

def qmul(a, b):
    w1, x1, y1, z1 = a.T; w2, x2, y2, z2 = b.T
    return np.stack([w1*w2-x1*x2-y1*y2-z1*z2, w1*x2+x1*w2+y1*z2-z1*y2,
                     w1*y2-x1*z2+y1*w2+z1*x2, w1*z2+x1*y2-y1*x2+z1*w2], 1)
def qconj(q): return q * np.array([1, -1, -1, -1])
def qrot(q, v):
    p = np.concatenate([np.zeros((len(v), 1)), v], 1)
    return qmul(qmul(q, p), qconj(q))[:, 1:]

def main():
    t0 = time.time()
    src = bpy.data.filepath
    out = os.environ.get('B_SAVE')
    assert out and os.path.abspath(out) != os.path.abspath(src), 'set B_SAVE to a new file (never the input)'
    assert 'v4b' not in os.path.basename(out), 'never write a v4b file'
    fr = T.frames()
    C, Q, F = T.cam_track(fr)
    parts = [o for o in bpy.data.objects if o.name.startswith(PREFIX)]
    assert parts, 'no drum objects found'
    tr = {o.name: T.read_all(T.ob(o.name), fr) for o in parts}
    vis_any = np.zeros(len(fr), bool)
    for v in tr.values(): vis_any |= T.visible(v)
    idx = np.flatnonzero(vis_any); i0, i1 = idx[0], idx[-1]
    moved = np.r_[False, (np.abs(np.diff(C, axis=0)).max(1) > 1e-7) | (np.abs(np.diff(Q, axis=0)).max(1) > 1e-7)]
    mv = np.flatnonzero(moved[i0:i1 + 1])
    first_move = i0 + mv[0] if len(mv) else i1 + 1
    pre_ref = max(i for i in range(i0, first_move) if vis_any[i]) if first_move > i0 else i0
    # B11r: default reference = first visible frame after the camera's LAST move inside the window
    # (post-dolly stretch is the longer one, ~to f1348); B11_REF=<frame> overrides.
    last_move = i0 + mv[-1] if len(mv) else i0
    post = [i for i in range(last_move, i1 + 1) if vis_any[i] and not moved[i + 1 if i + 1 < len(fr) else i]]
    ref_env = os.environ.get('B11_REF')
    if ref_env:
        ref = int(np.flatnonzero(np.asarray(fr) == int(ref_env))[0])
        assert vis_any[ref], f'B11_REF={ref_env} is not a visible drum frame'
    else:
        assert post, 'no visible still frame after the dolly'
        ref = post[0]
    Rr, Cr = Q[ref:ref+1], C[ref]
    B_ref = qrot(Rr, np.array([[0, 0, 1.]]))[0]
    rim = [n for n in tr if n.endswith('rim')]
    centre_old = np.mean([tr[n]['location'][ref] for n in rim], 0)
    d_old = float((Cr - centre_old) @ B_ref)
    mode = os.environ.get('B11_DEPTH', 'scene')
    if mode == 'scene':
        M = bpy.data.objects.get('Boatness end')
        assert M is not None, "B11_DEPTH=scene needs object 'Boatness end' (point M)"
        mloc = T.read(M, 'location', fr[ref:ref+1])[0] if M.animation_data else np.array(M.location)
        d_new = float((Cr - mloc) @ B_ref)
    else:
        d_new = float(mode)
    k = d_new / d_old
    assert k > 0
    rel = qmul(Rr.repeat(len(fr), 0), qconj(Q))          # R_ref R_f^-1 per frame
    new = {}
    for n, v in tr.items():
        p = Cr + k * qrot(rel, v['location'] - C)
        q = qmul(rel, v['rotation_quaternion'])
        s = v['scale'] * k
        win = np.zeros(len(fr), bool); win[i0:i1 + 1] = True   # untouched outside the drums' window
        p = np.where(win[:, None], p, v['location']); q = np.where(win[:, None], q, v['rotation_quaternion'])
        s = np.where(win[:, None], s, v['scale'])
        new[n] = (p, q, s, T.visible(v))
    # ---- asserts
    def project(P, i):
        d = P - C[i]; L = qrot(Q[i:i+1], np.array([[1, 0, 0.]]))[0]; U = qrot(Q[i:i+1], np.array([[0, 1, 0.]]))[0]
        B = qrot(Q[i:i+1], np.array([[0, 0, 1.]]))[0]; z = -d @ B
        return np.array([640 + F * (d @ L) / z, 360 - F * (d @ U) / z]), z
    worst_px = 0.0
    for n, (p, q, s, vis) in new.items():
        a, za = project(tr[n]['location'][ref], ref); b, zb = project(p[ref], ref)
        worst_px = max(worst_px, float(np.abs(a - b).max()))
        assert abs((s[ref].max() / zb) / (tr[n]['scale'][ref].max() / za) - 1) < 1e-6 or s[ref].max() < 1e-7, n
        if n.endswith(STILL) or any(w in n for w in (' lamp-1', ' lamp1')):
            vv = vis.copy()
            if vv.any():
                for arr, tol in ((p, 1e-6), (q, 1e-6), (s, 1e-9)):
                    assert np.ptp(arr[vv], axis=0).max() <= tol, f'{n}: not world-still ({np.ptp(arr[vv], axis=0).max():.3g})'
    assert worst_px <= 0.01, f'ref-frame pixel error {worst_px}'
    cen = np.mean([new[n][0] for n in rim], 0)
    depth = np.einsum('ij,ij->i', C - cen, qrot(Q, np.tile([0, 0, 1.], (len(fr), 1))))
    assert (depth[vis_any] > 0.05).all(), f'drum behind/inside the camera, min depth {depth[vis_any].min():.3f}'
    camrel = qrot(qconj(Q), cen - C)
    if len(mv):
        assert np.ptp(camrel[vis_any], axis=0).max() > 1e-4, 'drum still rides the camera'
    # fraction of rim corners in frame per visible frame (reporting only; composition)
    inframe = {}
    for i in idx[::10]:
        pts = [project(new[n][0][i], i)[0] for n in rim]
        inframe[int(fr[i])] = float(np.mean([(0 <= x <= 1280) and (0 <= y <= 720) for x, y in pts]))
    # ---- B11r in-frame check: every drum body (rim, housing, well and corner '(x, y)' parts, bounding boxes) fully inside 1280x720
    #      on every frame that drum is visible; stop (save nothing) if not.
    def corners(n, i):
        o = bpy.data.objects[n]
        bb = np.array([list(c) for c in o.bound_box]) * new[n][2][i]
        return new[n][0][i] + qrot(np.tile(new[n][1][i], (8, 1)), bb)
    margins, worst = {}, {}
    for d in PREFIX:
        body = [n for n in new if n.startswith(d) and (n.endswith(('rim', 'housing', 'well')) or n[len(d):].startswith('('))]
        if not body: continue
        dvis = np.zeros(len(fr), bool)
        for n in new:
            if n.startswith(d): dvis |= new[n][3]
        m_min, f_min = 1e9, None
        for i in np.flatnonzero(dvis):
            P = np.concatenate([corners(n, i) for n in body])
            xy, z = zip(*[project(P[j], i) for j in range(len(P))])
            xy = np.array(xy); z = np.array(z)
            m = min(xy[:, 0].min(), 1280 - xy[:, 0].max(), xy[:, 1].min(), 720 - xy[:, 1].max()) if (z > 0).all() else -1e9
            if m < m_min: m_min, f_min = float(m), int(fr[i])
        margins[d.strip()] = round(m_min, 2); worst[d.strip()] = f_min
    cen_pre = np.mean([new[n][0][pre_ref] for n in rim], 0)
    z_pre = float((C[pre_ref] - cen_pre) @ qrot(Q[pre_ref:pre_ref+1], np.array([[0, 0, 1.]]))[0])
    z_post = float(depth[ref])
    pre_size_ratio = z_post / z_pre          # on-screen size before the dolly vs at the reference frame
    print('B11 INFRAME', json.dumps(dict(ref_frame=int(fr[ref]), pre_ref_frame=int(fr[pre_ref]),
          min_margin_px=margins, worst_frame=worst, pre_dolly_size_ratio=round(pre_size_ratio, 4),
          depth_M=d_new, k=k)))
    if min(margins.values()) < 0:
        print('B11 STOP: drums leave the frame at depth M; nothing saved (no other depth chosen)')
        sys.exit(2)
    for n, (p, q, s, vis) in new.items():
        o = T.ob(n); T.write(o, 'location', fr, p); T.write(o, 'rotation_quaternion', fr, q); T.write(o, 'scale', fr, s)
    bpy.ops.wm.save_as_mainfile(filepath=out, copy=False)
    rep = dict(job='B11', parts=len(new), window=[int(fr[i0]), int(fr[i1])], ref_frame=int(fr[ref]),
               camera_moves_in_window=int(len(mv)), k=k, depth_old=d_old, depth_new=d_new, mode=mode,
               ref_pixel_error=worst_px, pre_ref_frame=int(fr[pre_ref]), min_margin_px=margins,
               margin_worst_frame=worst, pre_dolly_size_ratio=pre_size_ratio, min_depth=float(depth[vis_any].min()), rim_centre_in_frame=inframe,
               seconds=round(time.time() - t0, 1), result='PASS')
    T.REPORTS.mkdir(exist_ok=True); (T.REPORTS / 'B11.json').write_text(json.dumps(rep, indent=1))
    print('B11 REPORT', json.dumps({k_: rep[k_] for k_ in ('window', 'ref_frame', 'k', 'depth_new', 'min_depth', 'result')}))

main()
