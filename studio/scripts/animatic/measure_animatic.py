"""Measured checks for the animatic (v5: shot plan revision 8) (run after build_animatic.py --render).

python3 measure_animatic.py            -> prints every check and writes 03-animatic/measurements.json

0. stillness by the rules reviewer's method (review-rules-v2.md, "How it was measured"; the same metric
   as plan_checks/r6_measure_animatic.py): the film decoded to 320 x 180 grey, the 10 fps drawing
   sequence (frames 2, 5, 8 ...), per 0.5 s step the share of pixels changing by more than 8 levels
   (whole) and how many cells of a 4 x 4 grid have more than 2 % of their pixels so changed. A step is
   NEAR-STILL when whole < 4 % and at most one grid row is active, MOSTLY UNCHANGED when fewer than 8
   of the 16 cells are active. Any run of either kind longer than 2.0 s fails (the final fade excluded).
   Jumps: a 0.1 s step whose mean difference is above 2.5 x the local median (+-1 s) and above 6, with
   more than 30 % of the pixels changing by more than 8 levels, is a single-step jump of a large area.
1. stillness (v2's whole-frame metric, kept for comparison): for each 0.1 s step the share of pixels
   whose level changes by more than 6 (of 255). Lists every run longer than 2 s below 1 % and below 3 %.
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


def grid_stillness():
    W, H = 320, 180
    r = subprocess.run(['ffmpeg', '-v', 'error', '-i', MP4, '-vf', f'scale={W}:{H}:flags=area,format=gray', '-f', 'rawvideo', '-'],
                       capture_output=True, check=True)
    F = np.frombuffer(r.stdout, np.uint8).reshape(-1, H, W)
    seq = F[2::3].astype(np.int16)
    ts = (np.arange(len(seq))*3+2)/30.0
    rows = []
    for i in range(len(seq)-5):
        d = np.abs(seq[i]-seq[i+5]) > 8
        cells = d.reshape(4, H//4, 4, W//4).mean(axis=(1, 3)) > 0.02
        rows.append((ts[i], float(d.mean()), int(cells.sum()), int(cells.any(axis=1).sum())))
    R = np.array(rows)
    keep = R[:, 0] < 144.3                          # the fade to black (2:24.4-2:25.4) is the planned end
    near = (R[:, 1] < 0.04) & (R[:, 3] <= 1) & keep
    most = (R[:, 2] < 8) & keep

    def runs(mask):
        out, start, n = [], None, 0
        for t, m in zip(R[:, 0], mask):
            if m:
                if n == 0:
                    start = t
                n += 1
            else:
                if n:
                    out.append((round(float(start), 2), round(n*0.1, 1)))
                n = 0
        if n:
            out.append((round(float(start), 2), round(n*0.1, 1)))
        return out
    nr, mr = runs(near), runs(most)
    # single-step jumps on the 10 fps sequence
    step = np.array([np.abs(seq[i+1]-seq[i]).mean() for i in range(len(seq)-1)])
    share = np.array([(np.abs(seq[i+1]-seq[i]) > 8).mean() for i in range(len(seq)-1)])
    jumps = []
    for i in range(len(step)):
        lo, hi = max(0, i-10), min(len(step), i+11)
        med = float(np.median(np.r_[step[lo:i], step[i+1:hi]])) if hi-lo > 1 else 0.0
        if step[i] > 6 and step[i] > 2.5*max(med, 0.5) and share[i] > 0.30 and ts[i] < 144.3:
            jumps.append((round(float(ts[i]), 2), round(float(step[i]), 1), round(float(med), 1), round(float(share[i])*100)))
    np.savez(os.path.join(D, 'logs', 'grid_v6.npz'), R=R)
    per_line = []
    for (n, s_, e, txt) in v8_times.lines():
        m = (R[:, 0] >= s_-0.3) & (R[:, 0] <= e+0.3)
        per_line.append(dict(line=n, mean_whole_pct=round(float(R[m, 1].mean())*100, 1), min_cells=int(R[m, 2].min()),
                             mean_cells=round(float(R[m, 2].mean()), 1)))
    return dict(near_still_runs_over_1s=[r_ for r_ in nr if r_[1] > 1.0], mostly_unchanged_runs_over_1s=[r_ for r_ in mr if r_[1] > 1.0],
                fail_runs_over_2s=[r_ for r_ in nr+mr if r_[1] > 2.0], longest_near=max([r_[1] for r_ in nr], default=0.0),
                longest_mostly=max([r_[1] for r_ in mr], default=0.0), min_cells=int(R[keep, 2].min()),
                mean_cells=round(float(R[keep, 2].mean()), 1), jumps=jumps, per_line=per_line)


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
        for p in glob.glob(os.path.join(D, 'logs', 'measures_v6_*.json')):
            rows += json.load(open(p))
    if not rows:
        last = {}
        for p in sorted(glob.glob(os.path.join(FR, 'log_part*_of*_*.jsonl')), key=os.path.getmtime):
            for ln in open(p):
                r = json.loads(ln)
                last[r['frame']] = r                       # the frame's latest drawing
        rows = list(last.values())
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
    want = ['hero line', 'hamburger', 'strip', 'her answer', 'room ', 'Spanish', 'paper title', 'board:', 'message', 'river']   # every must-read text, its whole read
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
    gs = grid_stillness()
    res = dict(frames_logged=len(frows), measured_samples=len(rows), failed_frames=fails, grid_stillness=gs, stillness=st, lines=lines_check(),
               reveals=reveals(rows), em=ems(rows), contrast=contrast(rows))
    print('frames logged', len(frows), 'measured samples', len(rows), 'failed', fails)
    print('grid stillness (reviewer method):', json.dumps({k: v for k, v in gs.items() if k != 'per_line'}))
    for L in gs['per_line']:
        print(f"  line {L['line']:2d}: mean change {L['mean_whole_pct']:5.1f} %, cells min {L['min_cells']:2d} mean {L['mean_cells']:4.1f}")
    print('stillness (v2 metric):', json.dumps(st))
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
