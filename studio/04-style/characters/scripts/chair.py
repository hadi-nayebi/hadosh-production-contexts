"""Hair as clumped sculpted shells: a dark under-cap over the scalp, then tapered lens-section clumps laid on
designed paths (shingled, overlapping), a few deliberate flyaway strands. Head-local units (chin 0, crown 1).
Styles: bob, bun (top knot or messy), ponytail, short, curls, bald_sides. All placements are fixed by the style table."""
import math
import numpy as np
from ccore import star_project, smoothstep, mesh_object, merge_geo, quad_sphere

CH = np.array([0.0, 0.04, 0.55])


def sph(theta, phi):
    """theta from +Z, phi from front (-Y) toward +X (character's left)."""
    return np.stack([np.sin(theta) * np.sin(phi), -np.sin(theta) * np.cos(phi), np.cos(theta)], -1)


def surf_r(f, dirs):
    P = star_project(f, CH, dirs, tmax=1.6, steps=260)
    return np.linalg.norm(P - CH, axis=1)


def ribbon(P, N, width, thick, n=8, lens=1.6):
    """Lens-section tube along P with normals N (outward). width/thick arrays (K,). Returns V, F, UV(per corner), s."""
    K = len(P)
    T = np.gradient(P, axis=0)
    T /= np.maximum(np.linalg.norm(T, axis=1), 1e-9)[:, None]
    Bv = np.cross(T, N)
    Bv /= np.maximum(np.linalg.norm(Bv, axis=1), 1e-9)[:, None]
    Nn = np.cross(Bv, T)
    a = np.linspace(0, 2 * math.pi, n, endpoint=False)
    ca, sa = np.cos(a), np.sin(a)
    x = np.sign(ca) * np.abs(ca) ** (1 / lens)
    y = sa
    V = P[:, None, :] + Bv[:, None, :] * (width[:, None, None] / 2 * x[None, :, None]) + Nn[:, None, :] * (thick[:, None, None] / 2 * y[None, :, None])
    V = V.reshape(-1, 3)
    # close both ends with a point
    tip0 = P[0] - T[0] * thick[0] * 0.3
    tip1 = P[-1] + T[-1] * thick[-1] * 0.3
    V = np.vstack([V, tip0, tip1])
    i0, i1 = K * n, K * n + 1
    F, UV = [], []
    s = np.linspace(0, 1, K)
    for i in range(K - 1):
        for j in range(n):
            j2 = (j + 1) % n
            F.append([i * n + j, (i + 1) * n + j, (i + 1) * n + j2, i * n + j2])
            UV.append([(s[i], j / n), (s[i + 1], j / n), (s[i + 1], (j + 1) / n), (s[i], (j + 1) / n)])
    for j in range(n):
        j2 = (j + 1) % n
        F.append([j2, j, i0]); UV.append([(0, (j + 1) / n), (0, j / n), (0, 0.5)])
        F.append([(K - 1) * n + j, (K - 1) * n + j2, i1]); UV.append([(1, j / n), (1, (j + 1) / n), (1, 0.5)])
    sv = np.concatenate([np.repeat(s, n), [0, 1]])
    return V, F, UV, sv


