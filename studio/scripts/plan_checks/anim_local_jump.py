"""Gate check G9 (shot plan revision 8, section 2.6): the local one-drawing jump test, by per-area change.

Run: python3 anim_local_jump.py [film.mp4] [--every N] [--out PREFIX]
     (defaults as anim_camera_stop.py; output out_rev8/local_jump_<film name>.txt|json)

Why. A thing that pops (grows three times wider, appears, vanishes, changes its fill) in one drawing is a jump
(the client's "no stepped growth"; plan section 2.4, revision 8: "nothing appears, vanishes, changes its fill or
grows more than 1.25 x in one drawing"). When the thing is small (the
newborn cloud at 2:02.8 in animatic v4 is 4 % of the frame) the whole-frame step and jump tests can't see it.

Method.
1. Decode the film to grey at 320x180, one image per drawing (as anim_camera_stop.py). Cells: a 16 x 9 grid of
   20 x 20 px cells (each 60 x 60 px at 1080p, 0.7 % of the frame).
2. Per drawing step i (drawing i-1 -> i) and cell c: e[i, c], what appeared or vanished. Drawing i-1 is aligned
   to drawing i by the camera's homography (LK features + RANSAC); each cell of drawing i is then matched to its best
   place in the aligned drawing i-1 within +-24 px (at 1080p), and the RMS difference of the best match is kept;
   the same the other way (what vanished). A pan, a push or a slowly moving thing finds its match; something that
   appears, vanishes, changes its fill or grows more in one step than the search reaches does not.
3. A cell spikes at step i when e[i, c] >= 10 grey levels and >= 3 x the larger of its median e over the 0.5 s
   before and over the 0.5 s after (it changes at that one step, not steadily, as rain or a crowd of rising words do).
4. Spiking cells at one step are grouped 8-connected. A group is a travelling change, and not counted, when the two
   rings of cells round it spike at the step before or after, at half its peak or more, in at least half as many
   cells as the group has (a front sweeping across, a fast object). A change that goes on at the same place in the
   next drawings (a pop followed by more growth) is still counted.
   An event is any other group of 2 or more cells, or 1 cell with e >= 40 (a single small thing moving faster than
   the search is left to the eye). A step where more than 40 % of the cells
   spike is a whole-frame jump (a cut, a fade or a dissolve). Each event: time, cells, share of the frame, box,
   peak e; and out_rev8/local_jump_<film>.jpg shows each as a before / after pair (the box plus one cell round it).
5. The fade to black at the end is skipped, and so are steps where the camera's image speed (the homography's
   median inlier displacement) is over 400 px/s: there a cell can't be followed from one
   drawing to the next at 10 drawings a second, so the test would only report the move. Those passages are listed
   for a look by eye (and a render at 30 fps is tested by the same script, where far fewer steps are that fast).
Exit status 1 when any event or whole-frame jump is found. The gate (plan section 2.6) passes when every event in the
sheet has been looked at and logged as fixed, or as a named mover with its reason (a bead faster than the search, a
word landing on its cue over 0.3 s); a subject that pops is never a pass. A planned arrival that lands in one drawing
is still a pop. Calibrated on animatic v4: it finds the rules reviewer's four local pops (0:24.6, 1:14.7, 1:57.3,
2:02.8) among 198 events (out_rev8/local_jump_animatic.txt).
"""
import os, sys, json, argparse
import numpy as np
import cv2
from scipy import ndimage

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import anim_camera_stop as G8

W, H, GX, GY = 320, 180, 16, 9
THR = 10.0
FAST = 400.0   # px/s: above this camera speed a cell can't be followed from drawing to drawing; judged by eye
CW, CH = W//GX, H//GY

