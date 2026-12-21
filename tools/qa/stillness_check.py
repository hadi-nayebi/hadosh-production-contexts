"""Stillness check on a rendered film (round 19, Hadi Dec 21: a motion graphic must not hold still; at most 2 s with no visible change).

  python3 tools/qa/stillness_check.py FILM.mp4 [--limit 2.0] [--json OUT]

Per frame, the mean absolute luma change from the previous frame (320 x 180, 0-255) and the largest change in any cell of a 16 x 9 grid.
A frame is still when the whole-frame change is under 0.25 and no cell changes by more than 1.0 (nothing visible moves anywhere).
Every run of still frames longer than --limit seconds is listed. Exit 1 if any."""
import subprocess, sys, json, numpy as np
a = sys.argv[1]; lim = float(sys.argv[sys.argv.index('--limit') + 1]) if '--limit' in sys.argv else 2.0
out = sys.argv[sys.argv.index('--json') + 1] if '--json' in sys.argv else None
W, H = 320, 180
raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', a, '-vf', 'scale=%d:%d,format=gray' % (W, H), '-f', 'rawvideo', '-'], capture_output=True).stdout
F = np.frombuffer(raw, np.uint8).reshape(-1, H, W).astype(np.float32)
d = np.abs(np.diff(F, axis=0)); whole = d.mean(axis=(1, 2)); cell = d.reshape(len(d), 9, 20, 16, 20).mean(axis=(2, 4)).max(axis=(1, 2))
still = (whole < 0.25) & (cell < 1.0)
runs = []; i = 0
while i < len(still):
    if still[i]:
        j = i
        while j < len(still) and still[j]: j += 1
        if (j - i)/30 > lim: runs.append({"from": round((i+1)/30, 2), "to": round((j+1)/30, 2), "s": round((j-i)/30, 2)})
        i = j
    else: i += 1
print("# Stillness check (%s): %d frames, limit %.1f s, %d stretches over it" % (a, len(F), lim, len(runs)))
for r in runs: print("  still %6.2f-%6.2f s (%.2f s)" % (r['from'], r['to'], r['s']))
np.save(out.replace('.json', '-whole.npy'), whole) if out else None
if out: json.dump(runs, open(out, 'w'), indent=1)
sys.exit(1 if runs else 0)
