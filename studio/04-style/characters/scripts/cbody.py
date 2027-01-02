"""Skeleton, garments (lofted quad shells with modelled folds, hems and collars), five-finger hands, shoes.
World: feet on z=0, character faces -Y, character's left is +X. Left-side parts are built and mirrored."""
import math
import numpy as np
from ccore import (loft, resample, mesh_object, mirror_geo, merge_geo, smoothstep, hexcol,
                   sd_ellipsoid, sd_roundbox, sd_capsule, smin, quad_sphere, neighbours, star_project, relax_on_sdf)


def nrm(v):
    v = np.asarray(v, float)
    return v / np.linalg.norm(v)


def skeleton(d):
    H = d['H']; h = H / d['hr']; B = H - h
    b = d['build']
    cz = H - h
    st = b.get('stoop', 0.0)
    J = {}
    J['h'] = h; J['B'] = B
    J['pelvis'] = np.array([0, 0.005 * B, cz - 0.39 * B])
    J['waist'] = np.array([0, 0.0, cz - 0.30 * B])
    J['chest'] = np.array([0, -0.010 * st * B, cz - 0.167 * B])
    J['neck_base'] = np.array([0, (0.02 - 0.03 * st) * B, cz - 0.071 * B])
    # the head sinks 0.10 h into the collar line (short stylised neck; the figure's real height is H - 0.1 h)
    # pass 3: sinks 0.21 h (was 0.10 h): the visible neck falls from ~0.45 h to ~0.25 h (review 1.1)
    J['neck_top'] = np.array([0, 0.05 * h - 0.055 * st * B, H - h + 0.2 * h - 0.21 * h - 0.01 * st * B])
    J['cz'] = cz
    J['head_top'] = J['neck_top'] + np.array([0, 0, 0.8 * h])
    sw = b['sw'] * B
    for side, sx in (('L', 1), ('R', -1)):
        sh = np.array([sx * sw, 0.012 * B - 0.02 * st * B, cz - 0.106 * B - 0.004 * st * B])
        a = math.radians(b.get('arm_angle', 54))
        up_len = 0.233 * B * b.get('armf', 1.0)
        fo_len = 0.200 * B * b.get('armf', 1.0) * b.get('foref', 1.0)   # pass 3: 'foref' shortens the forearm alone
        d1 = nrm([sx * math.cos(a), 0.0, -math.sin(a)])
        el = sh + d1 * up_len + np.array([0, 0.03 * B, 0])
        el = sh + nrm(el - sh) * up_len
        d2 = nrm(d1 + np.array([0, -0.22, 0]))
        wr = el + d2 * fo_len
        J['clav_root.' + side] = np.array([sx * 0.022 * B, 0.0, cz - 0.082 * B])
        J['shoulder.' + side] = sh
        J['elbow.' + side] = el
        J['wrist.' + side] = wr
        hw = b.get('hipw', 0.055) * B
        hip = np.array([sx * hw, 0.0, cz - 0.42 * B])
        kn = np.array([sx * hw * 0.92, -0.012 * B, hip[2] * 0.53])
        an_z = 0.046 * H
        an = np.array([sx * hw * 0.86, 0.012 * B, an_z])
        fl = 0.15 * H * b.get('footf', 1.0)
        J['hip.' + side] = hip
        J['knee.' + side] = kn
        J['ankle.' + side] = an
        J['ball.' + side] = np.array([an[0] + sx * 0.004, an[1] - 0.55 * fl, 0.016 * H])
        J['toe.' + side] = np.array([an[0] + sx * 0.006, an[1] - 0.80 * fl, 0.016 * H])
        J['heel.' + side] = np.array([an[0], an[1] + 0.22 * fl, 0.02 * H])
        J['footlen'] = fl
        # hand frame: X along the hand (continues the forearm), Z = back of the hand (out and up), Y = Z x X
        X = d2
        Z0 = np.array([sx * 1.0, 0.0, 0.0]) * 0.0 + np.array([sx * math.sin(a), -0.35, math.cos(a)])
        Z = nrm(Z0 - np.dot(Z0, X) * X)
        Y = np.cross(Z, X)
        J['handM.' + side] = np.stack([X, Y, Z], 1)   # columns
        J['handL'] = 0.135 * B * b.get('handf', 1.0)
    return J

# ---------------------------------------------------------------- folds


def fold_fn(specs):
    """specs: list of dicts: s (centre along), ws (half width along), th (centre angle), wt (angular half width),
    amp (metres, + out / - in), k (number of ridges across the band), axis ('around' ridges run around the tube, i.e.
    horizontal wrinkles; 'along' ridges run along the tube, i.e. vertical drape)."""
    def disp(S, TH):
        out = np.zeros_like(S)
        for sp in specs:
            ds = (S - sp['s']) / sp['ws']
            dth = np.angle(np.exp(1j * (TH - sp.get('th', 0.0))))
            wt = sp.get('wt', math.pi)
            env = np.exp(-ds ** 2 * 2.0) * np.exp(-(dth / wt) ** 2 * 2.0)
            if sp.get('axis', 'around') == 'around':
                ridge = np.cos(ds * math.pi * sp.get('k', 2) + sp.get('ph', 0.0))
            elif sp['axis'] == 'along':
                ridge = np.cos(dth * sp.get('k', 3) + sp.get('ph', 0.0))
            else:
                ridge = 1.0
            out += sp['amp'] * env * ridge
        return out
    return disp


