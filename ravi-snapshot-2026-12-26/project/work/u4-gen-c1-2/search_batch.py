"""Batch offset search (settled>=8, report moving), ramp f18-34.
Also segment offsets for houseboat: seg A f18-500, seg B f501+ (ramp 501-517)."""
import sys
sys.path.insert(0, 'work/u4-gen-c1-2')
import numpy as np
from search_fast import prep, ramp

def batch(pre, offsets, ramp_fn):
    F, R, J, speed, pts = pre
    PX = np.stack([px for _, px in pts])              # P x n x 2
    ok = ~np.isnan(PX[:, :, 0])
    w = np.array([ramp_fn(f) for f in F])             # n
    settled = speed <= 2.0
    out = []
    for vec in offsets:
        shift = np.einsum('aij,j->ai', J, np.array(vec)) * w[:, None]
        R2 = R + np.hstack([shift, shift])            # n x 4
        dx = np.maximum(np.maximum(R2[None, :, 0] - PX[:, :, 0],
                                   PX[:, :, 0] - R2[None, :, 2]), 0.0)
        dy = np.maximum(np.maximum(R2[None, :, 1] - PX[:, :, 1],
                                   PX[:, :, 1] - R2[None, :, 3]), 0.0)
        gap = np.hypot(dx, dy)
        depth = np.minimum(np.minimum(PX[:, :, 0] - R2[None, :, 0], R2[None, :, 2] - PX[:, :, 0]),
                           np.minimum(PX[:, :, 1] - R2[None, :, 1], R2[None, :, 3] - PX[:, :, 1]))
        gap = np.where((dx == 0) & (dy == 0), -depth, gap)
        gap = np.where(ok, gap, 1e9)
        out.append((gap[:, settled].min(), gap[:, ~settled].min()))
    return out

if __name__ == '__main__':
    grid = [(dx, dy, dz) for dx in np.arange(-0.5, 0.501, 0.05)
            for dy in np.arange(-0.5, 0.501, 0.05)
            for dz in np.arange(-0.2, 0.801, 0.05) if (dx, dy, dz) != (0, 0, 0)]
    for cn in ('Rim | houseboat', 'Rim | speedboat'):
        pre = prep(cn)
        res = batch(pre, grid, ramp)
        cand = [(round(float(np.linalg.norm(v)), 3), tuple(round(x, 2) for x in v),
                 round(float(s), 1), round(float(m), 1))
                for v, (s, m) in zip(grid, res) if s >= 8.5]
        cand.sort()
        print(cn, 'settled>=8.5 candidates', len(cand))
        for c in cand[:10]: print('  ', c)
        small = [c for c in cand if c[0] <= 0.4]
        if small: print(cn, 'best moving norm<=0.4', max(small, key=lambda c: c[3]))
        both = [c for c in cand if c[3] >= 2.0]
        print(cn, 'settled>=8.5 & moving>=2', len(both), both[:5])

    def ramp_seg(f, f0=500, f1=530):
        if f < f0: return 0.0
        if f >= f1: return 1.0
        t = (f - f0) / (f1 - f0)
        return t * t * (3 - 2 * t)

    pre = prep('Rim | houseboat')
    res = batch(pre, grid, ramp_seg)
    cand = [(round(float(np.linalg.norm(v)), 3), tuple(round(x, 2) for x in v),
             round(float(s), 1), round(float(m), 1))
            for v, (s, m) in zip(grid, res) if s >= 8.5]
    cand.sort()
    print('houseboat late-seg settled>=8.5', len(cand))
    for c in cand[:10]: print('  ', c)
    both = [c for c in cand if c[3] >= 0]
    print('houseboat late-seg settled>=8.5 & moving>=0', len(both), both[:5])
    if cand:
        small = [c for c in cand if c[0] <= 0.4]
        if small: print('best moving norm<=0.4', max(small, key=lambda c: c[3]))

    res = batch(pre, grid, ramp_seg)
    order = sorted(range(len(grid)), key=lambda i: -res[i][0])[:10]
    print('houseboat late-seg best settled:')
    for i in order: print('  ', tuple(round(x,2) for x in grid[i]), [round(float(x),1) for x in res[i]])
    for f0,f1 in ((460,530),(481,521),(500,560),(530,560)):
        rf = lambda f, a=f0, b=f1: ramp_seg(f, a, b)
        res = batch(pre, grid, rf)
        i = max(range(len(grid)), key=lambda i: res[i][0])
        print('ramp',f0,f1,'best',tuple(round(x,2) for x in grid[i]),[round(float(x),1) for x in res[i]])