def mmss(t):
    m = int(t // 60); return f'{m}:{t - 60*m:04.1f}'

R = 8          # local search, px at 320x180 (24 px at 1080p per drawing, beyond the camera's own motion)

def sim_warp(a, b):
    """drawing a warped onto drawing b by the camera's homography (LK features + RANSAC): a pan, tilt, push or zoom,
    and the perspective change of a plane seen at an angle, are taken out"""
    p = cv2.goodFeaturesToTrack(a, 300, 0.01, 6)
    if p is not None and len(p) >= 12:
        q, st, _ = cv2.calcOpticalFlowPyrLK(a, b, p, None, winSize=(15, 15), maxLevel=3)
        ok = st.ravel() == 1
        if ok.sum() >= 12:
            M, inl = cv2.findHomography(p[ok], q[ok], cv2.RANSAC, 1.5)
            if M is not None and int(inl.sum()) >= 12:
                d = float(np.median(np.hypot(*(q[ok]-p[ok]).reshape(-1, 2)[inl.ravel() == 1].T)))
                return cv2.warpPerspective(a, M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE), d
    return a, 0.0

def resid(src, dst):
    """per cell of dst: the RMS difference to its best match in src within +-R px (src already camera-aligned)"""
    P = cv2.copyMakeBorder(src, R, R, R, R, cv2.BORDER_REPLICATE).astype(np.float32)
    out = np.zeros((GY, GX), np.float32)
    for r in range(GY):
        for c in range(GX):
            t = dst[r*CH:(r+1)*CH, c*CW:(c+1)*CW].astype(np.float32)
            m = cv2.matchTemplate(P[r*CH:(r+1)*CH+2*R, c*CW:(c+1)*CW+2*R], t, cv2.TM_SQDIFF)
            out[r, c] = np.sqrt(max(float(m.min()), 0.0)/(CW*CH))
    return out

def change(a, b):
    """what appeared (cells of b not found near their place in a) or vanished (cells of a not found in b)"""
    wa, d = sim_warp(a, b)
    wb, _ = sim_warp(b, a)
    return np.maximum(resid(wa, b), resid(wb, a)), d

def cellmean(x):
    return x[:GY*CH, :GX*CW].reshape(GY, CH, GX, CW).mean(axis=(1, 3))

def sheet(V, events, path, per_row=6):
    """before / after crops round each event (the box plus one cell), labelled with its time"""
    if not events:
        return
    tiles = []
    for e in events[:180]:
        i = e['i']; x0, y0, x1, y1 = [int(v*H/1080) for v in e['box']]
        x0, y0 = max(0, x0-CW), max(0, y0-CH); x1, y1 = min(W, x1+CW), min(H, y1+CH)
        pair = [cv2.resize(V[j][y0:y1, x0:x1], (120, 80), interpolation=cv2.INTER_NEAREST) for j in (i-1, i)]
        t = np.hstack([pair[0], np.full((80, 2), 255, np.uint8), pair[1]])
        t = cv2.copyMakeBorder(t, 14, 2, 2, 2, cv2.BORDER_CONSTANT, value=0)
        cv2.putText(t, mmss(e['t']), (3, 11), cv2.FONT_HERSHEY_SIMPLEX, 0.35, 255, 1)
        tiles.append(t)
    while len(tiles) % per_row:
        tiles.append(np.zeros_like(tiles[0]))
    rows = [np.hstack(tiles[k:k+per_row]) for k in range(0, len(tiles), per_row)]
    cv2.imwrite(path, np.vstack(rows), [cv2.IMWRITE_JPEG_QUALITY, 85])

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('mp4', nargs='?', default=os.path.join(G8.STUDIO, '03-animatic', 'animatic.mp4'))
    ap.add_argument('--every', type=int, default=0)
    ap.add_argument('--out', default='')
    a = ap.parse_args()
    fps = G8.probe(a.mp4)
    every, off = (a.every, 0) if a.every else G8.detect_every(a.mp4, fps)
    dps = fps/every
    V = G8.decode(a.mp4, W, H, every, off)
    n = len(V)
    t_of = lambda i: (off + i*every)/fps
    lum = V.reshape(n, -1).mean(1)
    fade_i = n
    if lum[-1] < 12:
        k = n - 1
        while k > 0 and lum[k-1] >= lum[k] - 0.05:
            k -= 1
        fade_i = k
    E = np.zeros((n, GY, GX), np.float32)          # E[i] = what appeared or vanished from drawing i-1 to i
    CAM = np.zeros(n, np.float32)                 # camera image speed, px/s at 1080p
    for i in range(1, n):
        E[i], d = change(V[i-1], V[i])
        CAM[i] = d*1080/H*dps
    fastmask = CAM > FAST
    half = max(2, int(round(0.5*dps)))
    spike = np.zeros(E.shape, bool)
    for i in range(half+1, n-half-1):
        base = np.maximum(np.median(E[i-half:i], axis=0), np.median(E[i+1:i+1+half], axis=0))
        spike[i] = (E[i] >= THR) & (E[i] >= 3*np.maximum(base, 1.0))
    events, whole, fronts, fast_skipped = [], [], 0, 0
    s = 1080/H
    for i in range(half+1, min(n-half-1, fade_i-1)):
        J = spike[i]
        if fastmask[i]:
            if J.any():
                fast_skipped += 1
            continue
        if J.mean() > 0.40:
            whole.append(dict(t=round(t_of(i), 2), share=round(float(J.mean()), 2), peak=round(float(E[i][J].max()), 1)))
            continue
        lab, nl = ndimage.label(J, structure=np.ones((3, 3)))
        for k in range(1, nl+1):
            m = lab == k
            cells = int(m.sum()); peak = float(E[i][m].max())
            if not (cells >= 2 or peak >= 40):
                continue
            ring = ndimage.binary_dilation(m, np.ones((3, 3)), iterations=2) & ~m
            strong = lambda j: spike[j] & (E[j] >= 0.5*peak)
            moved = int((strong(i-1) & ring).sum() + (strong(i+1) & ring).sum())
            if moved >= max(1, cells/2):
                fronts += 1          # the change travels into the cells round it: a moving edge or object, not a pop
                continue
            ys, xs = np.nonzero(m)
            events.append(dict(i=i, t=round(t_of(i), 2), cells=cells, share=round(cells/(GX*GY)*100, 1),
                               box=[int(xs.min()*CW*s), int(ys.min()*CH*s), int((xs.max()+1)*CW*s), int((ys.max()+1)*CH*s)],
                               peak=round(peak, 1)))
    name = os.path.splitext(os.path.basename(a.mp4))[0]
    prefix = a.out or os.path.join(HERE, 'out_rev8', f'local_jump_{name}')
    os.makedirs(os.path.dirname(prefix), exist_ok=True)
    L = [f'G9 local one-drawing jump test: {a.mp4}',
         f'{n} drawings at {dps:.2f} per second; cells {GX} x {GY} (60 x 60 px at 1080p); camera-aligned, local search +-{R*3} px at 1080p',
         f'rule: no cell group whose content appears or vanishes in one drawing ({THR:.0f} grey levels RMS or more, 3 x its own change over the 0.5 s either side, not travelling into its neighbours at the steps either side)',
         f'\nLOCAL JUMPS ({len(events)}; each to be looked at in the sheet; box in 1080p px from the top left):']
    for e in events:
        L.append(f"  {mmss(e['t'])}: {e['cells']} cells ({e['share']} %), box x {e['box'][0]}-{e['box'][2]}, y {e['box'][1]}-{e['box'][3]}, peak {e['peak']}")
    L.append(f'\nWHOLE-FRAME JUMPS (over 40 % of cells at one step) ({len(whole)}):')
    for e in whole:
        L.append(f"  {mmss(e['t'])}: {e['share']*100:.0f} % of cells, peak {e['peak']}")
    L.append(f'\n(not counted: {fronts} travelling changes, a moving edge or object; {fast_skipped} steps with spikes while the camera moved over {FAST:.0f} px/s, not testable this way: look at those passages by eye)')
    fast_runs = []
    k = 0
    while k < n:
        if fastmask[k]:
            j = k
            while j < n and fastmask[j]:
                j += 1
            if j - k >= 3:
                fast_runs.append(f'{mmss(t_of(k))}-{mmss(t_of(j))}')
            k = j
        else:
            k += 1
    L.append('fast passages (camera over ' + f'{FAST:.0f} px/s): ' + ', '.join(fast_runs))
    verdict = 'PASS' if not events and not whole else 'FAIL'
    L.append(f'\nG9 {verdict}')
    txt = '\n'.join(L)
    print(txt)
    with open(prefix + '.txt', 'w') as f:
        f.write(txt + '\n')
    with open(prefix + '.json', 'w') as f:
        json.dump(dict(film=a.mp4, dps=dps, events=events, whole=whole, verdict=verdict), f, indent=1)
    sheet(V, events, prefix + '.jpg')
    sys.exit(0 if verdict == 'PASS' else 1)

if __name__ == '__main__':
    main()
