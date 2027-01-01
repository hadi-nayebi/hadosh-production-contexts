"""Heads and faces that act at film scale (120-200 px tall): one smooth skin form, eyes with an iris and a lash line,
lids that set the expression, brows, a carved mouth line or an open mouth, cheeks, ears, hair by style, glasses, a
groomed beard. Head-local frame: origin at the head's centre, +y the face's direction, +z up, +x the character's right.
The pivot onto the neck is NECK_PIVOT (head-local). Built on a 1.8 mm grid; eyes are true spheres (UV meshes)."""
import math
import numpy as np
import lsdf as SD

NECK_PIVOT = np.array([0.0, -0.018, -0.105])
RE = 0.0215            # eyeball radius
EX, EZ = 0.0372, 0.006  # eye centres' half spacing and height


def skin_sdf(X, Y, Z, sp, carve=True, expr=None):
    fw = sp.get('face_w', 1.0)
    jw = sp.get('jaw', 1.0)
    d = SD.ellipsoid(X, Y, Z, (0.0, -0.006, 0.030), (0.098 * fw, 0.106, 0.108))            # cranium
    d = SD.smin(d, SD.ellipsoid(X, Y, Z, (0.0, 0.016, -0.030), (0.072 * fw * jw, 0.080, 0.080)), 0.040)   # face / jaw
    for s in (-1, 1):
        d = SD.smin(d, SD.sphere(X, Y, Z, (s * 0.044 * fw, 0.058, -0.030), 0.034 * sp.get('cheek', 1.0)), 0.025)  # cheeks
    d = SD.smin(d, SD.sphere(X, Y, Z, (0.0, 0.072, -0.082), 0.025 * sp.get('chin', 1.0)), 0.028)     # chin
    ns = sp.get('nose', 1.0)
    d = SD.smin(d, SD.ellipsoid(X, Y, Z, (0.0, 0.103 + 0.004 * (ns - 1), -0.020), (0.0125 * ns, 0.0150 * ns, 0.0175 * ns)), 0.012)
    d = SD.smin(d, SD.capsule(X, Y, Z, (0.0, 0.095, 0.006), (0.0, 0.104, -0.012), 0.0065 * ns, 0.0085 * ns), 0.010)  # bridge
    for s in (-1, 1):  # ears
        e = SD.ellipsoid(X, Y, Z, (s * 0.097 * fw, -0.010, -0.010), (0.011, 0.019, 0.029), SD.rot((0, 0, 1), s * 12))
        e = SD.smax(e, -SD.ellipsoid(X, Y, Z, (s * 0.104 * fw, -0.006, -0.010), (0.006, 0.011, 0.018)), 0.004)
        d = SD.smin(d, e, 0.008)
    # neck (under the collar)
    d = SD.smin(d, SD.capsule(X, Y, Z, (0.0, -0.020, -0.080), (0.0, -0.030, -0.215), 0.040 * sp.get('neck', 1.0), 0.047), 0.016)
    if carve:
        ey = eye_y(sp)
        for s in (-1, 1):   # shallow sockets the eyeballs sit in
            d = SD.smax(d, -SD.sphere(X, Y, Z, (s * EX * fw, ey, EZ), RE * 1.06), 0.006)
        if expr is not None:
            d = mouth_carve(X, Y, Z, d, sp, expr)
    return d


_EYE_Y = {}


def surf_y(sp, x, z, carve=False):
    """the skin's front surface y at (x, z) (bisection on the uncarved form)"""
    lo, hi = -0.02, 0.16
    for _ in range(28):
        m = (lo + hi) / 2
        v = skin_sdf(np.array([x]), np.array([m]), np.array([z]), sp, carve=False)[0]
        if v < 0:
            lo = m
        else:
            hi = m
    return (lo + hi) / 2


def eye_y(sp):
    k = (sp.get('face_w', 1.0), sp.get('jaw', 1.0), sp.get('cheek', 1.0), sp.get('nose', 1.0), sp.get('chin', 1.0))
    if k not in _EYE_Y:
        _EYE_Y[k] = surf_y(sp, EX * sp.get('face_w', 1.0), EZ) - RE * 0.80
    return _EYE_Y[k]


