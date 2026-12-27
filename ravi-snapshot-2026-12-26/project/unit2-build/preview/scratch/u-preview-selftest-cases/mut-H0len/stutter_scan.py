"""Stutter scan for the 15 fps preview (U-PREVIEW-MODE). Plain Python on an evaluated dump.

Reads DIR/LABEL.json + LABEL.mw.f32 [F,N,12] (world matrix rows 0-2) + LABEL.pres.u8 [F,N] + LABEL.ch.f32
(camera|lens). Projects with the dump's own camera (sensor 36 mm per the build dump, kit/spec_eval.project).

Two measures per preview image (frame f -> f+2, what the viewer sees change in one 15 fps image):
  camera  = median screen displacement of STATIC world points (objects whose matrix never changes and are on
            screen in both frames): the background sliding because the camera moves. Limit: the 7-second
            pan rule (ASC/RED: a full frame width in no less than ~7 s at 24 images/s) = W/(7*24) = 7.62 px per
            displayed image. Over it = judder risk on the background.
  object  = largest screen displacement of an ANIMATED object origin (present and on screen both frames).
            Limit: the 99.9th percentile of per-frame object jumps in locked Unit 1 at 30 fps (computed by
            --ref; Hadi watched and accepted it). Not the maximum (Unit 1 max = 108.3 px per preview image).
            Over it = rarer than 1 in 1000 of the jumps he accepted = strobe risk, flag only.
Output: stretches (runs of preview images over a limit), with times in seconds and frames.
"""
import json, os, sys
import numpy as np

W, H = 1280, 720
PAN_LIMIT = W / (7 * 24)  # 7.62 px per displayed image


def load(d, label):
    m = json.load(open(os.path.join(d, label + '.json')))
    F, N, _ = m['shapes']['mw.f32']
    mw = np.memmap(os.path.join(d, label + '.mw.f32'), np.float32, 'r', shape=(F, N, 12))
    pres = np.memmap(os.path.join(d, label + '.pres.u8'), np.uint8, 'r', shape=(F, N))
    C = m['shapes']['ch.f32'][1]
    ch = np.memmap(os.path.join(d, label + '.ch.f32'), np.float32, 'r', shape=(F, C))
    return m, mw, pres, ch


def camera_index(m, mw):
    """camera_key_exact when the dump has it (new dumps); older dumps (Unit 1 GEN) keyed the camera by name and
    duplicate names got '#2': then take the CAMERA-typed key whose matrix actually varies most (the rendering
    camera moves; a stale duplicate does not). Recorded in the output so the choice is visible."""
    if m.get('camera_key_exact'):
        return m['keys'].index(m['camera_key_exact'])
    cams = [i for i, k in enumerate(m['keys']) if m.get('types', {}).get(k) == 'CAMERA'] or [m['keys'].index(m['camera_key'])]
    var = [float(np.nanmax(np.abs(np.asarray(mw[:, i]) - np.asarray(mw[0, i])))) for i in cams]
    return cams[int(np.argmax(var))]


def screen(m, mw, ch, sensor=36.0):
    """[F,N,2] screen px (nan off-camera/behind) and [F,N] on-screen mask."""
    F, N, _ = mw.shape
    ci = camera_index(m, mw)
    li = m['channels'].index('camera|lens') if 'camera|lens' in m['channels'] else None
    xy = np.full((F, N, 2), np.nan, np.float32)
    for f in range(F):
        M = np.asarray(mw[f], np.float64)
        cam = np.eye(4); cam[:3, :] = M[ci].reshape(3, 4)
        lens = float(ch[f, li]) if li is not None and np.isfinite(ch[f, li]) else 35.0
        fpx = lens / sensor * max(W, H)
        R = cam[:3, :3]; t = cam[:3, 3]
        # unit-scale rotation (camera matrix may carry scale): normalise columns
        R = R / np.linalg.norm(R, axis=0, keepdims=True)
        p = M[:, [3, 7, 11]]  # world positions
        rel = (p - t) @ R  # camera-space coords
        z = -rel[:, 2]
        ok = z > 0.1
        x = W / 2 + fpx * rel[:, 0] / np.where(ok, z, 1)
        y = H / 2 - fpx * rel[:, 1] / np.where(ok, z, 1)
        good = ok & (x >= 0) & (x <= W) & (y >= 0) & (y <= H)
        xy[f, good, 0] = x[good]; xy[f, good, 1] = y[good]
    return xy, ci


