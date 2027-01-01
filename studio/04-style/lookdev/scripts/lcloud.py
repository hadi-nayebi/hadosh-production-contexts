"""Look development: THE cloud (one soft cumulus), as a pre-lit volume.

Why a volume now: every mesh cloud so far (round 3, the proof's v3-v4.1) read as a solid: clay, marshmallow, dough, a
sharp sculpture out of focus. Vapour has no surface: its edge is a fall-off of density, its crevices are lit by light
scattered through the thin lobes around them, its base is a soft floor, not a skin. So the cloud is a density field
and light is computed INTO that field once (numpy, here), then Cycles only integrates emission + absorption along
each ray: no lights are sampled, so a 16 spp frame has no light noise and needs no denoiser (the render rule: painted
light, baked).

Design (one cloud, one size, one place: the proof's locked numbers CC (-3150, 900), base 420 m, about 1.75 km across,
crown about 1,450 m):
  masses   eight stated masses (a tower west of centre, shoulders stepping down east and west, two low flanks), so the
           silhouette reads as one congestus with one tower from every side;
  heads    three generations on exposed caps (golden angle; sizes 0.30-0.55 of the parent by the fixed hash), so the
           crown is a cauliflower of varied lobe sizes and the sides step down in smaller heads;
  union    polynomial smooth-min, blend 0.32 of the smaller head: lobes melt into each other (no stuck spheres);
  floor    a soft smooth-max with the condensation level (rounding 60 m), five gentle pouches (35-80 m), a slow ripple:
           a soft rounded base, never a plate;
  edges    two billow octaves (110 m, 45 m) eroding the field near its surface, stronger low and on the flanks (ragged
           wisps), weaker on the crown (crisp cauliflower); a third, fine octave is added in the shader per sample.
Light (baked into the atlas, per act):
  sun      optical depth toward the key, three scattering octaves (1, 1/4, 1/16 of the depth): thin lobes glow, the
           interior keeps some light, so crevices stay light (review: 'crevices lighter than now');
  sky      depth to the top (cumsum up) mixed with a 32 m blur of the density: the open sky lights crowns and crevices;
  ground   depth to the floor (cumsum down): the city's bounce on the base (warm at night).
Atlas: the 3D grids stored as tiles of a 2D float image (one tile per z slice, 1 px padding); the shader does the
trilinear lookup (two taps and a mix). Nothing calls a random generator: every variation is the fixed hash h().
Run: MESA_SHADER_CACHE_DISABLE=true python3.13 lcloud.py   (writes bake/cloud_*.exr, bake/cloud_meta.npz, hull)
"""
import math
import os
import sys
import time
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
LOOK = os.path.dirname(HERE)
BAKE = os.path.join(LOOK, 'bake')
os.makedirs(BAKE, exist_ok=True)

CC = (-3150.0, 900.0)     # locked place (pkit.CC)
CBASE = 420.0             # locked condensation level (pkit.CBASE)
VOX = 8.0
X0, X1 = -1150.0, 1150.0  # local metres (x east of CC, y north of CC)
Y0, Y1 = -880.0, 880.0
Z0, Z1 = 280.0, 1600.0    # absolute height
SUN_DUSK = (255.0, 20.0)   # v2: 20 deg (v1 12): the crowns take the key, as in the painted targets  # bearing, elevation (the act-1 key's direction; painted 12 deg up, see lookdev.md)
MOON = (150.0, 38.0)


def h(*k):
    v = 0.0
    for i, x in enumerate(k):
        v += x * (12.9898, 78.233, 37.719, 19.173, 53.47)[i % 5]
    v = math.sin(v) * 43758.5453
    return v - math.floor(v)


def dvec(bearing, elev):
    b, e = math.radians(bearing), math.radians(elev)
    return np.array([math.sin(b) * math.cos(e), math.cos(b) * math.cos(e), math.sin(e)])


# (x, y, centre height over the base, r) metres, local
MASSES = [(-150.0, 40.0, 520.0, 365.0),      # A the tower (west of centre)
          (-560.0, 230.0, 270.0, 300.0),     # B west shoulder north
          (-520.0, -260.0, 240.0, 290.0),    # C west shoulder south
          (260.0, -200.0, 300.0, 330.0),     # D east shoulder (the second summit)
          (330.0, 300.0, 230.0, 285.0),      # E east shoulder north
          (-860.0, -20.0, 150.0, 215.0),     # F west flank (low)
          (720.0, 60.0, 160.0, 240.0),       # G east flank (low)
          (60.0, 420.0, 190.0, 250.0)]       # H north body
