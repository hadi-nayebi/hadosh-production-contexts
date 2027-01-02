"""Cloud v2: the same one cumulus (place, size, mass plan kept from lookdev's lcloud.py), rebuilt per
review-lookdev-v1 section 1: a flat darker base, a head hierarchy (crowns, mid heads, scallops), a painter's light
term per vertex, and a surface render (mesh) with a soft stroked rim instead of a marched volume.

FORM (all placements are stated rules; the only variation is the fixed hash h(), no random generator)
  masses    lcloud.MASSES (8 masses, the one design), gen-0 spheres at 0.86 r, squash 0.88, plus the wide low skirts.
  crowns    5 named crowns at 0.48-0.66 of their mass, stacked up and leaning to the film cameras' left (SSW, the
            side the painter key lights): K1 on the tower, K2 the summit above K1 and further SSW (crown top about
            1,460 m, the locked height), K3 on the east shoulder, K4 on the west shoulder, K5 on the north-east body.
            Sizes differ on purpose (240/160/210/190/170 m) so no two heads read equal (review 1.1).
  mid heads 22 heads at 0.2-0.35 of the mass scale (62-105 m) on the union's surface where the normal's z > 0.2
            (upper and sunward surfaces only), greedy spacing >= 1.5 x the sum of radii, priority by height + hash.
  scallops  96 small heads (18-36 m) on the rim band: surface points with normal z in [-0.10, 0.60] and more than
            70 m above the base (the silhouette from every film camera is a side view), spacing >= 1.35 x sum of
            radii; each sits 0.35 r inside the surface so it reads as a scalloped rim bump, not a ball.
  base      smooth max with the condensation plane at 420 m, rounding 30 m (review: 'soft skirt of about 30 m'):
            flat underneath, no pouches.
  skin      two gentle billow octaves (45 m at 4 m, 26 m at 2.5 m): a painted surface, not fractal fog.
LIGHT (per vertex, baked once; the cloud only drifts and scales)
  t = 0.55 clamp(n . key) vis + 0.35 clamp(n_z) + 0.10 (1 - AO)   (review 1.2), n from the field blurred 12 m (each
  scallop keeps its own normal, so each gets its own lit rim), vis = 0.30 + 0.70 exp(-d_inside / 120 m) along the
  key, AO from the occupancy blurred 40 m. Stretched so the base sits near 0 and the caps near 1. Night: the moon key
  and an 'under' term (the city's warm glow on the flat base).
STROKES: stroke_uv per vertex = arc length round each head's axis toward the film cameras (bearing 125 from the
  cloud, the side the KF-cameras stand on), so strokes run round each lobe's silhouette like the paintings'.
Run: MESA_SHADER_CACHE_DISABLE=true python3.13 env_cloud.py   (writes bake/cloud_v2.npz)
"""
import math
import os
import sys
import time
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, '/home/claude/q4/wt/studio/04-style/lookdev/scripts')
import lcloud as LC  # noqa: E402  (the one design's masses, grid, lattice noise)

ENV = os.path.dirname(HERE)
BAKE = os.path.join(ENV, 'bake')
NPZ = os.path.join(BAKE, 'cloud_v2.npz')
h = LC.h
CBASE = LC.CBASE
VOX = LC.VOX
KEY = (215.0, 38.0)        # the painter key (lcloud.PAINT_KEY): the bright western arc as the film cameras see it
MOON = LC.MOON
VIEW_B = 125.0             # bearing from the cloud toward the film cameras (KF16 b296, KF31 b297, KF36 b321)

CROWNS = [  # (x, y, z_abs, r): local metres east/north of CC
    (-150.0, 0.0, 1120.0, 260.0),     # K1 on the tower
    (-250.0, -120.0, 1250.0, 185.0),  # K2 the summit, leaning SSW (top about 1,460 m, the locked crown)
    (230.0, -180.0, 960.0, 220.0),    # K3 east shoulder
    (-480.0, -40.0, 860.0, 185.0),    # K4 west shoulder
    (210.0, 280.0, 880.0, 165.0),     # K5 north-east body
]


def smin_into(F, d, k):
    hh = np.clip(k - np.abs(F - d), 0.0, None) / k
    return np.minimum(F, d) - hh * hh * k * 0.25


