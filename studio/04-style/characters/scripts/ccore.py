"""Character kit core: numpy SDF, quad-sphere projection with relax, lofted quad tubes, bpy mesh helpers.
Everything is deterministic: no random numbers; variation comes from the design tables."""
import math
import numpy as np
import bpy

# ---------------------------------------------------------------- SDF (numpy, vectorised)

def sd_ellipsoid(p, c, r):
    q = (p - np.asarray(c)) / np.asarray(r)
    k0 = np.linalg.norm(q, axis=-1)
    k1 = np.linalg.norm(q / np.asarray(r), axis=-1)
    return k0 * (k0 - 1.0) / np.maximum(k1, 1e-9)


def sd_capsule(p, a, b, r):
    a = np.asarray(a, float); b = np.asarray(b, float)
    pa = p - a; ba = b - a
    h = np.clip((pa @ ba) / (ba @ ba), 0.0, 1.0)
    return np.linalg.norm(pa - h[..., None] * ba, axis=-1) - r


def sd_roundbox(p, c, half, rad):
    q = np.abs(p - np.asarray(c)) - (np.asarray(half) - rad)
    return np.linalg.norm(np.maximum(q, 0.0), axis=-1) + np.minimum(np.max(q, axis=-1), 0.0) - rad


def smin(a, b, k):
    h = np.clip(0.5 + 0.5 * (b - a) / k, 0.0, 1.0)
    return b * (1 - h) + a * h - k * h * (1 - h)


def smax(a, b, k):
    return -smin(-a, -b, k)


def sdf_grad(f, p, e=1e-4):
    g = np.zeros_like(p)
    for i in range(3):
        d = np.zeros(3); d[i] = e
        g[:, i] = (f(p + d) - f(p - d)) / (2 * e)
    return g


def project(f, p, iters=3):
    for _ in range(iters):
        d = f(p)
        g = sdf_grad(f, p)
        gg = np.maximum((g * g).sum(1), 1e-12)
        p = p - (d / gg)[:, None] * g
    return p

# ---------------------------------------------------------------- quad sphere


def quad_sphere(n):
    """Cube with n x n quads per face, pushed to the unit sphere. Returns verts (V,3), quads (F,4) outward."""
    verts = []
    index = {}
    faces = []

    def vid(key, pos):
        if key not in index:
            index[key] = len(verts)
            verts.append(pos)
        return index[key]
    # integer lattice on the cube surface: coordinates in [-n, n] step 2
    axes = [(0, 1, 2), (0, 1, 2)]
    for axis in range(3):
        for sign in (-1, 1):
            u_ax, v_ax = [a for a in range(3) if a != axis]
            for i in range(n):
                for j in range(n):
                    quad = []
                    for (di, dj) in ((0, 0), (1, 0), (1, 1), (0, 1)):
                        c = [0, 0, 0]
                        c[axis] = sign * n
                        c[u_ax] = -n + 2 * (i + di)
                        c[v_ax] = -n + 2 * (j + dj)
                        key = tuple(c)
                        pos = np.array(c, float) / n
                        quad.append(vid(key, pos))
                    # orient outward
                    a, b, cc = [verts[q] for q in quad[:3]]
                    nrm = np.cross(b - a, cc - a)
                    if np.dot(nrm, a) < 0:
                        quad = quad[::-1]
                    faces.append(quad)
    V = np.array(verts)
    # equal-angle cube map (less crowding at the corners)
    V = np.tan(V * math.pi / 4)
    V /= np.linalg.norm(V, axis=1)[:, None]
    return V, np.array(faces, int)


def neighbours(nv, faces):
    nb = [set() for _ in range(nv)]
    for f in faces:
        m = len(f)
        for k in range(m):
            a, b = f[k], f[(k + 1) % m]
            nb[a].add(b); nb[b].add(a)
    return [np.array(sorted(s)) for s in nb]


def star_project(f, center, dirs, tmax=3.0, steps=240):
    """First exit of rays center + t*dir from the inside of the SDF."""
    center = np.asarray(center, float)
    ts = np.linspace(0, tmax, steps)
    lo = np.zeros(len(dirs)); hi = np.full(len(dirs), tmax)
    found = np.zeros(len(dirs), bool)
    prev = f(center[None, :] + 0 * dirs)
    for k in range(1, steps):
        p = center + ts[k] * dirs
        d = f(p)
        hit = (~found) & (d > 0)
        lo[hit] = ts[k - 1]; hi[hit] = ts[k]
        found |= hit
        if found.all():
            break
    for _ in range(30):
        mid = 0.5 * (lo + hi)
        d = f(center + mid[:, None] * dirs)
        inside = d < 0
        lo = np.where(inside, mid, lo); hi = np.where(inside, hi, mid)
    return center + (0.5 * (lo + hi))[:, None] * dirs


