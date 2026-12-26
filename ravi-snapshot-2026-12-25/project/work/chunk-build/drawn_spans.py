"""Drawn spans per dumped object from the evaluated v6 dump: drawn = present (depsgraph) AND world scale > 1e-3."""
import json, numpy as np, sys
D = '/home/hatch/workspace/projects/section-zero-blender/unit3-build/dump/'
m = json.load(open(D + 'v6.json')); keys = m['keys']; n = m['n_frames']; K = len(keys)
print(m['shapes'], file=sys.stderr)
pres = np.fromfile(D + 'v6.pres.u8', dtype=np.uint8).reshape(n, K)
mw = np.fromfile(D + 'v6.mw.f32', dtype=np.float32)
mw = mw.reshape(n, K, -1)
c = mw.shape[2]
M = mw.reshape(n, K, 4, 4) if c == 16 else mw.reshape(n, K, 3, 4)
sc = np.linalg.norm(M[:, :, :3, :3], axis=2).max(axis=2)   # max column length
drawn = (pres > 0) & (sc > 1e-3)
out = {}
for j, k in enumerate(keys):
    f = np.nonzero(drawn[:, j])[0]
    if len(f) == 0: out[k] = None; continue
    runs = []; s = f[0]; p = f[0]
    for x in f[1:]:
        if x != p + 1: runs.append([int(s) + 1, int(p) + 1]); s = x
        p = x
    runs.append([int(s) + 1, int(p) + 1])
    out[k] = runs
json.dump(dict(rule='present & world max column length > 1e-3; frames 1-based', n=n, spans=out), open('drawn-spans-v6.json', 'w'))
print('objects', K, 'never drawn', sum(v is None for v in out.values()))
