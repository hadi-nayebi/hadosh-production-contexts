#!/usr/bin/env python3
"""Compare proof renders of a re-timed scene (new numbering) with the delivered unit movie frames.
usage: compare.py MOVIE PROOF_DIR OUT_JSON  (proof clips named <tag>.mp4 with <tag>.log holding --start)
Each proof clip covers new frames a..b; frame g must match movie frame g (1-based) within encode noise.
Discrimination check: the same proof frame vs movie frame g+-10 must be clearly worse in moving shots."""
import sys, json, subprocess as sp, re, glob, os
import numpy as np
W, H = 1280, 720
def frames(path, first=None, n=None):
    vf = [] if first is None else ['-vf', f'select=between(n\\,{first-1}\\,{first-1+n-1})', '-fps_mode', 'passthrough']
    raw = sp.check_output(['ffmpeg', '-v', 'error', '-threads', '1', '-i', path, *vf, '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'])
    return np.frombuffer(raw, np.uint8).reshape(-1, H, W, 3)
movie, pdir, out = sys.argv[1:4]
res = {}
for clip in sorted(glob.glob(os.path.join(pdir, '*.mp4'))):
    tag = os.path.basename(clip)[:-4]
    a = b = None
    with open(os.path.join(pdir, tag + '.ranges')) as f: a, b = map(int, f.read().split())
    P = frames(clip); assert len(P) == b - a + 1, (tag, len(P))
    M = frames(movie, a - 10, b - a + 21)          # movie frames a-10 .. b+10
    rows = []
    for i, g in enumerate(range(a, b + 1)):
        d = np.abs(P[i].astype(np.int16) - M[i + 10].astype(np.int16))
        off = [float(np.abs(P[i].astype(np.int16) - M[i + 10 + k].astype(np.int16)).mean()) for k in (-10, 10)]
        rows.append(dict(frame=g, mean=round(float(d.mean()), 3), p999=int(np.percentile(d, 99.9)), max=int(d.max()),
                         off10_mean=[round(x, 2) for x in off]))
    res[tag] = rows
    print(tag, a, b, 'worst mean %.3f p99.9 %d' % (max(r['mean'] for r in rows), max(r['p999'] for r in rows)),
          'vs +-10 frames min mean %.2f' % min(min(r['off10_mean']) for r in rows))
json.dump(res, open(out, 'w'), indent=1)
