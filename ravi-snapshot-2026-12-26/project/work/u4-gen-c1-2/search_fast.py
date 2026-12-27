"""Fast offset search: per-frame screen Jacobian of card centre; rect shifted by J@offset
(approx), candidates verified exactly with probe_cards.judge afterwards."""
import sys, math
sys.path.insert(0, 'work/u4-gen-c1-2')
import numpy as np
import probe_cards as P

def ramp(f, f0=18, f1=34):
    if f < f0: return 0.0
    if f >= f1: return 1.0
    t = (f - f0) / (f1 - f0)
    return t * t * (3 - 2 * t)

def prep(cn):
    ck = cn.split(' | ', 1)[1]
    rects, centres = P.rects_for(cn, lambda f: np.zeros(3))
    frames = sorted(rects)
    R = np.array([rects[i] for i in frames])          # n x 4
    C = np.array([centres[i] for i in frames])
    F = np.array([i + 1 for i in frames])
    # Jacobian: project card origin + basis*eps
    org = P.d.origins(cn)
    J = np.zeros((len(frames), 2, 3))
    eps = 0.01
    for a, i in enumerate(frames):
        cm = np.vstack([P.cam[i], [0, 0, 0, 1]])
        p0 = P.E.project(cm, org[i], P.lens[i], P.sensor[i])
        for k in range(3):
            q = org[i].copy(); q[k] += eps
            p1 = P.E.project(cm, q, P.lens[i], P.sensor[i])
            J[a, :, k] = (np.array(p1) - np.array(p0)) / eps
    speed = np.zeros(len(frames))
    idx = {f: a for a, f in enumerate(F)}
    for a, f in enumerate(F):
        if f - 1 in idx:
            speed[a] = np.linalg.norm(C[a] - C[idx[f - 1]])
    pts = []  # (name, px array aligned to frames, drawn mask)
    for pk, kind, pn in P.points:
        if kind == 'pin' and pk == ck:
            continue
        pdrawn = P.d.drawn(pn)[:P.NF]; porig = P.d.origins(pn)[:P.NF]
        px = np.full((len(frames), 2), np.nan)
        for a, i in enumerate(frames):
            if pdrawn[i]:
                cm = np.vstack([P.cam[i], [0, 0, 0, 1]])
                p = P.E.project(cm, porig[i], P.lens[i], P.sensor[i])
                if p is not None:
                    px[a] = p
        pts.append((pn, px))
    return F, R, J, speed, pts

def worst(pre, vec):
    F, R, J, speed, pts = pre
    shift = np.einsum('aij,j->ai', J, np.array(vec)) * np.array([ramp(f) for f in F])[:, None]
    # moving class changes with ramp; approx: baseline speed + ramp derivative shift
    R2 = R + np.hstack([shift, shift])
    ws, wm = 1e9, 1e9
    for pn, px in pts:
        ok = ~np.isnan(px[:, 0])
        dx = np.maximum(np.maximum(R2[:, 0] - px[:, 0], px[:, 0] - R2[:, 2]), 0.0)
        dy = np.maximum(np.maximum(R2[:, 1] - px[:, 1], px[:, 1] - R2[:, 3]), 0.0)
        gap = np.hypot(dx, dy)
        inside = (dx == 0) & (dy == 0)
        depth = np.minimum(np.minimum(px[:, 0] - R2[:, 0], R2[:, 2] - px[:, 0]),
                           np.minimum(px[:, 1] - R2[:, 1], R2[:, 3] - px[:, 1]))
        gap = np.where(inside, -depth, gap)
        gap = np.where(ok, gap, 1e9)
        s = gap[speed <= 2.0]; m = gap[speed > 2.0]
        if len(s): ws = min(ws, s.min())
        if len(m): wm = min(wm, m.min())
    return ws, wm

if __name__ == '__main__':
    for cn in ('Rim | houseboat', 'Rim | speedboat'):
        pre = prep(cn)
        print(cn, 'baseline approx', [round(x, 1) for x in worst(pre, (0, 0, 0))])
        best = []
        for dx in np.arange(-0.30, 0.301, 0.025):
            for dy in np.arange(-0.30, 0.301, 0.025):
                for dz in np.arange(-0.10, 0.401, 0.025):
                    if dx == dy == dz == 0: continue
                    s, m = worst(pre, (dx, dy, dz))
                    if s >= 10.0 and m >= 2.0:   # margin for approx
                        best.append((round(float(np.linalg.norm([dx, dy, dz])), 3),
                                     (round(dx, 3), round(dy, 3), round(dz, 3)),
                                     round(float(s), 1), round(float(m), 1)))
        best.sort()
        print(cn, 'candidates', len(best))
        for b in best[:15]:
            print('  ', b)

    print('--- settled-only, wider ---')
    for cn in ('Rim | houseboat', 'Rim | speedboat'):
        pre = prep(cn); best = []
        for dx in np.arange(-0.5, 0.501, 0.025):
            for dy in np.arange(-0.5, 0.501, 0.025):
                for dz in np.arange(-0.2, 0.801, 0.025):
                    if dx == dy == dz == 0: continue
                    s, m = worst(pre, (dx, dy, dz))
                    if s >= 10.0:
                        best.append((round(float(np.linalg.norm([dx, dy, dz])), 3),
                                     (round(dx, 3), round(dy, 3), round(dz, 3)),
                                     round(float(s), 1), round(float(m), 1)))
        best.sort(); print(cn, 'settled candidates', len(best))
        for b in best[:10]: print('  ', b)
        # best moving among settled-passing with norm<=0.35
        cand = [b for b in best if b[0] <= 0.35]
        if cand: print(cn, 'best moving (norm<=0.35)', max(cand, key=lambda b: b[3]))
