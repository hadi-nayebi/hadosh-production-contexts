#!/usr/bin/env python3
"""Row 7184 CHECK: re-extract events in screen time (root clock inverse).
Root: b8-google opacity reaches 1 at <=30.95 screen; crt-diagram (and
crt-step tail) fully off before Google starts. Pristine printed for contrast."""
import json, pathlib, sys

def load(root):
    root = pathlib.Path(root)
    final = json.load(open(root / 'system/scenes/section-zero-b001-035.final.json'))
    clock = final['root']['clock']
    d = json.load(open(root / 'system/scenes/section-zero/b001-005.json'))
    found = {}
    def walk(o):
        if isinstance(o, dict):
            if o.get('id') in ('b8-google', 'b8-crt-diagram', 'b8-crt-step'):
                found[o['id']] = o
            for v in o.values():
                walk(v)
        elif isinstance(o, list):
            for v in o:
                walk(v)
    walk(d['nodes'])
    return clock, found

def screen_of(clock, local):
    pts = sorted(clock, key=lambda p: p[1])
    for (sa, la), (sb, lb) in zip(pts, pts[1:]):
        if la <= local <= lb:
            return sa + (local - la) * (sb - sa) / (lb - la)
    # past last pair: extrapolate final slope
    (sa, la), (sb, lb) = pts[-2], pts[-1]
    return sa + (local - la) * (sb - sa) / (lb - la)

def local_of(clock, screen):
    for (sa, la), (sb, lb) in zip(clock, clock[1:]):
        if sa <= screen <= sb:
            return la + (screen - sa) * (lb - la) / (sb - sa)
    (sa, la), (sb, lb) = clock[-2], clock[-1]
    return la + (screen - sa) * (lb - la) / (sb - sa)

def keys_val(keys, t):
    if t <= keys[0][0]:
        return keys[0][1]
    for (ta, va), (tb, vb) in zip(keys, keys[1:]):
        if t <= tb:
            u = (t - ta) / (tb - ta)
            return va + (vb - va) * u * u * (3 - 2 * u)
    return keys[-1][1]

for label, root in [('pristine', sys.argv[1]), ('root', sys.argv[2])]:
    clock, n = load(root)
    g, c, s = n['b8-google']['tracks'], n['b8-crt-diagram']['tracks'], n['b8-crt-step']['tracks']
    print(label, 'google opacity screen keys',
          [(round(screen_of(clock, t), 4), v) for t, v in g['opacity']])
    print(label, 'google revealDown screen keys',
          [(round(screen_of(clock, t), 4), v) for t, v in g['revealDown']])
    print(label, 'crt-diagram opacity screen keys',
          [(round(screen_of(clock, t), 4), v) for t, v in c['opacity']])
    print(label, 'crt-step opacity screen tail',
          [(round(screen_of(clock, t), 4), v) for t, v in s['opacity'][-2:]])
    # sample every 0.001 screen s, 29.0-33.0
    ts = [29.0 + i * 0.001 for i in range(4001)]
    gv = [(t, keys_val(g['opacity'], local_of(clock, t))) for t in ts]
    rv = [(t, keys_val(g['revealDown'], local_of(clock, t))) for t in ts]
    cv = [(t, keys_val(c['opacity'], local_of(clock, t))) for t in ts]
    sv = [(t, keys_val(s['opacity'], local_of(clock, t))) for t in ts]
    g_start = next(t for t, v in gv if v > 0)
    g_full = next(t for t, v in gv if v >= 1)
    r_full = next(t for t, v in rv if v >= 1)
    c_off = next(t for t, v in cv if t > 29.0 and v == 0 and
                 all(vv == 0 for tt, vv in cv if tt >= t))
    s_off = next(t for t, v in sv if t > 29.0 and v == 0 and
                 all(vv == 0 for tt, vv in sv if tt >= t))
    print(label, f'sampled google start {g_start:.3f} opacity=1 at {g_full:.3f} '
                 f'revealDown=1 at {r_full:.3f} crt-diagram off {c_off:.3f} '
                 f'crt-step off {s_off:.3f}')
    if label == 'root':
        assert g_full <= 30.95, g_full
        assert r_full <= 30.95, r_full
        assert c_off < g_start, (c_off, g_start)
        assert s_off < g_start, (s_off, g_start)
        print('root CHECK PASS: opacity=1 <=30.95, crt off before google start, '
              f'gap {g_start - c_off:.3f} s')
