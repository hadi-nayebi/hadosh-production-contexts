"""Revision 6: the rules reviewer's stillness metric (review-rules-v2.md, "How it was measured"),
reproduced on animatic v2, so the plan's stillness estimate (r6_stillness.py) can be calibrated
against a measured frozen stretch.

Metric, per 0.5 s step on the 10 fps drawing sequence (drawings change on frames 2, 5, 8 ...),
the film decoded to 320 x 180 grey:
  whole  = share of pixels changing by more than 8 levels over 0.5 s;
  cells  = how many of the 4 x 4 grid's cells have more than 2 % of their pixels so changed;
  rows   = how many grid rows hold an active cell.
A step is NEAR-STILL (the reviewer's rule) when whole < 4 % and at most one grid row is active.
A step is MOSTLY UNCHANGED (revision 6's stricter rule for the client's "no stretch over 2 s
where most of the frame is unchanged") when fewer than 8 of the 16 cells are active.
Writes out_rev6/animatic_v2_grid.npz (per-step values) and prints per-line summaries.
Run: python3 r6_measure_animatic.py [path/to/animatic.mp4]
"""
import os, sys, subprocess
import numpy as np
import v8_times as V
HERE = os.path.dirname(os.path.abspath(__file__))
MP4 = sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, '..', '..', '03-animatic', 'animatic.mp4')
W, H = 320, 180

def decode():
    cmd = ['ffmpeg', '-v', 'error', '-i', MP4, '-vf', f'scale={W}:{H}:flags=area,format=gray', '-f', 'rawvideo', '-']
    raw = subprocess.run(cmd, capture_output=True, check=True).stdout
    return np.frombuffer(raw, np.uint8).reshape(-1, H, W)

def grid_metric(A, B):
    d = np.abs(A.astype(np.int16)-B.astype(np.int16)) > 8
    whole = d.mean()
    cells = d.reshape(4, H//4, 4, W//4).mean(axis=(1, 3))
    act = cells > 0.02
    return whole, int(act.sum()), int(act.any(axis=1).sum()), act

if __name__ == '__main__':
    F = decode()
    seq = F[2::3]                       # the 10 fps drawing sequence
    ts = (np.arange(len(seq))*3+2)/30.0
    rows = []
    for i in range(len(seq)-5):
        w, c, r, _ = grid_metric(seq[i], seq[i+5])
        rows.append((ts[i], w, c, r))
    R = np.array(rows)
    np.savez(os.path.join(HERE, 'out_rev6', 'animatic_v2_grid.npz'), R=R)
    near = (R[:, 1] < 0.04) & (R[:, 3] <= 1)
    most = R[:, 2] < 8
    def runs(mask):
        out, start, n = [], None, 0
        for t, m in zip(R[:, 0], mask):
            if m:
                if n == 0: start = t
                n += 1
            else:
                if n: out.append((start, n*0.1)); n = 0
        if n: out.append((start, n*0.1))
        return out
    print('animatic v2, the reviewer\'s grid metric (0.5 s steps on the 10 fps drawings)')
    print('near-still runs over 1.0 s:', ', '.join(f'{V.mmss(a)} ({d:.1f} s)' for a, d in runs(near) if d > 1.0) or 'none')
    print('mostly-unchanged runs over 1.0 s:', ', '.join(f'{V.mmss(a)} ({d:.1f} s)' for a, d in runs(most) if d > 1.0) or 'none')
    print('\nline  time             mean whole  min cells  mean cells  near-still steps  mostly-unchanged run')
    for n, s, e, txt in V.lines():
        m = (R[:, 0] >= s-0.3) & (R[:, 0] <= e+0.3)
        best = max((d for a, d in runs(most) if s-0.3 <= a <= e+0.3), default=0.0)
        print(f'{n:3d}  {V.mmss2(s)}-{V.mmss2(e)}  {R[m,1].mean()*100:7.1f} %  {R[m,2].min():6.0f}     {R[m,2].mean():6.1f}      '
              f'{near[m].sum():4d}            {best:4.1f} s')