class HairBuilder:
    def __init__(self, f):
        self.f = f
        self.parts = []   # (V, F, UV, attrs dict)

    def add(self, V, F, UV, s, clump, layer):
        self.parts.append((V, F, UV, dict(s=s, clump=np.full(len(V), clump), layer=np.full(len(V), layer))))

    def clump_sph(self, th, ph, off, width, thick, clump, layer, n=8):
        """Clump following spherical angles th(s), ph(s) at radial offset off(s) over the head surface."""
        dirs = sph(th, ph)
        R = surf_r(self.f, dirs)
        P = CH + dirs * (R + off)[:, None]
        V, F, UV, s = ribbon(P, dirs, width, thick, n=n)
        self.add(V, F, UV, s, clump, layer)
        return P

    def free(self, P, N, width, thick, clump, layer, n=8):
        V, F, UV, s = ribbon(np.asarray(P, float), np.asarray(N, float), width, thick, n=n)
        self.add(V, F, UV, s, clump, layer)

    def cap(self, Vh, Fh, mask_fn, offset, layer=-1):
        """Under-cap: head faces inside the hair region, offset along vertex normals (computed from the faces)."""
        nrmv = np.zeros_like(Vh)
        for f in Fh:
            a, b, c = Vh[f[0]], Vh[f[1]], Vh[f[2]]
            nn = np.cross(b - a, c - a)
            for i in f:
                nrmv[i] += nn
        nrmv /= np.maximum(np.linalg.norm(nrmv, axis=1), 1e-9)[:, None]
        m = mask_fn(Vh)
        keep = [f for f in Fh if m[f].mean() > 0.5]
        used = sorted(set(i for f in keep for i in f))
        remap = {o: k for k, o in enumerate(used)}
        off = offset(Vh[used]) if callable(offset) else offset
        V = Vh[used] + nrmv[used] * (np.asarray(off)[:, None] if np.ndim(off) else off)
        F = [[remap[i] for i in f] for f in keep]
        UV = [[(0.5, 0.5)] * len(f) for f in F]
        self.add(V, F, UV, np.full(len(V), 0.5), 0.0, layer)

    def build(self, name, coll, W):
        V, F, UV = merge_geo([(p[0], p[1], p[2]) for p in self.parts])
        attrs = {k: np.concatenate([p[3][k] for p in self.parts]) for k in ('s', 'clump', 'layer')}
        return mesh_object(name, W(V), F, coll, uvs=UV, attrs=attrs)


def hairline(V, lows):
    """lows: dict of |phi| degrees -> hairline z. Returns mask (z above the hairline)."""
    rel = V - CH
    phi = np.degrees(np.abs(np.arctan2(rel[:, 0], -rel[:, 1])))
    ks = sorted(lows)
    z = np.interp(phi, ks, [lows[k] for k in ks])
    return (V[:, 2] > z).astype(float)


HL_FULL = {0: 0.80, 35: 0.74, 60: 0.64, 95: 0.60, 125: 0.34, 180: 0.22}
HL_BACK = {0: 0.80, 35: 0.74, 60: 0.66, 95: 0.62, 125: 0.40, 180: 0.30}


def style_bob(hb, hs, Vh, Fh):
    side = hs.get('part', 1.0)   # +1 parting on the character's left
    hb.cap(Vh, Fh, lambda V: hairline(V, HL_FULL), 0.028)
    K = 30
    s = np.linspace(0, 1, K)
    th_end = math.radians(hs.get('length_deg', 134))
    # outer layer: 15 clumps from the parting down, bell volume around the ears, ends tucked under
    phis = [60, 76, 92, 108, 124, 140, 156, 172]
    k = 0
    for sx in (1, -1):
        for j, pd in enumerate(phis):
            if sx < 0 and pd == 172:
                continue
            ph0 = math.radians(pd) * sx
            ph = ph0 + 0.0 * s
            th = math.radians(12) + (th_end - math.radians(12) + math.radians(3 * ((j % 2) * 2 - 1))) * s
            off = 0.028 + 0.055 * smoothstep(0.1, 0.7, s) - 0.040 * smoothstep(0.86, 1.0, s) + 0.006 * (j % 2)
            width = (0.10 + 0.22 * smoothstep(0.0, 0.45, s)) * (1 - 0.75 * smoothstep(0.82, 1.0, s))
            thick = 0.05 * (1 - 0.5 * s) + 0.012
            hb.clump_sph(th, ph, off, width, thick, clump=((j * 7 + (sx > 0) * 3) % 10) / 10, layer=1)
            k += 1
    # inner layer: fills between the outer clumps, darker
    for sx in (1, -1):
        for j, pd in enumerate([68, 100, 132, 164]):
            ph = math.radians(pd) * sx + 0 * s
            th = math.radians(20) + (th_end - math.radians(24)) * s
            off = 0.02 + 0.04 * smoothstep(0.1, 0.7, s) - 0.03 * smoothstep(0.85, 1.0, s)
            width = (0.14 + 0.18 * smoothstep(0.0, 0.5, s)) * (1 - 0.6 * smoothstep(0.85, 1.0, s))
            hb.clump_sph(th, ph, off, width, 0.04 + 0 * s, clump=0.5, layer=0)
    # crown: clumps radiating from the parting over the top so the cap never shows
    for j, pd in enumerate([-40, -10, 20, 50, 100, 150, -100, -150]):
        ph = math.radians(pd) + 0 * s
        th = math.radians(0.5) + math.radians(60) * s
        off = 0.034 + 0.012 * s
        width = 0.16 + 0.10 * np.sin(np.pi * s)
        hb.clump_sph(th, ph, off, width, 0.045 + 0 * s, clump=(j % 5) / 5, layer=1)
    # side-swept fringe: from the parting across the forehead to the far temple, ending above the brow
    fr = hs.get('fringe', [(-8, 74, -64, 0.19), (0, 77, -46, 0.20), (8, 78, -26, 0.20), (16, 77, -5, 0.19), (24, 74, 16, 0.17), (32, 70, 38, 0.15)])
    for j, (ph_a, th_b, ph_b, w0) in enumerate(fr):
        ph = math.radians(ph_a * side) + (math.radians(ph_b * side) - math.radians(ph_a * side)) * smoothstep(0.0, 1.0, s)
        th = math.radians(14) + (math.radians(th_b) - math.radians(14)) * s
        off = 0.030 + 0.012 * np.sin(np.pi * s) + 0.003 * j - 0.008 * smoothstep(0.75, 1.0, s)
        width = w0 * (0.7 + 0.55 * np.sin(np.pi * np.clip(s * 0.8, 0, 1))) * (1 - 0.45 * smoothstep(0.86, 1.0, s))
        hb.clump_sph(th, ph, off, width, 0.04 * (1 - 0.5 * s) + 0.01, clump=((j * 3) % 7) / 7, layer=2)
    # flyaways: three thin strands, deliberately placed (crown, behind the left ear, fringe tip)
    for (ph_a, th_a, th_b, lift) in ((150, 20, 60, 0.05), (115, 95, 128, 0.04), (-58 * side, 50, 74, 0.03)):
        ph = math.radians(ph_a) + math.radians(8) * s
        th = math.radians(th_a) + math.radians(th_b - th_a) * s
        off = 0.05 + lift * np.sin(np.pi * s * 0.8) + 0.02 * s
        hb.clump_sph(th, ph, off, 0.018 * (1 - s) + 0.004, 0.010 + 0 * s, clump=0.9, layer=3, n=6)


