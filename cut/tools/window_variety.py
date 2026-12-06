#!/usr/bin/env python3
"""Which lit interior each window shows, so no two neighbouring windows show the same room (video-agnostic asset tool).

    python3 tools/window_variety.py lit.png windows.json out.json [--same 0.35] [--fit 1.06] [--keep i,j] [--seed 7] [--report]

A lit twin plate (E5 `lights` with `litAsset`) often repeats a few interiors across a facade; side by side the copies
read as a texture, not a street of homes (r4 #32). This finds the distinct interiors and writes `sources` for a lights
node: one entry per window, null (its own interior) or [j, mirror] (show window j's lit pixels, mirrored left-right
when mirror is 1).

Method. Each window's lit pixels are reduced to a 16 x 12 colour thumbnail, normalised (zero mean, unit variance), so
grade and exposure differences between floors don't hide a copy. The distance between two windows is the smallest RMS
difference of their thumbnails over shifts of up to 2 thumbnail pixels and a left-right mirror, so the same room cropped
a little differently, or mirrored, still counts as the same. Two windows show the same interior when that distance is under --same (measured on U2-facade-A-lit: copies 0.03-0.22, different rooms 0.6-1.2;
0.35 sits in the gap). Copies are joined into groups (union-find). Neighbours are windows within 1.5 grid pitches in
x and y (the 8 around a window). A window may show another's room only if both sides of the two windows agree within
--fit (1.06), so no interior is visibly stretched. Windows are assigned in reading order: a group already shown by a neighbour is
excluded; among the rest the cost prefers the window's own interior (fewest changes), groups not seen within two
pitches (0.4 per nearby copy, under the 1.0 a change costs, so a lone repeat two windows away stays), groups used least, and a mirror where the same group appears within two pitches. The result is checked: no
pair of neighbours may share a group, or the tool exits 1.

--keep: windows that must show their own room unmirrored (a window the camera goes into, say).

windows.json: [[x, y, w, h], ...] normalised to the plate (tools/find_windows.py, tools/grid_windows.py). The sources'
indices are that list's, which is also the order builders pass the rects in.
"""
import json, sys
import numpy as np
from PIL import Image

a = sys.argv[1:]
if len(a) < 3: sys.exit(__doc__)
lit_p, win_p, out_p = a[:3]
opt = lambda k, d: type(d)(a[a.index(k) + 1]) if k in a else d
KEEP = [int(k) for k in a[a.index('--keep') + 1].split(',')] if '--keep' in a else []
SAME, SEED, FIT, REPORT = opt('--same', 0.35), opt('--seed', 7), opt('--fit', 1.06), '--report' in a

L = Image.open(lit_p).convert('RGB'); W, H = L.size
R = json.loads(open(win_p).read()); n = len(R)
SH = 2   # shift tolerance, thumbnail pixels (each about 1/16 of the window): the same room cropped a little differently
def thumb(x, y, w, h, mirror=False):
    im = L.crop((round(x * W), round(y * H), round((x + w) * W), round((y + h) * H))).resize((16 + 2 * SH, 12 + 2 * SH), Image.BILINEAR)
    if mirror: im = im.transpose(Image.FLIP_LEFT_RIGHT)
    return np.asarray(im).astype(float)
def norm(t): return (t - t.mean()) / (t.std() + 1e-6)
T = [thumb(*r) for r in R]; Tm = [thumb(*r, mirror=True) for r in R]
C = np.array([norm(t[SH:SH + 12, SH:SH + 16]).ravel() for t in T])
D = np.full((n, n), 9.0)
for dy in range(2 * SH + 1):
    for dx in range(2 * SH + 1):
        for src_ in (T, Tm):
            Y = np.array([norm(t[dy:dy + 12, dx:dx + 16]).ravel() for t in src_])
            D = np.minimum(D, np.sqrt(((C[:, None] - Y[None]) ** 2).mean(2)))
D = np.minimum(D, D.T)
par = list(range(n))
def find(i):
    while par[i] != i: par[i] = par[par[i]]; i = par[i]
    return i
for i in range(n):
    for j in range(i + 1, n):
        if D[i, j] < SAME: par[find(i)] = find(j)
grp = [find(i) for i in range(n)]
groups = sorted(set(grp)); gi = {g: k for k, g in enumerate(groups)}; grp = [gi[g] for g in grp]

