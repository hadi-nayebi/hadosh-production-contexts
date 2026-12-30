"""The new town's towers in three archetypes (condition 5, KF02: no more three bare boxes), pre-lit as A's city is.
  deco   three setback tiers with proud piers (vertical rhythm) and a mast
  round  a drum with proud floor bands, a recessed top drum and a mast
  slab   a long slab with balcony bands on its river face and a pitched crown
Windows: warm flats in clusters by the fixed hash (as A), sized so a lit window is at least 2 px at the frame."""
import math
import numpy as np
import pkit as K

D, L, A, G = K.D, K.L, K.A, K.G

KIND = {0: 'deco', 1: 'round', 2: 'slab', 3: 'deco', 4: 'slab', 5: 'round'}


def _box(V, F, Kd, x0, x1, y0, y1, z0, z1, kind='wall', top=True):
    o = len(V)
    V += [(x0, y0, z0), (x1, y0, z0), (x1, y1, z0), (x0, y1, z0), (x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1)]
    F += [[o, o + 1, o + 5, o + 4], [o + 1, o + 2, o + 6, o + 5], [o + 2, o + 3, o + 7, o + 6], [o + 3, o, o + 4, o + 7]]
    Kd += [kind] * 4
    if top:
        F.append([o + 4, o + 5, o + 6, o + 7]); Kd.append('roof')


def _cyl(V, F, Kd, cx, cy, r, z0, z1, seg=28, kind='wall', top=True):
    o = len(V)
    for z in (z0, z1):
        for k in range(seg):
            a = 2 * math.pi * k / seg
            V.append((cx + r * math.cos(a), cy + r * math.sin(a), z))
    for k in range(seg):
        k2 = (k + 1) % seg
        F.append([o + k, o + k2, o + seg + k2, o + seg + k]); Kd.append(kind)
    if top:
        F.append([o + seg + k for k in range(seg)]); Kd.append('roof')


def tower_geo(i, x, y, h, hw):
    """V, F, kind per face, and window slots [(centre, normal, w, h)]"""
    V, F, Kd, W = [], [], [], []
    kind = KIND[i]
    fl = 3.4
    if kind == 'deco':
        tiers = [(0.0, 0.62, 1.0), (0.62, 0.86, 0.80), (0.86, 0.96, 0.62)]
        for (a, b, s) in tiers:
            _box(V, F, Kd, x - hw * s, x + hw * s, y - hw * 0.8 * s, y + hw * 0.8 * s, a * h, b * h)
            # proud piers on the south and east faces (0.5 m proud, 0.9 m wide, every 4.2 m)
            n = int(2 * hw * s / 4.2)
            for k in range(1, n):
                px = x - hw * s + k * 2 * hw * s / n
                _box(V, F, Kd, px - 0.45, px + 0.45, y - hw * 0.8 * s - 0.5, y - hw * 0.8 * s, a * h, b * h - 0.3, kind='pier', top=False)
            for z in np.arange(a * h + fl, b * h - 1.0, fl):
                for k in range(n):
                    cx = x - hw * s + (k + 0.5) * 2 * hw * s / n
                    W.append(((cx, y - hw * 0.8 * s - 0.05, z + 1.6), (0, -1, 0), 1.8, 1.9))
                m = int(2 * hw * 0.8 * s / 4.2)
                for k in range(m):
                    cy = y - hw * 0.8 * s + (k + 0.5) * 2 * hw * 0.8 * s / m
                    W.append(((x + hw * s + 0.05, cy, z + 1.6), (1, 0, 0), 1.8, 1.9))
        _box(V, F, Kd, x - 0.5, x + 0.5, y - 0.5, y + 0.5, 0.96 * h, 1.10 * h, kind='mast')
    elif kind == 'round':
        r = hw * 0.95
        _cyl(V, F, Kd, x, y, r, 0.0, 0.92 * h)
        _cyl(V, F, Kd, x, y, r * 0.72, 0.92 * h, 0.99 * h)
        _box(V, F, Kd, x - 0.4, x + 0.4, y - 0.4, y + 0.4, 0.99 * h, 1.12 * h, kind='mast')
        for z in np.arange(fl, 0.92 * h - 1.0, fl):
            _cyl(V, F, Kd, x, y, r + 0.35, z - 0.18, z + 0.12, kind='band', top=False)
            for k in range(28):
                a = 2 * math.pi * (k + 0.5) / 28
                W.append(((x + (r + 0.05) * math.cos(a), y + (r + 0.05) * math.sin(a), z + 1.6), (math.cos(a), math.sin(a), 0), 1.6, 1.8))
    else:  # slab: long along x, balcony bands on the south (river) face, a pitched crown
        lx, ly = hw * 1.35, hw * 0.55
        _box(V, F, Kd, x - lx, x + lx, y - ly, y + ly, 0.0, 0.93 * h, top=False)
        zt, zr = 0.93 * h, 0.93 * h + ly * 0.9
        o = len(V)
        V += [(x - lx, y - ly, zt), (x + lx, y - ly, zt), (x + lx, y, zr), (x - lx, y, zr), (x + lx, y + ly, zt), (x - lx, y + ly, zt)]
        F += [[o, o + 1, o + 2, o + 3], [o + 4, o + 5, o + 3, o + 2], [o + 1, o + 4, o + 2], [o + 5, o, o + 3]]
        Kd += ['roof_s', 'roof_n', 'wall', 'wall']
        for z in np.arange(fl, 0.93 * h - 1.0, fl):
            _box(V, F, Kd, x - lx + 0.6, x + lx - 0.6, y - ly - 1.3, y - ly, z - 0.12, z + 0.05, kind='band')
            n = int(2 * lx / 3.6)
            for k in range(n):
                cx = x - lx + (k + 0.5) * 2 * lx / n
                W.append(((cx, y - ly - 0.05, z + 1.5), (0, -1, 0), 2.2, 2.2))
            for k in range(int(2 * ly / 3.6)):
                cy = y - ly + (k + 0.5) * 3.6
                W.append(((x + lx + 0.05, cy, z + 1.5), (1, 0, 0), 1.6, 1.9))
    return V, F, Kd, W


