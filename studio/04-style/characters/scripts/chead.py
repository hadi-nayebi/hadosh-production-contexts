"""Purpose-made heads: quad-sphere projected on a designed SDF and relaxed (clean quads, eye sockets),
separate eyeballs (iris/pupil rings, fixed catchlights), upper and lower lid shells with a lash line,
brows, ears, a mouth mesh with shape keys (smile, open) matched by head shape keys, painted skin colours.
Head-local units: chin at z=0, crown at z=1, face toward -Y. World = neck_top + h * (p - PIVOT)."""
import math
import numpy as np
from ccore import (sd_ellipsoid, sd_capsule, smin, smax, quad_sphere, neighbours, star_project,
                   relax_on_sdf, project, loft, resample, mesh_object, hexcol, smoothstep, sdf_grad)

PIVOT = np.array([0.0, 0.05, 0.2])
CENTER = np.array([0.0, 0.0, 0.45])


def head_sdf(hp, sockets=True):
    """hp: head parameter dict (see cdesigns.HEAD_BASE)."""
    def f(p):
        cr = hp['cran']; fa = hp['face']; ch = hp['chin']
        d = sd_ellipsoid(p, (0, cr[3], cr[4]), cr[:3])
        d = smin(d, sd_ellipsoid(p, (0, fa[3], fa[4]), fa[:3]), 0.12)
        d = smin(d, sd_ellipsoid(p, (0, ch[3], ch[4]), ch[:3]), 0.10)
        ck = hp['cheek']
        for sx in (-1, 1):
            d = smin(d, sd_ellipsoid(p, (sx * ck[0], ck[1], ck[2]), (ck[3], ck[3] * 0.9, ck[3] * 0.85)), 0.08)
        if hp.get('jaw'):
            jw = hp['jaw']
            for sx in (-1, 1):
                d = smin(d, sd_ellipsoid(p, (sx * jw[0], jw[1], jw[2]), (jw[3], jw[3], jw[3] * 0.8)), 0.10)
        nk = hp['neck']
        d = smin(d, sd_capsule(p, (0, 0.06, 0.26), (0, 0.10 + nk[2], -0.55), nk[0]), 0.09)
        ns = hp['nose']  # (y, z, rx, ry, rz)
        d = smin(d, sd_ellipsoid(p, (0, ns[0], ns[1]), ns[2:5]), 0.045)
        # nose bridge: soft ridge from the brows to the tip
        d = smin(d, sd_capsule(p, (0, ns[0] + 0.045, ns[1] + 0.14), (0, ns[0] + 0.015, ns[1] + 0.02), ns[2] * 0.45), 0.05)
        if hp.get('nose_tip', 0) > 0:
            # pass 3: a nose TIP (review 1.1: 'a dot nose'): a small ball at the front-low end of the nose mass,
            # 0.55 of the nose depth forward and 0.35 of its height down, so the tip turns up and catches light
            r = hp['nose_tip']
            d = smin(d, sd_ellipsoid(p, (0, ns[0] - ns[3] * 0.62, ns[1] - ns[4] * 0.35), (r * 1.15, r, r * 0.95)), 0.022)
        if hp.get('lips', 0) > 0:
            # pass 3: upper and lower lip shapes on the face front (the face ellipsoid's front y at the lip height,
            # set 0.010 in so only the front half bulges); the lower lip fuller
            mz, mw = hp['mouth']
            fa = hp['face']; lk = hp['lips']
            def fy(z):
                t = np.clip((z - fa[4]) / fa[2], -0.999, 0.999)
                return fa[3] - fa[1] * math.sqrt(1 - t * t)
            zu, zl = mz + 0.020, mz - 0.024
            d = smin(d, sd_ellipsoid(p, (0, fy(zu) + 0.010, zu), (mw * 0.44, 0.022 * lk, 0.013 * lk)), 0.014)
            d = smin(d, sd_ellipsoid(p, (0, fy(zl) + 0.010, zl), (mw * 0.38, 0.026 * lk, 0.017 * lk)), 0.016)
        if hp.get('brow_ridge', 0) > 0:
            br = hp['brow_ridge']
            d = smin(d, sd_capsule(p, (-0.2, hp['eye'][1] - 0.02, hp['eye'][2] + 0.11),
                                   (0.2, hp['eye'][1] - 0.02, hp['eye'][2] + 0.11), br), 0.06)
        if sockets:
            ex, ey, ez, er = hp['eye']
            for sx in (-1, 1):
                d = smax(d, -sd_ellipsoid(p, (sx * ex, ey - 0.25 * er, ez), (er * 0.98, er * 0.9, er * 0.86)), 0.025)
        return d
    return f


