"""Revision 7: the measurements of animatic v3 that revision 7's checks are calibrated on.
Run: python3 r7_measure_v3.py [raw]    (raw: 320x180 grey, every 3rd film frame; made with ffmpeg if absent)

1. The rules reviewer's v3 stillness measure (review-rules-v3.md, "Unchanged fraction"): for every 2.0 s
   window of the 10 fps drawing sequence (21 drawings), the share of pixels whose range over the window stays
   under 10 levels (u10) and under 6 (u6). Printed for the stretches revision 7 changes, so r7_stillness.py can
   be calibrated on them (the night land 1:15.5-1:19.1, the board 1:37-1:51.6, Act 4's plain 2:03.2-2:05.8).
2. The whole-frame step (mean |difference| per 0.1 s and the share of pixels changing more than 6 levels): the
   reviewer's fade / wipe / jump evidence (1:14.8-1:15.4, 1:19.2-1:20.1, 2:02.8-2:03.2, 0:35.0-0:35.6).
3. Phase-correlated image speed (px/s at 1080p) over 0:33.5-0:36.5 (the halt between C3 and C4, V3-05) and
   1:30.4-1:36.0 (the paper: halt, whip, tilt, V3-03).
4. The hero line's contrast at 0:02.2-0:02.7 (V3-19) and "river"'s at 2:21-2:24.4 (V3-21), from the full-size
   board frames (03-animatic/frames, 1536x960 with the 1280x720 film frame inside): glyph core against the local
   background's median and 85th percentile, in the glyph boxes the editor's measure pass logged.
"""
import os, sys, subprocess, json, glob
import numpy as np
from colours import lum

HERE = os.path.dirname(os.path.abspath(__file__))
STUDIO = os.path.join(HERE, '..', '..')
MP4 = os.path.join(STUDIO, '03-animatic', 'animatic.mp4')
RAW = sys.argv[1] if len(sys.argv) > 1 else '/tmp/r7_v3_320.raw'
W, H, FPS = 320, 180, 10.0

def load():
    if not os.path.exists(RAW):
        with open(RAW, 'wb') as f:
            subprocess.run(['ffmpeg', '-loglevel', 'error', '-i', MP4, '-vf',
                            "select='not(mod(n\\,3))',scale=320:180,format=gray", '-vsync', '0', '-f', 'rawvideo', '-'],
                           stdout=f, check=True)
    a = np.fromfile(RAW, np.uint8)
    return a.reshape(-1, H, W).astype(np.int16)