def measure(d, label, step=2):
    m, mw, pres, ch = load(d, label)
    F, N, _ = mw.shape
    xy, ci = screen(m, mw, ch)
    fin = np.isfinite(np.asarray(mw[:, :, 3]))
    lo = np.full((N, 12), np.inf); hi = np.full((N, 12), -np.inf)
    for f in range(F):  # chunked: never load the whole matrix array (225 MB for Unit 2)
        M = np.asarray(mw[f], np.float64)
        lo = np.fmin(lo, M); hi = np.fmax(hi, M)
    static = np.all(hi - lo < 1e-6, axis=1) & np.all(fin, 0)
    static[ci] = False
    present = (np.asarray(pres) > 0) & fin
    animated = ~static; animated[ci] = False
    f0 = int(m['frames'][0]); rows = []
    for i in range(0, F - step):
        a, b = xy[i], xy[i + step]
        both = np.isfinite(a[:, 0]) & np.isfinite(b[:, 0])
        dd = np.hypot(*(b - a).T)
        s = both & static
        cam = float(np.median(dd[s])) if s.sum() >= 3 else 0.0
        o = both & animated & present[i] & present[i + step]
        if o.any():
            k = int(np.argmax(np.where(o, dd, -1))); obj = float(dd[k]); name = m['keys'][k]
        else:
            obj, name = 0.0, None
        rows.append(dict(f=f0 + i, cam=cam, obj=obj, obj_name=name))
    measure.camera = m['keys'][ci]
    return rows


def ref_object_limit(rows_step1):
    v = np.array([r['obj'] for r in rows_step1 if r['obj'] > 0])
    return float(np.percentile(v, 99.9)) if len(v) else 0.0


def stretches(rows, key, limit, fps=30, min_len=1):
    out, cur = [], None
    for r in rows:
        if r[key] > limit:
            if cur is None:
                cur = dict(f0=r['f'], f1=r['f'] + 2, peak=r[key], who=r.get('obj_name'))
            else:
                cur['f1'] = r['f'] + 2
                if r[key] > cur['peak']:
                    cur['peak'] = r[key]; cur['who'] = r.get('obj_name')
        elif cur is not None:
            out.append(cur); cur = None
    if cur is not None:
        out.append(cur)
    for s in out:
        s['t0'] = round((s['f0'] - 1) / fps, 2); s['t1'] = round((s['f1'] - 1) / fps, 2); s['peak'] = round(s['peak'], 1)
        if key == 'cam':
            s.pop('who', None)
    return [s for s in out if (s['f1'] - s['f0']) // 2 >= min_len]


if __name__ == '__main__':
    import argparse
    ap = argparse.ArgumentParser()
    ap.add_argument('dir'); ap.add_argument('label')
    ap.add_argument('--ref-dir'); ap.add_argument('--ref-label')
    ap.add_argument('--out')
    a = ap.parse_args()
    res = dict(pan_limit_px=round(PAN_LIMIT, 2))
    if a.ref_dir:
        rr = measure(a.ref_dir, a.ref_label, step=1)
        res['object_limit_px'] = round(ref_object_limit(rr), 1)
        res['ref_cam_max_per_frame'] = round(max(r['cam'] for r in rr), 1)
    rows = measure(a.dir, a.label, step=2); res['camera_used'] = measure.camera
    lim = res.get('object_limit_px', 1e9)
    res['cam_max_per_preview_image'] = round(max(r['cam'] for r in rows), 1)
    res['obj_max_per_preview_image'] = round(max(r['obj'] for r in rows), 1)
    res['camera_stretches'] = stretches(rows, 'cam', PAN_LIMIT)
    res['object_stretches'] = stretches(rows, 'obj', lim)
    s = json.dumps(res, indent=1)
    if a.out:
        open(a.out, 'w').write(s)
    print(s[:6000])