HS = 0.82    # the masses' horizontal places scaled in, so the grown cloud is about 1.75 km across (the locked size)
MASSES = [(x * HS, y * HS, z, r) for (x, y, z, r) in MASSES]
GA = math.pi * (3.0 - math.sqrt(5.0))
# v2 (01-01): the painted targets (KF07, KF36) show about 25-40 big rounded heads, not hundreds. v1 had 777 lobes in 3
# generations (a cauliflower of small spheres). v2: generation 1 heads 0.42-0.66 of the mass (fill 0.55 of the cap),
# generation 2 only above 330 m and 0.40-0.52 of its parent, no generation 3, gentler billows.
G1_FILL = 0.55
G2_MIN_Z = 480.0
GEN3 = False
BLEND = 0.26           # smooth-min blend as a fraction of the smaller head (v1 0.32): a readable crease between heads


def lobes():
    """list of (x, y, z_abs, r, gen)"""
    L = []
    for mi, (x, y, zc, r) in enumerate(MASSES):
        L.append((x, y, CBASE + zc, 0.86 * r, 0))
    g1 = []
    for mi, (x, y, zc, r) in enumerate(MASSES):
        c = np.array([x, y, CBASE + zc])
        pol_max = math.radians(108.0)
        mean = 0.56 * r
        cap = 2 * math.pi * (0.82 * r) ** 2 * (1 - math.cos(pol_max))
        n = max(4, int(round(G1_FILL * cap / (math.pi * mean ** 2))))
        for k in range(n):
            t = (k + 0.5) / n
            pol = math.acos(1 - t * (1 - math.cos(pol_max)))
            az = k * GA + mi * 1.7 + 0.4
            crown = pol < math.radians(48)
            f = (0.52 + 0.14 * h(mi, k, 1.3)) if crown else (0.42 + 0.14 * h(mi, k, 1.3))
            rr = r * f
            d = r * (0.80 + 0.06 * h(mi, k, 2.9))
            p = c + d * np.array([math.sin(pol) * math.cos(az), math.sin(pol) * math.sin(az), math.cos(pol)])
            if p[2] - 0.6 * rr < CBASE + 40.0:     # no head bulges under the floor: the base stays a floor
                continue
            g1.append((p[0], p[1], p[2], rr, 1, c))
    L += [(a, b, z, r, g) for (a, b, z, r, g, _) in g1]
    # skirts: a wide, low lens under each mass (gen -1: squashed 0.38), so the floor cuts one continuous flat base
    for mi, (x, y, zc, r) in enumerate(MASSES):
        L.append((x, y, CBASE + 0.12 * r, 0.80 * r, -1))
    # generation 2 on the exposed caps of generation 1 (facing out of the mass and up)
    g2 = []
    for i, (x, y, z, r, g, c) in enumerate(g1):
        p0 = np.array([x, y, z])
        out = p0 - c
        out /= np.linalg.norm(out)
        ax = out * 0.55 + np.array([0, 0, 1.0]) * 0.45
        ax /= np.linalg.norm(ax)
        # an orthonormal frame round ax
        t1 = np.cross(ax, [0.0, 1.0, 0.0] if abs(ax[1]) < 0.9 else [1.0, 0.0, 0.0])
        t1 /= np.linalg.norm(t1)
        t2 = np.cross(ax, t1)
        hi = (z - CBASE) / 1000.0
        if z < CBASE + G2_MIN_Z:        # v2: the lower sides stay big plain masses (the painted targets' flat soft base)
            continue
        n = 2 + int(h(i, 5.5) * 2) + (1 if hi > 0.55 else 0)
        for k in range(n):
            t = (k + 0.5) / n
            pol = math.acos(1 - t * (1 - math.cos(math.radians(78.0))))
            az = k * GA + i * 0.9
            f = 0.40 + 0.12 * h(i, k, 7.1)
            rr = r * f
            dirv = math.cos(pol) * ax + math.sin(pol) * (math.cos(az) * t1 + math.sin(az) * t2)
            p = p0 + r * (0.82 + 0.05 * h(i, k, 3.3)) * dirv
            if p[2] - 0.5 * rr < CBASE + 60.0:
                continue
            g2.append((p[0], p[1], p[2], rr, 2, p0, r))
    L += [(a, b, z, r, g) for (a, b, z, r, g, _, _) in g2]
    # generation 3: small heads only on the upper half (the cauliflower crown), on the outward caps of generation 2
    for i, (x, y, z, r, g, pp, rp) in enumerate(g2):
        if not GEN3 or z < CBASE + 420.0 or r < 40.0:
            continue
        p0 = np.array([x, y, z])
        out = p0 - pp
        out /= np.linalg.norm(out)
        ax = out * 0.5 + np.array([0, 0, 1.0]) * 0.5
        ax /= np.linalg.norm(ax)
        t1 = np.cross(ax, [0.0, 1.0, 0.0] if abs(ax[1]) < 0.9 else [1.0, 0.0, 0.0])
        t1 /= np.linalg.norm(t1)
        t2 = np.cross(ax, t1)
        n = 2 + int(h(i, 9.1) * 3)
        for k in range(n):
            pol = math.radians(25.0 + 45.0 * (k + 0.5) / n)
            az = k * GA + i * 1.3
            rr = r * (0.32 + 0.14 * h(i, k, 4.4))
            dirv = math.cos(pol) * ax + math.sin(pol) * (math.cos(az) * t1 + math.sin(az) * t2)
            p = p0 + r * 0.84 * dirv
            L.append((p[0], p[1], p[2], rr, 3))
    return L