def mmss(t): m = int(t//60); return f'{m}:{t-60*m:04.1f}'

def unchanged(V, t0, t1, thr):
    out = []
    for t in np.arange(t0, t1-2.0+1e-6, 0.1):
        i = int(round(t*FPS)); blk = V[i:i+21]
        rng = blk.max(0)-blk.min(0)
        out.append((t, float((rng < thr).mean())))
    return out

def phase_speed(V, t):
    i = int(round(t*FPS)); a, b = V[i].astype(float), V[i+1].astype(float)
    A, B = np.fft.fft2(a-a.mean()), np.fft.fft2(b-b.mean())
    R = A*np.conj(B); R /= np.abs(R)+1e-9
    r = np.fft.ifft2(R).real; y, x = np.unravel_index(np.argmax(r), r.shape)
    if y > H//2: y -= H
    if x > W//2: x -= W
    return np.hypot(x, y)*(1080/H)*FPS, r.max()

if __name__ == '__main__':
    V = load()
    print(f'animatic v3: {len(V)} drawings at 10 fps ({len(V)/FPS:.1f} s)')
    print('\n1. unchanged fraction per 2.0 s window (u10, u6): the stretches revision 7 changes')
    for a, b, what in ((14.0, 20.0, 'line 5 (control: the 2024 sheet)'), (33.0, 37.0, 'the C3-C4 junction'),
                       (74.0, 84.0, 'line 25: the fade, the night land, the veil'), (90.0, 97.0, 'the title and the rise'),
                       (96.0, 112.0, 'the board, lines 29-32'), (118.0, 128.0, 'the seed, the film, the plain')):
        u10 = unchanged(V, a, b, 10); u6 = unchanged(V, a, b, 6)
        k = int(np.argmax([u for _, u in u10]))
        over70 = [t for t, u in u10 if u > 0.70]
        print(f'  {what:45s} {mmss(a)}-{mmss(b)}: max u10 {u10[k][1]:.2f} at {mmss(u10[k][0])}, max u6 {max(u for _, u in u6):.2f}; '
              f'windows over 0.70 (u10): {len(over70)}' + (f' ({mmss(over70[0])}-{mmss(over70[-1]+2.0)})' if over70 else ''))
    print('\n2. whole-frame steps per 0.1 s (mean |diff|, share of pixels changing > 6 levels)')
    for a, b, what in ((34.6, 36.2, 'V3-05 halt'), (74.6, 75.9, 'V3-06 fade'), (79.0, 80.3, 'V3-06 veil'),
                       (88.2, 89.3, 'V3-17 window dive'), (89.6, 90.2, 'V3-03 arrival'), (92.0, 93.6, 'V3-03 whip'),
                       (122.6, 123.4, 'V3-02 film wipe')):
        row = []
        for t in np.arange(a, b, 0.1):
            i = int(round(t*FPS)); d = np.abs(V[i+1]-V[i])
            row.append(f'{mmss(t)} {d.mean():4.1f}/{(d > 6).mean()*100:3.0f}%')
        print(f'  {what:18s}: ' + '; '.join(row))
    print('\n3. phase-correlated image speed, px/s at 1080p (response in brackets)')
    for a, b in ((33.5, 36.5), (90.4, 96.0)):
        row = []
        for t in np.arange(a, b, 0.2):
            s, r = phase_speed(V, t); row.append(f'{mmss(t)} {s:5.0f} ({r:.2f})')
        print('  ' + '; '.join(row))

    print('\n4. contrast from the full-size board frames (glyph core = brightest 7 % of the box; background = the box less the glyphs dilated 3 px)')
    FR = os.path.join(STUDIO, '03-animatic', 'frames')
    from PIL import Image
    def frame(t):
        n = int(round(t*30))//3*3
        im = np.asarray(Image.open(os.path.join(FR, f'f_{n:05d}.jpg')).convert('RGB')).astype(float)/255
        Hh, Ww = im.shape[:2]; ox, oy = (Ww-1280)//2, (Hh-720)//2
        return im[oy:oy+720, ox:ox+1280]
    def rel(rgb):
        c = np.where(rgb <= 0.04045, rgb/12.92, ((rgb+0.055)/1.055)**2.4)
        return 0.2126*c[..., 0]+0.7152*c[..., 1]+0.0722*c[..., 2]
    def box_contrast(t, box):
        x0, y0, x1, y1 = box; L = rel(frame(t)[max(y0, 0):min(y1, 720), max(x0, 0):min(x1, 1280)])
        core = L >= np.quantile(L, 0.93)       # glyph cores: the brightest 7 % of the box
        txt = np.median(L[core])
        from scipy.ndimage import binary_dilation
        glyph = binary_dilation(L > 0.5*(txt+np.median(L)), iterations=3)   # glyphs and their anti-aliased rims
        bg = L[~glyph]
        ring = binary_dilation(glyph, iterations=6) & ~glyph       # what sits right against the glyphs' edges
        med, p85 = np.median(bg), np.quantile(L[ring], 0.95)
        return txt, med, p85, (txt+0.05)/(med+0.05), (txt+0.05)/(p85+0.05)
    # glyph boxes from the editor's measure pass (03-animatic/logs/measures_v3_*.json, 1080p pixels, y down),
    # interpolated between its sampled times and scaled to the 720p film frame
    LOGS = os.path.join(STUDIO, '03-animatic', 'logs')
    boxes = {}
    for f in sorted(glob.glob(os.path.join(LOGS, 'measures_v3_*.json'))):
        for r in json.load(open(f)):
            for m in r['measures']:
                boxes.setdefault(m['name'], []).append((r['t'], m['box']))
    for k in boxes: boxes[k].sort()
    def find_box(t, name):
        L = boxes.get(name, [])
        if not L or t < L[0][0]-0.3 or t > L[-1][0]+0.3: return None
        ts = np.array([a for a, _ in L]); B = np.array([b for _, b in L])
        b = [np.interp(t, ts, B[:, j]) for j in range(4)]
        return tuple(int(round(v*720/1080)) for v in b)
    def cream_box(t):
        """both lines of the hero line during its re-flow: cream glyph pixels (colour within 0.08 of #F3E6C8) inside a
        window round the editor's logged box (which holds the first line only), extended right and down by one line,
        so the far rising words elsewhere in the frame are left out; padded 4 px"""
        b = find_box(t, 'hero line')
        if b is None: return None
        x0, y0, x1, y1 = b; w, h = x1-x0, y1-y0
        X0, Y0, X1, Y1 = max(x0-20, 0), max(y0-10, 0), min(int(x1+0.8*w), 1279), min(int(y1+0.9*h), 719)
        im = frame(t)[Y0:Y1, X0:X1]; c = np.array([0xF3, 0xE6, 0xC8])/255
        m = np.sqrt(((im-c)**2).sum(-1)) < 0.08
        from scipy.ndimage import label
        lab, n = label(m)
        sizes = np.bincount(lab.ravel()); keep = np.isin(lab, [i for i in range(1, n+1) if sizes[i] >= 25])
        ys, xs = np.where(keep)
        if len(ys) < 50: return None
        return (X0+xs.min()-4, Y0+ys.min()-4, X0+xs.max()+4, Y0+ys.max()+4)
    print('  hero line, 0:02.0-0:03.0 (V3-19): text core, background median, the 6 px ring round the glyphs (95th pct), ratios')
    worst = 9
    for t in np.arange(1.9, 3.01, 0.1):
        b = cream_box(t)
        if b is None: continue
        txt, med, p85, r1, r2 = box_contrast(t, b); worst = min(worst, r2)
        print(f'    {mmss(t)} box y {b[1]}-{b[3]}: core {txt:.3f}, bg median {med:.3f}, ring p95 {p85:.3f}: median {r1:4.2f}:1, ring {r2:4.2f}:1')
    print(f'  hero line worst (against the ring, 95th pct) {worst:.2f}:1 (4.5 passes)')
    print('  "river", 2:20.8-2:24.4 (V3-21)')
    worst = 9
    for t in np.arange(140.8, 144.41, 0.4):
        b = find_box(t, 'river')
        if b is None: continue
        txt, med, p85, r1, r2 = box_contrast(t, b); worst = min(worst, r2)
        print(f'    {mmss(t)} box y {b[1]}-{b[3]}: core {txt:.3f}, bg median {med:.3f}, ring p95 {p85:.3f}: median {r1:4.2f}:1, ring {r2:4.2f}:1')
    print(f'  "river" worst (against the ring, 95th pct) {worst:.2f}:1')