def style_back(hb, hs, Vh, Fh, target_th, target_ph, tight=0.022, n_clumps=16, hl=HL_BACK):
    """Hair combed back from the hairline to a gathering point (bun base or ponytail tie)."""
    hb.cap(Vh, Fh, lambda V: hairline(V, hl), tight)
    K = 26
    s = np.linspace(0, 1, K)
    ks = sorted(hl)
    for j in range(n_clumps):
        pd = -180 + 360 * (j + 0.5) / n_clumps
        z_hl = np.interp(abs(pd), ks, [hl[k] for k in ks])
        # start angle on the hairline
        th0 = math.acos(np.clip((z_hl - CH[2] + 0.02) / 0.52, -1, 1))
        ph0 = math.radians(pd)
        # great-circle-ish interpolation toward the gather point
        a = sph(np.array([th0]), np.array([ph0]))[0]
        b = sph(np.array([target_th]), np.array([target_ph]))[0]
        omega = math.acos(np.clip(np.dot(a, b), -1, 1))
        dirs = np.array([(math.sin((1 - t) * omega) * a + math.sin(t * omega) * b) / max(math.sin(omega), 1e-6) for t in s])
        R = surf_r(hb.f, dirs)
        off = tight + 0.008 + 0.012 * np.sin(np.pi * s)
        P = CH + dirs * (R + off)[:, None]
        width = (0.20 - 0.12 * s) * smoothstep(-0.2, 0.15, s)
        hb.free(P, dirs, width, 0.028 + 0 * s, clump=(j * 3 % 8) / 8, layer=1)