def relax_on_sdf(f, V, nb, iters=12, lam=0.5, keep=None):
    for _ in range(iters):
        avg = np.array([V[n].mean(0) for n in nb])
        delta = avg - V
        if keep is not None:
            delta[keep] = 0
        V = V + lam * delta
        V = project(f, V, 2)
    return V

# ---------------------------------------------------------------- lofts


def smoothstep(a, b, x):
    t = np.clip((np.asarray(x, float) - a) / (b - a), 0.0, 1.0)
    return t * t * (3 - 2 * t)


def path_frames(P, front0):
    """Parallel-transport frames along polyline P. Returns T, S(side), F(front) with F = S x T."""
    P = np.asarray(P, float)
    n = len(P)
    T = np.zeros_like(P)
    T[1:-1] = P[2:] - P[:-2]
    T[0] = P[1] - P[0]; T[-1] = P[-1] - P[-2]
    T /= np.linalg.norm(T, axis=1)[:, None]
    f0 = np.asarray(front0, float)
    f0 = f0 - np.dot(f0, T[0]) * T[0]; f0 /= np.linalg.norm(f0)
    S = np.zeros_like(P); F = np.zeros_like(P)
    S[0] = np.cross(T[0], f0)
    for i in range(1, n):
        s = S[i - 1] - np.dot(S[i - 1], T[i]) * T[i]
        S[i] = s / np.linalg.norm(s)
    for i in range(n):
        F[i] = np.cross(S[i], T[i])
    return T, S, F


def resample(P, spacing):
    P = np.asarray(P, float)
    seg = np.linalg.norm(np.diff(P, axis=0), axis=1)
    L = np.concatenate([[0], np.cumsum(seg)])
    m = max(2, int(math.ceil(L[-1] / spacing)) + 1)
    s = np.linspace(0, L[-1], m)
    out = np.stack([np.interp(s, L, P[:, k]) for k in range(3)], 1)
    return out, s / L[-1], L[-1]


def loft(P, prof, n=16, front0=(0, -1, 0), disp=None, cap0=None, cap1=None, theta0=0.0):
    """Quad tube along polyline P (already resampled).
    prof(s) -> (rx, ryf, ryb, expo) arrays for s in [0,1] (vectorised); front = F axis.
    disp(s, theta) -> radial offset (metres), vectorised over a grid.
    caps: None (open) or 'round'. Returns verts, faces (quads/tris), corner uvs (per face list), per-vertex (s, theta)."""
    P = np.asarray(P, float)
    m = len(P)
    T, S, F = path_frames(P, front0)
    s = np.linspace(0, 1, m)
    rx, ryf, ryb, ex = [np.broadcast_to(np.asarray(a, float), (m,)) for a in prof(s)]
    th = theta0 + np.linspace(0, 2 * math.pi, n, endpoint=False)
    ct, st = np.cos(th), np.sin(th)
    ry = ryb[:, None] + (ryf - ryb)[:, None] * smoothstep(-0.35, 0.35, st)[None, :]
    e = 2.0 / ex[:, None]
    x = rx[:, None] * np.sign(ct) * np.abs(ct)[None, :] ** e
    y = ry * np.sign(st) * np.abs(st)[None, :] ** e
    rad = np.sqrt(x * x + y * y) + 1e-12
    if disp is not None:
        d = disp(s[:, None] * np.ones((1, n)), th[None, :] * np.ones((m, 1)))
        x = x * (1 + d / rad); y = y * (1 + d / rad)
    V = P[:, None, :] + S[:, None, :] * x[..., None] + F[:, None, :] * y[..., None]
    V = V.reshape(-1, 3)
    # arc length along and around, for UVs in metres
    seg = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))])
    circ = np.mean(2 * math.pi * np.sqrt(0.5 * (rx ** 2 + (0.5 * (ryf + ryb)) ** 2)))
    faces, uvs = [], []
    for i in range(m - 1):
        for j in range(n):
            j2 = (j + 1) % n
            q = [i * n + j, (i + 1) * n + j, (i + 1) * n + j2, i * n + j2]
            faces.append(q)
            vj2 = (j + 1) / n
            uvs.append([(seg[i], circ * j / n), (seg[i + 1], circ * j / n), (seg[i + 1], circ * vj2), (seg[i], circ * vj2)])
    verts = list(V)
    param = [(s[i], th[j]) for i in range(m) for j in range(n)]

    def add_cap(end):
        i = 0 if end == 0 else m - 1
        ring = [i * n + j for j in range(n)]
        c = P[i]
        t = -T[i] if end == 0 else T[i]
        rr = np.mean(np.linalg.norm(V[ring] - c, axis=1))
        rings = []
        k_rings = 3
        for k in range(1, k_rings + 1):
            a = k / (k_rings + 0.6) * math.pi / 2
            base = len(verts)
            for j in range(n):
                p = V[ring[j]]
                verts.append(c + (p - c) * math.cos(a) + t * rr * math.sin(a) * 0.9)
                param.append((s[i], th[j]))
            rings.append(list(range(base, base + n)))
        tip = len(verts)
        verts.append(c + t * rr * 0.9)
        param.append((s[i], 0.0))
        prev = ring
        u0 = seg[i]
        for k, r in enumerate(rings):
            for j in range(n):
                j2 = (j + 1) % n
                if end == 0:
                    q = [prev[j], prev[j2], r[j2], r[j]]
                else:
                    q = [prev[j], r[j], r[j2], prev[j2]]
                faces.append(q)
                du = (k + 1) * rr * 0.4 * (-1 if end == 0 else 1)
                uvs.append([(u0 + du * 0.8, circ * j / n)] * 4)
            prev = r
        for j in range(n):
            j2 = (j + 1) % n
            if end == 0:
                faces.append([prev[j], prev[j2], tip])
            else:
                faces.append([prev[j], tip, prev[j2]])
            uvs.append([(u0, 0.0)] * 3)
    def flat_cap(end):
        i = 0 if end == 0 else m - 1
        ring = [i * n + j for j in range(n)]
        c = len(verts)
        verts.append(V[ring].mean(0))
        param.append((s[i], 0.0))
        for j in range(n):
            j2 = (j + 1) % n
            faces.append([ring[j2], ring[j], c] if end == 0 else [ring[j], ring[j2], c])
            uvs.append([(seg[i], 0.0)] * 3)
    if cap0 == 'round':
        add_cap(0)
    elif cap0 == 'flat':
        flat_cap(0)
    if cap1 == 'round':
        add_cap(1)
    elif cap1 == 'flat':
        flat_cap(1)
    return np.array(verts), faces, uvs, np.array(param)