def hem_disp(s0, s1, amp, pos='end'):
    """A rolled band between s0 and s1 (knit rib band): slight bulge and a rolled lip at the end."""
    def disp(S, TH):
        band = smoothstep(s0 - 0.01, s0 + 0.01, S) * (1 - smoothstep(s1 - 0.005, s1 + 0.005, S)) if pos == 'end' else \
            (1 - smoothstep(s1 - 0.01, s1 + 0.01, S)) * smoothstep(s0 - 0.005, s0 + 0.005, S)
        lip_c = s1 - 0.012 if pos == 'end' else s0 + 0.012
        lip = np.exp(-((S - lip_c) / 0.012) ** 2)
        return amp * (0.35 * band + lip)
    return disp


def sum_disp(*fs):
    fs = [f for f in fs if f is not None]

    def disp(S, TH):
        out = np.zeros_like(S)
        for f in fs:
            out = out + f(S, TH)
        return out
    return disp


def prof_table(tab, key_len):
    """tab rows (s, rx, ryf, ryb, expo); interpolated by s in [0,1]."""
    tab = np.array(tab, float)

    def prof(s):
        return tuple(np.interp(s, tab[:, 0], tab[:, k]) for k in range(1, 5))
    return prof

# ---------------------------------------------------------------- torso garment


def torso_path(J, d, zb_top, zb_bot, spacing):
    B = J['B']; cz = J['cz']
    key = [J['pelvis'], J['waist'], J['chest'], J['neck_base']]
    zs = np.array([p[2] for p in key]); ys = np.array([p[1] for p in key])
    z = np.linspace(cz - zb_bot * B, cz - zb_top * B, 200)
    y = np.interp(z, zs, ys)
    P = np.stack([np.zeros_like(z), y, z], 1)
    P, s, L = resample(P, spacing)
    return P


