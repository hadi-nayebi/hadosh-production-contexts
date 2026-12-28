"""Animatic v7 measured the rules reviewer's way (review-rules-v3.md, "How it was measured"; the same code as
plan_checks/r7_measure_v3.py, pointed at v7; v5 added the son's reply to the texts;
revision 8.2, R82-4: part 4 is measured on the encoded film).
Run: python3 measure_v7.py        (parts 1-3; decodes 03-animatic/animatic.mp4 to 320x180 grey, every 3rd film frame)
     python3 measure_v7.py ring   (part 4 only, on the encoded film: R82-4)
     python3 measure_v7.py zone   (the clear-zone patch check, zonekit.patch_free, on the encoded film)

1. Unchanged fraction per 2.0 s window of the 10 fps drawings (u10 and u6), over the whole film, and per stretch
   the worst window and the windows over 0.70.
2. Whole-frame steps per 0.1 s: every step whose mean |difference| is over 10 or which changes more than 60 % of
   the pixels by more than 6 levels (fades, wipes, whips), and the steps at the v3 fault places.
3. Phase-correlated image speed (px/s at 1080p) at the C3-C4 junction, the paper, the rise and the end rise.
4. Contrast on the encoded film (revision 8.2, R82-4; the v6 reviewer's method): the delivered mp4 decoded at 1280 x 720
   (the middle film frame of each drawing) and scaled to 1920 x 1080 (bicubic); for every must-read text over its whole
   read (every logged frame with em >= 63 px, the fade to black from 2:24.4 excepted) and the hero line from its first logged frame whatever its size, boxes
   from the frame logs: the reviewer's glyphs (cream text: R > 215, G > 200, B > 165, luminance > 0.55; dark text: past
   the midpoint between the box's darkest 7 % and its median), the glyph core (the glyphs eroded 1 px), and the 95th
   percentile toward the text of the ring 2-6 px out from the glyphs (elliptical dilations; 3-7 px reported beside it). Pass 4.5:1 on the 2-6 px ring in every frame (designed to 5:1).
"""
import os, sys, json, glob
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, '/home/claude/q4/wt/studio/scripts/plan_checks')
import r7_measure_v3 as R
D = '/home/claude/q4/wt/studio/03-animatic'
R.MP4 = os.path.join(D, 'animatic.mp4')
R.RAW = '/tmp/v7_320.raw'
mmss = R.mmss

def main():
    if os.path.exists(R.RAW) and os.path.getmtime(R.RAW) < os.path.getmtime(R.MP4):
        os.remove(R.RAW)
    V = R.load()
    out = {}
    print(f'animatic v7: {len(V)} drawings at 10 fps')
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
    json.dump(out, open(os.path.join(D, 'logs', 'measure_v7.json'), 'w'), indent=1)


def film_frames(frames):
    """yields (film frame, 1920 x 1080 RGB float array) for the requested film frames, decoding the mp4 at 1280 x 720"""
    import subprocess
    import cv2
    want = sorted(set(frames))
    p = subprocess.Popen(['ffmpeg', '-loglevel', 'error', '-i', R.MP4, '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'],
                         stdout=subprocess.PIPE)
    n, k, sz = 0, 0, 1280*720*3
    while k < len(want):
        buf = p.stdout.read(sz)
        if len(buf) < sz:
            break
        if n == want[k]:
            a = np.frombuffer(buf, np.uint8).reshape(720, 1280, 3)
            yield n, cv2.resize(a, (1920, 1080), interpolation=cv2.INTER_CUBIC).astype(np.float32)/255
            k += 1
        n += 1
    p.stdout.close(); p.kill()