def add_sphere(F, xs, ys, zs, x, y, z, r, blend, sq=1.0):
    k = max(blend * r, 1.0)
    m = r + k + 20.0
    i0, i1 = np.searchsorted(xs, x - m), np.searchsorted(xs, x + m)
    j0, j1 = np.searchsorted(ys, y - m), np.searchsorted(ys, y + m)
    k0, k1 = np.searchsorted(zs, z - m * sq), np.searchsorted(zs, z + m * sq)
    if i1 <= i0 or j1 <= j0 or k1 <= k0:
        return
    X = xs[i0:i1, None, None] - x
    Y = ys[None, j0:j1, None] - y
    Z = (zs[None, None, k0:k1] - z) / sq
    d = (np.sqrt(X * X + Y * Y + Z * Z) - r).astype(np.float32)
    F[i0:i1, j0:j1, k0:k1] = smin_into(F[i0:i1, j0:j1, k0:k1], d, k)


def surface_points(F, xs, ys, zs, step=2):
    """zero-surface points and outward normals of F (marching cubes on a 2x coarser grid)"""
    from skimage.measure import marching_cubes
    Fc = F[::step, ::step, ::step]
    V, T, Nm, _ = marching_cubes(Fc, level=0.0)
    V = V * step * VOX
    V[:, 0] += xs[0]; V[:, 1] += ys[0]; V[:, 2] += zs[0]
    Nm = -Nm      # skimage normals point toward lower values (inside); outward = rising F
    Nm /= np.linalg.norm(Nm, axis=1, keepdims=True) + 1e-9
    return V, Nm


def greedy(cands, rads, pri, gap, existing=(), max_n=10**9):
    """pick candidates in priority order, keeping centre distance >= gap x (r_i + r_j)"""
    order = np.argsort(-pri)
    chosen = []
    pts = [np.array(e[:3]) for e in existing]
    rr = [e[3] for e in existing]
    for i in order:
        c, r = cands[i], rads[i]
        ok = True
        for p, q in zip(pts, rr):
            if np.linalg.norm(c - p) < gap * (r + q):
                ok = False
                break
        if ok:
            chosen.append(i)
            pts.append(c)
            rr.append(r)
            if len(chosen) >= max_n:
                break
    return chosen