def face_y(hp, x, z):
    """Front surface y at (x, z) without sockets (ray from far in front)."""
    f = head_sdf(hp, sockets=False)
    ys = np.linspace(-0.8, 0.2, 2001)
    p = np.stack([np.full_like(ys, x), ys, np.full_like(ys, z)], 1)
    d = f(p)
    k = np.argmax(d < 0)
    return ys[k]


def surface_point(f, p_dir_from, target):
    """Project a point onto the surface along the ray from CENTER through it."""
    t = np.asarray(target, float)[None, :]
    dirs = t - CENTER
    dirs /= np.linalg.norm(dirs, axis=1)[:, None]
    return star_project(f, CENTER, dirs, tmax=1.5, steps=300)


def place_eyes(hp):
    ex, ey, ez, er = hp['eye']
    ys = face_y(hp, ex, ez)
    # eyeball front protrudes 0.32 er in front of the un-socketed face
    hp['eye'] = (ex, ys + er * 0.68 + hp.get('eye_depth', 0.0), ez, er)
    return hp


def build_head(d, coll, W):
    """W(p_local) -> world. Returns dict of objects and rig points (head-local)."""
    hp = d['head']
    hp = place_eyes(dict(hp))
    f = head_sdf(hp)
    V0, F = quad_sphere(hp.get('res', 26))
    dirs = V0.copy()
    V = star_project(f, CENTER, dirs, tmax=1.6, steps=320)
    nb = neighbours(len(V), F)
    V = relax_on_sdf(f, V, nb, iters=14, lam=0.5)
    # ---- painted skin colours (vertex colours)
    skin = hexcol(hp['skin'])
    col = np.tile(skin, (len(V), 1))
    blush = hexcol(hp.get('blush_col', '#E07A6E'))
    ck = hp['cheek']
    ex, ey, ez, er = hp['eye']
    for sx in (-1, 1):
        # pass 3 blush rule (review 1.1): #E79A8F at 35 %, a soft oval 0.18 of face width (0.13 h across) at the
        # outer eye corner, a little below it
        c = np.array([sx * (ex + er * 0.55), ey - 0.02, ez - er * 1.45])
        w = np.exp(-np.sum(((V - c) / np.array([0.068, 0.09, 0.046])) ** 2, 1)) * hp.get('blush', 0.3)
        col = col * (1 - w[:, None]) + blush * w[:, None]
    # warm shadow under the nose tip (review 1.1): skin x (0.82, 0.62, 0.58) at 40 %, a 0.045 x 0.02 oval
    nsv = hp['nose']
    c = np.array([0.0, nsv[0] - nsv[3] * 0.2, nsv[1] - nsv[4] * 1.05])
    w = np.exp(-np.sum(((V - c) / np.array([0.045, 0.05, 0.020])) ** 2, 1)) * 0.40
    col = col * (1 - w[:, None]) + (skin * np.array([0.82, 0.62, 0.58])) * w[:, None]
    ns = hp['nose']
    c = np.array([0, ns[0] - ns[3] * 0.6, ns[1]])
    w = np.exp(-np.sum(((V - c) / 0.05) ** 2, 1)) * hp.get('blush', 0.3) * 0.7
    col = col * (1 - w[:, None]) + blush * w[:, None]
    # lips: painted, soft; lower lip fuller
    mz = hp['mouth'][0]
    lip = hexcol(hp.get('lip', '#B0585C'))
    yl = face_y(hp, 0.0, mz)
    dxw = hp['mouth'][1] * 0.5
    lo = np.exp(-(((V[:, 0]) / (dxw * 0.7)) ** 4) - (((V[:, 2] - (mz - 0.016)) / 0.009) ** 2)) * (V[:, 1] < yl + 0.06)
    up = np.exp(-(((V[:, 0]) / (dxw * 0.9)) ** 4) - (((V[:, 2] - (mz + 0.010)) / 0.008) ** 2)) * (V[:, 1] < yl + 0.06)
    wl = np.clip(lo * hp.get('lip_amt', 0.55) + up * hp.get('lip_amt', 0.55) * 0.6, 0, 1)
    col = col * (1 - wl[:, None]) + lip * wl[:, None]
    # painted warm shadow round the eye sockets and under the chin
    for sx in (-1, 1):
        c = np.array([sx * ex, ey, ez])
        w = np.exp(-np.sum(((V - c) / np.array([er * 1.5, er * 1.2, er * 1.35])) ** 2, 1)) * 0.07
        col = col * (1 - w[:, None]) + (skin * np.array([0.78, 0.62, 0.62])) * w[:, None]
    under = smoothstep(0.08, -0.12, V[:, 2]) * smoothstep(-0.2, 0.0, -V[:, 1] + 0.1) * 0.22
    col = col * (1 - under[:, None]) + (skin * np.array([0.7, 0.55, 0.6])) * under[:, None]
    if hp.get('beard_shadow'):
        bs = hp['beard_shadow']
        jaw = smoothstep(mz + 0.03, mz - 0.05, V[:, 2]) * smoothstep(-0.02, -0.18, V[:, 1]) * (V[:, 2] > -0.06)
        side = smoothstep(0.34, 0.20, np.abs(V[:, 0] * 0 + np.sqrt(V[:, 0] ** 2)) + 0 * V[:, 2])
        lipzone = np.exp(-((V[:, 0] / (dxw * 1.1)) ** 2) - ((V[:, 2] - mz) / 0.02) ** 2)
        w = np.clip(jaw * side * (1 - 0.9 * lipzone), 0, 1) * bs[1]
        col = col * (1 - w[:, None]) + hexcol(bs[0]) * w[:, None]
    if hp.get('age'):
        # painted age lines: a soft crease from the nose wing to the mouth corner and a fold under each eye
        ag = hp['age']
        crease = skin * np.array([0.72, 0.55, 0.55])
        for sx in (-1, 1):
            for k in range(12):
                t = k / 11
                p = np.array([sx * (0.07 + 0.06 * t), ns[0] + 0.05 + 0.04 * t, ns[1] - 0.02 - (ns[1] - mz) * 0.9 * t])
                w = np.exp(-np.sum(((V - p) / np.array([0.012, 0.03, 0.012])) ** 2, 1)) * 0.35 * ag
                col = col * (1 - w[:, None]) + crease * w[:, None]
            for k in range(8):
                t = k / 7
                p = np.array([sx * (ex - er * 0.6 + er * 1.3 * t), ey, ez - er * 1.15 - 0.01 * math.sin(math.pi * t)])
                w = np.exp(-np.sum(((V - p) / np.array([0.012, 0.04, 0.008])) ** 2, 1)) * 0.3 * ag
                col = col * (1 - w[:, None]) + crease * w[:, None]
    if hp.get('freckles'):
        # fixed pattern: a golden-angle spiral of 26 dots over each cheek and the nose bridge
        fr = hexcol(hp['freckles'])
        pts = []
        for sx in (-1, 1):
            for k in range(26):
                a = k * 2.39996
                r = 0.012 * math.sqrt(k + 1)
                pts.append((sx * (ex * 0.85) + r * math.cos(a), ey - 0.03, ez - 0.09 + 0.8 * r * math.sin(a)))
        pts = np.array(pts)
        for p in pts:
            w = np.exp(-np.sum(((V - p) / 0.007) ** 2, 1)) * 0.35
            col = col * (1 - w[:, None]) + fr * w[:, None]
    # ---- shape keys (head): open (jaw drop below the mouth line) and smile (cheeks up)
    jaw_w = smoothstep(mz + 0.005, mz - 0.04, V[:, 2]) * smoothstep(0.12, -0.08, V[:, 1]) * smoothstep(0.34, 0.12, np.abs(V[:, 0]))
    jaw_w *= smoothstep(-0.10, 0.02, V[:, 2] + 0.15 * (-V[:, 1]))
    key_open = V.copy()
    key_open[:, 2] -= 0.065 * jaw_w
    key_open[:, 1] += 0.012 * jaw_w
    key_smile = V.copy()
    for sx in (-1, 1):
        c = np.array([sx * 0.15, ey, mz + 0.06])
        w = np.exp(-np.sum(((V - c) / np.array([0.09, 0.2, 0.07])) ** 2, 1)) * (V[:, 1] < 0)
        key_smile[:, 2] += 0.014 * w
        key_smile[:, 0] += sx * 0.006 * w
        key_smile[:, 1] -= 0.006 * w
    Vw = W(V)
    ob = mesh_object(d['name'] + '_head', Vw, F, coll, colors={'col': col})
    ob.shape_key_add(name='Basis', from_mix=False)
    for nm, K in (('open', key_open), ('smile', key_smile)):
        sk = ob.shape_key_add(name=nm, from_mix=False)
        sk.data.foreach_set('co', W(K).ravel())
        sk.value = 0.0
    out = dict(head=ob, hp=hp, f=f, V=V, F=F, f_nosock=head_sdf(hp, sockets=False))
    out['eyes'] = build_eyes(d, hp, coll, W)
    out['lids'] = build_lids(d, hp, coll, W, skin)
    out['brows'] = build_brows(d, hp, f, coll, W)
    out['mouth'] = build_mouth(d, hp, f, coll, W)
    out['ears'] = build_ears(d, hp, coll, W, col_skin=skin, blush=blush)
    return out


