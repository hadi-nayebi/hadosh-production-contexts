"""Bodies, clothes and poses: a puppet skeleton with two-bone IK for arms and legs, clothes built as smooth
signed-distance shapes along it (a jumper or shirt with ribbed collar and cuffs, compression folds at the inner
elbow, a few folds where the top bunches at the waist; trousers or a skirt; shoes), the lhead head on the neck and
lhand hands at the wrists. Character-local frame: origin on the floor under the pelvis, facing +y, +x right, +z up.

A pose is a dict: P (pelvis position), yaw, spine (pitch fwd, roll, twist), head (pitch down, yaw, roll),
wrist{R,L} targets, hand{R,L} (finger direction, back-of-hand normal), grip{R,L}, elbow{R,L} pole directions,
ankle{R,L} targets, foot{R,L} directions, knee{R,L} poles, expr (lhead expression). Missing keys: standing relaxed."""
import math
import numpy as np
import lsdf as SD
import lhand as LH
import lhead as LHd

S_ = dict(pelvis=0.80, chest=0.32, neck=0.125, shoulder=0.165, hip=0.085, upper=0.262, fore=0.232, thigh=0.335, shin=0.355,
          ankle=0.075)


def two_bone(a, t, l1, l2, pole):
    a = np.asarray(a, float); t = np.asarray(t, float)
    d = t - a
    L = np.linalg.norm(d)
    L = min(max(L, abs(l1 - l2) + 1e-4), l1 + l2 - 1e-4)
    u = d / max(np.linalg.norm(d), 1e-9)
    p = np.asarray(pole, float) - u * (np.asarray(pole, float) @ u)
    p /= max(np.linalg.norm(p), 1e-9)
    x = (l1 * l1 - l2 * l2 + L * L) / (2 * L)
    h = math.sqrt(max(l1 * l1 - x * x, 0.0))
    e = a + u * x + p * h
    return e, a + u * L


def skeleton(ch, pose):
    s = ch.get('scale', 1.0)
    bw = ch.get('bw', 1.0)
    P = np.asarray(pose.get('P', (0.0, 0.0, S_['pelvis'] * s)), float)
    Ry = SD.rot((0, 0, 1), pose.get('yaw', 0.0))
    sp = pose.get('spine', (0.0, 0.0, 0.0))
    Rp = Ry @ SD.rot((1, 0, 0), -sp[0] * 0.35)
    Rs = Ry @ SD.rot((0, 0, 1), sp[2]) @ SD.rot((1, 0, 0), -sp[0]) @ SD.rot((0, 1, 0), sp[1])
    C = P + Rs @ np.array([0.0, 0.0, S_['chest'] * s])
    Nb = C + Rs @ np.array([0.0, -0.01, S_['neck'] * s])
    sh = {k: Nb + Rs @ np.array([sg * S_['shoulder'] * s * bw, -0.012, -0.045 * s]) for k, sg in (('R', 1), ('L', -1))}
    hp = {k: P + Rp @ np.array([sg * S_['hip'] * s * bw, 0.0, -0.06 * s]) for k, sg in (('R', 1), ('L', -1))}
    hd = pose.get('head', (0.0, 0.0, 0.0))
    Rh = Rs @ SD.rot((0, 0, 1), hd[1]) @ SD.rot((1, 0, 0), -hd[0]) @ SD.rot((0, 1, 0), hd[2])
    head_pivot = Nb + Rs @ np.array([0.0, 0.006, 0.032 * s])
    sk = dict(P=P, C=C, Nb=Nb, Rp=Rp, Rs=Rs, Rh=Rh, head_pivot=head_pivot, sh=sh, hp=hp, s=s)
    # arms
    sk['el'], sk['wr'], sk['hand'] = {}, {}, {}
    for k, sg in (('R', 1), ('L', -1)):
        wt = pose.get('wrist', {}).get(k)
        if wt is None:
            wt = sh[k] + Ry @ np.array([sg * 0.06 * s, 0.03 * s, -0.47 * s])
        pole = pose.get('elbow', {}).get(k, Ry @ np.array([sg * 0.3, -1.0, -0.2]))
        e, w = two_bone(sh[k], wt, S_['upper'] * s, S_['fore'] * s, pole)
        sk['el'][k], sk['wr'][k] = e, w
        hf = pose.get('hand', {}).get(k)
        if hf is None:
            fwd = w - e; fwd /= np.linalg.norm(fwd)
            back = Ry @ np.array([sg * 1.0, 0.0, 0.0])
        else:
            fwd, back = hf
        sk['hand'][k] = LH.frame(w, fwd, back)
    # legs
    sk['kn'], sk['an'] = {}, {}
    for k, sg in (('R', 1), ('L', -1)):
        at = pose.get('ankle', {}).get(k)
        if at is None:
            at = np.array([hp[k][0] + sg * 0.012, hp[k][1] + 0.0, S_['ankle'] * s])
        pole = pose.get('knee', {}).get(k, Ry @ np.array([0.0, 1.0, 0.0]))
        kn, an = two_bone(hp[k], at, S_['thigh'] * s, S_['shin'] * s, pole)
        sk['kn'][k], sk['an'][k] = kn, an
    sk['foot'] = {k: np.asarray(pose.get('foot', {}).get(k, Ry @ np.array([0.0, 1.0, 0.0])), float) for k in ('R', 'L')}
    return sk