def build():
    t0 = time.time()
    xs, ys, zs = LC.grid()
    F = np.full((len(xs), len(ys), len(zs)), 150.0, np.float32)
    heads = []    # (x, y, z, r, gen) for the stroke frames
    # masses and skirts (the kept design: lookdev v2's gen-0 masses and lens skirts)
    for (x, y, zc, r) in sorted(LC.MASSES, key=lambda m: -m[3]):
        add_sphere(F, xs, ys, zs, x, y, CBASE + zc, 0.86 * r, 0.26, 0.88)
        heads.append((x, y, CBASE + zc, 0.86 * r, 0))
    for (x, y, zc, r) in LC.MASSES:
        add_sphere(F, xs, ys, zs, x, y, CBASE + 0.12 * r, 0.80 * r, 0.26, 0.50)
    for (x, y, z, r) in CROWNS:
        add_sphere(F, xs, ys, zs, x, y, z, r, 0.22, 0.92)
        heads.append((x, y, z, r, 1))
    # body heads: every mass's cap carries heads at 0.36-0.50 of its radius (golden angle, fill 0.5, polar < 100 deg,
    # none under the floor, none inside a crown), so no mass shows as one smooth ball (v2b's snowman)
    GA = math.pi * (3.0 - math.sqrt(5.0))
    for mi, (x, y, zc, r) in enumerate(LC.MASSES):
        c = np.array([x, y, CBASE + zc])
        pol_max = math.radians(100.0)
        mean = 0.43 * r
        cap = 2 * math.pi * (0.86 * r) ** 2 * (1 - math.cos(pol_max))
        n = max(4, int(round(0.5 * cap / (math.pi * mean ** 2))))
        for k in range(n):
            t = (k + 0.5) / n
            pol = math.acos(1 - t * (1 - math.cos(pol_max)))
            az = k * GA + mi * 1.7 + 0.4
            rr = r * (0.36 + 0.14 * h(mi, k, 1.3))
            d = r * 0.80
            p = c + d * np.array([math.sin(pol) * math.cos(az), math.sin(pol) * math.sin(az), 0.88 * math.cos(pol)])
            if p[2] - 0.6 * rr < CBASE + 40.0:
                continue
            if any(np.linalg.norm(p - np.array(cr[:3])) < cr[3] * 0.9 for cr in CROWNS):
                continue
            add_sphere(F, xs, ys, zs, p[0], p[1], p[2], rr, 0.26, 0.92)
            heads.append((p[0], p[1], p[2], rr, 1))
    print('masses, crowns, body heads %.1f s' % (time.time() - t0), flush=True)
    # mid heads on the upper surfaces
    V, Nm = surface_points(F, xs, ys, zs)
    sel = (Nm[:, 2] > 0.2) & (V[:, 2] > CBASE + 180.0)
    C, Nc = V[sel], Nm[sel]
    idx = np.arange(len(C))
    r_mid = 62.0 + 43.0 * np.array([h(i, 1.7) for i in idx])
    # priority: sunward surfaces first (where the paintings put their mid heads), then height, then the hash
    kv = dvec(*KEY)
    pri = 0.6 * np.clip(Nc @ kv, 0, 1) + 0.3 * (C[:, 2] - CBASE) / 1000.0 + 0.3 * np.array([h(i, 2.9) for i in idx])
    ch = greedy(C, r_mid, pri, 0.70, existing=[], max_n=22)
    mids = []
    for i in ch:
        r = r_mid[i]
        c = C[i] - Nc[i] * 0.42 * r
        add_sphere(F, xs, ys, zs, c[0], c[1], c[2], r, 0.25, 0.94)
        mids.append((c[0], c[1], c[2], r))
        heads.append((c[0], c[1], c[2], r, 2))
    print('mid heads %d %.1f s' % (len(mids), time.time() - t0), flush=True)
    # scallops on the rim band
    V, Nm = surface_points(F, xs, ys, zs)
    # the rim band as the film cameras see it: normals nearly perpendicular to the view axis (|n.ax| < 0.40) or the
    # upper rims (n_z > 0.55); never on faces turned to the camera (v2a put them there: they read as warts)
    axv = dvec(VIEW_B, 0.0)
    band = (np.abs(Nm @ axv) < 0.40) | (Nm[:, 2] > 0.55)
    sel = band & (Nm[:, 2] > -0.10) & (V[:, 2] > CBASE + 70.0)
    C, Nc = V[sel], Nm[sel]
    idx = np.arange(len(C))
    r_sc = 18.0 + 18.0 * np.array([h(i, 4.3) for i in idx])
    pri = np.array([h(i, 5.1) for i in idx]) + 0.3 * (C[:, 2] - CBASE) / 1000.0
    ch = greedy(C, r_sc, pri, 0.68, max_n=96)
    for i in ch:
        r = r_sc[i]
        c = C[i] - Nc[i] * 0.45 * r
        add_sphere(F, xs, ys, zs, c[0], c[1], c[2], r, 0.45, 1.0)
        heads.append((c[0], c[1], c[2], r, 3))
    print('scallops %d %.1f s' % (len(ch), time.time() - t0), flush=True)
    # flat base: smooth max with the plane z = CBASE (rounding 30 m)
    plane = (CBASE - zs)[None, None, :].astype(np.float32)
    kf = 30.0
    hh = np.clip(kf - np.abs(F - plane), 0, None) / kf
    F = np.maximum(F, plane) + hh * hh * kf * 0.25
    # gentle skin
    n2 = LC.lattice_noise(None, 45.0, 2.0, xs, ys, zs)
    n3 = LC.lattice_noise(None, 26.0, 3.0, xs, ys, zs)
    F = F + 4.0 * (0.35 - np.abs(n2)) + 2.5 * n3
    print('field %.1f s' % (time.time() - t0), flush=True)
    return xs, ys, zs, np.clip(F, -150, 150).astype(np.float32), heads


def sample(G, P, xs, ys, zs, order=1):
    from scipy.ndimage import map_coordinates
    c = [(P[:, 0] - xs[0]) / VOX, (P[:, 1] - ys[0]) / VOX, (P[:, 2] - zs[0]) / VOX]
    return map_coordinates(G, c, order=order, mode='nearest')


def dvec(b, e):
    b, e = math.radians(b), math.radians(e)
    return np.array([math.sin(b) * math.cos(e), math.cos(b) * math.cos(e), math.sin(e)])


