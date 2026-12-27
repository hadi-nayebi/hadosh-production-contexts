"""Animatic v6 measured the rules reviewer's way (review-rules-v3.md, "How it was measured"; the same code as
plan_checks/r7_measure_v3.py, pointed at v6; v5 added the son's reply to the texts).
Run: python3 measure_v6.py        (parts 1-3; decodes 03-animatic/animatic.mp4 to 320x180 grey, every 3rd film frame)
     python3 measure_v6.py ring   (part 4 only, from the full-size frames)

1. Unchanged fraction per 2.0 s window of the 10 fps drawings (u10 and u6), over the whole film, and per stretch
   the worst window and the windows over 0.70.
2. Whole-frame steps per 0.1 s: every step whose mean |difference| is over 10 or which changes more than 60 % of
   the pixels by more than 6 levels (fades, wipes, whips), and the steps at the v3 fault places.
3. Phase-correlated image speed (px/s at 1080p) at the C3-C4 junction, the paper, the rise and the end rise.
4. Contrast against the 6 px ring round the glyphs (the ring's 95th percentile toward the text: the brightest ring
   pixels for light text, the darkest for dark text) for every must-read text over its whole read (every logged
   frame with em >= 63 px) and the hero line from its first logged frame whatever its size, from the full-size
   frames, boxes from the frame logs; the reviewer's glyph-core, glyph and ring definitions, for either polarity.
"""
import os, sys, json, glob
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, '/home/claude/q4/wt/studio/scripts/plan_checks')
import r7_measure_v3 as R
D = '/home/claude/q4/wt/studio/03-animatic'
R.MP4 = os.path.join(D, 'animatic.mp4')
R.RAW = '/tmp/v6_320.raw'
mmss = R.mmss

def main():
    if os.path.exists(R.RAW) and os.path.getmtime(R.RAW) < os.path.getmtime(R.MP4):
        os.remove(R.RAW)
    V = R.load()
    out = {}
    print(f'animatic v6: {len(V)} drawings at 10 fps')
    u10 = R.unchanged(V, 0.0, 144.3, 10); u6 = R.unchanged(V, 0.0, 144.3, 6)
    a10 = np.array([u for _, u in u10]); a6 = np.array([u for _, u in u6])
    print(f'\n1. unchanged fraction (2 s windows): max u10 {a10.max():.2f} at {mmss(u10[int(a10.argmax())][0])}, max u6 {a6.max():.2f}; '
          f'windows over 0.70: {int((a10 > 0.70).sum())}, over 0.60: {int((a10 > 0.60).sum())} (of {len(a10)})')
    runs, k = [], 0
    while k < len(a10):
        if a10[k] > 0.60:
            j = k
            while j < len(a10) and a10[j] > 0.60: j += 1
            runs.append((mmss(u10[k][0]), mmss(u10[j-1][0]+2.0), round(float(a10[k:j].max()), 2))); k = j
        else: k += 1
    print('  stretches with windows over 0.60:', runs)
    out['u10_max'] = round(float(a10.max()), 3); out['u10_over_070'] = int((a10 > 0.70).sum()); out['u10_runs_over_060'] = runs
    st = {}
    for a, b, what in ((0.0, 9.5, 'lines 1-3'), (9.0, 20.0, 'lines 4-6'), (19.5, 30.0, 'lines 7-9 (the strip, "a tenth")'),
                       (30.0, 39.5, 'lines 10-11 and the junction'), (39.5, 53.5, 'lines 12-18 (rain, rooms)'), (53.5, 61.5, 'lines 19-21'),
                       (61.0, 67.8, 'line 22'), (67.5, 74.5, 'lines 23-24 (the region view)'), (74.0, 79.5, 'line 25 industrial (tide, night land)'),
                       (79.0, 84.0, 'line 25 cognitive'), (83.5, 91.0, 'lines 26-28'), (90.5, 98.0, 'line 29 (the paper, the rise)'),
                       (97.5, 112.0, 'the board, lines 30-32'), (112.0, 120.5, 'lines 33-34'), (120.0, 128.0, 'lines 35-36 (seed, film, swell)'),
                       (128.0, 144.3, 'lines 37-40')):
        w = [(t, u) for t, u in u10 if a <= t <= b-2.0]
        k = int(np.argmax([u for _, u in w]))
        st[what] = (round(w[k][1], 2), mmss(w[k][0]), sum(1 for _, u in w if u > 0.7))
        print(f'  {what:42s} {mmss(a)}-{mmss(b)}: worst u10 {w[k][1]:.2f} at {mmss(w[k][0])}; windows over 0.70: {st[what][2]}')
    out['u10_by_stretch'] = st
    print('\n2. whole-frame steps (mean |diff| > 10, or > 60 % of pixels changing by more than 6 levels):')
    big = []
    for i in range(len(V)-1):
        t = i/10.0
        if t > 144.3: break
        d = np.abs(V[i+1]-V[i]); m, sh = float(d.mean()), float((d > 6).mean())
        if m > 10 or sh > 0.60:
            big.append((mmss(t), round(m, 1), round(sh*100)))
    print('  ', big if big else 'none')
    out['whole_frame_steps'] = big
    for a, b, what in ((34.6, 36.2, 'v3 halt (C3-C4)'), (74.6, 76.8, 'v3 fade -> the tide'), (79.0, 80.6, 'v3 veil -> honey in place'),
                       (88.2, 89.3, 'window dive'), (89.6, 90.4, 'arrival'), (90.6, 93.6, 'v3 halt and whip -> the widening'),
                       (122.6, 123.6, 'v3 film wipe -> the ceiling'), (139.6, 141.6, 'the end rise')):
        row = []
        for t in np.arange(a, b, 0.1):
            i = int(round(t*10)); d = np.abs(V[i+1]-V[i])
            row.append((mmss(t), round(float(d.mean()), 1), round(float((d > 6).mean())*100)))
        mx = max(row, key=lambda r: r[1])
        print(f'  {what:30s}: largest step {mx[1]} at {mx[0]} ({mx[2]} % of pixels); steps: ' + ', '.join(f'{r[1]}' for r in row))
        out.setdefault('steps_at', {})[what] = row
    print('\n3. phase-correlated image speed, px/s at 1080p (response):')
    for a, b, what in ((33.5, 37.6, 'the junction'), (90.6, 98.0, 'the paper to the board'), (139.6, 142.0, 'the end rise')):
        row = [(mmss(t),) + tuple(round(float(x), 2) for x in R.phase_speed(V, t)) for t in np.arange(a, b, 0.2)]
        sp = [r[1] for r in row if r[2] > 0.15]
        print(f'  {what}: min {min(sp):.0f} max {max(sp):.0f} px/s; ' + '; '.join(f'{r[0]} {r[1]:.0f} ({r[2]:.2f})' for r in row))
        out.setdefault('phase_speed', {})[what] = row
    json.dump(out, open(os.path.join(D, 'logs', 'measure_v6.json'), 'w'), indent=1)