def mouth_curve(sp, expr, n=15):
    mw = 0.021 * sp.get('mouth_w', 1.0) * (1.0 + 0.18 * expr.get('smile', 0.0))
    zm = -0.061
    pts = []
    for i in range(n):
        s = -1 + 2 * i / (n - 1)
        x = s * mw
        z = zm + expr.get('smile', 0.0) * 0.0075 * (s * s) - expr.get('frown', 0.0) * 0.005 * s * s
        y = surf_y(sp, x, z)
        pts.append((x, y - 0.0012, z))
    return np.array(pts)


def mouth_carve(X, Y, Z, d, sp, expr):
    pts = mouth_curve(sp, expr)
    op = expr.get('open', 0.0)
    if op > 0.01:
        c = pts[len(pts) // 2]
        d = SD.smax(d, -SD.ellipsoid(X, Y, Z, (c[0], c[1] - 0.004, c[2] - 0.004 * op), (0.0165, 0.010, 0.0035 + 0.010 * op)), 0.003)
    else:
        line = SD.chain(X, Y, Z, [p + np.array([0, 0.0008, 0]) for p in pts], [0.0010] + [0.0019] * (len(pts) - 2) + [0.0010])
        d = SD.smax(d, -line, 0.0016)
    return d


def hair_sdf(X, Y, Z, sp):
    st = sp.get('hair', 'bob')
    fw = sp.get('face_w', 1.0)
    az = np.arctan2(X, Y + 0.02)
    if st == 'bob':
        # v2 (01-01, concept KF01/KF12): a full, soft bob. The mass sits wider than the skull (volume at the crown and
        # the cheeks), the ends turn inward under the jaw, a side-swept fringe parts on her left and leaves the brows
        # and eyes clear, and the surface carries 9 broad strand clumps (not fine grooves) so the light breaks into
        # painted locks. All amounts are fixed numbers; the clump phase is az * 9 (one clump every 40 deg).
        cap = SD.ellipsoid(X, Y, Z, (0.0, -0.010, 0.040), (0.122 * fw, 0.128, 0.128))
        sides = SD.ellipsoid(X, Y, Z, (0.0, -0.026, -0.020), (0.130 * fw, 0.118, 0.118))
        h = SD.smin(cap, sides, 0.035)
        # tucked ends: the outer shell pulled in below the jaw line (turned-under bob)
        tuck = np.clip((-0.055 - Z) / 0.05, 0.0, 1.0)
        rr = np.sqrt(X * X + (Y + 0.02) ** 2)
        h = h + 0.018 * tuck * np.clip(rr / 0.12, 0.0, 1.0)
        # hem: a touch longer at the front, gently curved
        s_ = SD.plane(X, Y, Z, (0.0, 0.0, -0.100), (0.0, -0.25, 1.0)) + 0.003 * np.sin(az * 9.0)
        h = SD.smax(h, -s_, 0.012)
        # the face opening up to the hairline, then the fringe as its own soft mass lying on the forehead, swept to
        # her left (lower on -x), its lower edge in soft scallops; blended into the cap (no carved brim)
        face = SD.rbox(X, Y, Z, (0.0, 0.140, -0.030), (0.076 * fw, 0.100, 0.096), 0.036)
        h = SD.smax(h, -face, 0.010)
        Rf = SD.rot((0, 1, 0), 14.0)
        fr = SD.ellipsoid(X, Y, Z, (0.004, 0.090, 0.064), (0.088 * fw, 0.022, 0.040), Rf)
        cutf = SD.plane(X, Y, Z, (0.0, 0.0, 0.050 - 0.18 * X), (0.0, 0.0, -1.0)) + 0.0025 * np.sin(X * 95.0)
        fr = SD.smax(fr, cutf, 0.008)
        h = SD.smin(h, fr, 0.022)
        # a few broad locks (7 round the head, bent by height so they fall), kept shallow: light breaks into locks
        clump = np.sin(az * 7.0 + 3.0 * Z + 0.6 * np.sin(az * 3.0))
        h = h + 0.0013 * (clump ** 2) * (Z < 0.10)
    elif st == 'bun':
        h = SD.ellipsoid(X, Y, Z, (0.0, -0.008, 0.032), (0.105 * fw, 0.113, 0.118))
        h = SD.smax(h, -SD.plane(X, Y, Z, (0.0, 0.0, -0.075), (0.0, -0.6, 1.0)), 0.01)
        face = SD.ellipsoid(X, Y, Z, (0.0, 0.135, -0.025), (0.088 * fw, 0.115, 0.112))
        h = SD.smax(h, -face, 0.008)
        h = SD.smin(h, SD.sphere(X, Y, Z, (0.0, -0.075, 0.105), 0.044), 0.014)          # the bun, high at the back
        h = h + 0.0008 * np.sin(np.arctan2(Z - 0.03, Y) * 30.0)
    elif st == 'ponytail':
        h = SD.ellipsoid(X, Y, Z, (0.0, -0.008, 0.032), (0.106 * fw, 0.114, 0.119))
        h = SD.smax(h, -SD.plane(X, Y, Z, (0.0, 0.0, -0.07), (0.0, -0.5, 1.0)), 0.01)
        face = SD.ellipsoid(X, Y, Z, (0.0, 0.135, -0.025), (0.088 * fw, 0.115, 0.112))
        h = SD.smax(h, -face, 0.008)
        # the tail falls from a band at the back of the head and lies against the nape
        h = SD.smin(h, SD.chain(X, Y, Z, [(0.0, -0.112, 0.040), (0.0, -0.128, -0.020), (0.0, -0.118, -0.100), (0.0, -0.100, -0.150)],
                                [0.022, 0.024, 0.017, 0.008], k=0.012), 0.012)
        h = h + 0.0008 * np.sin(az * 40.0)
    elif st == 'short':
        h = SD.ellipsoid(X, Y, Z, (0.0, -0.010, 0.036), (0.107 * fw, 0.116, 0.120))
        h = SD.smax(h, -SD.plane(X, Y, Z, (0.0, 0.0, -0.005), (0.0, -0.9, 1.0)), 0.012)     # nape up to the ears
        # hairline: high on the forehead, a side part sweeping up to the right
        face = SD.ellipsoid(X, Y, Z, (0.012, 0.135, -0.030), (0.090 * fw, 0.112, 0.108), SD.rot((0, 1, 0), -6))
        h = SD.smax(h, -face, 0.008)
        h = SD.smin(h, SD.ellipsoid(X, Y, Z, (-0.012, 0.058, 0.112), (0.060, 0.050, 0.030), SD.rot((0, 1, 0), 10)), 0.02)  # the swept top
        h = SD.smax(h, -face, 0.006)
        h = h + 0.0008 * np.sin(az * 34.0 + Z * 60)
    elif st == 'curls':
        h = SD.ellipsoid(X, Y, Z, (0.0, -0.010, 0.038), (0.106 * fw, 0.114, 0.118))
        h = SD.smax(h, -SD.plane(X, Y, Z, (0.0, 0.0, -0.02), (0.0, -0.7, 1.0)), 0.01)
        face = SD.ellipsoid(X, Y, Z, (0.0, 0.135, -0.035), (0.088 * fw, 0.112, 0.105))
        h = SD.smax(h, -face, 0.006)
        ga = math.pi * (3 - math.sqrt(5))
        for i in range(150):
            t = (i + 0.5) / 150
            pol = math.acos(1 - 1.25 * t)
            a = i * ga
            dirv = np.array([math.sin(pol) * math.sin(a), math.sin(pol) * math.cos(a), math.cos(pol)])
            c = np.array([0.0, -0.010, 0.038]) + dirv * np.array([0.106, 0.114, 0.118])
            if c[1] > 0.06 and c[2] < 0.07:
                continue
            r = 0.011 + 0.006 * (0.5 + 0.5 * math.sin(i * 7.31))
            h = SD.smin(h, SD.sphere(X, Y, Z, c * 0.98 + np.array([0, -0.0002, 0.0007]), r), 0.007)
        h = SD.smax(h, -face, 0.006)
    elif st == 'bald_sides':
        # v2: a thin horseshoe of hair hugging the skull behind the ears and round the back (v1 was a thick striped
        # roll that read as ear-muffs): a 5 mm shell over the cranium, kept only in a band from ear-top to nape and
        # behind the temples, with a soft taper at its front ends and a tuft over each ear
        skull = SD.ellipsoid(X, Y, Z, (0.0, -0.006, 0.030), (0.098 * fw, 0.106, 0.108))
        shell = skull - 0.006
        band = SD.smax(Z - 0.030, -(Z + 0.045), 0.012)                       # from 45 mm below centre to 30 mm above
        back = Y - (0.020 - 0.25 * np.clip(Z + 0.02, 0.0, 1.0))               # behind the temples
        h = SD.smax(SD.smax(shell, band, 0.012), back, 0.012)
        for s_ in (-1, 1):
            h = SD.smin(h, SD.ellipsoid(X, Y, Z, (s_ * 0.094 * fw, 0.004, 0.010), (0.012, 0.022, 0.016)), 0.010)
        h = h + 0.0006 * np.sin(np.arctan2(Z, Y) * 22.0)
    else:
        h = np.full(np.broadcast_shapes(X.shape, Y.shape, Z.shape), 1.0, np.float32)
    return h


def beard_sdf(X, Y, Z, sp, skin):
    """a groomed short beard: a 5 mm shell on the jaw, cheeks below the cheekbone line, chin and moustache; the
    mouth left clear (a beard that reads as hair, never as a mask: its edge follows the jaw and it stops under the
    cheek apples)"""
    shell = np.maximum(skin - 0.0042, -skin - 0.002)
    region = -SD.plane(X, Y, Z, (0.0, 0.0, -0.046), (0.0, 0.25, -1.0))            # below the cheek line
    region = SD.smax(region, -SD.plane(X, Y, Z, (0.0, -0.005, 0.0), (0.0, 1.0, 0.0)), 0.01)   # the face's front only
    region = SD.smax(region, -SD.plane(X, Y, Z, (0.0, 0.0, -0.108), (0.0, 0.55, 1.0)), 0.008)  # stops at the jaw line (never the neck)
    mouth = SD.ellipsoid(X, Y, Z, (0.0, 0.10, -0.062), (0.024, 0.03, 0.0075))
    must = SD.ellipsoid(X, Y, Z, (0.0, 0.10, -0.050), (0.026, 0.03, 0.0065))
    reg = SD.smax(region, -mouth, 0.003)
    reg = SD.smin(reg, must, 0.004)
    return SD.smax(shell, reg, 0.003)


def uv_sphere(c, r, nu=40, nv=28):
    V = []
    for j in range(nv + 1):
        th = math.pi * j / nv
        for i in range(nu):
            ph = 2 * math.pi * i / nu
            V.append((c[0] + r * math.sin(th) * math.cos(ph), c[1] + r * math.sin(th) * math.sin(ph), c[2] + r * math.cos(th)))
    T = []
    for j in range(nv):
        for i in range(nu):
            a = j * nu + i; b = j * nu + (i + 1) % nu; c_ = a + nu; d = b + nu
            T.append((a, c_, b)); T.append((b, c_, d))
    return np.array(V, np.float32), np.array(T, np.int32)


def gaze_dir(expr, side):
    yaw = expr.get('gaze', (0.0, -4.0))[0] - side * 2.0     # a little convergence
    pitch = expr.get('gaze', (0.0, -4.0))[1]
    y, p = math.radians(yaw), math.radians(pitch)
    return np.array([math.sin(y) * math.cos(p), math.cos(y) * math.cos(p), math.sin(p)])


def head_parts(sp, expr, vox=0.0018, catch_dir=(-0.4, 0.3, 0.6)):
    """list of (name, V, T, albedo (n,3) linear, kind) in head-local coordinates"""
    import lshade as SH
    out = []
    fw = sp.get('face_w', 1.0)
    G = SD.Grid((-0.135, -0.16, -0.23), (0.135, 0.15, 0.175), vox)
    sk = skin_sdf(G.X, G.Y, G.Z, sp, carve=True, expr=expr)
    V, T = SD.mesh_from(G, sk)
    skin = SH.lin3(sp['skin'])
    alb = np.broadcast_to(skin, (len(V), 3)).copy()
    # cheeks (blush), nose tip and ears a little warmer
    for s in (-1, 1):
        dc = np.linalg.norm(V - np.array([s * 0.050 * fw, 0.082, -0.034]), axis=1)
        w = np.exp(-(dc / 0.020) ** 2) * sp.get('blush', 0.35)
        alb = alb * (1 - w[:, None]) + SH.lin3(sp.get('blush_col', '#E0807A'))[None] * w[:, None]
    dn = np.linalg.norm(V - np.array([0.0, 0.117, -0.022]), axis=1)
    alb *= (1.0 - 0.06 * np.exp(-(dn / 0.012) ** 2))[:, None] + np.array([0.06, 0.0, 0.0]) * np.exp(-(dn / 0.012) ** 2)[:, None]
    # mouth: the line (or the open mouth's inside) in a dark rose
    mp = mouth_curve(sp, expr, 31)
    from scipy.spatial import cKDTree
    dm, _ = cKDTree(mp).query(V)
    op = expr.get('open', 0.0)
    lip = SH.lin3(sp.get('lip', '#9A4E4E'))
    wl = np.clip(1.0 - (dm - 0.0016) / 0.0014, 0, 1)
    if op > 0.01:
        c = mp[len(mp) // 2]
        e = ((V[:, 0] - c[0]) / 0.0175) ** 2 + ((V[:, 2] - c[2] + 0.004 * op) / (0.0040 + 0.0105 * op)) ** 2
        wl = np.maximum(wl * 0.0, np.clip(1.0 - (e - 0.85) / 0.25, 0, 1))
        lip = SH.lin3('#4A2228')
    alb = alb * (1 - wl[:, None]) + lip[None] * wl[:, None]
    out.append(('skin', V, T, alb, 'skin'))
    # eyes
    ey = eye_y(sp)
    eye_col = SH.lin3(sp.get('eye', '#4A3024'))
    for s in (-1, 1):
        E = np.array([s * EX * fw, ey, EZ])
        Ve, Te = uv_sphere(E, RE, 120, 80)
        g = gaze_dir(expr, s)
        u = (Ve - E) / RE
        ang = np.degrees(np.arccos(np.clip(u @ g, -1, 1)))
        a = np.broadcast_to(SH.lin3('#E8E0D8'), (len(Ve), 3)).copy()
        iris_r = 36.0
        wi = np.clip((iris_r - ang) / 3.0, 0, 1)
        ring = np.clip((ang - (iris_r - 6)) / 6.0, 0, 1)
        ic = eye_col[None] * (1.0 - 0.45 * ring[:, None]) * (1.0 + 0.35 * np.clip((22 - ang) / 10, 0, 1))[:, None]
        a = a * (1 - wi[:, None]) + ic * wi[:, None]
        wp = np.clip((15.5 - ang) / 2.5, 0, 1)
        a = a * (1 - wp[:, None]) + SH.lin3('#120C10')[None] * wp[:, None]
        out.append(('eye_%d' % s, Ve, Te, a, 'eye_white'))
        # catch light: a small glint on the cornea toward the key
        cd = np.asarray(catch_dir, float); cd = g * 0.75 + cd / np.linalg.norm(cd) * 0.35; cd /= np.linalg.norm(cd)
        Vc, Tc = uv_sphere(E + cd * (RE + 0.0003), 0.0027 * sp.get('catch', 1.0), 12, 8)
        out.append(('glint_%d' % s, Vc, Tc, SH.lin3('#FFF8EE') * 1.3, 'glow'))
        # upper lid with its lash line, lower lid
        Gl = SD.Grid(E - RE * 1.5, E + RE * 1.5, 0.0007)
        dd = np.sqrt((Gl.X - E[0]) ** 2 + (Gl.Y - E[1]) ** 2 + (Gl.Z - E[2]) ** 2)
        shell = np.abs(dd - (RE + 0.0022)) - 0.0019
        lid = expr.get('lid', 0.25)
        tilt = math.radians(14.0 + expr.get('lid_tilt', 0.0))
        n = np.array([0.0, -math.sin(tilt), math.cos(tilt)])
        h = RE * (0.58 - 1.0 * lid)
        cut = ((Gl.X - E[0]) * n[0] + (Gl.Y - E[1]) * n[1] + (Gl.Z - E[2]) * n[2]) - h
        front = (Gl.Y - E[1]) + RE * 0.35
        dlid = SD.smax(shell, -cut, 0.0008)
        dlid = SD.smax(dlid, -front, 0.002)
        Vl, Tl = SD.mesh_from(Gl, dlid)
        if len(Vl):
            pl = (Vl - E) @ n - h
            wlash = np.clip(1.0 - pl / 0.0034, 0, 1) * np.clip(((Vl - E) @ np.array([0, 1.0, 0])) / RE + 0.45, 0, 1)
            la = np.broadcast_to(skin * 0.92, (len(Vl), 3)).copy()
            la = la * (1 - wlash[:, None]) + SH.lin3(sp.get('lash', '#24181C'))[None] * wlash[:, None]
            out.append(('lid_%d' % s, Vl, Tl, la, 'skin'))
        cutl = -(Gl.Z - E[2]) - RE * (0.70 - 0.25 * expr.get('squint', 0.0))
        dll = SD.smax(np.abs(dd - (RE + 0.0016)) - 0.0010, -cutl, 0.0008)
        dll = SD.smax(dll, -front, 0.002)
        Vll, Tll = SD.mesh_from(Gl, dll)
        if len(Vll):
            out.append(('lidl_%d' % s, Vll, Tll, np.broadcast_to(skin * 0.95, (len(Vll), 3)).copy(), 'skin'))
        # brow: an arc above the eye, raised / tilted by the expression
        br = expr.get('brow', 0.0); bt = expr.get('brow_tilt', 0.0)
        bth = sp.get('brow_w', 1.0)
        pts = []
        for i, t in enumerate((0.0, 0.33, 0.66, 1.0)):
            x = s * (0.014 + 0.046 * t) * fw
            z = EZ + 0.030 + br * 0.007 + 0.006 * math.sin(math.pi * (0.25 + 0.6 * t)) + bt * 0.006 * (1 - t)
            y = surf_y(sp, x, z) - 0.0006
            pts.append((x, y, z))
        rr = [0.0034 * bth, 0.0046 * bth, 0.0038 * bth, 0.0022 * bth]
        Gb = SD.Grid(np.min(pts, 0) - 0.01, np.max(pts, 0) + 0.01, 0.0008)
        Vb, Tb = SD.mesh_from(Gb, SD.chain(Gb.X, Gb.Y, Gb.Z, pts, rr, k=0.002))
        out.append(('brow_%d' % s, Vb, Tb, np.broadcast_to(SH.lin3(sp.get('brow_col', sp['hair_col'])), (len(Vb), 3)).copy(), 'hair'))
    # hair
    hs = hair_sdf(G.X, G.Y, G.Z, sp)
    Vh, Th = SD.mesh_from(G, hs)
    if len(Vh):
        hc = SH.lin3(sp['hair_col'])
        # broad painted value: lighter crown, darker toward the ends
        hk = np.clip((Vh[:, 2] + 0.10) / 0.24, 0, 1)
        ah = hc[None] * (0.82 + 0.30 * hk)[:, None]
        out.append(('hair', Vh, Th, ah, 'hair'))
    if sp.get('beard'):
        bd = beard_sdf(G.X, G.Y, G.Z, sp, skin_sdf(G.X, G.Y, G.Z, sp, carve=False))
        Vbd, Tbd = SD.mesh_from(G, bd)
        if len(Vbd):
            out.append(('beard', Vbd, Tbd, np.broadcast_to(SH.lin3(sp.get('beard_col', sp['hair_col'])), (len(Vbd), 3)).copy(), 'hair'))
    if sp.get('glasses'):
        Gg = SD.Grid((-0.11, -0.03, -0.03), (0.11, 0.13, 0.05), 0.0008)
        dg = None
        for s in (-1, 1):
            c = (s * EX * fw, ey + RE + 0.010, EZ + 0.001)
            rim = SD.torus(Gg.X, Gg.Y, Gg.Z, c, 0.0225, 0.0018, SD.rot((1, 0, 0), 90))
            tmp = SD.capsule(Gg.X, Gg.Y, Gg.Z, (s * (EX * fw + 0.0225), c[1], c[2]), (s * 0.100 * fw, -0.012, EZ + 0.004), 0.0016)
            dg = SD.smin(rim, tmp, 0.002) if dg is None else SD.smin(dg, SD.smin(rim, tmp, 0.002), 0.002)
        dg = SD.smin(dg, SD.capsule(Gg.X, Gg.Y, Gg.Z, (-0.013, ey + RE + 0.011, EZ + 0.006), (0.013, ey + RE + 0.011, EZ + 0.006), 0.0016), 0.002)
        Vg, Tg = SD.mesh_from(Gg, dg)
        out.append(('glasses', Vg, Tg, np.broadcast_to(SH.lin3(sp.get('glasses_col', '#3A2E2E')), (len(Vg), 3)).copy(), 'cloth'))
    return out