def build(cam, mat_body, mat_win, which=None, far_scale=1.0, moved=None):
    """all six towers as one pre-lit mesh (sun rim on faces toward the low sun, darker piers, lighter bands) plus their
    lit windows; returns (body object, windows object, tower records)"""
    S = A.sun_vec()
    VV, FF, CC = [], [], []
    WV, WF, WC = [], [], []
    recs = []
    for i, (x, y, h, hw) in enumerate(G.TOWERS):
        if which is not None and i not in which:
            continue
        if moved and i in moved:              # proof v3: a tower re-sited (KF02: the slab stood under the cloud's floor)
            x, y = moved[i]
        V, F, Kd, W = tower_geo(i, x, y, h, hw)
        V = np.array(V, float)
        o = len(VV)
        pal = [D.lin3(c) for c in ('#4A4262', '#3E3A58', '#52445E')][i % 3]
        sun = [D.lin3(c) for c in ('#E3A47E', '#D8A486', '#D28A6C')][i % 3]
        for f, kd in zip(F, Kd):
            p = V[f]
            n = np.cross(p[1] - p[0], p[2] - p[0]); n /= max(np.linalg.norm(n), 1e-9)
            lam = np.clip((n @ S - 0.30) / 0.5, 0, 1); lam = lam * lam * (3 - 2 * lam)
            base = pal * (0.82 if kd == 'pier' else (1.18 if kd == 'band' else 1.0))
            if kd.startswith('roof'):
                base = D.lin3('#5C5676') * (0.85 + 0.25 * max(n[2], 0))
            if kd == 'mast':
                base = D.lin3('#3A3450')
            c = base * (1 - lam) + sun * lam
            # a value gradient up the face: the sky lifts the top a little (no flat plate)
            for vi in f:
                z = V[vi, 2]
                VV.append(V[vi]); CC.append(c * (0.9 + 0.22 * min(1.0, z / h)))
            FF.append(list(range(len(VV) - len(f), len(VV))))
        # windows: lit flats in clusters (a floor's run of 2-4 slots), the rest unlit (not drawn: A's rule)
        for j, (c, n, ww, wh) in enumerate(W):
            fl_ = int(c[2] / 3.4)
            run = j // 3
            if L.h(i, fl_, run, 6.1) > 0.13:
                continue
            c = np.array(c, float); n = np.array(n, float)
            t = np.cross(n, (0, 0, 1.0)); t /= np.linalg.norm(t)
            dist = np.linalg.norm(c - cam.pos)
            sc = max(1.0, (2.2 * dist / cam.fpx) / ww) * far_scale         # at least 2.2 px across
            du = t * ww / 2 * sc; dv = np.array([0, 0, wh / 2 * max(1.0, sc * 0.8)])
            q = len(WV)
            WV += [c - du - dv, c + du - dv, c + du + dv, c - du + dv]
            WF.append([q, q + 1, q + 2, q + 3])
            warm = L.h(i, fl_, run, 4.4)
            col = D.lin3(A.PAL['win']) if warm < 0.7 else (D.lin3(A.PAL['win2']) if warm < 0.93 else D.lin3(A.PAL['win_tv']))
            WC += [col] * 4
        recs.append(dict(i=i, kind=KIND[i], x=x, y=y, h=h))
    body = D.mesh('towers', np.array(VV), FF, mat=mat_body, pattrs={'col': np.array(CC, np.float32)})
    wins = D.mesh('tower_wins', np.array(WV), WF, mat=mat_win, pattrs={'col': np.array(WC, np.float32)}) if WV else None
    return body, wins, recs