def _fold_bands(X, Y, Z, a, b, inner_dir, t0, t1, n, amp):
    """compression folds: bands across a limb segment between t0..t1 of its length, stronger on the inner side"""
    t, (dx, dy, dz) = SD.capsule_t(X, Y, Z, a, b)
    rl = np.sqrt(dx * dx + dy * dy + dz * dz) + 1e-9
    side = np.clip((dx * inner_dir[0] + dy * inner_dir[1] + dz * inner_dir[2]) / rl, 0.0, 1.0)
    w = np.clip((t - t0) / 0.08, 0, 1) * np.clip((t1 - t) / 0.08, 0, 1)
    wave = np.sin((t - t0) / max(t1 - t0, 1e-6) * math.pi * n) ** 2
    return amp * w * side * wave


def top_sdf(G, ch, sk):
    X, Y, Z = G.X, G.Y, G.Z
    s = sk['s']; bw = ch.get('bw', 1.0); bd = ch.get('bd', 1.0)
    Rs, Rp, P, C = sk['Rs'], sk['Rp'], sk['P'], sk['C']
    top = ch.get('top', 'jumper')
    d = SD.ellipsoid(X, Y, Z, C + Rs @ np.array([0.0, 0.012, 0.020 * s]), (0.142 * s * bw, 0.102 * s * bd, 0.150 * s), Rs)
    # the shoulder line: a low slope from the neck to the shoulders (trapezius), never a pad
    d = SD.smin(d, SD.ellipsoid(X, Y, Z, sk['Nb'] + Rs @ np.array([0.0, -0.016, -0.062 * s]), (0.150 * s * bw, 0.066 * s, 0.040 * s), Rs), 0.045)
    W = (P + C) / 2
    d = SD.smin(d, SD.ellipsoid(X, Y, Z, W, (0.128 * s * bw * ch.get('belly_w', 1.0), 0.098 * s * bd * ch.get('belly', 1.0), 0.125 * s), Rp), 0.06)
    d = SD.smin(d, SD.ellipsoid(X, Y, Z, P + Rp @ np.array([0.0, 0.0, 0.035 * s]), (0.150 * s * bw, 0.106 * s * bd, 0.10 * s), Rp), 0.05)
    for k in ('R', 'L'):
        # v2: the deltoid sits lower and smaller (v1 0.049 m at -14 mm read as puffed sleeves from the front)
        d = SD.smin(d, SD.sphere(X, Y, Z, sk['sh'][k] + Rs @ np.array([0.0, 0.0, -0.030 * s]), 0.043 * s * ch.get('arm', 1.0)), 0.05)
    # hem: the top ends a little below the pelvis centre (a soft rounded edge)
    hem = SD.plane(X, Y, Z, P + Rp @ np.array([0.0, 0.0, -0.075 * s * ch.get('hem', 1.0)]), Rp @ np.array([0.0, 0.0, 1.0]))
    d = SD.smax(d, -hem, 0.014)
    # bunching folds above the hem (three shallow horizontal ridges)
    zl = (X - P[0]) * Rp[0, 2] + (Y - P[1]) * Rp[1, 2] + (Z - P[2]) * Rp[2, 2]
    d = d - 0.0012 * np.sin((zl + 0.07 * s) / (0.030 * s) * math.pi) ** 2 * np.clip(1 - np.abs(zl + 0.02 * s) / (0.05 * s), 0, 1)
    # sleeves
    for k, sg in (('R', 1), ('L', -1)):
        sh, el, wr = sk['sh'][k], sk['el'][k], sk['wr'][k]
        cuff = wr + (el - wr) / np.linalg.norm(el - wr) * 0.018 * s
        ar = ch.get('arm', 1.0)
        up = SD.capsule(X, Y, Z, sh + Rs @ np.array([0.0, 0.0, -0.030 * s]), el, 0.045 * s * ar, 0.042 * s * ar)
        lo = SD.capsule(X, Y, Z, el, cuff, 0.046 * s * ar, 0.040 * s * ar)
        a = sh - el; b = cuff - el
        inner = a / np.linalg.norm(a) + b / np.linalg.norm(b)
        if np.linalg.norm(inner) > 1e-3:
            inner = inner / np.linalg.norm(inner)
            up = up - _fold_bands(X, Y, Z, sh, el, inner, 0.55, 1.0, 3, 0.0045 * s)
            lo = lo - _fold_bands(X, Y, Z, el, cuff, inner, 0.0, 0.45, 3, 0.0040 * s)
        d = SD.smin(d, SD.smin(up, lo, 0.022), 0.03)
        # ribbed cuff (or a rolled sleeve for shirts)
        ax = (el - wr) / np.linalg.norm(el - wr)
        Rc = _frame_z(ax)
        d = SD.smin(d, SD.torus(X, Y, Z, cuff - ax * 0.004, 0.036 * s * ar, 0.0085 * s, Rc), 0.006)
    # collar
    Rcol = Rs @ SD.rot((1, 0, 0), -12)
    if top in ('shirt', 'blouse'):
        # a shirt collar: two soft wings
        for sg in (1, -1):
            d = SD.smin(d, SD.ellipsoid(X, Y, Z, sk['Nb'] + Rs @ np.array([sg * 0.040 * s, 0.030 * s, 0.004]), (0.034 * s, 0.012 * s, 0.026 * s),
                                        Rs @ SD.rot((0, 1, 0), sg * 30) @ SD.rot((1, 0, 0), 25)), 0.008)
    elif top == 'hoodie':
        d = SD.smin(d, SD.torus(X, Y, Z, sk['Nb'] + Rs @ np.array([0.0, -0.025 * s, 0.000]), 0.075 * s, 0.026 * s, Rcol), 0.02)
    else:
        d = SD.smin(d, SD.torus(X, Y, Z, sk['Nb'] + Rs @ np.array([0.0, 0.004, 0.0]), 0.058 * s, 0.0115 * s, Rcol), 0.008)
    return d