def build_top(d, J, coll):
    """Upper garment: torso shell + both sleeves, with the kind's details. Returns list of (object, weight_group_spec)."""
    B = J['B']; cz = J['cz']
    b = d['build']; top = d['top']
    kind = top['kind']
    tab = [list(r) for r in b['torso']]  # rows: (zb, rx, ryf, ryb, expo), zb from the neck down (B units)
    hem_zb = top.get('hem', b['torso'][-1][0])
    # convert to path parameter: path runs bottom (hem) -> top (collar)
    zb_top = tab[0][0]; zb_bot = hem_zb
    P = torso_path(J, d, zb_top, zb_bot, 0.010)
    L = np.linalg.norm(np.diff(P, axis=0), axis=1).sum()
    rows = []
    for (zb, rx, ryf, ryb, ex) in tab:
        if zb > zb_bot + 1e-6:
            continue
        s = (zb_bot - zb) / (zb_bot - zb_top)
        rows.append((s, rx * B, ryf * B, ryb * B, ex))
    # extend the last row to the hem if the garment is longer than the table
    rows.append((0.0, tab[-1][1] * B, tab[-1][2] * B, tab[-1][3] * B, tab[-1][4]))
    rows = sorted(rows)
    prof = prof_table(rows, L)
    folds = []
    # blousing above the hem band and drape folds (knit and hoodie blouse, shirts hang straight)
    band = top.get('band', 0.035 if kind in ('jumper', 'hoodie', 'cardigan') else 0.0)
    sb = band * B / L
    disp_list = []
    if band > 0:
        disp_list.append(hem_disp(0.0, sb, 0.006, pos='start'))
        folds += [dict(s=sb + 0.05, ws=0.05, th=math.radians(a), wt=0.5, amp=0.004, k=3, axis='along', ph=a * 0.1)
                  for a in (-60, -120, 60, 120, -90)]
    else:
        disp_list.append(hem_disp(0.0, 0.02, 0.002, pos='start'))
    # side drape under the arms and a horizontal crease at the waist front
    folds += [dict(s=0.62, ws=0.08, th=0.0, wt=0.35, amp=0.003, k=2, axis='around'),
              dict(s=0.62, ws=0.08, th=math.pi, wt=0.35, amp=0.003, k=2, axis='around'),
              dict(s=0.40, ws=0.10, th=math.pi / 2, wt=0.6, amp=0.0025, k=2, axis='around', ph=0.6)]
    disp = sum_disp(fold_fn(folds), *disp_list)
    n = 40
    V, F, UV, par = loft(P, prof, n=n, front0=(0, -1, 0), disp=disp, cap1='flat')
    # masks for materials: band (rib), under (the under-layer seen in a V neck), placket
    s_par = par[:, 0]; th = par[:, 1]
    rib = (s_par < sb + 0.004).astype(float) if band > 0 else np.zeros(len(V))
    under = np.zeros(len(V))
    if kind == 'cardigan':
        # a V opening at the front: the under-layer shows (shirt colour); a button band borders it
        vfront = np.abs(np.angle(np.exp(1j * (th - math.pi / 2))))
        vdepth = top.get('vdepth', 0.55)
        edge = 0.05 + 0.62 * np.clip((s_par - vdepth) / (1 - vdepth), 0, 1) ** 0.9
        # signed distances for a crisp V drawn in the shader (attributes interpolate smoothly under subdivision)
        vsd = np.minimum(edge - vfront, (s_par - vdepth) * 3.0)
        under = smoothstep(-0.02, 0.02, vsd)
        # recess the V slightly and raise a band along its edge and down the front centre
        k_edge = np.exp(-((vfront - edge - 0.05) / 0.045) ** 2) * smoothstep(vdepth - 0.04, vdepth, s_par)
        k_front = np.exp(-((vfront - 0.05) / 0.045) ** 2) * (1 - smoothstep(vdepth - 0.04, vdepth, s_par))
        rad = (V - P[np.clip((np.arange(len(V)) // n), 0, len(P) - 1)])
        rad[:, 2] = 0
        rn = rad / np.maximum(np.linalg.norm(rad, axis=1), 1e-6)[:, None]
        V = V + rn * (0.004 * (k_edge + k_front) - 0.004 * under)[:, None]
        rib = np.maximum(rib, np.clip(k_edge + k_front, 0, 1))
    placket = np.zeros(len(V))
    if kind == 'shirt':
        vfront = np.abs(np.angle(np.exp(1j * (th - math.pi / 2))))
        placket = (vfront < 0.06).astype(float)
        rad = V - P[np.clip(np.arange(len(V)) // n, 0, len(P) - 1)]; rad[:, 2] = 0
        rn = rad / np.maximum(np.linalg.norm(rad, axis=1), 1e-6)[:, None]
        V = V + rn * (0.0025 * placket)[:, None]
    if kind != 'cardigan':
        vsd = np.full(len(V), -1.0)
    torso = mesh_object(d['name'] + '_top', V, F, coll, uvs=UV,
                        attrs={'rib': rib, 'under': under, 'placket': placket, 'vsd': vsd + 10.0})
    parts = [(torso, 'torso')]
    # ---- sleeves
    sl = top.get('sleeve', 'long')
    sv, sf, su, sattr = [], [], [], []
    geo_L = build_sleeve(d, J, 'L', kind, sl)
    V1, F1, U1, R1 = geo_L
    V2, F2, U2 = mirror_geo(V1, F1, U1)
    Vs, Fs, Us = merge_geo([(V1, F1, U1), (V2, F2, U2)])
    Rs = np.concatenate([R1, R1])
    sleeves = mesh_object(d['name'] + '_sleeves', Vs, Fs, coll, uvs=Us, attrs={'rib': Rs, 'under': np.zeros(len(Vs)), 'placket': np.zeros(len(Vs))})
    parts.append((sleeves, 'sleeves'))
    # ---- collar / neck details
    parts += build_neckwear(d, J, coll, kind)
    if kind == 'hoodie':
        parts += build_hoodie_extras(d, J, coll)
    if kind in ('cardigan', 'shirt'):
        parts.append((build_buttons(d, J, coll, kind), 'torso'))
    return parts


def build_sleeve(d, J, side, kind, sl):
    B = J['B']; b = d['build']
    sh, el, wr = J['shoulder.' + side], J['elbow.' + side], J['wrist.' + side]
    ar = b['arm']  # (upper, elbow, fore, wrist) radii in B
    d1 = nrm(el - sh)
    start = sh - d1 * 0.010 * B
    if sl == 'rolled':
        end = el + nrm(wr - el) * 0.045 * B
    else:
        end = wr + nrm(wr - el) * 0.012 * B
    pts = [start, sh, (sh + el) / 2, el, (el + wr) / 2, wr] if sl != 'rolled' else [start, sh, (sh + el) / 2, el]
    if sl == 'rolled':
        pts.append(end)
    else:
        pts[-1] = end
    P, s, L = resample(np.array(pts), 0.008)
    # s of the elbow along the path
    Ls = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))])
    s_el = np.linalg.norm(el - start) / Ls[-1]
    loose = 1.0 if kind != 'shirt' else 1.05
    if sl == 'rolled':
        rows = [(0.0, ar[0] * 0.55, ar[0] * 0.55, ar[0] * 0.55, 2), (0.1, ar[0] * 0.8, ar[0] * 0.8, ar[0] * 0.8, 2.2), (0.2, ar[0], ar[0] * 0.95, ar[0] * 0.95, 2.2),
                (0.55, ar[0] * 0.92, ar[0] * 0.9, ar[0] * 0.9, 2), (0.86, ar[1] * 1.02, ar[1], ar[1], 2),
                (0.93, ar[1] * 1.35, ar[1] * 1.3, ar[1] * 1.3, 2), (1.0, ar[1] * 1.22, ar[1] * 1.2, ar[1] * 1.2, 2)]
    else:
        rows = [(0.0, ar[0] * 0.5, ar[0] * 0.5, ar[0] * 0.5, 2), (0.08, ar[0] * 0.68, ar[0] * 0.7, ar[0] * 0.7, 2.2),
                (0.2, ar[0] * 0.97, ar[0] * 0.93, ar[0] * 0.93, 2.2), (0.3, ar[0] * 0.93, ar[0] * 0.9, ar[0] * 0.9, 2), (s_el, ar[1], ar[1] * 0.98, ar[1] * 0.98, 2),
                (s_el + 0.2, ar[2], ar[2], ar[2], 2), (0.88, ar[3] * 1.05, ar[3], ar[3], 2), (0.93, ar[3] * 0.82, ar[3] * 0.78, ar[3] * 0.78, 2), (1.0, ar[3] * 0.74, ar[3] * 0.68, ar[3] * 0.68, 2)]
    rows = [(r[0], r[1] * B * loose, r[2] * B * loose, r[3] * B * loose, r[4]) for r in rows]
    prof = prof_table(rows, L)
    # folds: inner-elbow wedge folds, a few soft rings on the forearm (knit bunching above the cuff)
    folds = [dict(s=s_el, ws=0.06, th=math.pi / 2 + 0.3, wt=0.7, amp=0.004, k=3, axis='around'),
             dict(s=s_el - 0.08, ws=0.05, th=-math.pi / 2, wt=0.5, amp=0.0025, k=2, axis='around', ph=1.0)]
    band = 0.0
    if sl != 'rolled':
        if kind in ('jumper', 'cardigan', 'hoodie'):
            folds += [dict(s=0.86, ws=0.05, th=0.0, wt=math.pi, amp=0.003, k=3, axis='around', ph=0.4)]
            band = 0.028 * B / L
        else:
            band = 0.02 * B / L
    disp = sum_disp(fold_fn(folds), hem_disp(1 - band, 1.0, 0.004 if band > 0 else 0.0) if band > 0 else None)
    # front of the arm: world front
    V, F, UV, par = loft(P, prof, n=16, front0=(0, -1, 0), disp=disp, cap0='round', cap1='flat' if sl != 'rolled' else None)
    rib = (par[:, 0] > 1 - band - 0.003).astype(float) if band > 0 else np.zeros(len(V))
    if sl == 'rolled':
        rib = (par[:, 0] > 0.88).astype(float) * 0.0
    return V, F, UV, rib


def build_neckwear(d, J, coll, kind):
    """Knit collars are part of the torso table; here: rolled crew-neck ring, shirt collars, the under-collar."""
    B = J['B']; h = J['h']
    top = d['top']
    nb = J['neck_base']
    out = []
    if kind in ('jumper', 'hoodie') or top.get('collar_ring'):
        # rolled rib ring at the neckline
        r0 = top.get('neck_r', 0.046) * B
        ang = np.linspace(0, 2 * math.pi, 41)[:-1]
        front_drop = top.get('neck_drop', 0.010) * B
        ring = np.stack([r0 * 1.08 * np.cos(ang), nb[1] + r0 * np.sin(ang) * -1.0,
                         nb[2] + 0.010 * B - front_drop * np.clip(np.sin(ang), 0, 1) ** 2], 1)
        ring = np.vstack([ring, ring[:1]])
        P, s, L = resample(ring, 0.006)
        t = 0.010 * B
        Vc, Fc, Uc, par = loft(P[:-1], lambda s: (t, t * 0.8, t * 0.8, 2.0), n=8, front0=(0, 0, 1), cap0='round', cap1='round')
        ob = mesh_object(d['name'] + '_collar', Vc, Fc, coll, uvs=Uc, attrs={'rib': np.ones(len(Vc)), 'under': np.zeros(len(Vc)), 'placket': np.zeros(len(Vc))})
        ob['part'] = 'top'
        out.append((ob, 'neck'))
    if kind == 'shirt' or top.get('under_collar'):
        out.append((build_shirt_collar(d, J, coll, kind != 'shirt'), 'neck'))
    return out


def build_shirt_collar(d, J, coll, under):
    B = J['B']
    nb = J['neck_base']
    r0 = d['top'].get('neck_r', 0.046) * B * (1.05 if under else 1.16)
    phi = np.linspace(math.radians(-70), math.radians(250), 41)  # around the neck, front gap at -90 deg
    rows = 6
    V, F, UV = [], [], []
    for k in range(rows):
        t = k / (rows - 1)
        for j, a in enumerate(phi):
            frontness = np.clip(-np.sin(a), 0, 1)   # 1 at the front (-y)
            rr = r0 + t * (0.036 + 0.024 * frontness) * B * (0.75 if under else 1.0)
            z = nb[2] + 0.020 * B - t * (0.016 + 0.03 * frontness ** 3) * B * (0.45 if under else 1.0)
            # collar points: ends at the front drop further and spread
            end = np.exp(-((a - phi[0]) / 0.18) ** 2) + np.exp(-((a - phi[-1]) / 0.18) ** 2)
            z -= t * end * 0.03 * B * (0.25 if under else 1.0)
            V.append((rr * math.cos(a), nb[1] + rr * math.sin(a), z))
            UV.append((j / (len(phi) - 1), t))
    nj = len(phi)
    for k in range(rows - 1):
        for j in range(nj - 1):
            F.append([k * nj + j, k * nj + j + 1, (k + 1) * nj + j + 1, (k + 1) * nj + j])
    uvs = [[UV[i] for i in f] for f in F]
    ob = mesh_object(d['name'] + '_shirtcollar', np.array(V), F, coll, uvs=uvs,
                     attrs={'rib': np.zeros(len(V)), 'under': np.zeros(len(V)), 'placket': np.zeros(len(V))})
    sol = ob.modifiers.new('Solidify', 'SOLIDIFY'); sol.thickness = 0.003; sol.offset = 0
    ob['part'] = 'shirt' if not under else 'under'
    return ob


def build_buttons(d, J, coll, kind):
    B = J['B']
    top = d['top']
    tab = d['build']['torso']
    V, F = [], []
    zs = np.linspace(0.12 if kind == 'shirt' else top.get('vdepth_zb', 0.22), top.get('hem', 0.40) - 0.04, 5 if kind == 'shirt' else 4)
    cz = J['cz']
    rows = np.array(tab)
    for zb in zs:
        ryf = np.interp(zb, rows[:, 0], rows[:, 2]) * B
        yb = np.interp(cz - zb * B, [J['pelvis'][2], J['waist'][2], J['chest'][2], J['neck_base'][2]],
                       [J['pelvis'][1], J['waist'][1], J['chest'][1], J['neck_base'][1]])
        c = np.array([0, yb - ryf - 0.004, cz - zb * B])
        V0, F0 = quad_sphere(2)
        r = 0.006 * B if kind == 'cardigan' else 0.0035 * B
        Vb = c + V0 * np.array([r, r * 0.45, r])
        F.extend([[i + len(V) for i in f] for f in F0])
        V.extend(list(Vb))
    ob = mesh_object(d['name'] + '_buttons', np.array(V), F, coll)
    ob['part'] = 'button'
    return ob


def build_hoodie_extras(d, J, coll):
    B = J['B']
    nb = J['neck_base']
    out = []
    # collapsed hood: a thick rolled loft lying round the back of the neck and over the shoulders
    a = np.linspace(math.radians(-25), math.radians(205), 30)
    r = 0.075 * B
    P = np.stack([r * np.cos(a), nb[1] + r * np.sin(a) * 0.9 + 0.012 * B, nb[2] - 0.004 * B + 0.018 * B * np.sin(a)], 1)
    P, s, L = resample(P, 0.008)

    def prof(s):
        w = 0.030 * B * (0.55 + 0.45 * np.sin(np.pi * s)) + 0.004 * B
        return (w, w * 0.55, w * 0.55, 2.0)
    V, F, U, par = loft(P, prof, n=10, front0=(0, 0, 1), cap0='round', cap1='round',
                        disp=fold_fn([dict(s=0.5, ws=0.25, th=math.pi / 2, wt=1.0, amp=0.003, k=4, axis='around')]))
    ob = mesh_object(d['name'] + '_hood', V, F, coll, uvs=U, attrs={'rib': np.zeros(len(V)), 'under': np.zeros(len(V)), 'placket': np.zeros(len(V))})
    ob['part'] = 'top'
    out.append((ob, 'neck'))
    # drawstrings
    strings = []
    for sx in (-1, 1):
        p0 = np.array([sx * 0.028 * B, nb[1] - 0.05 * B, nb[2] - 0.005 * B])
        P = np.array([p0, p0 + np.array([sx * 0.004 * B, -0.008 * B, -0.06 * B]), p0 + np.array([sx * 0.002 * B, -0.016 * B, -0.11 * B])])
        P, s, L = resample(P, 0.006)
        V, F, U, par = loft(P, lambda s: (0.0035 * B, 0.0035 * B, 0.0035 * B, 2.0), n=6, cap1='round')
        strings.append((V, F, U))
    V, F, U = merge_geo(strings)
    ob = mesh_object(d['name'] + '_strings', V, F, coll, uvs=U)
    ob['part'] = 'string'
    out.append((ob, 'torso'))
    return out

# ---------------------------------------------------------------- lower garments


def build_bottom(d, J, coll):
    B = J['B']; b = d['build']; bot = d['bottom']
    cz = J['cz']
    parts = []
    if bot['kind'] == 'trousers':
        # pelvis: waist (hidden under the top) to the crotch, closed below
        P = torso_path(J, d, 0.33, 0.455, 0.01)[::-1]
        pr = b['pelvis']  # (rx, ryf, ryb) in B
        rows = [(0.0, pr[0] * 0.96, pr[1] * 0.95, pr[2] * 0.95, 2.3), (0.45, pr[0], pr[1], pr[2] * 1.05, 2.3),
                (1.0, pr[0] * 0.86, pr[1] * 0.8, pr[2] * 0.9, 2.2)]
        rows = [(r[0], r[1] * B, r[2] * B, r[3] * B, r[4]) for r in rows]
        V, F, U, par = loft(P, prof_table(rows, 0), n=24, front0=(0, -1, 0), cap1='round')
        pel = mesh_object(d['name'] + '_pelvis', V, F, coll, uvs=U)
        parts.append((pel, 'pelvis'))
        legs = []
        for side in ('L',):
            hip, kn, an = J['hip.' + side], J['knee.' + side], J['ankle.' + side]
            start = hip + np.array([0, 0, 0.0])
            hem = an + np.array([0, 0, 0.012 * B])
            P, s, L = resample(np.array([start, hip, (hip + kn) / 2, kn, (kn + hem) / 2, hem]), 0.01)
            s_kn = np.linalg.norm(kn - start) / L
            lr = b['leg']  # (thigh, knee, calf, hem) in B
            wide = bot.get('wide', 1.0)
            rows = [(0.0, lr[0] * 0.72, lr[0] * 0.72, lr[0] * 0.72, 2), (0.07, lr[0] * 0.95, lr[0] * 0.92, lr[0] * 0.98, 2.1),
                    (s_kn, lr[1] * wide, lr[1] * wide, lr[1] * wide, 2), (s_kn + 0.18, lr[2] * wide, lr[2] * wide, lr[2] * wide, 2),
                    (0.96, lr[3] * wide, lr[3] * wide * 1.05, lr[3] * wide * 1.05, 2), (1.0, lr[3] * wide * 1.02, lr[3] * wide * 1.08, lr[3] * wide * 1.08, 2)]
            rows = [(r[0], r[1] * B, r[2] * B, r[3] * B, r[4]) for r in rows]
            folds = [dict(s=s_kn, ws=0.05, th=-math.pi / 2, wt=0.6, amp=0.003, k=2, axis='around'),  # back of knee
                     dict(s=s_kn + 0.02, ws=0.06, th=math.pi / 2, wt=0.8, amp=0.0022, k=2, axis='around', ph=1.2),
                     dict(s=0.93, ws=0.045, th=math.pi / 2, wt=0.9, amp=0.004, k=2, axis='around'),  # break over the shoe
                     dict(s=0.2, ws=0.12, th=math.pi / 2 + 0.5, wt=0.4, amp=0.002, k=1, axis='around', ph=0.5)]
            V, F, U, par = loft(P, prof_table(rows, 0), n=16, front0=(0, -1, 0), disp=fold_fn(folds), cap0='round')
            legs.append((V, F, U))
        V1, F1, U1 = legs[0]
        V2, F2, U2 = mirror_geo(V1, F1, U1)
        V, F, U = merge_geo([(V1, F1, U1), (V2, F2, U2)])
        parts.append((mesh_object(d['name'] + '_trouser_legs', V, F, coll, uvs=U), 'legs'))
    else:
        # A-line skirt from the waist to below the knee, soft pleats growing toward the hem
        hem_zb = bot.get('hem_zb', 0.72)
        P = torso_path(J, d, 0.285, 0.42, 0.01)[::-1]
        top_z = P[0, 2]
        z_hem = cz - hem_zb * B
        P = np.array([P[0], np.array([0, J['pelvis'][1], z_hem])])
        P, s, L = resample(P, 0.012)
        pr = b['pelvis']
        fl = bot.get('flare', 1.55)
        rows = [(0.0, pr[0] * 0.93, pr[1] * 0.9, pr[2] * 0.9, 2.2), (0.18, pr[0] * 1.05, pr[1] * 1.0, pr[2] * 1.1, 2.2),
                (1.0, pr[0] * fl, pr[1] * fl * 1.2, pr[2] * fl * 1.2, 2.0)]
        rows = [(r[0], r[1] * B, r[2] * B, r[3] * B, r[4]) for r in rows]

        def pleats(S, TH):
            return 0.008 * smoothstep(0.15, 1.0, S) * np.cos(TH * 7 + 0.4) + 0.003 * smoothstep(0.0, 0.2, S) * (1 - smoothstep(0.2, 0.35, S))
        V, F, U, par = loft(P, prof_table(rows, 0), n=42, front0=(0, -1, 0), disp=pleats)
        parts.append((mesh_object(d['name'] + '_skirt', V, F, coll, uvs=U), 'skirt'))
        # bare lower legs (skin)
        legs = []
        side = 'L'
        kn, an = J['knee.' + side], J['ankle.' + side]
        start = kn + np.array([0, 0, 0.09 * B])
        P, s, L = resample(np.array([start, kn, (kn + an) / 2 + np.array([0, 0.004 * B, 0]), an, an - np.array([0, 0, 0.02 * B])]), 0.01)
        lr = b['leg']
        rows = [(0.0, lr[1] * 0.78, lr[1] * 0.78, lr[1] * 0.78, 2), (0.3, lr[1] * 0.7, lr[1] * 0.68, lr[1] * 0.75, 2),
                (0.55, lr[2] * 0.78, lr[2] * 0.7, lr[2] * 0.85, 2), (0.9, lr[3] * 0.48, lr[3] * 0.48, lr[3] * 0.5, 2), (1.0, lr[3] * 0.46, lr[3] * 0.46, lr[3] * 0.46, 2)]
        rows = [(r[0], r[1] * B, r[2] * B, r[3] * B, r[4]) for r in rows]
        V, F, U, par = loft(P, prof_table(rows, 0), n=14, front0=(0, -1, 0), cap1='round')
        V2, F2, U2 = mirror_geo(V, F, U)
        V, F, U = merge_geo([(V, F, U), (V2, F2, U2)])
        skin = hexcol(d['head']['skin'])
        parts.append((mesh_object(d['name'] + '_shins', V, F, coll, uvs=U, colors={'col': np.tile(skin, (len(V), 1))}), 'shins'))
    return parts


def build_forearms(d, J, coll):
    """Bare forearms under rolled sleeves (skin)."""
    B = J['B']; b = d['build']
    el, wr = J['elbow.L'], J['wrist.L']
    P, s, L = resample(np.array([el - nrm(wr - el) * 0.02 * B, el, (el + wr) / 2, wr + nrm(wr - el) * 0.01 * B]), 0.008)
    ar = b['arm']
    rows = [(0.0, ar[1] * 0.72, ar[1] * 0.7, ar[1] * 0.7, 2), (0.35, ar[2] * 0.72, ar[2] * 0.62, ar[2] * 0.62, 2),
            (1.0, ar[3] * 0.62, ar[3] * 0.48, ar[3] * 0.48, 2)]
    rows = [(r[0], r[1] * B, r[2] * B, r[3] * B, r[4]) for r in rows]
    V, F, U, par = loft(P, prof_table(rows, 0), n=12, front0=(0, -1, 0), cap0='round', cap1='round')
    V2, F2, U2 = mirror_geo(V, F, U)
    V, F, U = merge_geo([(V, F, U), (V2, F2, U2)])
    skin = hexcol(d['head']['skin'])
    return [(mesh_object(d['name'] + '_forearms', V, F, coll, uvs=U, colors={'col': np.tile(skin, (len(V), 1))}), 'forearms')]


def build_shoes(d, J, coll):
    B = J['B']; sh = d['shoes']
    geo = []
    side = 'L'
    heel, ball, toe, an = J['heel.' + side], J['ball.' + side], J['toe.' + side], J['ankle.' + side]
    fl = J['footlen']
    hgt = sh.get('height', 0.055) * B
    P = np.array([heel + np.array([0, 0.02 * fl, 0]), an * np.array([1, 1, 0]) + np.array([0, 0, 0]), ball * np.array([1, 1, 0]), toe * np.array([1, 1, 0])])
    P[:, 2] = 0
    P, s, L = resample(P, 0.008)
    w = sh.get('width', 0.034) * B
    rows = [(0.0, w * 0.75, hgt * 0.5, hgt * 0.5, 2.6), (0.35, w * 0.85, hgt * 0.62, hgt * 0.62, 2.6), (0.7, w, hgt * 0.42, hgt * 0.42, 2.6),
            (1.0, w * 0.82, hgt * 0.32, hgt * 0.32, 2.4)]

    def prof(s):
        return tuple(np.interp(s, [r[0] for r in rows], [r[k] for r in rows]) for k in range(1, 5))
    # lift the path so the sole sits on the floor: centre at half height
    hh = np.interp(np.linspace(0, 1, len(P)), [r[0] for r in rows], [r[2] for r in rows])
    P[:, 2] = hh
    # frames: front axis = up for a foot (path runs forward)
    V, F, U, par = loft(P, prof, n=16, front0=(0, 0, 1), cap0='round', cap1='round')
    V[:, 2] = np.maximum(V[:, 2], 0.0)
    sole = (V[:, 2] < 0.012 * B).astype(float)
    V2, F2, U2 = mirror_geo(V, F, U)
    Vm, Fm, Um = merge_geo([(V, F, U), (V2, F2, U2)])
    ob = mesh_object(d['name'] + '_shoes', Vm, Fm, coll, uvs=Um, attrs={'sole': np.concatenate([sole, sole])})
    return [(ob, 'shoes')]

# ---------------------------------------------------------------- hands

FINGERS = {  # name: (knuckle x, y, lengths (prox, mid, dist), radius, yaw deg)  canonical L units, left hand, thumb at -Y
    'index': (0.50, -0.140, (0.205, 0.125, 0.105), 0.050, -5.0),
    'middle': (0.515, -0.045, (0.225, 0.140, 0.110), 0.052, 0.0),
    'ring': (0.495, 0.050, (0.205, 0.130, 0.105), 0.048, 5.0),
    'pinky': (0.455, 0.135, (0.160, 0.100, 0.090), 0.042, 11.0),
}
THUMB = [(0.05, -0.10, -0.035), (0.21, -0.235, -0.085), (0.35, -0.30, -0.115), (0.465, -0.325, -0.135)]
REST_CURL = (10.0, 14.0, 8.0)


def finger_chain(name, curls=REST_CURL, spread=0.0):
    x, y, lens, r, yaw = FINGERS[name]
    yaw = math.radians(yaw + spread)
    p = np.array([x, y, 0.015])
    pts = [p.copy()]
    c = 0.0
    for L, cu in zip(lens, curls):
        c += math.radians(cu)
        dvec = np.array([math.cos(c) * math.cos(yaw), math.cos(c) * math.sin(yaw), -math.sin(c)])
        p = p + dvec * L
        pts.append(p.copy())
    return np.array(pts), r


def hand_geometry(d, J, side='L'):
    """Canonical left hand built in L units, returns world geometry for the given side (mirror for R).
    Also returns bone joints (canonical -> world) for the rig."""
    Lh = J['handL']
    skin = hexcol(d['head']['skin'])
    nail = skin * 0.75 + np.array([1.0, 0.85, 0.82]) * 0.25
    knuck = skin * np.array([1.0, 0.86, 0.84])
    palm_sdf = lambda p: smin(smin(sd_roundbox(p, (0.26, 0.0, 0.0), (0.25, 0.195, 0.062), 0.055),
                                   sd_ellipsoid(p, (0.16, -0.12, -0.035), (0.14, 0.085, 0.062)), 0.05),
                              sd_ellipsoid(p, (-0.03, 0.0, 0.0), (0.14, 0.145, 0.082)), 0.06)
    V0, F0 = quad_sphere(8)
    Vp = star_project(palm_sdf, np.array([0.22, 0, 0]), V0, tmax=1.0, steps=300)
    nb = neighbours(len(Vp), F0)
    Vp = relax_on_sdf(palm_sdf, Vp, nb, iters=8, lam=0.45)
    Cp = np.tile(skin, (len(Vp), 1))
    parts = [(Vp, [list(f) for f in F0], Cp)]
    bones = {}
    for name in FINGERS:
        pts, r = finger_chain(name)
        start = pts[0] - (pts[1] - pts[0]) / np.linalg.norm(pts[1] - pts[0]) * 0.06
        P, s, Lf = resample(np.vstack([start, pts]), 0.012)
        seg = np.concatenate([[0], np.cumsum([np.linalg.norm(start - pts[0])] + [np.linalg.norm(pts[i + 1] - pts[i]) for i in range(3)])]) / Lf
        joints = seg[1:4]

        def prof(s, r=r, joints=joints):
            rr = r * (1.0 - 0.2 * s)
            bump = sum(np.exp(-((s - j) / 0.035) ** 2) for j in joints) * 0.06 * r
            rr = rr + bump
            return (rr, rr * 0.86, rr * 0.92, 2.2)
        V, F, U, par = loft(P, prof, n=10, front0=(0, 0, -1), cap0='round', cap1='round')
        # nails: dorsal side of the last 40 % of the distal phalanx
        sp = par[:, 0]
        dors = (V[:, 2] - np.interp(sp, s, P[:, 2])) > r * 0.35
        C = np.tile(skin, (len(V), 1))
        tipw = (sp > joints[2] + 0.55 * (1 - joints[2])) & dors
        C[tipw] = nail
        kn = np.exp(-((sp - joints[0]) / 0.03) ** 2)[:, None] * dors[:, None] * 0.5
        C = C * (1 - kn) + knuck * kn
        parts.append((V, F, C))
        bones[name] = pts
    # thumb
    T = np.array(THUMB)
    start = T[0] - (T[1] - T[0]) * 0.3
    P, s, Lt = resample(np.vstack([start, T]), 0.012)

    def tprof(s):
        rr = 0.068 * (1.0 - 0.28 * s) + 0.012 * np.exp(-((s - 0.2) / 0.15) ** 2)
        return (rr, rr * 0.85, rr * 0.9, 2.2)
    tfront = np.array([0.2, 0.55, -0.8])
    V, F, U, par = loft(P, tprof, n=10, front0=tfront, cap0='round', cap1='round')
    C = np.tile(skin, (len(V), 1))
    parts.append((V, F, C))
    bones['thumb'] = T
    Vall, Fall, _ = merge_geo([(p[0], p[1], None) for p in parts])
    Call = np.vstack([p[2] for p in parts])
    labels = np.concatenate([np.full(len(p[0]), k) for k, p in enumerate(parts)])  # 0 palm, 1-4 fingers, 5 thumb
    M = J['handM.L']
    wr = J['wrist.L']
    Vw = wr + (Vall * Lh) @ M.T
    bw = {k: wr + (v * Lh) @ M.T for k, v in bones.items()}
    dorsal_w = M[:, 2]
    thumb_dorsal = nrm(M @ np.array([0.0, -0.75, 0.6]))
    return Vw, Fall, Call, bw, dorsal_w, thumb_dorsal, labels


def build_hands(d, J, coll):
    Vw, F, C, bones, dors, tdors, lab = hand_geometry(d, J, 'L')
    V2, F2, _ = mirror_geo(Vw, F)
    Vm, Fm, _ = merge_geo([(Vw, F, None), (V2, F2, None)])
    Cm = np.vstack([C, C])
    ob = mesh_object(d['name'] + '_hands', Vm, Fm, coll, colors={'col': Cm}, attrs={'hpart': np.concatenate([lab, lab])})
    return ob, bones, dors, tdors
