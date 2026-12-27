# Stable overlap factors for Unit 5 heads (flicker fix, Dec 23 2026; method copied from Unit 6 flicker/fix_factors.py).
# Input: heads-nosep.json (unshrunk heads, replay proven exact vs v2), heads-v2.json.
# Output: factors-v3.json {head: {frame: k}}, factors-v2.json (what v2 did), report printed.
# Rule (arrow standard): tip never moves. Two heads of near-equal size that overlap shrink TOGETHER by the
# same factor until they at most touch (3.3 px = 1 phone px apart), never below 11 px base. A clearly smaller
# head gives way alone. Per head the factor is held CONSTANT over each overlap episode (episode minimum;
# episodes closer than MERGE frames are merged) and eases in/out over RAMP frames outside the episode,
# so the size never changes frame to frame.
import json, math, sys, os
sys.path.insert(0, os.path.expanduser('~/workspace/projects/section-zero-blender/kit'))
from arrows import head_triangle_px, poly_gap, MIN_HEAD_PX
D = os.path.dirname(os.path.abspath(__file__))
PAD, FLOOR, EQUAL, MERGE, RAMP = 3.3, MIN_HEAD_PX[1], 1.25, 45, 20
N = json.load(open(D + '/heads-nosep.json'))['heads']
V = json.load(open(D + '/heads-v3.json'))['heads']   # current scene = Unit 5 v3
FAM = {'boats': [n for n in N if n.startswith('Head |')],
       'house': [n for n in N if n.startswith('House') and n.endswith('head')],
       'mean': [n for n in ('Mean • head', 'Step • original • head') if n in N]}

def vis(r):
    return r['a'] > 0.01 and r['s'][2] > 1e-7

def tri(r, k):
    return head_triangle_px(r['apex'], r['base'], r['w'], k)

def solve(gapfn, lo):
    if gapfn(lo) < 0:
        return lo
    a, b = lo, 1.0
    for _ in range(30):
        m = (a + b) / 2
        if gapfn(m) >= 0: a = m
        else: b = m
    return a

need = {}   # head -> {frame: k required}
for fam, hs in FAM.items():
    frames = sorted({int(f) for h in hs for f in N[h]['rows']})
    for f in frames:
        rs = {h: N[h]['rows'].get(str(f)) for h in hs}
        rs = {h: r for h, r in rs.items() if r and vis(r)}
        names = sorted(rs)
        for i in range(len(names)):
            for j in range(i + 1, len(names)):
                hi, hj = names[i], names[j]
                ri, rj = rs[hi], rs[hj]
                if poly_gap(tri(ri, 1), tri(rj, 1)) >= PAD:
                    continue
                Li, Lj = math.dist(ri['apex'], ri['base']), math.dist(rj['apex'], rj['base'])
                if max(Li, Lj) / max(1e-6, min(Li, Lj)) <= EQUAL:      # equal: shrink together
                    lo = min(1.0, max(FLOOR / ri['w'], FLOOR / rj['w']))
                    k = solve(lambda s: poly_gap(tri(ri, s), tri(rj, s)) - PAD, lo)
                    for h in (hi, hj):
                        need.setdefault(h, {})[f] = min(need.get(h, {}).get(f, 1.0), k)
                else:                                                   # smaller gives way alone
                    hs_, ro, rs_ = (hi, rj, ri) if Li < Lj else (hj, ri, rj)
                    lo = min(1.0, FLOOR / rs_['w'])
                    k = solve(lambda s: poly_gap(tri(rs_, s), tri(ro, 1)) - PAD, lo)
                    need.setdefault(hs_, {})[f] = min(need.get(hs_, {}).get(f, 1.0), k)

def smooth(t):
    return t * t * (3 - 2 * t)

out, report = {}, {}
for h, nk in need.items():
    fs = sorted(f for f, k in nk.items() if k < 0.999)
    if not fs:
        continue
    eps = []
    for f in fs:
        if eps and f - eps[-1][1] <= MERGE: eps[-1][1] = f
        else: eps.append([f, f])
    allf = sorted(int(f) for f in N[h]['rows'])
    kf = {f: 1.0 for f in allf}
    for a, b in eps:
        kc = min(nk[f] for f in range(a, b + 1) if f in nk)
        for f in allf:
            if a <= f <= b: t = 1.0
            elif a - RAMP <= f < a: t = smooth((f - (a - RAMP)) / RAMP)
            elif b < f <= b + RAMP: t = smooth(((b + RAMP) - f) / RAMP)
            else: continue
            kf[f] = min(kf[f], 1.0 - (1.0 - kc) * t)
    out[h] = {str(f): round(k, 6) for f, k in kf.items()}
    report[h] = [(a, b, round(min(nk[f] for f in range(a, b + 1) if f in nk), 3)) for a, b in eps]

v2k = {}
for h in N:
    if h not in V: continue
    v2k[h] = {f: round(V[h]['rows'][f]['s'][2] / N[h]['rows'][f]['s'][2], 6)
              if abs(N[h]['rows'][f]['s'][2]) > 1e-9 else 1.0 for f in N[h]['rows']}
json.dump(out, open(D + '/factors-v4.json', 'w'))
json.dump(v2k, open(D + '/factors-current-v3.json', 'w'))
for h, e in sorted(report.items()):
    print(h, e)
# max frame-to-frame step of k, v2 vs v3, visible frames only
def maxstep(kd, h):
    fs = sorted(int(f) for f in kd)
    st = [abs(kd[str(b)] - kd[str(a)]) for a, b in zip(fs, fs[1:]) if b == a + 1 and vis(N[h]['rows'][str(b)])]
    return max(st) if st else 0
print('max per-frame step (current v3 -> v4):')
for h in sorted(set(out) | {x for x in v2k if any(v < 0.999 for v in v2k[x].values())}):
    print(' ', h, round(maxstep(v2k[h], h), 3), '->', round(maxstep(out.get(h, {f: 1.0 for f in N[h]['rows']}), h), 3))