def grid():
    xs = np.arange(X0, X1 + 1e-6, VOX)
    ys = np.arange(Y0, Y1 + 1e-6, VOX)
    zs = np.arange(Z0, Z1 + 1e-6, VOX)
    return xs, ys, zs


def smin_into(F, d, k):
    hh = np.clip(k - np.abs(F - d), 0.0, None) / k
    return np.minimum(F, d) - hh * hh * k * 0.25


def lattice_noise(shape_m, cell, seed, xs, ys, zs):
    """smooth value noise (cubic spline over a hashed lattice), evaluated on the grid; cell in metres"""
    from scipy.ndimage import map_coordinates
    nx = int((xs[-1] - xs[0]) / cell) + 4
    ny = int((ys[-1] - ys[0]) / cell) + 4
    nz = int((zs[-1] - zs[0]) / cell) + 4
    I, J, K = np.meshgrid(np.arange(nx), np.arange(ny), np.arange(nz), indexing='ij')
    lat = np.sin(I * 12.9898 + J * 78.233 + K * 37.719 + seed * 19.173) * 43758.5453
    lat = (lat - np.floor(lat)) * 2.0 - 1.0
    gx = (xs - xs[0]) / cell + 1.0
    gy = (ys - ys[0]) / cell + 1.0
    gz = (zs - zs[0]) / cell + 1.0
    out = np.empty((len(xs), len(ys), len(zs)), np.float32)
    GY, GZ = np.meshgrid(gy, gz, indexing='ij')
    for i, x in enumerate(gx):
        out[i] = map_coordinates(lat, [np.full_like(GY, x), GY, GZ], order=3, mode='nearest')
    return out