def style_bun(hb, hs, Vh, Fh):
    bth, bph = math.radians(hs.get('bun_th', 22)), math.radians(180)
    style_back(hb, hs, Vh, Fh, bth, bph)
    d = sph(np.array([bth]), np.array([bph]))[0]
    R = surf_r(hb.f, d[None, :])[0]
    br = hs.get('bun_r', 0.12)
    c = CH + d * (R + br * 0.75)
    # core
    V0, F0 = quad_sphere(4)
    hb.add(c + V0 * br * 0.82, [list(f) for f in F0], [[(0.5, 0.5)] * 4 for _ in F0], np.full(len(V0), 0.5), 0.2, 0)
    # wrapped strands: 4 spiral clumps round the bun axis
    axis = d
    u = np.cross(axis, [1, 0, 0]); u /= np.linalg.norm(u); v = np.cross(axis, u)
    K = 40
    s = np.linspace(0, 1, K)
    for j in range(4):
        a = 2 * math.pi * (j / 4 + 1.25 * s)
        hgt = (-0.55 + 1.1 * s) * br * (0.9 - 0.15 * j / 3)
        rr = br * np.sqrt(np.clip(1 - (hgt / br) ** 2, 0.15, 1)) * 0.98
        P = c + np.outer(np.cos(a) * rr, u) + np.outer(np.sin(a) * rr, v) + np.outer(hgt, axis)
        N = P - c; N /= np.linalg.norm(N, axis=1)[:, None]
        width = (0.08 + 0.05 * np.sin(np.pi * s)) * smoothstep(-0.1, 0.1, s) * (1 - 0.6 * smoothstep(0.85, 1, s))
        hb.free(P, N, width, 0.035 + 0 * s, clump=(j * 2 % 5) / 5, layer=1)
    # loose locks (messy bun): wavy strands at the temples and nape
    for (pd, th_a, th_b, wave) in hs.get('locks', []):
        s2 = np.linspace(0, 1, 24)
        ph = math.radians(pd) + math.radians(wave) * np.sin(2 * np.pi * s2 * 1.3)
        th = math.radians(th_a) + math.radians(th_b - th_a) * s2
        dirs = sph(th, ph)
        R = surf_r(hb.f, dirs)
        off = 0.03 + 0.03 * s2 + 0.015 * np.sin(2 * np.pi * s2 * 1.5)
        P = CH + dirs * (R + off)[:, None]
        hb.free(P, dirs, 0.04 * (1 - 0.7 * s2) + 0.006, 0.02 + 0 * s2, clump=0.8, layer=3, n=6)


def style_ponytail(hb, hs, Vh, Fh):
    tth, tph = math.radians(hs.get('tie_th', 78)), math.radians(180)
    style_back(hb, hs, Vh, Fh, tth, tph, tight=0.024)
    d = sph(np.array([tth]), np.array([tph]))[0]
    R = surf_r(hb.f, d[None, :])[0]
    tie = CH + d * (R + 0.03)
    # band
    V0, F0 = quad_sphere(3)
    hb.add(tie + V0 * np.array([0.05, 0.03, 0.05]), [list(f) for f in F0], [[(0.5, 0.5)] * 4 for _ in F0], np.full(len(V0), 0.5), 0.0, -2)
    K = 30
    s = np.linspace(0, 1, K)
    L = hs.get('tail_len', 0.75)
    for j in range(5):
        spread = (j - 2) * 0.025
        P = np.stack([spread * (1 + s) + 0.0 * s,
                      tie[1] + 0.05 + 0.10 * np.sin(np.pi * s * 0.6) + 0.02 * (j % 2),
                      tie[2] - L * s], 1)
        P[:, 0] += 0.0
        N = np.tile([0, 1.0, 0], (K, 1))
        width = (0.13 + 0.07 * np.sin(np.pi * s)) * (1 - 0.75 * smoothstep(0.8, 1, s))
        hb.free(P, N, width * 1.1, 0.11 * (1 - 0.5 * s) + 0.012, clump=(j % 4) / 4, layer=1)


