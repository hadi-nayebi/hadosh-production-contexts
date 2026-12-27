"""v7 reference: largest single-frame arrow length ratio change while drawn (tail = Shaft origin,
tip = Head origin, as the extractor reads the tip), GEN timeline, per boat. Bound for the continuity check."""
import json, sys, numpy as np
sys.path.insert(0, 'kit'); import timing
DD = 'unit5-build/dump/'
ev = json.load(open(DD + 'v7.json')); K = ev['keys']; NK = len(K); kidx = {n: i for i, n in enumerate(K)}; F1 = 3236
mw = np.memmap(DD + 'v7.mw.f32', np.float32, 'r', shape=(F1, NK, 3, 4))
col = np.memmap(DD + 'v7.col.f32', np.float32, 'r', shape=(F1, NK, 4)); pres = np.memmap(DD + 'v7.pres.u8', np.uint8, 'r', shape=(F1, NK))
rt = json.load(open('work/u5-gen-inputs/retime.json')); W = timing.remap_fn([tuple(e) for e in rt['edits']])
G2V = np.zeros(3381, int)
for f in range(1, F1 + 1): G2V[W(f)] = f
for g in range(1, 3381):
    if G2V[g] == 0: G2V[g] = G2V[g - 1]
GV = G2V[1:] - 1
out = {}
for b in ('canoe', 'cutter', 'houseboat', 'longship'):
    s, h = kidx['Shaft | ' + b], kidx['Head | ' + b]
    M = np.array(mw[GV, s], float); wsc = np.linalg.norm(M[:, :, :3], axis=1).max(axis=1)
    vis = (pres[GV, s] > 0) & (wsc > 1e-3) & (col[GV, s, 3] > 0.01)
    L = np.linalg.norm(np.array(mw[GV, h, :, 3], float) - M[:, :, 3], axis=1)
    r = np.abs(L[1:] / L[:-1] - 1); ok = vis[1:] & vis[:-1]
    r[~ok] = 0; i = int(r.argmax())
    out[b] = dict(max_ratio=round(float(r.max()), 5), at_gen=i + 2)
    print(b, out[b])
print('V7_MAX_RATIO', max(v['max_ratio'] for v in out.values()))