def build_sdf():
    xs, ys, zs = grid()
    nx, ny, nz = len(xs), len(ys), len(zs)
    F = np.full((nx, ny, nz), 150.0, np.float32)
    L = lobes()
    t0 = time.time()
    # big first (the smooth-min blends each head into what is already there)
    for (x, y, z, r, g) in sorted(L, key=lambda l: -l[3]):
        sq = 0.50 if g < 0 else (0.88 if g <= 1 else 0.95)          # heads a little wider than tall
        k = BLEND * r
        m = r + k + 130.0
        i0, i1 = np.searchsorted(xs, x - m), np.searchsorted(xs, x + m)
        j0, j1 = np.searchsorted(ys, y - m), np.searchsorted(ys, y + m)
        k0, k1 = np.searchsorted(zs, z - m * sq), np.searchsorted(zs, z + m * sq)
        if i1 <= i0 or j1 <= j0 or k1 <= k0:
            continue
        X = xs[i0:i1, None, None] - x
        Y = ys[None, j0:j1, None] - y
        Z = (zs[None, None, k0:k1] - z) / sq
        d = (np.sqrt(X * X + Y * Y + Z * Z) - r).astype(np.float32)
        sub = F[i0:i1, j0:j1, k0:k1]
        F[i0:i1, j0:j1, k0:k1] = smin_into(sub, d, k)
    print('lobes %d union %.1f s' % (len(L), time.time() - t0), flush=True)
    # the floor: smooth max with the condensation level lowered by five pouches and a slow ripple
    X = xs[:, None]
    Y = ys[None, :]
    pouch = np.zeros((nx, ny), np.float32)
    # nine gentle pouches (bellies 26-52 m deep, 150-230 m wide) under the masses, by the fixed hash
    for i, (px, py) in enumerate([(-420, 40), (-180, 160), (-60, -120), (230, -170), (330, 230), (-560, -200),
                                  (90, 380), (560, 40), (-720, 80)]):
        w = 150.0 + 80.0 * h(i, 0.7)
        dep = 26.0 + 26.0 * h(i, 1.9)
        pouch += dep * np.exp(-((X - px) ** 2 + (Y - py) ** 2) / (2 * (w * 0.5) ** 2))
    # a slow irregular undulation (value noise, 170 m), never a regular ripple (a sine read as stripes)
    nf = lattice_noise(None, 170.0, 5.0, xs, ys, np.array([CBASE]))[:, :, 0]
    ripple = 12.0 * nf
    zb = (CBASE - pouch - ripple)[:, :, None]
    plane = (zb - zs[None, None, :]).astype(np.float32)          # >0 below the floor
    kf = 45.0
    hh = np.clip(kf - np.abs(F - plane), 0, None) / kf
    F = np.maximum(F, plane) + hh * hh * kf * 0.25
    # billow erosion near the surface: weaker on the crown, stronger low and on the flanks
    t0 = time.time()
    n1 = lattice_noise(None, 110.0, 1.0, xs, ys, zs)
    n2 = lattice_noise(None, 45.0, 2.0, xs, ys, zs)
    zrel = np.clip((zs - CBASE) / 900.0, 0.0, 1.0)[None, None, :]
    n3 = lattice_noise(None, 26.0, 3.0, xs, ys, zs)
    # v2: gentle billows (v1 24/11/8 m made the fine cauliflower skin); the heads themselves carry the form
    amp1 = 16.0 * (1.0 - 0.45 * zrel)
    amp2 = 9.0 * (1.0 - 0.30 * zrel)
    amp3 = 6.0 * (1.0 - 0.5 * zrel)
    # billow: |n| makes rounded bulges with creases between them (cauliflower), sign so bulges stand out; the 26 m
    # octave is signed (a soft ragged edge, finest the 8 m grid holds; it was a shader noise: 2x the render cost)
    F = F + amp1 * (0.35 - np.abs(n1)) + amp2 * (0.35 - np.abs(n2)) + amp3 * n3
    print('erosion %.1f s' % (time.time() - t0), flush=True)
    return xs, ys, zs, np.clip(F, -150.0, 150.0).astype(np.float32), L


EDGE_LO, EDGE_HI = 52.0, 26.0   # density ramp width (m): soft and ragged at the floor, crisper on the crown


def edge_w(zs):
    return EDGE_LO + (EDGE_HI - EDGE_LO) * np.clip((zs - CBASE) / 700.0, 0.0, 1.0)


def density(F):
    _, _, zs = grid()
    return np.clip((12.0 - F) / edge_w(zs)[None, None, :], 0.0, 1.0)


CORE = -95.0   # the opaque core's level (m inside the field's zero)
SIGMA = 0.16   # 1/m at full density (rays end about 60 m in: crisp lobes, early end of the march; 0.09 was softer and 25 % slower)


