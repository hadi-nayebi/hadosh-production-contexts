#!/usr/bin/env python3
"""UPDF-APPLY-U01-2: fold the writing group clock
crt-text (b8-crt-step, in-film-4) into their subtree keys so JSON key time = parent time;
remove the group clock. Cue-referenced times (screen-diagram/screen-step, values in the root
scene cues, in group-local time) are resolved to folded numeric times; root cues untouched.
Exact: track segments that straddle a clock breakpoint are split there; linear pieces stay linear,
hold pieces stay hold, smooth pieces become the exact cubic sub-arc as ['bezier', 1/3, y1, 2/3, y2]
(x controls 1/3, 2/3 make x(u)=u, so the player's Newton solve returns at once)."""
import json, sys, math

GROUPS = [('in-film-4', 'writing')]
CUES = {'question-start': 14.5667, 'card-reveal': 14.71, 'pencil-entry': 14.82, 'fork-motion': 16.1, 'junction-trace': 16.2564, 'fork-upper': 18.83, 'fork-lower': 18.9578}
ND = 9


def r(x):
    return round(x, ND)


def mapc(C, T):  # player.js mapClock
    if T <= C[0][0]:
        return C[0][1] + (T - C[0][0])
    for i in range(1, len(C)):
        a, b = C[i - 1]; c, d = C[i]
        if T <= c:
            return b + (T - a) * (d - b) / (c - a)
    a, b = C[-1]
    return b + (T - a)


def inv(C, tau):
    if tau <= C[0][1]:
        return C[0][0] + (tau - C[0][1])
    for i in range(1, len(C)):
        a, b = C[i - 1]; c, d = C[i]
        if d == b:
            if tau == b:
                raise ValueError('key exactly on a clock freeze value %r' % tau)
            continue
        if b < tau <= d:
            return a + (tau - b) * (c - a) / (d - b)
    a, b = C[-1]
    return a + (tau - b)


def S(u):
    return u * u * (3 - 2 * u)


def dS(u):
    return 6 * u * (1 - u)


def tau_of(w):
    if isinstance(w, (int, float)):
        return w
    name, off = (w[0], w[1] if len(w) > 1 else 0) if isinstance(w, list) else (w, 0)
    return CUES[name] + off


def fold_keys(C, keys):
    keys = [[tau_of(k[0]), k[1]] + list(k[2:]) for k in keys]
    bps = [T for T, _ in C]
    out = []
    t0, v0 = keys[0][0], keys[0][1]
    first = [r(inv(C, t0)), keys[0][1]] + list(keys[0][2:])
    out.append(first)
    for i in range(1, len(keys)):
        k = keys[i]
        ta, va = keys[i - 1][0], keys[i - 1][1]
        tb, vb = k[0], k[1]
        mode = k[2] if len(k) > 2 else None
        Ta, Tb = inv(C, ta), inv(C, tb)
        inside = [T for T in bps if Ta < T < Tb]
        if not inside:
            out.append([r(Tb), vb] + list(k[2:]))
            continue
        assert not isinstance(va, list), 'vector key straddles breakpoint'
        assert mode in (None, 'linear', 'hold', 'smooth'), mode
        pts = [Ta] + inside + [Tb]
        us = [0.0] + [(mapc(C, T) - ta) / (tb - ta) for T in inside] + [1.0]
        for j in range(1, len(pts)):
            ua, ub = us[j - 1], us[j]
            last = j == len(pts) - 1
            if mode == 'linear':
                val = vb if last else r(va + (vb - va) * ub)
                out.append([r(pts[j]), val, 'linear'])
            elif mode == 'hold':
                out.append([r(pts[j]), vb, 'hold'] if last else [r(pts[j]), va, 'linear'])
            else:  # smooth (default)
                ya, yb = S(ua), S(ub)
                val = vb if last else r(va + (vb - va) * yb)
                if yb == ya or vb == va:
                    out.append([r(pts[j]), val, 'linear'])
                else:
                    du = ub - ua
                    d0 = dS(ua) * du / (yb - ya); d1 = dS(ub) * du / (yb - ya)
                    out.append([r(pts[j]), val, ['bezier', 1 / 3, r(d0 / 3), 2 / 3, r(1 - d1 / 3)]])
    return out


def fold_track(C, v):
    if isinstance(v, dict):
        v = dict(v)
        if 'base' in v:
            v['base'] = fold_track(C, v['base'])
        if 'keys' in v:
            assert v.get('interp') is None
            v['keys'] = fold_track(C, v['keys'])
        # 'use' = constant root signal track, time-invariant, left as-is
        return v
    if isinstance(v, list) and v and isinstance(v[0], list):
        return fold_keys(C, v)
    return v  # constant


def fold_node(C, n):
    if 'time' in n:
        n['time'] = [r(inv(C, tau_of(x))) for x in n['time']]
    if 'frames' in n:
        n['frames'] = [[r(inv(C, tau_of(t))), a] for t, a in n['frames']]
    if 'tracks' in n:
        n['tracks'] = {k: fold_track(C, v) for k, v in n['tracks'].items()}
    for c in n.get('children', []):
        assert 'clock' not in c, c.get('id')
        fold_node(C, c)


def main(path):
    d = json.load(open(path))
    done = []
    for lst, gid in GROUPS:
        for g in d['nodes'][lst]:
            if g.get('id') == gid:
                C = g.pop('clock')
                for c in g.get('children', []):
                    fold_node(C, c)
                done.append((gid, C))
    assert [x for x, _ in done] == [g for _, g in GROUPS], done
    txt = json.dumps(d, indent=1, ensure_ascii=False) + '\n'
    open(path, 'w').write(txt)
    json.dump(done, open("/home/hatch/workspace/section-zero/polish/plans/jobs/UPDF-APPLY-U01-8/removed_clocks_7170.json", "w"))
    print('folded', [x for x, _ in done])


if __name__ == '__main__':
    main(sys.argv[1])