def ring_contrast():
    import cv2
    import measure_animatic as MA
    want = ['hero line', 'hamburger', 'strip', 'her answer', 'room ', 'Spanish', 'paper title', 'board:', 'message', 'river', 'son']

    def lin(c):
        return np.where(c <= 0.04045, c/12.92, ((c+0.055)/1.055)**2.4)
    rows = MA.load_logs('frames')
    jobs, first_hero = {}, None
    for r in rows:
        for m in r['measures']:
            if not any(m['name'].startswith(w) for w in want):
                continue
            hero = m['name'] == 'hero line'
            if hero and first_hero is None:
                first_hero = r['t']
            if m['em'] < 63 and not hero:
                continue
            jobs.setdefault(r['frame']+1, []).append((r['t'], m))
    res = {}
    for fr, im in film_frames(list(jobs)):
        for (t, m) in jobs[fr]:
            x0, y0, x1, y1 = m['box']
            X0, Y0, X1, Y1 = max(0, int(x0)), max(0, int(y0)), min(1920, int(x1)), min(1080, int(y1))
            if X1-X0 < 6 or Y1-Y0 < 6:
                continue
            pad = 12
            A0, B0, A1, B1 = max(0, X0-pad), max(0, Y0-pad), min(1920, X1+pad), min(1080, Y1+pad)
            C8 = (im[B0:B1, A0:A1]*255.0)
            c = lin(im[B0:B1, A0:A1])
            L = 0.2126*c[..., 0]+0.7152*c[..., 1]+0.0722*c[..., 2]
            inb = np.zeros(L.shape, bool); inb[Y0-B0:Y1-B0, X0-A0:X1-A0] = True
            Lb = L[inb]
            med = np.median(Lb)
            # polarity by what the text is: ink on the strip, the board and the paper; cream everywhere else (from the box's
            # tails it misread the strip in two drawings where its box takes in the dark ground under the strip's edge)
            light = not m['name'].startswith(('strip', 'board', 'paper'))
            # the v6 reviewer's glyphs for cream text: R > 215, G > 200, B > 165, luminance > 0.55; its core the glyphs
            # eroded 1 px; for dark text (ink on paper or board) the pixels past the midpoint between the box's darkest
            # 7 % and its median
            if light:
                g = (C8[..., 0] > 215) & (C8[..., 1] > 200) & (C8[..., 2] > 165) & (L > 0.55) & inb
            else:
                core0 = np.median(Lb[Lb <= np.quantile(Lb, 0.07)])
                g = (L < 0.5*(core0+med)) & inb
            if g.sum() < 50:
                continue
            g8 = g.astype(np.uint8)
            cr = cv2.erode(g8, np.ones((3, 3), np.uint8))
            core = float(np.median(L[cr > 0])) if cr.sum() > 20 else float(np.median(L[g]))
            out = []
            for (r0, r1) in ((2, 6), (3, 7)):
                dA = cv2.dilate(g8, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2*r0+1, 2*r0+1)))
                dB = cv2.dilate(g8, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2*r1+1, 2*r1+1)))
                ringm = (dB > 0) & (dA == 0)
                if ringm.sum() < 10:
                    out.append(None); continue
                rv = float(np.quantile(L[ringm], 0.95 if light else 0.05))
                out.append(float((max(core, rv)+0.05)/(min(core, rv)+0.05)))
            if out[0] is None:
                continue
            if t >= 144.4:              # the fade to black (2:24.4-2:25.4): the text fades with the picture; not gated
                continue
            o = res.setdefault(m['name'], dict(n=0, min=99.0, at=None, vals=[], vals37=[], rows=[]))
            o['n'] += 1; o['vals'].append(out[0]); o['vals37'].append(out[1] if out[1] else out[0])
            o['rows'].append((round(t, 2), round(out[0], 2), round(out[1] if out[1] else out[0], 2)))
            if out[0] < o['min']:
                o['min'], o['at'] = round(out[0], 2), t
    print('4. contrast on the encoded film (720p decode scaled to 1080p): glyph core against the 95th percentile of the ring '
          '2-6 px out (3-7 px beside it):')
    print(f'  hero line first logged at {mmss(first_hero)}')
    out = {}
    for k in sorted(res):
        o = res[k]; v = np.array(o['vals']); v37 = np.array(o['vals37'])
        print(f"  {k:30s} min {o['min']:.2f}:1 at {mmss(o['at'])} (3-7 px: min {v37.min():.2f}), median {np.median(v):.2f}:1, "
              f"frames under 4.5: {int((v < 4.5).sum())} of {o['n']}, under 5.0: {int((v < 5.0).sum())}")
        out[k] = dict(min=o['min'], at=o['at'], min37=round(float(v37.min()), 2), median=round(float(np.median(v)), 2),
                      under45=int((v < 4.5).sum()), under50=int((v < 5.0).sum()), n=o['n'], rows=o['rows'])
        lo = [r_ for r_ in o['rows'] if r_[1] < 4.5]
        if lo:
            print('      under 4.5 at: ' + ', '.join(f'{mmss(r_[0])} {r_[1]:.2f}' for r_ in lo))
    json.dump(dict(first_hero=first_hero, method='encoded film, 720p decode scaled to 1080p bicubic, ring 2-6 px (3-7 px)',
                   ring=out), open(os.path.join(D, 'logs', 'measure_v7_ring.json'), 'w'), indent=1)


def zone_film():
    """the clear-zone patch check (zonekit.patch_free) on the encoded film: each logged frame of the hero line,
    "hamburger" at rest and "river", the 720p film frame placed where the drawn frame holds it"""
    from PIL import Image
    import zonekit as Z
    import measure_animatic as MA
    NAMES = ('hero line', 'hamburger at rest', 'river')
    rows = MA.load_logs('frames')
    jobs = {}
    for r in rows:
        for m in r['measures']:
            if m['name'] in NAMES and m.get('box'):
                jobs.setdefault(r['frame']+1, []).append((r['t'], m))
    res = []
    for fr, im in film_frames(list(jobs)):
        a = (np.clip(im, 0, 1)*255).astype(np.uint8)
        import cv2
        small = cv2.resize(a, (1280, 720), interpolation=cv2.INTER_AREA)
        canvas = np.zeros((960, 1536, 3), np.uint8); canvas[120:840, 128:1408] = small
        img = Image.fromarray(canvas)
        for (t, m) in jobs[fr]:
            pf = Z.patch_free(img, m['box'], m['em'], rain_check=t > 139.7)
            res.append(dict(t=t, name=m['name'], em=m['em'], **pf))
    L = ['zone patch check on the encoded film (zonekit.patch_free): a patch is mean_ratio < 0.97, tex_ratio < 0.8 or '
         'rain_ratio < 0.7']
    for nm in NAMES:
        rr = [x for x in res if x['name'] == nm]
        if not rr:
            continue
        pt = [x['t'] for x in rr if x.get('patch')]
        def rng(k):
            v = [x[k] for x in rr if x.get(k) is not None]
            return f'{min(v):.3f}-{max(v):.3f}' if v else 'n/a'
        L.append(f'  {nm}: {len(rr)} frames; mean_ratio {rng("mean_ratio")}; tex_ratio {rng("tex_ratio")}; rain_ratio '
                 f'{rng("rain_ratio")}; patch in {len(pt)} frames' + (f' ({", ".join(f"{t:.1f}" for t in pt[:15])})' if pt else ''))
    print('\n'.join(L))
    json.dump(res, open(os.path.join(D, 'logs', 'zone_v7_film.json'), 'w'), indent=0)
    open(os.path.join(D, 'logs', 'zone_v7_film.txt'), 'w').write('\n'.join(L)+'\n')


if __name__ == '__main__':
    if sys.argv[1:] == ['ring']:
        ring_contrast()
    elif sys.argv[1:] == ['zone']:
        zone_film()
    else:
        main()