def style_short(hb, hs, Vh, Fh):
    hl = hs.get('hl', {0: 0.84, 35: 0.78, 60: 0.70, 95: 0.64, 125: 0.42, 180: 0.30})
    hb.cap(Vh, Fh, lambda V: hairline(V, hl), hs.get('cap', 0.035))
    side = hs.get('part', 1.0)
    K = 14
    s = np.linspace(0, 1, K)
    ks = sorted(hl)
    # rows of short clumps combed from a side part: up front they sweep back and to the far side (quiff), on the
    # sides and back they run down
    rows = hs.get('rows', [(10, 10), (30, 14), (52, 18), (74, 20), (98, 22)])
    for (th_d, nphi) in rows:
        for j in range(nphi):
            pd = -180 + 360 * (j + 0.5 * (th_d // 10 % 2)) / nphi
            ph0 = math.radians(pd)
            z_hl = np.interp(abs(pd), ks, [hl[k] for k in ks])
            d0 = sph(np.array([math.radians(th_d)]), np.array([ph0]))[0]
            if CH[2] + d0[2] * 0.5 < z_hl - 0.02:
                continue
            front = math.cos(ph0)  # 1 at the front
            # comb direction: back/down on sides, sideways-back across the top front
            dth = math.radians(26) * (1 - 0.6 * max(front, 0) * (th_d < 40))
            dph = math.radians(-24 * side) * max(front, 0)
            th = math.radians(th_d) + dth * s
            ph = ph0 + dph * s
            off = hs.get('cap', 0.035) + 0.012 + hs.get('lift', 0.03) * max(front, 0) * (th_d < 45) * np.sin(np.pi * s * 0.8) \
                + hs.get('wave', 0.0) * np.sin(2 * np.pi * s)
            width = 0.15 * (1 - 0.7 * smoothstep(0.6, 1, s)) * smoothstep(-0.3, 0.2, s)
            hb.clump_sph(th, ph, off, width * 1.15, 0.024 + 0 * s, clump=((j * 5 + th_d) % 9) / 9, layer=1)


def style_curls(hb, hs, Vh, Fh):
    hl = {0: 0.82, 35: 0.76, 60: 0.68, 95: 0.62, 125: 0.40, 180: 0.30}
    hb.cap(Vh, Fh, lambda V: hairline(V, hl), 0.045)
    ks = sorted(hl)
    n = 110
    gold = math.pi * (3 - math.sqrt(5))
    for i in range(n):
        z = 1 - (i + 0.5) / n * 1.3
        if z < -0.35:
            continue
        th0 = math.acos(np.clip(z, -1, 1)); ph0 = (i * gold) % (2 * math.pi) - math.pi
        d0 = sph(np.array([th0]), np.array([ph0]))[0]
        z_hl = np.interp(abs(math.degrees(ph0)), ks, [hl[k] for k in ks])
        if CH[2] + d0[2] * 0.52 < z_hl - 0.01:
            continue
        s = np.linspace(0, 1, 12)
        a = math.pi * 1.5 * s + i * 0.7
        rc = 0.035
        # a C-shaped curl rising off the scalp: around an axis tangent to the head
        t1 = np.cross(d0, [0, 0, 1.0]); t1 = t1 / (np.linalg.norm(t1) + 1e-9)
        R = surf_r(hb.f, d0[None, :])[0]
        c0 = CH + d0 * (R + 0.06)
        P = c0 + np.outer(np.cos(a) * rc, t1) + np.outer(np.sin(a) * rc, d0)
        N = P - (CH + d0 * R); N /= np.linalg.norm(N, axis=1)[:, None]
        width = 0.06 * np.sin(np.pi * np.clip(s * 1.0, 0.05, 0.95)) + 0.012
        hb.free(P, N, width, 0.03 + 0 * s, clump=(i % 7) / 7, layer=1, n=6)


def style_bald_sides(hb, hs, Vh, Fh):
    hl = {0: 0.93, 40: 0.90, 70: 0.66, 95: 0.58, 125: 0.36, 180: 0.26}
    top_bald = lambda V: hairline(V, hl) * (1 - ((V[:, 2] > 0.86) & (np.abs(V[:, 0]) < 0.28)).astype(float))
    hb.cap(Vh, Fh, top_bald, 0.022)
    K = 12
    s = np.linspace(0, 1, K)
    for th_d in (60, 74, 88, 102):
        for j in range(26):
            pd = 78 + (j + 0.5 * ((th_d // 14) % 2)) * (204 / 26)
            ph0 = math.radians(pd if pd <= 180 else pd - 360)
            th = math.radians(th_d) + math.radians(18) * s
            ph = ph0 + math.radians(4) * s
            off = 0.024 + 0.006 * np.sin(np.pi * s)
            width = 0.10 * (1 - 0.6 * smoothstep(0.6, 1, s))
            hb.clump_sph(th, ph, off, width, 0.016 + 0 * s, clump=((j * 5 + th_d) % 7) / 7, layer=1)


STYLES = dict(bob=style_bob, bun=style_bun, ponytail=style_ponytail, short=style_short, curls=style_curls,
              bald_sides=style_bald_sides)


def build_hair(d, f_nosock, Vh, Fh, coll, W):
    hs = d['hair']
    hb = HairBuilder(f_nosock)
    STYLES[hs['style']](hb, hs, Vh, Fh)
    return hb.build(d['name'] + '_hair', coll, W)