cx = np.array([x + w / 2 for x, y, w, h in R]); cy = np.array([y + h / 2 for x, y, w, h in R])
hh = np.median([h for *_, h in R]); ww = np.median([w for _, _, w, _ in R])
def pitch(c, o, tol):  # median gap to the nearest window in the same row (or column)
    g = []
    for i in range(n):
        d = [abs(c[j] - c[i]) for j in range(n) if j != i and abs(o[j] - o[i]) < tol and abs(c[j] - c[i]) > 1e-9]
        if d: g.append(min(d))
    return float(np.median(g))
px, py = pitch(cx, cy, hh / 2), pitch(cy, cx, ww / 2)
def near(i, j, k): return abs(cx[i] - cx[j]) < k * px and abs(cy[i] - cy[j]) < k * py
N1 = [[j for j in range(n) if j != i and near(i, j, 1.5)] for i in range(n)]
N2 = [[j for j in range(n) if j != i and near(i, j, 2.5)] for i in range(n)]

rng = np.random.default_rng(SEED)
def fits(k, i):  # window k's pixels can fill window i without visible stretch (both sides within FIT)
    return max(R[k][2] / R[i][2], R[i][2] / R[k][2], R[k][3] / R[i][3], R[i][3] / R[k][3]) <= FIT
members = {g: [i for i in range(n) if grp[i] == g] for g in range(len(groups))}
order = KEEP + [i for i in sorted(range(n), key=lambda i: (round(cy[i] / py), cx[i])) if i not in KEEP]   # --keep: shown as photographed, placed first
shown, mir, use = [None] * n, [0] * n, np.zeros(len(groups))
for i in order:
    best = None
    for g in range(len(groups)):
        if any(shown[j] == g for j in N1[i]): continue
        if i in KEEP and g != grp[i]: continue
        if g != grp[i] and not any(fits(k, i) for k in members[g]): continue   # no copy of that room fits this window
        near2 = [j for j in N2[i] if shown[j] == g]
        m = 1 if i not in KEEP and any(mir[j] == 0 for j in near2) else 0
        cost = (0 if g == grp[i] else 1.0) + 0.4 * len(near2) + 0.15 * use[g] + 0.3 * m * (g == grp[i]) + 0.01 * rng.random()
        if best is None or cost < best[0]: best = (cost, g, m)
    if best is None: sys.exit(f'window {i}: every interior is already beside it ({len(groups)} interiors)')
    _, g, m = best; shown[i], mir[i] = g, m; use[g] += 1

def src(i):
    g = shown[i]
    if g == grp[i]: j = i
    else:  # the copy in that group closest in size, so the reveal isn't stretched
        j = min((k for k in members[g] if fits(k, i)), key=lambda k: abs(R[k][2] - R[i][2]) + abs(R[k][3] - R[i][3]))
    return None if (j == i and not mir[i]) else [j, mir[i]]
sources = [src(i) for i in range(n)]

before = sum(grp[i] == grp[j] for i in range(n) for j in N1[i] if j > i)
after = sum(shown[i] == shown[j] for i in range(n) for j in N1[i] if j > i)
rep = {'windows': n, 'interiors': len(groups), 'group_sizes': sorted((len(v) for v in members.values()), reverse=True),
       'neighbour_pairs': sum(len(v) for v in N1) // 2, 'same_interior_neighbours_before': int(before),
       'same_interior_neighbours_after': int(after), 'changed': sum(s is not None for s in sources),
       'mirrored': int(sum(mir)), 'same': SAME, 'seed': SEED, 'fit': FIT,
       'stretch_max': float(max([max(R[S[0]][2] / R[i][2], R[i][2] / R[S[0]][2], R[S[0]][3] / R[i][3], R[i][3] / R[S[0]][3]) for i, S in enumerate(sources) if S] or [1])),
       'copy_distance_max': float(max([D[i, j] for i in range(n) for j in range(n) if i < j and grp[i] == grp[j]] or [0])),
       'different_distance_min': float(min([D[i, j] for i in range(n) for j in range(n) if grp[i] != grp[j]] or [0]))}
json.dump({'_about': f'tools/window_variety.py {lit_p} {win_p} (lights `sources`: null = own interior, [j, mirror])',
           'report': rep, 'groups': grp, 'sources': sources}, open(out_p, 'w'), indent=None, separators=(',', ':'))
print(json.dumps(rep) if REPORT else f"{n} windows, {len(groups)} interiors; neighbours sharing one: {before} -> {after}; {rep['changed']} changed")
sys.exit(1 if after else 0)
