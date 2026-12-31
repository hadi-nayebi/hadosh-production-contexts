"""Moving test 3 (review-proof-v2 section 7): the KF20 region move on the layout's own path and timing (film
75.40-77.37, frames/kf20/f001..f060.png, cameras in frames/kf20/build.json). Measures:
  times          render seconds a frame (budget 25 s)
  image motion   px/s of the scene on screen: (a) predicted, the p95 screen motion of a ground grid under the frame's
                 cameras (as path3 measures a leg); (b) measured, block phase correlation between consecutive frames
                 in the land band (median and p95 of the 8x4 blocks' shifts)
  shimmer        the 2.3 px lights under that motion: local maxima in the land band, matched frame to frame after the
                 block's own measured shift (within 3 px); for matched lights, |log(peak ratio)| less its block's median
                 (the wave and the far-town rise are smooth per block, a shimmer is per light): median and p90 per step;
                 plus sky flicker (levels)
  wave           around our station (tracked on screen from the cameras), the light in screen rings of 40-120, 120-240,
                 240-480, 480-900 px: the frame each ring reaches half of its rise; the front's travel = last minus first
  far towns      the band from 6 to 70 px under the horizon (from each frame's pitch), its small-point energy per frame:
                 the largest single-frame relative step and the frames over which it rises
Writes renders/moving_test_kf20.json and the 720p / 1080p encodes.
usage: python3 panalyze3.py"""
import os
import json
import math
import subprocess
import numpy as np
from PIL import Image
from scipy import ndimage as ndi

PROOF = '/home/claude/q4/wt/studio/04-style/directions/proof'
FD = f'{PROOF}/frames/kf20'
W, H = 1920, 1080


def lum8(a):
    return 0.2126 * a[..., 0] + 0.7152 * a[..., 1] + 0.0722 * a[..., 2]


def cam_basis(b, p):
    b, p = math.radians(b), math.radians(p)
    f = np.array([math.sin(b) * math.cos(p), math.cos(b) * math.cos(p), math.sin(p)])
    r = np.array([math.cos(b), -math.sin(b), 0.0])
    u = np.cross(r, f)
    return f, r, u


def project(P, c):
    f, r, u = cam_basis(c['bearing'], c['pitch'])
    fpx = c['lens'] / 36.0 * W
    d = P - np.array(c['pos'])
    z = d @ f
    return W / 2 + (d @ r) / z * fpx, H / 2 - (d @ u) / z * fpx, z


def phase_shift(a, b):
    A = np.fft.fft2(a - a.mean()); B = np.fft.fft2(b - b.mean())
    R = A * np.conj(B); R /= np.maximum(np.abs(R), 1e-9)
    r = np.fft.ifft2(R).real
    i, j = np.unravel_index(np.argmax(r), r.shape)
    if i > a.shape[0] // 2:
        i -= a.shape[0]
    if j > a.shape[1] // 2:
        j -= a.shape[1]
    return -i, -j                    # shift of b relative to a (rows, cols)