def optical_depth_dir(rho, d, step=12.0, dist=1800.0):
    """optical depth from each voxel toward direction d (unit), on a 2x coarser grid, marched"""
    from scipy.ndimage import map_coordinates, zoom
    rc = rho[::2, ::2, ::2].astype(np.float32)
    v = 2 * VOX
    sh = rc.shape
    I, J, K = np.meshgrid(np.arange(sh[0], dtype=np.float32), np.arange(sh[1], dtype=np.float32),
                          np.arange(sh[2], dtype=np.float32), indexing='ij')
    od = np.zeros(sh, np.float32)
    n = int(dist / step)
    for s in range(1, n + 1):
        t = s * step / v
        od += map_coordinates(rc, [I + d[0] * t, J + d[1] * t, K + d[2] * t], order=1, mode='constant', cval=0.0)
    od *= SIGMA * step
    full = zoom(od, [rho.shape[i] / sh[i] for i in range(3)], order=1)
    return full[:rho.shape[0], :rho.shape[1], :rho.shape[2]]


WRAP, OCC_FLOOR, OCC_DIV = 0.35, 0.30, 30.0
# the painter key's direction (not the physical sun): the film's cameras look along bearings 296-321, so the setting
# sun (255) sits behind the cloud's left edge and lights only a rim. The painted targets light the upper-left third of
# every head (the whole bright western arc of the dusk sky, not a point). 215 deg / 38 deg does that from the film's
# cameras while staying in the sun's half of the sky; the physical sun still gives the forward-scatter rim (octaves).
PAINT_KEY = (215.0, 38.0)


def light_fields(F, sun, moon):
    from scipy.ndimage import gaussian_filter
    rho = density(F)
    t0 = time.time()
    od_s = optical_depth_dir(rho, sun)
    od_m = optical_depth_dir(rho, moon)
    print('sun/moon depth %.1f s' % (time.time() - t0), flush=True)
    s = SIGMA * VOX
    od_up = (np.cumsum(rho[:, :, ::-1], axis=2)[:, :, ::-1] - rho) * s
    od_dn = (np.cumsum(rho, axis=2) - rho) * s
    blur = gaussian_filter(rho, 4.0)

    def octaves(od):
        return (np.exp(-od) + 0.45 * np.exp(-od / 4.0) + 0.18 * np.exp(-od / 16.0)) / 1.63
    # v2 painter's key: every head is lit on its sun side and turns to shadow across its own terminator (KF07: each
    # lobe keeps a lit upper rim even deep in the mass), then dimmed softly by the mass between it and the sun. The
    # physical transmittance alone (v1) left 75 % of the visible skin below 0.25 (median 0.012): a mauve blob with a
    # rim. Normal = gradient of the field blurred 20 m (head scale, not billow scale); wrap 0.35; soft occlusion at
    # 1/30 of the optical depth; max() with the physical octaves keeps the thin-edge glow.
    Fb = gaussian_filter(F, 1.6)
    gx, gy, gz = np.gradient(Fb)
    gn = np.sqrt(gx * gx + gy * gy + gz * gz) + 1e-6

    def painter(d, od):
        ndl = (gx * d[0] + gy * d[1] + gz * d[2]) / gn
        lam = np.clip((ndl + WRAP) / (1.0 + WRAP), 0.0, 1.0) ** 1.3
        return lam * (OCC_FLOOR + (1.0 - OCC_FLOOR) * np.exp(-od / OCC_DIV))
    pk = dvec(*PAINT_KEY)
    od_p = optical_depth_dir(rho, pk)
    sun_l = np.maximum(octaves(od_s), painter(pk, od_p))
    moon_l = np.maximum(octaves(od_m), painter(moon, od_m))
    sky = 0.55 * np.exp(-od_up * 0.22) + 0.45 * np.clip(1.0 - blur, 0.0, 1.0) ** 1.5
    ground = np.exp(-od_dn * 0.30)
    return sun_l.astype(np.float32), moon_l.astype(np.float32), sky.astype(np.float32), ground.astype(np.float32)


def atlas(chans):
    """chans: list of 4 (nx, ny, nz) arrays -> (H, W, 4) float32 atlas, tiles (nx+2) x (ny+2), padded by edge copy"""
    nx, ny, nz = chans[0].shape
    tw, th = nx + 2, ny + 2
    cols = int(math.ceil(math.sqrt(nz * th / tw)))
    rows = int(math.ceil(nz / cols))
    A = np.zeros((rows * th, cols * tw, 4), np.float32)
    for c, ch in enumerate(chans):
        P = np.pad(ch, ((1, 1), (1, 1), (0, 0)), mode='edge')
        for k in range(nz):
            r, q = divmod(k, cols)
            # image rows = y, columns = x
            A[r * th:(r + 1) * th, q * tw:(q + 1) * tw, c] = P[:, :, k].T
    return A, cols, rows, tw, th