def sphere_about(axis, up, n_lat, n_lon, radius, center, a0=0.0, a1=math.pi):
    """Lat-long sphere section around `axis` (polar angle a0..a1). Returns verts, faces, polar angle, azimuth."""
    axis = np.asarray(axis, float); axis /= np.linalg.norm(axis)
    up = np.asarray(up, float); up = up - np.dot(up, axis) * axis; up /= np.linalg.norm(up)
    side = np.cross(axis, up)
    verts, pol, azi = [], [], []
    lats = np.linspace(a0, a1, n_lat + 1)
    lons = np.linspace(0, 2 * math.pi, n_lon, endpoint=False)
    for a in lats:
        for b in lons:
            v = math.cos(a) * axis + math.sin(a) * (math.cos(b) * up + math.sin(b) * side)
            verts.append(np.asarray(center) + radius * v)
            pol.append(a); azi.append(b)
    faces = []
    for i in range(n_lat):
        for j in range(n_lon):
            j2 = (j + 1) % n_lon
            faces.append([i * n_lon + j, i * n_lon + j2, (i + 1) * n_lon + j2, (i + 1) * n_lon + j])
    return np.array(verts), faces, np.array(pol), np.array(azi)


def build_eyes(d, hp, coll, W):
    ex, ey, ez, er = hp['eye']
    res = []
    for side, sx in (('L', 1), ('R', -1)):
        c = np.array([sx * ex, ey, ez])
        # look axis slightly outward (stylised eyes diverge 3 deg) so both irises read frontal
        axis = np.array([sx * 0.05, -1.0, 0.0])
        V, F, pol, azi = sphere_about(axis, (0, 0, 1), 24, 32, er, c, 0.0, math.pi)
        # close the poles cleanly: faces on the first ring are degenerate quads -> keep (subsurf tolerant)
        up = (V[:, 2] - c[2]) / er
        uvs = [[(pol[i] / math.pi, (up[i] + 1) * 0.5) for i in f] for f in F]
        ob = mesh_object(f"{d['name']}_eye.{side}", W(V), F, coll, uvs=uvs)
        # catchlights: same world offset for both eyes (the key is on the character's right, above)
        cl = []
        for (dx, dz, rr, nm) in ((-0.42, 0.50, 0.24, 'catch'), (0.30, -0.30, 0.10, 'catch2')):
            dirv = np.array([dx, -1.0, dz]); dirv /= np.linalg.norm(dirv)
            p = c + dirv * er * 1.01
            Vc, Fc, _, _ = sphere_about(dirv, (0, 0, 1), 4, 12, er * rr, p)
            Vc = p + (Vc - p) * np.array([1, 1, 1])
            # flatten along the view direction
            rel = Vc - p
            rel = rel - 0.75 * np.outer(rel @ dirv, dirv)
            co = mesh_object(f"{d['name']}_{nm}.{side}", W(p + rel), Fc, coll)
            cl.append(co)
        res.append(dict(ob=ob, center=c, catch=cl, side=side))
    return res


