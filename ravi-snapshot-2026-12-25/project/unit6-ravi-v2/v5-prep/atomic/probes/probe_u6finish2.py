import sys, json
from pathlib import Path
sys.path[:0] = ['/home/hatch/workspace/projects/section-zero-blender/origin-grid/stability/atomic']
import bpy, numpy as np, bpy_tracks as T
fr = T.frames(); C, Q, F = T.cam_track(fr)
def qmul(a, b):
    w1, x1, y1, z1 = a.T; w2, x2, y2, z2 = b.T
    return np.stack([w1*w2-x1*x2-y1*y2-z1*z2, w1*x2+x1*w2+y1*z2-z1*y2, w1*y2-x1*z2+y1*w2+z1*x2, w1*z2+x1*y2-y1*x2+z1*w2], 1)
def qconj(q): return q * np.array([1, -1, -1, -1])
def qrot(q, v):
    p = np.concatenate([np.zeros((len(v), 1)), v], 1); return qmul(qmul(q, p), qconj(q))[:, 1:]
o = {}
for n in ('Drum 1 rim', 'Drum 3 rim'):
    tr = T.read_all(T.ob(n), fr); rel = qrot(qconj(Q), tr['location'] - C)
    o[n] = {int(f): dict(w=[round(x, 5) for x in tr['location'][f-1]], rel=[round(x, 5) for x in rel[f-1]], a=round(float(tr['color'][f-1][3]), 3))
            for f in list(range(1318, 1362)) + [760, 765, 791, 800, 1000]}
print(sorted({k for k in T.read_all(T.ob('Drum 1 rim'), fr)}))
Path(__file__).with_suffix('.json').write_text(json.dumps(o, indent=0))