def _frame_z(z):
    z = np.asarray(z, float); z /= np.linalg.norm(z)
    x = np.cross((0.0, 0.0, 1.0) if abs(z[2]) < 0.9 else (1.0, 0.0, 0.0), z); x /= np.linalg.norm(x)
    y = np.cross(z, x)
    return np.stack([x, y, z], axis=1)


def bottom_sdf(G, ch, sk):
    X, Y, Z = G.X, G.Y, G.Z
    s = sk['s']; bw = ch.get('bw', 1.0)
    P, Rp = sk['P'], sk['Rp']
    d = SD.ellipsoid(X, Y, Z, P + Rp @ np.array([0.0, -0.004, 0.0]), (0.152 * s * bw, 0.104 * s, 0.112 * s), Rp)
    if ch.get('bottom', 'trousers') == 'skirt':
        kn = (sk['kn']['R'] + sk['kn']['L']) / 2
        top_c = P + Rp @ np.array([0.0, 0.0, 0.05 * s])
        bot_c = kn + (kn - top_c) * 0.04
        # a soft A-line: round cone, flattened front to back
        ax = bot_c - top_c
        Rk = _frame_z(ax)
        lx = (X - top_c[0]) * Rk[0, 0] + (Y - top_c[1]) * Rk[1, 0] + (Z - top_c[2]) * Rk[2, 0]
        ly = (X - top_c[0]) * Rk[0, 1] + (Y - top_c[1]) * Rk[1, 1] + (Z - top_c[2]) * Rk[2, 1]
        lz = (X - top_c[0]) * Rk[0, 2] + (Y - top_c[1]) * Rk[1, 2] + (Z - top_c[2]) * Rk[2, 2]
        Lz = np.linalg.norm(ax)
        sk_ = SD.capsule(lx, ly * 1.25, lz, (0, 0, 0), (0, 0, Lz), 0.150 * s * bw, 0.205 * s * bw) * 0.85
        sk_ = SD.smax(sk_, lz - Lz, 0.012)
        sk_ = SD.smax(sk_, -lz, 0.012)     # v2: cut at the waistband (v1's round top cap rose to the chest: a bib)
        # skirt folds (soft vertical flutes at the hem)
        az = np.arctan2(ly, lx)
        sk_ = sk_ - 0.004 * np.clip(lz / Lz, 0, 1) ** 2 * np.sin(az * 7.0)
        d = SD.smin(d, sk_, 0.03)
        for k in ('R', 'L'):
            d = SD.smin(d, SD.capsule(X, Y, Z, sk['hp'][k], sk['kn'][k], 0.072 * s, 0.060 * s), 0.02)
        d = SD.smax(d, SD.plane(X, Y, Z, bot_c, ax), 0.01)
        return d
    for k in ('R', 'L'):
        hp, kn, an = sk['hp'][k], sk['kn'][k], sk['an'][k]
        hemc = an + (kn - an) / np.linalg.norm(kn - an) * 0.03 * s
        th = SD.capsule(X, Y, Z, hp, kn, 0.076 * s * bw, 0.058 * s)
        sh = SD.capsule(X, Y, Z, kn, hemc, 0.057 * s, 0.049 * s)
        a = hp - kn; b = hemc - kn
        inner = a / np.linalg.norm(a) + b / np.linalg.norm(b)
        if np.linalg.norm(inner) > 1e-3:
            inner /= np.linalg.norm(inner)
            th = th - _fold_bands(X, Y, Z, hp, kn, inner, 0.6, 1.0, 2, 0.004 * s)
            sh = sh - _fold_bands(X, Y, Z, kn, hemc, inner, 0.0, 0.4, 2, 0.004 * s)
        d = SD.smin(d, SD.smin(th, sh, 0.02), 0.03)
    return d


