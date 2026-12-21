"""Stop-start motion check on a rendered film (round 19, Hadi Dec 21: moves must be continuous, never move-stop-move-stop).

  python3 tools/qa/stopstart_check.py FILM.mp4 [--from S --to S] [--json OUT]

Per frame, the image is split into a 16 x 9 grid of cells and the mean absolute change of each cell from the previous frame is taken
(luma, 320 x 180). A cell's motion series is smoothed over 3 frames. A stop-start is a dip: within 1.6 s, the cell's motion is at least
MOVE (a visible move), falls below STOP x that level for 2 to 14 frames, and rises to at least MOVE again. A dip flags only when it is
seen in at least 3 cells at once (a real asset or the camera, not noise). Cuts (whole-frame change above CUT) are skipped.
Exit 1 if anything is flagged."""
import subprocess, sys, json, numpy as np
a = sys.argv[1]; fr = to = None; out = None
if '--from' in sys.argv: fr = float(sys.argv[sys.argv.index('--from') + 1])
if '--to' in sys.argv: to = float(sys.argv[sys.argv.index('--to') + 1])
if '--json' in sys.argv: out = sys.argv[sys.argv.index('--json') + 1]
W, H, GX, GY = 320, 180, 16, 9
cmd = ['ffmpeg', '-v', 'error'] + (['-ss', str(fr)] if fr else []) + ['-i', a] + (['-t', str(to - (fr or 0))] if to else []) + ['-vf', 'scale=%d:%d,format=gray' % (W, H), '-f', 'rawvideo', '-']
raw = subprocess.run(cmd, capture_output=True).stdout
F = np.frombuffer(raw, np.uint8).reshape(-1, H, W).astype(np.float32)
t0 = fr or 0.0
d = np.abs(np.diff(F, axis=0))                                   # n-1 x H x W
cells = d.reshape(len(d), GY, H//GY, GX, W//GX).mean(axis=(2, 4))  # n-1 x GY x GX
whole = d.mean(axis=(1, 2))
k = np.ones(3)/3
S = np.apply_along_axis(lambda v: np.convolve(v, k, 'same'), 0, cells)
MOVE, STOP, CUT, WIN = 1.2, 0.3, 25.0, 48
flags = {}
n = len(S)
for gy in range(GY):
    for gx in range(GX):
        v = S[:, gy, gx]
        i = 1
        while i < n - 1:
            if v[i] < STOP*max(v[max(0, i-WIN//2):i].max(initial=0), 1e-6) and v[max(0, i-WIN//2):i].max(initial=0) >= MOVE:
                j = i
                while j < n and v[j] < STOP*v[max(0, i-WIN//2):i].max(): j += 1
                L = j - i
                if 2 <= L <= 14 and j < n and v[j:j+WIN//2].max(initial=0) >= MOVE and whole[max(0,i-3):j+3].max() < CUT:
                    f = i + 1
                    flags.setdefault(f//6, []).append((f, L))
                i = j + 1
            else:
                i += 1
res = []
for key in sorted(flags):
    if len(flags[key]) >= 3:
        f = min(x[0] for x in flags[key]); L = max(x[1] for x in flags[key])
        res.append({"t": round(t0 + f/30, 2), "stop_frames": L, "cells": len(flags[key])})
# merge flags closer than 0.3 s
m = []
for r in res:
    if m and r['t'] - m[-1]['t'] < 0.3: m[-1]['cells'] += r['cells']; continue
    m.append(r)
print("# Stop-start check (%s): %d frames, %d flagged" % (a, len(F), len(m)))
for r in m: print("  stop-start at %6.2f s: motion stops for %d frames and starts again (%d cells)" % (r['t'], r['stop_frames'], r['cells']))
if out: json.dump(m, open(out, 'w'), indent=1)
sys.exit(1 if m else 0)
