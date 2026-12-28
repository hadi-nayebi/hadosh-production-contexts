"""Gate check G8 (shot plan revision 8, section 2.6): the camera-stop test, by on-screen image speed.

Run: python3 anim_camera_stop.py [film.mp4] [--every N] [--out PREFIX]
     (default film: 03-animatic/animatic.mp4; --every: film frames per drawing, auto-detected if left out;
      --out: write PREFIX.txt and PREFIX.json; default out_rev8/camera_stop_<film name>)

Why. The whole-frame step and unchanged-fraction tests can't see a camera that halts while the drawing stays busy,
or a halt in a small part of a big move (animatic v4: V4-01, V4-02, V4-04, V4-05 all passed them). The client's
rule is "never move-stop-move"; the plan's rule (section 2.5, revision 8) is "the camera's image speed never falls under 10 px/s for 0.3 s or more
anywhere but the final fade, and every start is eased".
This test measures what the viewer sees: how fast the picture moves on screen.

Method.
1. Decode the film to grey at 640x360, one image per drawing (every N-th film frame; N detected from where the
   frame-to-frame change concentrates, 3 for the animatic's 10 fps drawings, 1 for a render).
2. Camera image speed per drawing step, in px/s at 1080p: up to 400 corner features (Shi-Tomasi) tracked by
   pyramidal Lucas-Kanade into the next drawing; a similarity transform (shift, scale, rotation) fitted by RANSAC
   (1 px tolerance); the image speed is the median displacement that transform gives at its inlier features. So
   the camera's own motion is measured (pans, tilts, pushes and zooms alike: a push moves features outward, which
   a whole-frame phase correlation, translation only, reads as 0), and a moving subject is an outlier, not the
   camera. With fewer than 12 inliers (a flat frame) the whole-frame phase correlation (Hanning window) stands in;
   its response is reported (under 0.3 it is not to be trusted).
3. A stop: a stretch of 0.3 s or more (from the last drawing step above the threshold to the next one, so at
   10 drawings a second two steps in a row) in which the camera image speed is under 10 px/s, anywhere but the
   fade to black (a slow ease down into a halt and up again is a stop as much as a move-stop-move; the fastest
   speed in the 1.2 s before and after is reported). The film's first frames count (the opening must already
   move). A stretch that reaches the fade to black is not a stop.
   Each stop is classed by the 90th percentile of the raw feature motion: under 40 px/s a "picture stop" (nothing
   on screen moves either); otherwise a "camera hold under a moving subject" (the camera halts while, say, the
   wall swells). Both fail: the plan's rule is that the camera never stops. A stretch whose whole-frame step is 4
   or more is a fast sweep past a near surface (the fit follows the far features) and is listed, not counted.
4. An unease start: one drawing step in which the image speed rises from under 10 px/s to more than 30 px/s (an
   eased start from rest takes 0.3 s or more to reach that; the v4 end rise jumped 0 -> 68 px/s in one drawing).
   Also listed: steps whose speed jumps by more than 120 px/s and 2.5 x in one drawing (a one-drawing lurch).
5. For each stop: its time, length, slowest speed, the fit's inlier count, the whole-frame step (mean |grey diff|
   at 320x180) as context (a stop with steps over 1.0 has something else moving, but the camera has still halted).
6. Revision 8.2 (R82-11, V6-22): beside the corner-feature fit, the median dense optical flow (Farneback) over textured
   pixels (gradient in the top 30 % of the frame and over 6 levels/px). Where the fit's inliers cover under 20 % of the
   frame (their convex hull: e.g. a band of far, near-still horizon lights during a climb) and the textured flow, confirmed
   by the whole-frame phase correlation (response 0.2 or more, within a factor 2), is over 3 x the fit and over 30 px/s,
   the textured flow stands for that step (marked "tex" in the table). Where the fit and the textured flow disagree by
   over 60 % and the phase response is under 0.12, the step is listed as not measurable, with both values (C14's descent
   over re-placed rain beads); such steps are not counted as stops or starts on the fit's value alone.
Fails (exit 1) when any stop or unease start is found. Calibrated on animatic v4: it finds every stop the rules reviewer
measured (V4-01, V4-02, V4-04, V4-05, V4-28) and five more, 13 stops and 4 uneased starts (out_rev8/camera_stop_animatic.txt).
"""
import os, sys, json, subprocess, argparse
import numpy as np
import cv2

