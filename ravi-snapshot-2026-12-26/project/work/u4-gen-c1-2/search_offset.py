"""Grid-search constant world offsets for houseboat/speedboat cards (ramp f18-34 in,
hold after; f1-17 word stage untouched). Objective: settled>=8px, moving>=0 all pairs."""
import sys, math, itertools
sys.path.insert(0, 'work/u4-gen-c1-2')
import numpy as np
import probe_cards as P

def ramp_offset(vec, f0=18, f1=34):
    v = np.array(vec, dtype=np.float64)
    def fn(f):
        if f < f0: return np.zeros(3)
        if f >= f1: return v
        t = (f - f0) / (f1 - f0)
        return v * (t * t * (3 - 2 * t))
    return fn

def card_worst(cn, offset_fn):
    ck = cn.split(' | ', 1)[1]
    rects, centres = P.rects_for(cn, offset_fn)
    worst_s, worst_m = (1e9, None), (1e9, None)
    for pk, kind, pn in P.points:
        if kind == 'pin' and pk == ck:
            continue
        pdrawn = P.d.drawn(pn)[:P.NF]; porig = P.d.origins(pn)[:P.NF]
        for i, r in rects.items():
            if not pdrawn[i]:
                continue
            cm = np.vstack([P.cam[i], [0, 0, 0, 1]])
            p = P.E.project(cm, porig[i], P.lens[i], P.sensor[i])
            if p is None:
                continue
            dx = max(r[0] - p[0], p[0] - r[2], 0.0)
            dy = max(r[1] - p[1], p[1] - r[3], 0.0)
            gap = math.hypot(dx, dy)
            if dx == 0.0 and dy == 0.0:
                gap = -min(p[0] - r[0], r[2] - p[0], p[1] - r[1], r[3] - p[1])
            speed = (float(np.linalg.norm(centres[i] - centres[i - 1]))
                     if i - 1 in centres else 0.0)
            if speed > 2.0:
                if gap < worst_m[0]: worst_m = (gap, (pn, i + 1))
            else:
                if gap < worst_s[0]: worst_s = (gap, (pn, i + 1))
    return worst_s, worst_m

for cn in ('Rim | houseboat', 'Rim | speedboat'):
    print(cn, 'baseline', card_worst(cn, lambda f: np.zeros(3)))
    best = []
    for dx in np.arange(-0.30, 0.301, 0.05):
        for dy in np.arange(-0.30, 0.301, 0.05):
            for dz in np.arange(-0.10, 0.401, 0.05):
                if dx == dy == dz == 0: continue
                s, m = card_worst(cn, ramp_offset((dx, dy, dz)))
                if s[0] >= 8.0 and m[0] >= 0:
                    best.append((round(float(np.linalg.norm([dx, dy, dz])), 3),
                                 (round(dx, 2), round(dy, 2), round(dz, 2)),
                                 round(s[0], 1), s[1], round(m[0], 1), m[1]))
    best.sort()
    print(cn, 'passing offsets', len(best))
    for b in best[:12]:
        print('  ', b)