def legs_skin_sdf(G, ch, sk):
    X, Y, Z = G.X, G.Y, G.Z
    s = sk['s']
    d = None
    for k in ('R', 'L'):
        e = SD.capsule(X, Y, Z, sk['kn'][k], sk['an'][k], 0.045 * s, 0.033 * s)
        d = e if d is None else np.minimum(d, e)
    return d


def shoes_sdf(G, ch, sk):
    X, Y, Z = G.X, G.Y, G.Z
    s = sk['s']
    d = None
    for k in ('R', 'L'):
        an = sk['an'][k]
        f = sk['foot'][k].copy(); f[2] = 0.0; f /= np.linalg.norm(f)
        up = np.array([0.0, 0.0, 1.0]); x = np.cross(f, up)
        R = np.stack([x, f, up], axis=1)
        c = an + f * 0.055 * s + up * (-0.035 * s)
        e = SD.rbox(X, Y, Z, c, (0.046 * s, 0.118 * s, 0.040 * s), 0.032 * s, R)
        e = SD.smin(e, SD.sphere(X, Y, Z, an + up * (-0.01 * s), 0.044 * s), 0.02)
        d = e if d is None else np.minimum(d, e)
    return d


def _bbox(pts, pad):
    pts = np.asarray(pts)
    return pts.min(0) - pad, pts.max(0) + pad