HERE = os.path.dirname(os.path.abspath(__file__))
STUDIO = os.path.normpath(os.path.join(HERE, '..', '..'))
W, H = 640, 360
STOP_V, MOVE_V, STOP_LEN, CTX = 10.0, 40.0, 0.3, 1.2
START_JUMP = 30.0

def mmss(t):
    m = int(t // 60); return f'{m}:{t - 60*m:04.1f}'

def probe(mp4):
    out = subprocess.run(['ffprobe', '-v', 'error', '-select_streams', 'v:0', '-show_entries',
                          'stream=r_frame_rate,nb_frames', '-of', 'json', mp4], capture_output=True, text=True, check=True)
    s = json.loads(out.stdout)['streams'][0]
    a, b = s['r_frame_rate'].split('/')
    return float(a)/float(b)

def decode(mp4, w, h, every=1, offset=0):
    vf = f'scale={w}:{h},format=gray'
    if every > 1:
        vf = f"select='eq(mod(n\\,{every})\\,{offset})'," + vf
    p = subprocess.run(['ffmpeg', '-loglevel', 'error', '-i', mp4, '-vf', vf, '-vsync', '0', '-f', 'rawvideo', '-'],
                       capture_output=True, check=True)
    return np.frombuffer(p.stdout, np.uint8).reshape(-1, h, w)

def detect_every(mp4, fps):
    """film frames per drawing and the phase at which drawings change (from the first 60 s at 160x90)"""
    V = decode(mp4, 160, 90)[:int(60*fps)].astype(np.int16)
    d = np.abs(np.diff(V, axis=0)).mean(axis=(1, 2))      # d[i] = change from frame i to i+1
    for n in (1, 2, 3, 4, 5, 6):
        ph = np.array([d[k::n].mean() for k in range(n)])
        if n == 1:
            continue
        k = int(ph.argmax())
        others = np.delete(ph, k)
        if ph[k] > 20*max(others.max(), 1e-3):
            # change happens from frame n*j+k to n*j+k+1, so a new drawing starts at frames = (k+1) mod n
            return n, (k+1) % n
    return 1, 0

def speeds(V, dps):
    """per step i (drawing i -> i+1), all px/s at 1080p:
    camera image speed (LK similarity fit, median displacement at its inliers; the whole-frame phase correlation
    where fewer than 12 inliers), inlier count, whole-frame phase speed and its response"""
    n = len(V)
    gwin = cv2.createHanningWindow((W, H), cv2.CV_32F)
    scale = 1080.0/H*dps
    out = np.zeros((n-1, 9), np.float32)
    for i in range(n-1):
        a, b = V[i], V[i+1]
        (gx, gy), gr = cv2.phaseCorrelate(a.astype(np.float32), b.astype(np.float32), gwin)
        g = float(np.hypot(gx, gy))*scale
        v, ni, p90 = g, 0, g
        hull = 0.0
        # revision 8.2: textured-pixel dense flow
        fl_ = cv2.calcOpticalFlowFarneback(a, b, None, 0.5, 4, 21, 3, 5, 1.1, 0)
        gm = np.hypot(cv2.Sobel(a, cv2.CV_32F, 1, 0, ksize=3), cv2.Sobel(a, cv2.CV_32F, 0, 1, ksize=3))
        tm = (gm > max(6.0*8, float(np.percentile(gm, 70))))
        vt = float(np.median(np.hypot(fl_[..., 0], fl_[..., 1])[tm]))*scale if tm.sum() > 200 else g
        p = cv2.goodFeaturesToTrack(a, 400, 0.01, 8)
        if p is not None and len(p) >= 12:
            q, st, _ = cv2.calcOpticalFlowPyrLK(a, b, p, None, winSize=(21, 21), maxLevel=3)
            ok = st.ravel() == 1
            if ok.sum() >= 12:
                fl = np.hypot(*(q[ok]-p[ok]).reshape(-1, 2).T)
                p90 = float(np.percentile(fl, 90))*scale
                M, inl = cv2.estimateAffinePartial2D(p[ok], q[ok], method=cv2.RANSAC, ransacReprojThreshold=1.0)
                if M is not None and int(inl.sum()) >= 12:
                    P = p[ok][inl.ravel() == 1].reshape(-1, 2)
                    D = P @ M[:, :2].T + M[:, 2] - P
                    v, ni = float(np.median(np.hypot(D[:, 0], D[:, 1])))*scale, int(inl.sum())
                    if len(P) >= 3:
                        hull = float(cv2.contourArea(cv2.convexHull(P.astype(np.float32))))/(W*H)
        vfit = v
        src = 0.0                          # 0 the fit (or phase where flat), 1 the textured flow, 2 not measurable
        if ni >= 12 and hull < 0.20 and vt > max(3.0*v, 30.0) and gr >= 0.2 and 0.5 <= g/max(vt, 1e-3) <= 2.0:
            v, src = vt, 1.0
        elif ni >= 12 and gr < 0.12 and abs(v-vt) > 0.6*max(v, vt) and max(v, vt) > 30.0:
            src = 2.0
        out[i] = (v, ni, g, gr, p90, vt, hull, src, vfit)
    return out

def runs(mask):
    r, k = [], 0
    while k < len(mask):
        if mask[k]:
            j = k
            while j < len(mask) and mask[j]:
                j += 1
            r.append((k, j)); k = j
        else:
            k += 1
    return r

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('mp4', nargs='?', default=os.path.join(STUDIO, '03-animatic', 'animatic.mp4'))
    ap.add_argument('--every', type=int, default=0)
    ap.add_argument('--out', default='')
    a = ap.parse_args()
    fps = probe(a.mp4)
    if a.every:
        every, off = a.every, 0
    else:
        every, off = detect_every(a.mp4, fps)
    dps = fps/every
    V = decode(a.mp4, W, H, every, off)
    small = np.stack([cv2.resize(v, (320, 180), interpolation=cv2.INTER_AREA) for v in V]).astype(np.int16)
    step = np.abs(np.diff(small, axis=0)).mean(axis=(1, 2))
    lum = small.mean(axis=(1, 2))
    S = speeds(V, dps)
    v = S[:, 0]
    t_of = lambda i: (off + i*every)/fps          # time of drawing i
    # the fade to black: the last stretch where mean luminance falls steadily to near black
    fade_i = len(V)
    if lum[-1] < 12:
        k = len(lum) - 1
        while k > 0 and lum[k-1] >= lum[k] - 0.05:
            k -= 1
        fade_i = k
    dt = 1.0/dps
    ctx = int(round(CTX*dps))
    stops, sweeps = [], []
    unmeas = [i for i in range(len(v)) if S[i, 7] == 2.0]
    texd = [i for i in range(len(v)) if S[i, 7] == 1.0]
    for k, j in runs((v < STOP_V) & (S[:, 7] != 2.0)):
        length = (j - k + 1)*dt          # from the last step above the threshold to the next one
        if length < STOP_LEN - 1e-6:
            continue
        if j >= fade_i - 1:
            continue
        before = v[max(0, k-ctx):k]
        after = v[j:j+ctx]
        if True:   # every stretch counts; the speeds either side are reported
            p90 = float(np.median(S[k:j, 4]))
            stp = float(step[k:j].max())
            if p90 < MOVE_V:
                kind = 'picture stop'
            elif stp < 4.0:
                kind = 'camera hold under a moving subject'
            else:
                kind = None            # a fast sweep with parallax: the majority of features far and slow; listed only
            if kind is None:
                sweeps.append(dict(t0=round(t_of(k), 2), t1=round(t_of(j), 2), step=round(stp, 2)))
                continue
            stops.append(dict(kind=kind, p90=round(p90, 0),t0=round(t_of(k), 2), t1=round(t_of(j), 2), len=round(length, 2),
                              slowest=round(float(v[k:j].min()), 1), cells=int(S[k:j, 1].min()),
                              step=[round(float(step[k:j].min()), 2), round(float(step[k:j].max()), 2)],
                              before=round(float(before.max()) if before.size else 0.0, 0),
                              after=round(float(after.max()), 0), film_start=(k == 0)))
    starts, lurches = [], []
    for i in range(1, len(v)):
        if i >= fade_i - 1:
            break
        if v[i-1] < STOP_V and v[i] > START_JUMP and S[i-1, 7] != 2.0 and S[i, 7] != 2.0:
            starts.append(dict(t=round(t_of(i), 2), frm=round(float(v[i-1]), 1), to=round(float(v[i]), 1)))
        if v[i] - v[i-1] > 120 and v[i] > 2.5*max(v[i-1], 1.0) and S[i, 1] >= 4 and S[i-1, 1] >= 4:
            lurches.append(dict(t=round(t_of(i), 2), frm=round(float(v[i-1]), 0), to=round(float(v[i]), 0)))
    name = os.path.splitext(os.path.basename(a.mp4))[0]
    prefix = a.out or os.path.join(HERE, 'out_rev8', f'camera_stop_{name}')
    os.makedirs(os.path.dirname(prefix), exist_ok=True)
    L = []
    L.append(f'G8 camera-stop test: {a.mp4}')
    L.append(f'{len(V)} drawings at {dps:.2f} per second (every {every} film frames, offset {off}); fade from {mmss(t_of(fade_i)) if fade_i < len(V) else "none"}')
    L.append(f'rule: no stretch of {STOP_LEN} s or more under {STOP_V:.0f} px/s (fade excepted); '
             f'no one-drawing start from under {STOP_V:.0f} to over {START_JUMP:.0f} px/s')
    L.append(f'image speed: median {np.median(v):.0f} px/s; drawings under {STOP_V:.0f} px/s: {(v < STOP_V).sum()} of {len(v)}')
    L.append(f'\nSTOPS ({len(stops)}):')
    for s in stops:
        L.append(f"  {mmss(s['t0'])}-{mmss(s['t1'])} ({s['len']:.1f} s) {s['kind']}{' [film start]' if s['film_start'] else ''}: slowest {s['slowest']} px/s, "
                 f"inliers {s['cells']}, step {s['step'][0]}-{s['step'][1]}, before up to {s['before']:.0f}, after up to {s['after']:.0f} px/s")
    L.append(f'\nNot counted (a fast sweep: the camera fit follows far, slow features while a near surface sweeps; whole-frame step 4 or more) ({len(sweeps)}):')
    for s in sweeps:
        L.append(f"  {mmss(s['t0'])}-{mmss(s['t1'])}, step up to {s['step']}")
    L.append(f'\nUNEASED STARTS ({len(starts)}):')
    for s in starts:
        L.append(f"  {mmss(s['t'])}: {s['frm']} -> {s['to']} px/s in one drawing")
    L.append(f'\nONE-DRAWING LURCHES (listed, judge by eye) ({len(lurches)}):')
    for s in lurches:
        L.append(f"  {mmss(s['t'])}: {s['frm']:.0f} -> {s['to']:.0f} px/s")
    L.append(f'\nTEXTURED FLOW STOOD FOR THE FIT (inliers on under 20 % of the frame, confirmed by phase) ({len(texd)}):')
    for i in texd:
        L.append(f"  {mmss(t_of(i))}: fit {S[i, 8]:.0f} -> textured flow {S[i, 5]:.0f} px/s (phase {S[i, 2]:.0f}, response {S[i, 3]:.2f}, hull {S[i, 6]:.2f})")
    L.append(f'\nNOT MEASURABLE (fit and textured flow disagree, phase response under 0.12; listed, judge by eye) ({len(unmeas)}):')
    for i in unmeas:
        L.append(f"  {mmss(t_of(i))}: fit {S[i, 0]:.0f}, textured flow {S[i, 5]:.0f} px/s, phase response {S[i, 3]:.2f}")
    verdict = 'PASS' if not stops and not starts else 'FAIL'
    L.append(f'\nG8 {verdict}')
    txt = '\n'.join(L)
    print(txt)
    with open(prefix + '.txt', 'w') as f:
        f.write(txt + '\n')
    np.save(prefix + '_speed.npy', np.column_stack([[t_of(i) for i in range(len(v))], S, step]))
    with open(prefix + '.json', 'w') as f:
        json.dump(dict(film=a.mp4, dps=dps, every=every, offset=off, stops=stops, uneased_starts=starts,
                       lurches=lurches, verdict=verdict), f, indent=1)
    sys.exit(0 if verdict == 'PASS' else 1)

if __name__ == '__main__':
    main()