def march_inside(F, P, d, xs, ys, zs, dist=900.0, step=12.0):
    """metres of cloud (F < 0) crossed from P along d"""
    acc = np.zeros(len(P), np.float32)
    for s in np.arange(step, dist, step):
        f = sample(F, P + d[None, :] * s, xs, ys, zs)
        acc += np.clip(-f / 12.0, 0.0, 1.0) * step
    return acc


def bake():
    from skimage.measure import marching_cubes
    from scipy.ndimage import gaussian_filter
    t0 = time.time()
    xs, ys, zs, F, heads = build()
    Fp = np.pad(F, 1, constant_values=150.0)
    V, T, _, _ = marching_cubes(Fp, level=0.0)
    V = (V - 1.0) * VOX
    V[:, 0] += xs[0]; V[:, 1] += ys[0]; V[:, 2] += zs[0]
    print('mesh', V.shape, T.shape, '%.1f s' % (time.time() - t0), flush=True)
    # outward winding
    Fs = gaussian_filter(F, 1.0)
    g = np.stack(np.gradient(Fs), -1)
    a, b, c = V[T[:, 0]], V[T[:, 1]], V[T[:, 2]]
    fn = np.cross(b - a, c - a)
    gv = np.stack([sample(g[..., i], V, xs, ys, zs) for i in range(3)], -1)
    if (fn * gv[T[:, 0]]).sum() < 0:
        T = T[:, ::-1].copy()
    Nv = gv / (np.linalg.norm(gv, axis=1, keepdims=True) + 1e-9)
    # shading normal: the field blurred 12 m (each scallop keeps its own normal)
    Fl = gaussian_filter(F, 1.5)
    gl = np.stack(np.gradient(Fl), -1)
    Nl = np.stack([sample(gl[..., i], V, xs, ys, zs) for i in range(3)], -1)
    Nl /= np.linalg.norm(Nl, axis=1, keepdims=True) + 1e-9
    key, moon = dvec(*KEY), dvec(*MOON)
    P0 = V + Nv * 2.5 * VOX
    din = march_inside(F, P0, key, xs, ys, zs)
    vis = 0.45 + 0.55 * np.exp(-din / 160.0)
    dinm = march_inside(F, P0, moon, xs, ys, zs)
    vism = 0.45 + 0.55 * np.exp(-dinm / 160.0)
    occ = gaussian_filter((F < 0).astype(np.float32), 5.0)
    ao = np.clip(sample(occ, V + Nv * 16.0, xs, ys, zs) * 2.0, 0.0, 1.0)
    nz = Nl[:, 2]
    # cavity: the field blurred 24 m is negative in the creases between heads; creases go one value step darker so
    # each head separates from the next (KF07's dark seams between lit caps)
    # pass 3 (review 2.3): the cavity blurred 40 m (sigma 5 voxels, was 3) and clamped to one ramp step (0.18, was
    # 0.35): soft mauve planes between heads, not hard blue bruises
    cav = np.clip(-sample(gaussian_filter(F, 5.0), V, xs, ys, zs) / 14.0, 0.0, 1.0)
    t = (0.50 * np.clip(Nl @ key, 0, 1) * vis + 0.45 * np.clip(nz, 0, 1) * (0.5 + 0.5 * vis) + 0.10 * (1.0 - ao)) * (1.0 - 0.18 * cav)
    tn = (0.55 * np.clip(Nl @ moon, 0, 1) * vism + 0.35 * np.clip(nz, 0, 1) + 0.10 * (1.0 - ao)) * (1.0 - 0.18 * cav)

    def stretch(x):
        lo, hi = np.percentile(x, 2.0), np.percentile(x, 98.5)
        return np.clip((x - lo) / (hi - lo) * 0.95 + 0.02, 0.0, 1.0)
    t, tn = stretch(t), stretch(tn)
    # lift the mid values (gamma 0.65): the paintings keep about 40 % of a cloud's visible skin in the peach-cream
    # half of the ramp; v2b had its median at 0.29 (lilac), which read as a dull mauve cloud next to KF07
    t = t ** 0.65
    # the flat, darker base (review 1.1): the lowest 160 m step down toward the mauve end of the ramp
    low = np.clip((V[:, 2] - CBASE) / 160.0, 0.0, 1.0)
    low = low * low * (3 - 2 * low)
    t = t * (0.45 + 0.55 * low)
    tn = tn * (0.55 + 0.45 * low)
    under = np.clip(-nz, 0, 1) * np.exp(-np.clip(V[:, 2] - CBASE, 0, None) / 150.0)
    # stroke frames: nearest head by normalised distance, arc length round the axis toward the cameras
    H = np.array([hd[:4] for hd in heads], np.float32)
    best = np.full(len(V), 1e9, np.float32)
    hid = np.zeros(len(V), np.int32)
    for i, (x, y, z, r) in enumerate(H):
        dd = (np.sqrt(((V - [x, y, z]) ** 2).sum(1)) - r) / r
        m = dd < best
        best[m] = dd[m]
        hid[m] = i
    # the stroke axis points toward the cameras and 45 deg down: each head's concentric strokes arc along its upper
    # rim, and their centre falls low on the head, in its shadowed lower part (v2a's level axis put a bullseye on
    # every head's face)
    ax = dvec(VIEW_B, -45.0)
    e1 = np.array([0.0, 0.0, 1.0]) - ax * ax[2]
    e1 /= np.linalg.norm(e1)
    e2 = np.cross(ax, e1)
    d = V - H[hid, :3]
    rr = H[hid, 3]
    dl = np.linalg.norm(d, axis=1) + 1e-6
    # the seam (phi = +-pi) points straight down, into each head's lower crease
    phi = np.arctan2(d @ e2, d @ e1)
    th = np.arccos(np.clip((d @ ax) / dl, -1, 1))
    su = phi * rr * np.maximum(np.sin(th), 0.15)
    sv = th * rr
    # pass 3 (review 2.3): silhouette-following strokes only in each head's outer 25 % band as the cameras see it
    # (th > 60 deg from the head's view axis); the interior takes broad up-left diagonal dabs (35 deg) at 2x size
    # (coordinates halved), so the big lobes stop showing concentric thumbprint swirls
    ax_flat = dvec(VIEW_B, 0.0)
    e_r = np.cross(ax_flat, [0, 0, 1.0]); e_r /= np.linalg.norm(e_r)
    a35 = math.radians(35.0)
    du_ = np.cos(a35) * e_r + np.sin(a35) * np.array([0, 0, 1.0])
    dv_ = -np.sin(a35) * e_r + np.cos(a35) * np.array([0, 0, 1.0])
    interior = th < math.radians(60.0)
    su = np.where(interior, 0.5 * (V @ du_), su)
    sv = np.where(interior, 0.5 * (V @ dv_), sv)
    # the flat base: strokes lie flat along the wind (bearing 40 -> 220, the sky streaks' direction), not radial
    wb = math.radians(40.0)
    under_side = Nv[:, 2] < -0.35
    fu = V[:, 0] * math.sin(wb) + V[:, 1] * math.cos(wb)
    fv = V[:, 0] * math.cos(wb) - V[:, 1] * math.sin(wb)
    su = np.where(under_side, fu, su)
    sv = np.where(under_side, fv, sv)
    # the low band's sides (below base + 110 m): strokes run level round the cloud (arc length round its centre,
    # height), never radial (a plan mapping on a vertical face gives vertical streaks: v2b's 'fur')
    band = (~under_side) & (V[:, 2] < CBASE + 110.0)
    arc = np.arctan2(V[:, 1], V[:, 0]) * 900.0
    su = np.where(band, arc, su)
    sv = np.where(band, V[:, 2], sv)
    gens = np.array([hd[4] if len(hd) > 4 else 0 for hd in heads])
    wisp = (gens[hid] == 4).astype(np.float32)
    np.savez(NPZ, wisp=wisp, V=V.astype(np.float32), T=T.astype(np.int32), N=Nv.astype(np.float32), t=t.astype(np.float32),
             tn=tn.astype(np.float32), under=under.astype(np.float32), su=su.astype(np.float32),
             sv=sv.astype(np.float32), heads=np.array(heads, np.float32))
    top = V[:, 2].max()
    print('TOP %.0f m, x %.0f..%.0f y %.0f..%.0f, heads %d, total %.1f s' % (
        top, V[:, 0].min(), V[:, 0].max(), V[:, 1].min(), V[:, 1].max(), len(heads), time.time() - t0), flush=True)


if __name__ == '__main__':
    bake()
