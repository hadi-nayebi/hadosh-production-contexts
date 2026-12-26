"""Measured checks for the animatic v2 (run after build_animatic.py --render).

python3 measure_animatic.py            -> prints every check and writes 03-animatic/measurements.json

1. stillness: the mp4 at 10 fps, 320x180 grey; for each 0.1 s step the share of pixels whose
   level changes by more than 6 (of 255). Lists every run longer than 2 s below 1 % and below 3 %.
2. lines: for every v8 line, the share of its spoken span during which a board of that line is
   on screen (moving_boards.schedule()).
3. reveals: from the frame logs' measured text: "cup" absent before 1:39.13; the paper title
   em >= 63 px from 1:30.53 ("Need"); the river word read only from 2:19.66 ("turn").
4. em: every must-read measure in the frame logs, minimum em per name (>= 63 px on 1080p).
5. contrast: for the hero line, her answers, the title, "cup", the message and the river word,
   the WCAG ratio between the text and the ground in its measured box, read from the frames
   (Otsu split of the box's luminance; the smaller class is the text, read at its core (far 10 %),
   against the larger class's median).
"""
import os
import sys
import json
import glob
import subprocess
import numpy as np
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.abspath(os.path.join(HERE, '..', 'boards')))
sys.path.insert(0, '/home/claude/q4/wt/studio/scripts/plan_checks')
import v8_times                                    # noqa: E402

D = '/home/claude/q4/wt/studio/03-animatic'
FR = os.path.join(D, 'frames')
MP4 = os.path.join(D, 'animatic.mp4')


def mm(t):
    return v8_times.mmss2(t)


def stillness():
    w, h = 320, 180
    r = subprocess.run(['ffmpeg', '-v', 'error', '-i', MP4, '-vf', f'fps=10,scale={w}:{h},format=gray', '-f', 'rawvideo',
                        '-pix_fmt', 'gray', '-'], capture_output=True, check=True)
    F = np.frombuffer(r.stdout, np.uint8).reshape(-1, h, w).astype(np.int16)
    share = (np.abs(np.diff(F, axis=0)) > 6).mean(axis=(1, 2))*100      # % of pixels per 0.1 s
    res = {}
    for lim in (1.0, 3.0):
        runs, k = [], 0
        while k < len(share):
            if share[k] < lim:
                j = k
                while j < len(share) and share[j] < lim:
                    j += 1
                if (j-k)/10 > 2.0:
                    runs.append((round(k/10, 1), round(j/10, 1)))
                k = j
            else:
                k += 1
        res[f'runs_below_{lim:g}pct_over_2s'] = runs
    # the stillest 2 s window
    c = np.convolve(share, np.ones(20)/20, 'valid')
    i = int(np.argmin(c[:-12]))                        # leave out the final fade to black
    res['stillest_2s_window'] = (round(i/10, 1), round(float(c[i]), 2))
    res['median_share_pct'] = round(float(np.median(share)), 2)
    return res, share


def lines_check():
    import moving_boards as M
    S = M.schedule()
    out = []
    for (n, s, e, txt) in v8_times.lines():
        tt = np.arange(s, e, 0.01)
        own = 0
        foreign = set()
        for t in tt:
            for (a, b, bd) in S:
                if a <= t < b:
                    if bd['line'] == str(n):
                        own += 1
                    else:
                        foreign.add(bd['id'])
                    break
        out.append(dict(line=n, start=round(s, 2), end=round(e, 2), own_share=round(own/len(tt), 3),
                        others=sorted(foreign)))
    return out


def load_logs(kind='measures'):
    """kind 'frames': the render logs (one row per rendered frame); 'measures': measure_pass.py's
    rows (the same world, measured with the final measuring code), falling back to the frame logs"""
    rows = []
    if kind == 'measures':
        for p in glob.glob(os.path.join(D, 'logs', 'measures_v2_*.json')):
            rows += json.load(open(p))
    if not rows:
        for p in glob.glob(os.path.join(FR, 'log_part*_of4_*.json')):
            rows += json.load(open(p))
    rows.sort(key=lambda r: r['t'])
    return rows


def _crossing(series, level):
    """first time a sampled (t, value) series reaches level, linearly interpolated"""
    for (t0, v0), (t1, v1) in zip(series, series[1:]):
        if v0 < level <= v1:
            return round(t0+(level-v0)/(v1-v0)*(t1-t0), 3)
    return None


def reveals(rows):
    cup = [r['t'] for r in rows for m in r['measures'] if 'cup' in m['name']]
    cup_drawn = [r['t'] for r in rows if 98.5 <= r['t'] < 99.13 and any('cup' in m['name'] for m in r['measures'])]
    title = [(r['t'], m['em']) for r in rows for m in r['measures'] if m['name'] == 'paper title']
    river = [(r['t'], m['em']) for r in rows for m in r['measures'] if m['name'] == 'river']
    t_ok = [x for x in title if x[1] >= 63]
    return dict(
        cup_first_measured=min(cup) if cup else None, cup_rule='none before 99.13',
        cup_ok=(min(cup) >= 99.13 and not cup_drawn) if cup else None,
        title_first_em63=t_ok[0] if t_ok else None,
        title_em63_crossing=_crossing(title, 63.0),
        title_rule='em >= 63 while "Need" is spoken (90.53-90.69; plan B4: from 90.65)',
        title_ok=(_crossing(title, 63.0) or 99) <= 90.69,
        title_em_after_9053=[x for x in title if 90.4 <= x[0] <= 91.6],
        river_first=river[0] if river else None, river_rule='lifts on "turn" 139.66',
        river_min_em=min(x[1] for x in river) if river else None)