def build_lids(d, hp, coll, W, skin):
    ex, ey, ez, er = hp['eye']
    out = []
    lu = hp.get('lid_up', (35, 93))   # (tilt back deg, cap half-angle deg)
    ll = hp.get('lid_lo', (30, 82))
    for side, sx in (('L', 1), ('R', -1)):
        c = np.array([sx * ex, ey, ez])
        objs = []
        for nm, (beta, alpha), upv in (('lidU', lu, 1), ('lidL', ll, -1)):
            b = math.radians(beta)
            # outer corner droop: the cap axis leans outward a little (gives the almond shape)
            lean = math.radians(hp.get('lid_lean', 8)) * sx * (1 if upv > 0 else -1)
            axis = np.array([math.sin(lean), math.sin(b), upv * math.cos(b)])
            R = er * (1.055 if upv > 0 else 1.02)
            V, F, pol, azi = sphere_about(axis, (0, -1, 0), 10, 36, R, c, 0.0, math.radians(alpha))
            # lash line: dark band near the rim, thicker toward the outer corner (upper lid only)
            rim = math.radians(alpha) - pol
            fr = (V - c) / R
            outer = smoothstep(-0.2, 0.9, fr[:, 0] * sx)
            if upv > 0:
                band = 0.15 + 0.16 * outer
            else:
                band = 0.0 * outer - 1.0
            lash = (rim < band).astype(float)
            uvs = [[(rim[i], lash[i]) for i in f] for f in F]
            ob = mesh_object(f"{d['name']}_{nm}.{side}", W(V), F, coll, uvs=uvs, attrs={'lash': lash})
            objs.append(ob)
        out.append(dict(up=objs[0], lo=objs[1], center=c, side=side))
    return out