def ring_contrast():
    from PIL import Image
    from scipy.ndimage import binary_dilation
    import measure_animatic as MA
    want = ['hero line', 'hamburger', 'strip', 'her answer', 'room ', 'Spanish', 'paper title', 'board:', 'message', 'river', 'son']

    def lin(c):
        return np.where(c <= 0.04045, c/12.92, ((c+0.055)/1.055)**2.4)
    rows = MA.load_logs('frames')
    res, first_hero = {}, None
    for r in rows:
        ms = [m for m in r['measures'] if any(m['name'].startswith(w) for w in want)]
        for m in ms:
            hero = m['name'] == 'hero line'
            if hero and first_hero is None:
                first_hero = r['t']
            if m['em'] < 63 and not hero:
                continue
            x0, y0, x1, y1 = m['box']
            X0, Y0 = max(0, int(x0*2/3+128)), max(0, int(y0*2/3+120))
            X1, Y1 = min(1536, int(x1*2/3+128)), min(960, int(y1*2/3+120))
            if X1-X0 < 6 or Y1-Y0 < 6:
                continue
            im = np.asarray(Image.open(os.path.join(MA.FR, f"f_{r['frame']:05d}.jpg")).convert('RGB')).astype(np.float32)/255
            c = lin(im[Y0:Y1, X0:X1])
            L = 0.2126*c[..., 0]+0.7152*c[..., 1]+0.0722*c[..., 2]
            # polarity: light text if the box's bright tail is farther from its median than its dark tail
            med = np.median(L)
            light = (np.quantile(L, 0.97)-med) > (med-np.quantile(L, 0.03))
            # the reviewer's definitions (r7_measure_v3 part 4), for either polarity: the glyph core is the
            # extreme 7 % of the box toward the text, the glyphs are the pixels past the midpoint between that
            # core and the box median, dilated 3 px, the ring the next 6 px
            core = np.median(L[L >= np.quantile(L, 0.93)]) if light else np.median(L[L <= np.quantile(L, 0.07)])
            mid = 0.5*(core+med)
            glyph = binary_dilation(L > mid if light else L < mid, iterations=3)
            ringm = binary_dilation(glyph, iterations=6) & ~glyph
            if ringm.sum() < 10 or glyph.sum() < 10:
                continue
            rv = np.quantile(L[ringm], 0.95 if light else 0.05)
            ratio = (max(core, rv)+0.05)/(min(core, rv)+0.05)
            o = res.setdefault(m['name'], dict(n=0, min=99.0, at=None, vals=[]))
            o['n'] += 1; o['vals'].append(float(ratio))
            if ratio < o['min']:
                o['min'], o['at'] = round(float(ratio), 2), r['t']
    print('4. contrast against the ring round the glyphs (95th percentile toward the text):')
    print(f'  hero line first logged at {mmss(first_hero)}')
    out = {}
    for k in sorted(res):
        o = res[k]; v = np.array(o['vals'])
        print(f"  {k:30s} min {o['min']:.2f}:1 at {mmss(o['at'])}, median {np.median(v):.2f}:1, frames under 4.5: {int((v < 4.5).sum())} of {o['n']}")
        out[k] = dict(min=o['min'], at=o['at'], median=round(float(np.median(v)), 2), under45=int((v < 4.5).sum()), n=o['n'])
    json.dump(dict(first_hero=first_hero, ring=out), open(os.path.join(D, 'logs', 'measure_v6_ring.json'), 'w'), indent=1)


if __name__ == '__main__':
    ring_contrast() if sys.argv[1:] == ['ring'] else main()