def hull(F, level=21.0, inner=None):
    """a closed mesh round the cloud (marching cubes on the 2x coarser field), for the volume's domain"""
    from skimage.measure import marching_cubes
    from scipy.ndimage import grey_erosion
    Fc = F[::2, ::2, ::2]
    # (level 21 m: density is zero past 12 m; the 9 m margin covers the coarse grid's interpolation)
    Fc = np.pad(Fc, 1, constant_values=150.0)
    if inner is not None:
        # the inner core: everything deeper than `inner` m (optical depth > 8 already) is closed by an opaque surface,
        # so a ray marches only the outer shell (about 110 m) and stops there, instead of crossing the whole cloud
        Fc = -Fc
        level = -inner
    V, T, Nm, _ = marching_cubes(Fc, level=level)
    V = (V - 1.0) * 2 * VOX
    V[:, 0] += X0
    V[:, 1] += Y0
    V[:, 2] += Z0
    # outward winding: compare a face normal with the field gradient (outward = rising F)
    a, b, c = V[T[:, 0]], V[T[:, 1]], V[T[:, 2]]
    fn = np.cross(b - a, c - a)
    if (fn * Nm[T[:, 0]]).sum() > 0:      # skimage normals point down the gradient (into lower values = inside)
        T = T[:, ::-1]
    if inner is not None:
        T = T[:, ::-1]                    # the core's faces point into the core (out of the shell volume)
    return V.astype(np.float32), T.astype(np.int32)


def bake():
    import bpy
    t0 = time.time()
    xs, ys, zs, F, L = build_sdf()
    sun_l, moon_l, sky, ground = light_fields(F, dvec(*SUN_DUSK), dvec(*MOON))
    sdfn = np.clip(F / 150.0, -1.0, 1.0) * 0.5 + 0.5           # 0..1 (0.5 at the field's zero)
    sc = bpy.context.scene
    ims = sc.render.image_settings
    ims.file_format = 'OPEN_EXR'
    ims.color_depth = '16'
    ims.exr_codec = 'ZIP'
    for name, chans in (('dusk', [sdfn, sun_l, sky, ground]), ('night', [sdfn, moon_l, sky, ground])):
        A, cols, rows, tw, th = atlas(chans)
        img = bpy.data.images.new('cloud_' + name, A.shape[1], A.shape[0], alpha=True, float_buffer=True)
        img.colorspace_settings.name = 'Non-Color'
        img.pixels.foreach_set(A[::-1].ravel())           # Blender rows run bottom-up
        path = os.path.join(BAKE, 'cloud_%s.exr' % name)
        img.save_render(path, scene=sc)
        print('wrote', path, A.shape, '%.1f MB' % (os.path.getsize(path) / 1e6), flush=True)
    V, T = hull(F)
    Vi, Ti = hull(F, inner=CORE)
    np.savez(os.path.join(BAKE, 'cloud_meta.npz'), xs=xs, ys=ys, zs=zs, cols=cols, rows=rows, tw=tw, th=th,
             W=A.shape[1], H=A.shape[0], V=V, T=T, Vi=Vi, Ti=Ti, lobes=np.array(L, np.float32))
    print('core', Vi.shape, Ti.shape)
    np.save(os.path.join(BAKE, 'cloud_sdf.npy'), F.astype(np.float16))
    top = zs[np.where((F < 0).any(axis=(0, 1)))[0].max()]
    occ = (F < 0).any(axis=2)
    print('TOP %.0f m, footprint x %.0f..%.0f y %.0f..%.0f' % (top, xs[occ.any(1)].min(), xs[occ.any(1)].max(),
          ys[occ.any(0)].min(), ys[occ.any(0)].max()))
    print('hull', V.shape, T.shape, 'total %.1f s' % (time.time() - t0), flush=True)


if __name__ == '__main__':
    bake()