# ---------------------------------------------------------------- bpy helpers


def mesh_object(name, verts, faces, coll, uvs=None, smooth=True, colors=None, attrs=None):
    me = bpy.data.meshes.new(name)
    me.from_pydata([tuple(map(float, v)) for v in verts], [], [list(map(int, f)) for f in faces])
    me.validate(clean_customdata=False)
    if uvs is not None:
        uvl = me.uv_layers.new(name='UVMap')
        flat = [c for f in uvs for c in f]
        uvl.data.foreach_set('uv', np.array(flat, float).ravel())
    if colors is not None:
        for cname, arr in colors.items():
            ca = me.color_attributes.new(cname, 'FLOAT_COLOR', 'POINT')
            a = np.ones((len(verts), 4)); a[:, :3] = np.asarray(arr)[:, :3]
            ca.data.foreach_set('color', a.ravel())
    if attrs is not None:
        for aname, arr in attrs.items():
            at = me.attributes.new(aname, 'FLOAT', 'POINT')
            at.data.foreach_set('value', np.asarray(arr, float).ravel())
    if smooth:
        me.shade_smooth()
    ob = bpy.data.objects.new(name, me)
    coll.objects.link(ob)
    return ob


def mirror_geo(verts, faces, uvs=None):
    V = np.array(verts, float).copy(); V[:, 0] *= -1
    F = [list(f)[::-1] for f in faces]
    U = [list(u)[::-1] for u in uvs] if uvs is not None else None
    return V, F, U


def merge_geo(parts):
    V, F, U = [], [], []
    off = 0
    for (v, f, u) in parts:
        V.extend(list(v))
        F.extend([[i + off for i in ff] for ff in f])
        if u is not None:
            U.extend(u)
        off += len(v)
    return np.array(V), F, (U if U else None)


def hexcol(h):
    h = h.lstrip('#')
    c = np.array([int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)])
    return np.where(c <= 0.04045, c / 12.92, ((c + 0.055) / 1.055) ** 2.4)


def add_subsurf(ob, view=1, render=2):
    m = ob.modifiers.new('Subdivision', 'SUBSURF')
    m.levels = view; m.render_levels = render
    m.uv_smooth = 'PRESERVE_BOUNDARIES'
    return m