def build(ch, pose, vox=0.004, hand_vox=0.0012, head_vox=0.0018):
    """parts (name, V, T, albedo, kind) in character-local coordinates, and the skeleton"""
    import lshade as SH
    sk = skeleton(ch, pose)
    s = sk['s']
    out = []
    tops = [sk['C'], sk['Nb'], sk['P']] + list(sk['sh'].values()) + list(sk['el'].values()) + list(sk['wr'].values())
    lo, hi = _bbox(tops, 0.20 * s)
    G = SD.Grid(lo, hi, vox)
    V, T = SD.mesh_from(G, top_sdf(G, ch, sk))
    out.append(('top', V, T, np.broadcast_to(SH.lin3(ch['top_col']), (len(V), 3)).copy(), 'cloth'))
    bots = [sk['P']] + list(sk['hp'].values()) + list(sk['kn'].values()) + list(sk['an'].values())
    lo, hi = _bbox(bots, 0.24 * s)
    G = SD.Grid(lo, hi, vox)
    V, T = SD.mesh_from(G, bottom_sdf(G, ch, sk))
    out.append(('bottom', V, T, np.broadcast_to(SH.lin3(ch['bottom_col']), (len(V), 3)).copy(), 'cloth'))
    if ch.get('bottom') == 'skirt':
        lo, hi = _bbox(list(sk['kn'].values()) + list(sk['an'].values()), 0.06 * s)
        G = SD.Grid(lo, hi, vox)
        V, T = SD.mesh_from(G, legs_skin_sdf(G, ch, sk))
        out.append(('legs', V, T, np.broadcast_to(SH.lin3(ch.get('legs_col', ch['head']['skin'])), (len(V), 3)).copy(),
                    'skin' if 'legs_col' not in ch else 'cloth'))
    lo, hi = _bbox(list(sk['an'].values()), 0.20 * s)
    G = SD.Grid(lo, hi, vox)
    V, T = SD.mesh_from(G, shoes_sdf(G, ch, sk))
    out.append(('shoes', V, T, np.broadcast_to(SH.lin3(ch.get('shoe_col', '#4A3430')), (len(V), 3)).copy(), 'cloth'))
    # hands
    skin = SH.lin3(ch['head']['skin'])
    for k in ('R', 'L'):
        grip = pose.get('grip', {}).get(k, 'relaxed')
        Vh, Th = LH.hand_mesh(grip, k, scale=s * ch.get('hand', 1.0), vox=hand_vox)
        o, R = sk['hand'][k]
        Vh = Vh @ R.T + o
        out.append(('hand_' + k, Vh, Th, np.broadcast_to(skin, (len(Vh), 3)).copy(), 'skin'))
    # head
    hs = ch.get('head_scale', 1.0) * 1.12 * (0.92 + 0.08 * s)       # the look's large head (about 5 heads tall)
    for (n, Vh, Th, a, kd) in LHd.head_parts(ch['head'], pose.get('expr', {}), vox=head_vox, catch_dir=pose.get('catch', (-0.4, 0.3, 0.6))):
        Vw = ((Vh - LHd.NECK_PIVOT) * hs) @ sk['Rh'].T + sk['head_pivot']
        out.append(('head_' + n, Vw, Th, a, kd))
    return out, sk