def build_brows(d, hp, f, coll, W):
    ex, ey, ez, er = hp['eye']
    bw = hp.get('brow', (1.0, 1.0, 0.0))  # (thickness scale, length scale, raise)
    out = []
    for side, sx in (('L', 1), ('R', -1)):
        ts = np.linspace(0, 1, 9)
        xs = sx * (ex + er * (-0.95 + 2.05 * ts) * bw[1])
        zs = ez + er * (1.30 + bw[2] + 0.20 * np.sin(np.pi * np.clip(ts * 0.85, 0, 1)) - 0.10 * ts)
        pts = np.stack([xs, np.full_like(xs, ey - 0.1), zs], 1)
        dirs = pts - CENTER
        dirs /= np.linalg.norm(dirs, axis=1)[:, None]
        S = star_project(f, CENTER, dirs, tmax=1.5, steps=300)
        nrm = sdf_grad(f, S); nrm /= np.linalg.norm(nrm, axis=1)[:, None]
        S = S + nrm * 0.012
        P, s, L = resample(S, 0.01)
        mid = nrm[len(nrm) // 2]
        th = 0.028 * bw[0]

        def prof(s):
            w = th * (1.0 - 0.55 * s ** 1.6) * smoothstep(-0.15, 0.12, s)
            w = np.maximum(w, 0.004)
            return (w, w * 0.28, w * 0.28, 2.0)
        V, F, uv, par = loft(P, prof, n=8, front0=mid, cap0='round', cap1='round')
        ob = mesh_object(f"{d['name']}_brow.{side}", W(V), F, coll)
        out.append(dict(ob=ob, pos=S[len(S) // 2], side=side))
    return out


def build_mouth(d, hp, f, coll, W):
    mz, mw = hp['mouth']
    ns, nt = 13, 7
    s = np.linspace(-1, 1, ns); t = np.linspace(-1, 1, nt)
    S, T = np.meshgrid(s, t, indexing='ij')

    def layout(width, curve, aperture, line=0.014):
        x = S * width / 2
        mid = curve * S ** 2 - curve * 0.35
        ap = aperture * np.clip(1 - S ** 2, 0, 1) ** 0.6 + line * np.clip(1 - S ** 2, 0, 1) ** 0.35
        z = mz + mid + T * ap / 2
        pts = np.stack([x.ravel(), np.zeros(x.size), z.ravel()], 1)
        dirs = np.array([0, -1.0, 0])
        # project along -y from behind the face
        out = []
        ys = np.linspace(-0.7, 0.1, 801)
        for px, _, pz in pts:
            p = np.stack([np.full_like(ys, px), ys, np.full_like(ys, pz)], 1)
            dd = f(p)
            k = np.argmax(dd < 0)
            out.append((px, ys[k] - 0.004, pz))
        return np.array(out)
    smile = hp.get('smile0', 0.010)
    base = layout(mw, smile, 0.0)
    k_smile = layout(mw * 1.18, smile + 0.018, 0.006, 0.012)
    k_open = layout(mw * 0.78, 0.004, 0.068, 0.012)
    F = []
    for i in range(ns - 1):
        for j in range(nt - 1):
            F.append([i * nt + j, (i + 1) * nt + j, (i + 1) * nt + j + 1, i * nt + j + 1])
    uvs = [[((S.ravel()[k] + 1) / 2, (T.ravel()[k] + 1) / 2) for k in q] for q in F]
    ob = mesh_object(d['name'] + '_mouth', W(base), F, coll, uvs=uvs)
    ob.shape_key_add(name='Basis', from_mix=False)
    for nm, K in (('open', k_open), ('smile', k_smile)):
        sk = ob.shape_key_add(name=nm, from_mix=False)
        sk.data.foreach_set('co', W(K).ravel())
        sk.value = 0.0
    return ob


def build_ears(d, hp, coll, W, col_skin, blush):
    es = hp.get('ears', 1.0)
    out = []
    ey = 0.06
    for side, sx in (('L', 1), ('R', -1)):
        c = np.array([sx * (hp['cran'][0] * 0.98), ey, 0.44])
        r = np.array([0.028, 0.06, 0.095]) * es

        def fe(p):
            q = p - c
            dd = sd_ellipsoid(q, (0, 0, 0), r)
            # a shallow bowl on the outer face
            dd = smax(dd, -sd_ellipsoid(q, (sx * 0.03 * es, -0.005, -0.005), r * np.array([0.9, 0.62, 0.66])), 0.012)
            return dd
        V0, F = quad_sphere(6)
        V = star_project(fe, c - np.array([sx * 0.01, 0, 0]), V0, tmax=0.2, steps=200)
        nb = neighbours(len(V), F)
        V = relax_on_sdf(fe, V, nb, iters=6, lam=0.4)
        inner = smoothstep(0.0, 0.03 * es, (V[:, 0] - c[0]) * sx)
        colv = col_skin[None, :] * (1 - 0.25 * inner[:, None]) + blush[None, :] * 0.25 * inner[:, None]
        # tilt the ear back 12 deg
        a = math.radians(12)
        rel = V - c
        rel = np.stack([rel[:, 0], rel[:, 1] * math.cos(a) - rel[:, 2] * math.sin(a), rel[:, 1] * math.sin(a) + rel[:, 2] * math.cos(a)], 1)
        ob = mesh_object(f"{d['name']}_ear.{side}", W(c + rel), F, coll, colors={'col': colv})
        out.append(ob)
    return out
