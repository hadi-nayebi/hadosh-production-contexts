#!/usr/bin/env python3
"""Numeric equivalence: every track/span/frame in the title+crt-text groups, old (group clock) vs new (folded),
sampled at every 1/30 s from 0 to 50 s (and at 1/240 s), mirroring player.js sample()/mapClock()."""
import json, sys
sys.path.insert(0, '/home/hatch/workspace/section-zero/polish/plans/jobs/UPDF-APPLY-U01-2')
from fold_clocks import mapc, GROUPS, tau_of


def bez(x1, y1, x2, y2):
    cx = 3 * x1; bx = 3 * (x2 - x1) - cx; ax = 1 - cx - bx; cy = 3 * y1; by = 3 * (y2 - y1) - cy; ay = 1 - cy - by
    X = lambda u: ((ax * u + bx) * u + cx) * u; Y = lambda u: ((ay * u + by) * u + cy) * u; dX = lambda u: (3 * ax * u + 2 * bx) * u + cx
    def f(v):
        if v <= 0: return 0
        if v >= 1: return 1
        u = v
        for _ in range(8):
            e = X(u) - v
            if abs(e) < 1e-7: return Y(u)
            d = dX(u)
            if abs(d) < 1e-6: break
            u -= e / d
        lo, hi = 0, 1; u = v
        for _ in range(40):
            x = X(u)
            if abs(x - v) < 1e-7: break
            if x < v: lo = u
            else: hi = u
            u = (lo + hi) / 2
        return Y(u)
    return f


def ease(m):
    if m is None or m == 'smooth': return lambda v: v * v * (3 - 2 * v)
    if m == 'linear': return lambda v: v
    if m == 'hold': return lambda v: 1 if v >= 1 else 0
    if isinstance(m, list) and m[0] == 'bezier': return bez(*m[1:5])
    raise ValueError(m)


def sample(tr, t):
    if isinstance(tr, dict):
        return sample(tr.get('base', tr.get('keys')), t)
    if not isinstance(tr, list) or not tr or not isinstance(tr[0], list): return tr
    if t <= tr[0][0]: return tr[0][1]
    for i in range(1, len(tr)):
        t1, v1 = tr[i][0], tr[i][1]; m = tr[i][2] if len(tr[i]) > 2 else None
        t0, v0 = tr[i - 1][0], tr[i - 1][1]
        if t <= t1:
            e = ease(m)(min(1, max(0, (t - t0) / (t1 - t0))))
            if isinstance(v0, list): return [a + (b - a) * e for a, b in zip(v0, v1)]
            return v0 + (v1 - v0) * e
    return tr[-1][1]


def frame_at(frames, t):
    j = 0
    while j + 1 < len(frames) and frames[j + 1][0] <= t: j += 1
    return frames[j][1]


def collect(n, path, out):
    if 'time' in n: n['time'] = [tau_of(x) for x in n['time']]
    for k, v in (n.get('tracks') or {}).items():
        if isinstance(v, list) and v and isinstance(v[0], list):
            n['tracks'][k] = [[tau_of(key[0]), key[1]] + list(key[2:]) for key in v]
    out[path] = n
    for i, c in enumerate(n.get('children', [])): collect(c, path + '/' + str(c.get('id', i)), out)


old = json.load(open(sys.argv[1])); new = json.load(open(sys.argv[2]))
og = {g['id']: g for lst in old['nodes'].values() for g in lst}; ng = {g['id']: g for lst in new['nodes'].values() for g in lst}
worst = {}; nchk = 0; bad = []
for _lst, gid in GROUPS:
    C = og[gid]['clock']; assert 'clock' not in ng[gid]
    a = {}; b = {}
    for c in og[gid].get('children', []): collect(c, c['id'], a)
    for c in ng[gid].get('children', []): collect(c, c['id'], b)
    assert a.keys() == b.keys()
    for p in a:
        A, B = a[p], b[p]
        # spans are evaluated against the PARENT's time: for direct children parent time = group local
        # (old) vs screen (new); for deeper nodes it is the folded local of the parent group -> also screen.
        steps = [i / 240 for i in range(0, 50 * 240)]
        for T in steps:
            tl = mapc(C, T)
            if 'time' in A:
                on_a = A['time'][0] <= tl < A['time'][1]; on_b = B['time'][0] <= T < B['time'][1]
                if on_a != on_b: bad.append((gid, p, 'span', T, on_a, on_b))
            if 'frames' in A:
                fa, fb = frame_at(A['frames'], tl), frame_at(B['frames'], T)
                if fa != fb: bad.append((gid, p, 'frame', T, fa, fb))
            for k, tr in (A.get('tracks') or {}).items():
                va, vb = sample(tr, tl), sample(B['tracks'][k], T)
                nchk += 1
                if isinstance(va, list):
                    d = max(abs(x - y) for x, y in zip(va, vb))
                elif isinstance(va, (int, float)):
                    d = abs(va - vb)
                else:
                    d = 0 if va == vb else 1e9
                key = (gid, p, k)
                if d > worst.get(key, (0, 0))[0]: worst[key] = (d, T)
print('samples', nchk, 'span/frame mismatches', len(bad))
for x in bad[:20]: print(' ', x)
top = sorted(worst.items(), key=lambda kv: -kv[1][0])[:12]
for k, (d, T) in top: print('  max|diff| %.3g at T=%.4f' % (d, T), k)