def ems(rows):
    out = {}
    for r in rows:
        for m in r['measures']:
            k = m['name']
            if k.startswith('board:') and 'recognition' not in k and 'cup' not in k and 'sentence' not in k:
                pass
            o = out.setdefault(k, dict(n=0, min=1e9, at=None, max=0))
            o['n'] += 1
            if m['em'] < o['min']:
                o['min'], o['at'] = m['em'], r['t']
            o['max'] = max(o['max'], m['em'])
    return out


def otsu_ratio(Y):
    y = Y.ravel()
    hist, edges = np.histogram(y, 64, (0, 1))
    best, thr = -1, 0.5
    w = hist/hist.sum()
    mids = (edges[:-1]+edges[1:])/2
    for k in range(1, 64):
        w0, w1 = w[:k].sum(), w[k:].sum()
        if w0 < 0.02 or w1 < 0.02:
            continue
        m0, m1 = (w[:k]*mids[:k]).sum()/w0, (w[k:]*mids[k:]).sum()/w1
        v = w0*w1*(m0-m1)**2
        if v > best:
            best, thr = v, edges[k]
    a, b = y[y < thr], y[y >= thr]
    if len(a) == 0 or len(b) == 0:
        return 1.0

    def lin(c):
        return np.where(c <= 0.04045, c/12.92, ((c+0.055)/1.055)**2.4)
    # the text is the smaller class; its stroke colour is read at its core (the class's far
    # 10 %, since antialiased edges of thin strokes pull a mean toward the ground), the ground
    # at the larger class's median
    if len(a) < len(b):
        text, ground = np.percentile(lin(a), 10), np.median(lin(b))
    else:
        text, ground = np.percentile(lin(b), 90), np.median(lin(a))
    return (max(text, ground)+0.05)/(min(text, ground)+0.05)


def contrast(rows):
    want = ['hero line', 'her answer', 'room ', 'paper title', 'board: "cup"', 'board: callout "cup"', 'message', 'river']
    out = {}
    for r in rows:
        p = os.path.join(FR, f"f_{r['frame']:05d}.jpg")
        if not os.path.exists(p):
            continue
        ms = [m for m in r['measures'] if any(m['name'].startswith(w) for w in want) and m['em'] >= 63]   # while it is to be read
        if not ms:
            continue
        im = None
        for m in ms:
            x0, y0, x1, y1 = m['box']
            # 1080p frame px -> the 1536x960 render (frame at 1280x720, offset 128, 120)
            X0, Y0 = max(0, int(x0*2/3+128)), max(0, int(y0*2/3+120))
            X1, Y1 = min(1536, int(x1*2/3+128)), min(960, int(y1*2/3+120))
            if X1-X0 < 6 or Y1-Y0 < 6:
                continue
            if im is None:
                im = np.asarray(Image.open(p).convert('RGB')).astype(np.float32)/255
            c = im[Y0:Y1, X0:X1]
            Y = 0.2126*c[..., 0]+0.7152*c[..., 1]+0.0722*c[..., 2]
            ratio = otsu_ratio(Y)
            o = out.setdefault(m['name'], dict(n=0, min=1e9, at=None, median=[]))
            o['n'] += 1
            o['median'].append(float(ratio))
            if ratio < o['min']:
                o['min'], o['at'] = round(float(ratio), 2), r['t']
    for k, o in out.items():
        o['median'] = round(float(np.median(o['median'])), 2)
    return out


def main():
    frows = load_logs('frames')
    fails = sorted(set(r['t'] for r in frows if not r['ok']))
    rows = load_logs('measures')
    st, share = stillness()
    res = dict(frames_logged=len(frows), measured_samples=len(rows), failed_frames=fails, stillness=st, lines=lines_check(),
               reveals=reveals(rows), em=ems(rows), contrast=contrast(rows))
    print('frames logged', len(frows), 'measured samples', len(rows), 'failed', fails)
    print('stillness:', json.dumps(st))
    for L in res['lines']:
        if L['own_share'] < 1.0:
            print(f"line {L['line']:2d} {mm(L['start'])}-{mm(L['end'])}: own board {L['own_share']*100:.0f} %, also {L['others']}")
    print('reveals:', json.dumps(res['reveals'], indent=1))
    for k, o in sorted(res['em'].items()):
        print(f"em {k:32s} min {o['min']:6.1f} px at {mm(o['at'])}  max {o['max']:.1f}  ({o['n']} frames)")
    for k, o in sorted(res['contrast'].items()):
        print(f"contrast {k:28s} min {o['min']:.2f}:1 at {mm(o['at'])}  median {o['median']:.2f}:1  ({o['n']} frames)")
    np.save(os.path.join(D, 'logs', 'stillness_share.npy'), share)
    with open(os.path.join(D, 'measurements.json'), 'w') as fh:
        json.dump(res, fh, indent=1)


if __name__ == '__main__':
    main()