def main():
    B = json.load(open(f'{FD}/build.json'))
    cams = B['cams']
    times = json.load(open(f'{FD}/times.json'))
    tv = np.array([times[k] for k in sorted(times, key=int)])
    files = sorted(f for f in os.listdir(FD) if f.startswith('f') and f.endswith('.png'))
    n = len(files)
    Lm = [lum8(np.asarray(Image.open(f'{FD}/{f}').convert('RGB')).astype(np.float32)) for f in files]
    # ---- predicted image motion: a ground grid in front of the key camera, p95 screen step per frame
    gx, gy = np.meshgrid(np.linspace(-90000, 40000, 140), np.linspace(-30000, 160000, 160))
    G = np.stack([gx.ravel(), gy.ravel(), np.zeros(gx.size)], 1)
    pred = []
    for i in range(n - 1):
        u1, v1, z1 = project(G, cams[i]); u2, v2, z2 = project(G, cams[i + 1])
        ok = (z1 > 0) & (z2 > 0) & (u1 > 0) & (u1 < W) & (v1 > 0) & (v1 < H)
        pred.append(float(np.percentile(np.hypot(u2[ok] - u1[ok], v2[ok] - v1[ok]), 95)) * 30.0 if ok.sum() > 50 else 0.0)
    pred = np.array(pred)
    st_px = np.array([c['stations_px'] for c in cams])           # (n, 2 stations, 2)
    st_speed = np.hypot(*np.diff(st_px, axis=0).transpose(2, 0, 1)) * 30.0
    # ---- measured image motion and shimmer: every 2.3 px light (a local maximum 18 levels over its 7x7 surround) in
    # frame i is carried to frame i+1 through the two cameras (back-projected onto the ground, curvature included, then
    # projected), matched within 2.5 px; image motion = the matched lights' displacement; shimmer = each matched light's
    # flux change (5x5 sum over a 9 px background) less the median change of its 240x180 px block (the wave and the far
    # rise are smooth per block; a shimmer is per light)
    R_EFF = 4.0 * 6371000.0
    CP0 = np.array(cams[30]['pos'][:2])
    # the visible horizon: the pitch plus the dip of the horizon at the camera's height (curvature at 4 R, as built)
    # the visible horizon: the terrain mesh's far edge (420 km from the key's camera, the drop at 4 R) under the pitch
    hz_v = [H / 2 + math.tan(math.radians(c['pitch']) + math.atan((c['pos'][2] + 420000.0 ** 2 / (2 * 4 * 6371000.0)) / 420000.0)) * (c['lens'] / 36.0 * W) for c in cams]

    def lights(L):
        bg = ndi.uniform_filter(L, 7)
        mx = ndi.maximum_filter(L, 3)
        yy, xx = np.where((L == mx) & (L - bg > 18.0))
        fl = ndi.uniform_filter(np.clip(L - ndi.uniform_filter(L, 9), 0, None), 5) * 25
        return xx.astype(float), yy.astype(float), fl[yy, xx]

    def to_ground(c, u, v):
        f, r, up = cam_basis(c['bearing'], c['pitch'])
        fpx = c['lens'] / 36.0 * W
        d = f[None] + ((u - W / 2) / fpx)[:, None] * r[None] - ((v - H / 2) / fpx)[:, None] * up[None]
        p0 = np.array(c['pos'])
        t = -p0[2] / np.minimum(d[:, 2], -1e-6)
        for _ in range(3):
            P = p0[None] + d * t[:, None]
            zc = -((P[:, 0] - CP0[0]) ** 2 + (P[:, 1] - CP0[1]) ** 2) / (2 * R_EFF)
            t = (zc - p0[2]) / np.minimum(d[:, 2], -1e-6)
        return p0[None] + d * t[:, None]
    from scipy.spatial import cKDTree
    meas_med, meas_p95, shim_med, shim_p90, n_match = [], [], [], [], []
    LT = [lights(l) for l in Lm]
    for i in range(n - 1):
        xa, ya, fa = LT[i]; xb, yb, fb = LT[i + 1]
        sel = (ya > hz_v[i] + 8) & (fa > 30)
        xa, ya, fa = xa[sel], ya[sel], fa[sel]
        Pg = to_ground(cams[i], xa, ya)
        u2, v2, z2 = project(Pg, cams[i + 1])
        tr = cKDTree(np.stack([xb, yb], 1))
        d, j = tr.query(np.stack([u2, v2], 1), distance_upper_bound=2.5)
        ok = np.isfinite(d) & (z2 > 0)
        n_match.append(int(ok.sum()))
        if ok.sum() < 20:
            meas_med.append(float('nan')); meas_p95.append(float('nan')); shim_med.append(float('nan')); shim_p90.append(float('nan'))
            continue
        disp = np.hypot(xb[j[ok]] - xa[ok], yb[j[ok]] - ya[ok]) * 30.0
        meas_med.append(float(np.median(disp))); meas_p95.append(float(np.percentile(disp, 95)))
        # flux of an isolated light (no other light within 12 px in either frame) summed over a 15x15 window round it
        # (a motion-blurred 2.3 px light is a streak up to ~25 px long at the fastest step: a peak or a 5x5 sum is not
        # its brightness), the window centred on the light in frame i and on its carried position in frame i+1
        ta = cKDTree(np.stack([xa, ya], 1))
        iso_a = np.array([len(q) == 1 for q in ta.query_ball_point(np.stack([xa, ya], 1), 12.0)])
        iso_b = np.array([len(q) == 1 for q in tr.query_ball_point(np.stack([u2, v2], 1), 12.0)])
        ok2 = ok & iso_a & iso_b & (u2 > 10) & (u2 < W - 10) & (v2 > 10) & (v2 < H - 10)
        ha = np.clip(Lm[i] - ndi.uniform_filter(Lm[i], 21), 0, None); hb = np.clip(Lm[i + 1] - ndi.uniform_filter(Lm[i + 1], 21), 0, None)
        Sa = ndi.uniform_filter(ha, 15) * 225; Sb = ndi.uniform_filter(hb, 15) * 225
        if ok2.sum() < 10:
            shim_med.append(float('nan')); shim_p90.append(float('nan'))
            continue
        fa2 = Sa[ya[ok2].astype(int), xa[ok2].astype(int)]
        fb2 = Sb[np.round(v2[ok2]).astype(int), np.round(u2[ok2]).astype(int)]
        lr = np.log(np.maximum(fb2, 1.0) / np.maximum(fa2, 1.0))
        ok = ok2
        bid = (xa[ok] // 240).astype(int) * 100 + (ya[ok] // 180).astype(int)
        dev = np.zeros_like(lr)
        for bb in np.unique(bid):
            m = bid == bb
            dev[m] = np.abs(lr[m] - np.median(lr[m]))
        shim_med.append(float(np.median(dev))); shim_p90.append(float(np.percentile(dev, 90)))
    sky = [l[20:200, 100:1820] for l in Lm]
    sky_d = [float(np.mean(np.abs(sky[i + 1] - sky[i]))) for i in range(n - 1)]
    ft = lambda f: round(75.40 + (f - 1) / 30.0, 3)   # noqa: E731
    # ---- the wave round our station (station 0: ours on the coast)
    rings = [(40, 120), (120, 240), (240, 480), (480, 900)]
    yy, xx = np.mgrid[0:H, 0:W]
    ring_e = np.zeros((n, len(rings)))
    for i in range(n):
        sx, sy = st_px[i, 0]
        r = np.hypot(xx - sx, yy - sy)
        L = Lm[i]
        hp = np.clip(L - ndi.uniform_filter(L, 7) - 12.0, 0, None)
        for k, (r0, r1) in enumerate(rings):
            m = (r >= r0) & (r < r1) & (yy > hz_v[i] + 6)
            ring_e[i, k] = hp[m].sum() / max(m.sum(), 1)
    half = []
    for k in range(len(rings)):
        e = ring_e[:, k]
        lo, hi = e[:10].mean(), e[-8:].max()
        idx = np.where(e >= lo + 0.5 * (hi - lo))[0]
        half.append(int(idx[0]) + 1 if len(idx) else None)
    # ---- far towns
    far = []
    for i in range(n):
        v0 = int(hz_v[i] + 6); v1 = int(hz_v[i] + 70)
        c = Lm[i][max(v0, 0):max(v1, 1), 0:1300]
        far.append(float(np.clip(c - ndi.uniform_filter(c, 5) - 10.0, 0, None).sum()))
    far = np.array(far)
    far_step = np.diff(far) / np.maximum(far[:-1], 1.0)
    fl, fh = far[:8].mean(), far.max()
    f10 = int(np.argmax(far >= fl + 0.1 * (fh - fl))) + 1
    f90 = int(np.argmax(far >= fl + 0.9 * (fh - fl))) + 1
    # ---- the wave and the far towns apart from the move: the control pass (key camera held, film time running,
    # frames/kf20_control f010-f048 = film 75.70-76.97, no blur, 8 spp)
    CD = f'{PROOF}/frames/kf20_control'
    ctl = None
    if os.path.isdir(CD):
        cf = sorted(f for f in os.listdir(CD) if f.endswith('.png'))
        if cf:
            fr_ = [int(f[1:4]) for f in cf]
            LC = [lum8(np.asarray(Image.open(f'{CD}/{f}').convert('RGB').resize((1920, 1080), Image.LANCZOS)).astype(np.float32)) for f in cf]
            kcam = cams[30]
            hzk = hz_v[30]
            rings2 = [(30, 90), (90, 200), (200, 400), (400, 800)]
            res = {}
            for si, nm in ((0, 'ours (coast)'), (1, 'inland')):
                sx, sy = kcam['stations_px'][si]
                r = np.hypot(xx - sx, yy - sy)
                E = np.zeros((len(LC), len(rings2)))
                for i, L in enumerate(LC):
                    hp = np.clip(L - ndi.uniform_filter(L, 7) - 12.0, 0, None)
                    for k, (r0, r1) in enumerate(rings2):
                        m = (r >= r0) & (r < r1) & (yy > hzk + 6)
                        E[i, k] = hp[m].sum() / max(m.sum(), 1)
                hf = []
                for k in range(len(rings2)):
                    e = E[:, k]; lo, hi = e[:3].mean(), e.max()
                    idx = np.where(e >= lo + 0.5 * (hi - lo))[0]
                    hf.append(fr_[int(idx[0])] if len(idx) and hi > lo * 1.05 else None)
                res[nm] = dict(rings_px=rings2, half_rise_frame=hf, half_rise_film_s=[ft(h) if h else None for h in hf])
            # the lines' wave: warm line pixels (R over B by 40+, L over 0.22) per frame, the frames of its 10-90 % rise
            warm = []
            for f in cf:
                a_ = np.asarray(Image.open(f'{CD}/{f}').convert('RGB').resize((1920, 1080), Image.LANCZOS)).astype(np.float32)
                Lw = lum8(a_) / 255.0
                warm.append(int(((a_[..., 0] - a_[..., 2] > 40) & (Lw > 0.22) & (yy > hzk + 6)).sum()))
            warm = np.array(warm, float)
            w10 = fr_[int(np.argmax(warm >= warm[0] + 0.1 * (warm.max() - warm[0])))]
            w90 = fr_[int(np.argmax(warm >= warm[0] + 0.9 * (warm.max() - warm[0])))]
            res['lines_warm_px'] = dict(rise_10_90_frames=[w10, w90], rise_10_90_film_s=[ft(w10), ft(w90)], frames=w90 - w10, counts=warm.astype(int).tolist())
            band = []
            for L in LC:
                c = L[int(hzk + 1):int(hzk + 81), 0:1300]          # the far towns are hazed: points 3 levels over their 5x5 mean
                band.append(float(np.clip(c - ndi.uniform_filter(c, 5) - 3.0, 0, None).sum()))
            band = np.array(band)
            stp = np.diff(band) / np.maximum(band[:-1], 1.0)
            allh = [h for k_, v in res.items() if k_ != 'lines_warm_px' for h in v['half_rise_frame'] if h]
            ctl = dict(frames=[fr_[0], fr_[-1]], film_s=[ft(fr_[0]), ft(fr_[-1])], wave=res,
                       wave_travel_frames=(max(allh) - min(allh)) if allh else None,
                       far_band=dict(max_single_frame_step=round(float(stp.max()), 4), energy=band.round(1).tolist(),
                                     rise_10_90_film_s=[ft(fr_[int(np.argmax(band >= band[:5].mean() + q * (band.max() - band[:5].mean())))]) for q in (0.1, 0.9)]))
    for (name, extra) in (('moving_test_kf20_720p.mp4', ['-vf', 'scale=1280:720:flags=lanczos', '-crf', '23']), ('moving_test_kf20_1080p.mp4', ['-crf', '18'])):
        subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-framerate', '30', '-i', f'{FD}/f%03d.png'] + extra[:-2] + ['-c:v', 'libx264'] + extra[-2:] +
                       ['-preset', 'slow', '-pix_fmt', 'yuv420p', f'{PROOF}/renders/{name}'], check=False)
    out = dict(frames=n, film_s=[75.40, 77.37], path='layout keys3 KF19->KF20->KF21 (path3 Hermite + PCHIP image-travel timing), re-anchored on the proof KF20 framing',
               render_s=dict(mean=round(float(tv.mean()), 2), max=float(tv.max()), min=float(tv.min()), budget=25.0),
               image_motion_px_s=dict(predicted_ground_p95=dict(mean=round(float(pred.mean())), max=round(float(pred.max()))),
                                      stations_on_screen=dict(mean=round(float(np.nanmean(st_speed))), max=round(float(np.nanmax(st_speed)))),
                                      measured_lights_median=dict(mean=round(float(np.nanmean(meas_med))), max=round(float(np.nanmax(meas_med)))),
                                      measured_lights_p95=dict(mean=round(float(np.nanmean(meas_p95))), max=round(float(np.nanmax(meas_p95))))),
               shimmer=dict(matched_lights_per_step=int(np.median(n_match)), abs_log_flux_dev_median=round(float(np.nanmedian(shim_med)), 4),
                            abs_log_flux_dev_p90=dict(median=round(float(np.nanmedian(shim_p90)), 4), max=round(float(np.nanmax(shim_p90)), 4)),
                            sky_change_levels=dict(mean=round(float(np.mean(sky_d)), 3), max=round(float(np.max(sky_d)), 3))),
               wave=dict(word_multiplied=[75.85, 76.37], rings_px=rings, half_rise_frame=half, half_rise_film_s=[ft(h) if h else None for h in half],
                         travel_frames=(max(h for h in half if h) - min(h for h in half if h)) if all(half) else None),
               far_towns=dict(max_single_frame_step=round(float(far_step.max()), 4), rise_10_90_frames=[f10, f90], rise_10_90_film_s=[ft(f10), ft(f90)],
                              phrase_end_power=77.84),
               control_fixed_camera=ctl)
    json.dump(dict(summary=out, pred=pred.tolist(), meas_med=meas_med, meas_p95=meas_p95, shim_p90=shim_p90, ring_e=ring_e.tolist(), far=far.tolist(),
                   times=tv.tolist(), sky=sky_d), open(f'{PROOF}/renders/moving_test_kf20.json', 'w'), indent=1)
    print(json.dumps(out, indent=1))


if __name__ == '__main__':
    main()
