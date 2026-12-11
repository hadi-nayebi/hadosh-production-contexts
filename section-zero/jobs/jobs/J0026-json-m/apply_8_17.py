#!/usr/bin/env python3
"""P001 PLN B021-025 v2.2 rows #8 and #17 (fragment b021-025 only). Node times are FILM-LOCAL = scene - 2.133.
#8  motor-yacht-set children (motor-yacht, -shadow, -pin): first slide (right, to the galleon's size) was per-frame keys
    local 147.5-149.1 (scene 149.633-151.233, peak 11.8 px/f at 150.43, i.e. inside the galleon pulse 150.43-150.78).
    Now ONE eased path (smoothstep, 2 keys) local 146.867-148.267 = scene 149.000-150.400 (starts in "modern design",
    lands 30 ms before the pulse window). Same from/to values. Second slide (down, 152.13-152.93) untouched.
#17 size-axis-galleon: draw scene 134.95-135.55 (local 132.817-133.417, smooth); opacity 0.33 -> 1.0 (fade-out at 158 scaled).
    size-column-up/-down/-foot/-ring: start scene 136.65 (every reveal key and time span +0.0833 s); stroke colour of the
    column parts -> rgb(36,86,63), and the axis trace too (one ink), for >=3:1 vs the plane (measured).
    galleon x/y: keys strictly inside local (132.066667, 137.5) removed -> constant 912.98 / 319.98 (no +-13 px wiggle).
"""
import json, sys
W = sys.argv[1]; P = W + '/system/scenes/section-zero/b021-025.json'
f = json.load(open(P)); idx = {}
def walk(n):
    idx[n['id']] = n
    for c in n.get('children', []) or []: walk(c)
for v in f['nodes'].values():
    for s in v: walk(s)
SH = 2.133; r4 = lambda x: round(x, 6)
# ---- #8
A0, A1 = 147.5, 149.1          # old slide window (local)
N0, N1 = 149.0 - SH, 150.4 - SH  # new (local)
for nid in ('motor-yacht', 'motor-yacht-shadow', 'motor-yacht-pin'):
    tr = idx[nid]['tracks']
    for ch in ('x', 'y', 'scale'):
        k = tr.get(ch)
        if not isinstance(k, list): continue
        before = [p for p in k if p[0] < A0 - 1e-6]; win = [p for p in k if A0 - 1e-6 <= p[0] <= A1 + 0.25]
        after = [p for p in k if p[0] > A1 + 0.25]
        assert before and after, (nid, ch)
        v0 = before[-1][1]; v1 = after[0][1]
        assert all(abs(p[1] - v0) < 0.05 for p in k if N0 - 0.05 <= p[0] < A0), (nid, ch, 'not at rest before')
        assert all(abs(p[1] - v1) < 0.05 for p in k if A1 + 0.2 <= p[0] <= after[0][0]), (nid, ch, 'not at rest after')
        before = [p for p in before if p[0] < N0 - 1e-6]
        new = before + [[r4(N0), v0, 'linear'], [r4(N1), v1, 'smooth']] + after
        if ch != 'x': assert abs(v1 - v0) < 0.05, (nid, ch, v0, v1)
        print(nid, ch, f'{v0:.2f} -> {v1:.2f}', 'keys', len(k), '->', len(new)); tr[ch] = new
# ---- #17 axis trace
ax = idx['size-axis-galleon']
assert ax['tracks']['draw'] == [[131.333333, 0], [132.9, 1, 'linear']], ax['tracks']['draw']
ax['tracks']['draw'] = [[r4(134.95 - SH), 0], [r4(135.55 - SH), 1, 'smooth']]
op = ax['tracks']['opacity']; assert abs(op[0][1] - 0.33) < 1e-3
ax['tracks']['opacity'] = [[p[0], round(p[1] / 0.33, 4)] + p[2:] for p in op]
ax['time'] = [r4(134.95 - SH - 0.0167), ax['time'][1]]
assert ax['path']['strokes'][0]['color'] == 'rgb(44,101,74)'; ax['path']['strokes'][0]['color'] = 'rgb(36,86,63)'
# ---- #17 column
D = r4(136.65 - SH - 134.433333)   # +0.083334
INK = 'rgb(36,86,63)'   # measured J0012 frame 4080 (scene 136.0): min 3.42:1 / median 4.12:1 vs the plane along both strokes; rgb(44,101,74) measured min 2.76:1 (fails)
for nid, rk in (('size-column-up', 'revealUp'), ('size-column-down', 'revealDown'), ('size-column-foot', 'revealDown'), ('size-column-ring', None)):
    n = idx[nid]
    if rk: n['tracks'][rk] = [[r4(p[0] + D), p[1]] + p[2:] for p in n['tracks'][rk]]
    n['time'] = [r4(n['time'][0] + D), n['time'][1]]
    for s in n['path']['strokes']:
        assert s['color'] == 'rgb(96,140,112)'; s['color'] = INK
    print(nid, rk, n['tracks'].get(rk) if rk else '', n['time'])
assert abs(idx['size-column-up']['tracks']['revealUp'][0][0] + SH - 136.65) < 1e-3
# ---- #17 galleon still
g = idx['galleon']['tracks']
for ch, val in (('x', 912.98), ('y', 319.98)):
    k = g[ch]; assert abs(k[0][0] - 132.066667) < 1e-6 and abs(k[0][1] - val) < 1e-6
    end = [p for p in k if abs(p[0] - 137.5) < 1e-6][0]; assert abs(end[1] - val) < 0.01
    g[ch] = [p for p in k if not (132.066667 < p[0] < 137.5 - 1e-6)]
    print('galleon', ch, len(k), '->', len(g[ch]))
open(P, 'w').write(json.dumps(f, ensure_ascii=False, indent=1) + '\n')
print('written', P)
