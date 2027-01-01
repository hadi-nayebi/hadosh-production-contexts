"""Set dressing for the people tests, in the painted targets' spirit (KF01, KF12, KF26): an ashlar facade with a deep
window reveal, a stone sill and louvred shutters folded back; a window box of blossoms; a lived-in room behind (shelf
with books, a trailing plant, a desk lamp, a framed picture), all pre-lit like the people.

Every variation is a rule on a fixed hash h() (no random generator): block lengths, block tints, book heights and
colours, blossom places (golden angle), leaf places along the stem."""
import math
import numpy as np
import lsdf as SD
import lshade as SH
import lprops as PR


def h(*k):
    v = 0.0
    for i, x in enumerate(k):
        v += x * (12.9898, 78.233, 37.719, 19.173, 53.47)[i % 5]
    v = math.sin(v) * 43758.5453
    return v - math.floor(v)


def hv(a, b, c=0.0):
    v = np.sin(a * 12.9898 + b * 78.233 + c * 37.719) * 43758.5453
    return v - np.floor(v)


STONE = '#CDB8B0'       # the facade (KF01/KF12: a warm lilac-grey limestone)
MORTAR = '#A8928E'


def ashlar_albedo(V, y_face, base=STONE, course=0.30, L0=0.52, L1=0.78, tint=0.06):
    """per-vertex albedo for an ashlar wall facing +y: courses of `course` m, blocks L0..L1 long (by the hash of
    course and index), alternate courses offset half a block; 11 mm mortar joints a value darker; each block tinted
    +-tint; a slow darkening toward the ground (weather)"""
    x, z = V[:, 0], V[:, 2]
    ci = np.floor(z / course)
    # block index along the course with varying lengths: use a cumulative pattern of period 4 blocks
    Ls = np.array([L0 + (L1 - L0) * h(k, 3.1) for k in range(4)])
    P = Ls.sum()
    xo = x + (ci % 2) * Ls[0] * 0.5 + ci * 0.173
    xm = np.mod(xo, P)
    edges = np.concatenate([[0.0], np.cumsum(Ls)])
    bi = np.searchsorted(edges, xm, side='right') - 1
    bstart = edges[np.clip(bi, 0, 3)]
    bend = edges[np.clip(bi + 1, 1, 4)]
    dx = np.minimum(xm - bstart, bend - xm)
    dz = np.minimum(z - ci * course, (ci + 1) * course - z)
    joint = (np.minimum(dx, dz) < 0.0055).astype(np.float32)
    blk = hv(ci, np.floor(xo / P) * 4 + bi)
    c0 = SH.lin3(base)
    cm = SH.lin3(MORTAR)
    t = (1.0 + tint * (blk - 0.5) * 2)[:, None]
    weather = (0.90 + 0.10 * np.clip(z / 3.0, 0, 1))[:, None]
    # a soft mottle within each block (two hashed lattices at 0.2 m)
    mot = (1.0 + 0.03 * (hv(np.floor(x / 0.2), np.floor(z / 0.2), 4.0) - 0.5))[:, None]
    col = c0[None, :] * t * weather * mot
    return col * (1 - joint[:, None]) + cm[None, :] * joint[:, None] * weather


def facade(name, y_out, x0, x1, z0, z1, win, thick=0.34, vox=0.012):
    """the wall's outer face at y = y_out (facing +y, the street), inner face at y_out - thick; one opening
    win = (xa, xb, za, zb) with a deep reveal, a proud stone sill and a lintel band"""
    xa, xb, za, zb = win
    yc = y_out - thick / 2

    def f(X, Y, Z):
        slab = SD.rbox(X, Y, Z, ((x0 + x1) / 2, yc, (z0 + z1) / 2), ((x1 - x0) / 2, thick / 2, (z1 - z0) / 2), 0.01)
        hole = SD.rbox(X, Y, Z, ((xa + xb) / 2, yc, (za + zb) / 2), ((xb - xa) / 2, thick, (zb - za) / 2), 0.018)
        d = SD.smax(slab, -hole, 0.012)
        # sill: 7 cm proud, 6 cm thick, 10 cm wider each side, a drip edge
        d = SD.smin(d, SD.rbox(X, Y, Z, ((xa + xb) / 2, y_out + 0.02, za - 0.035), ((xb - xa) / 2 + 0.10, 0.07, 0.035), 0.010), 0.004)
        # a lintel (keystone band) and a string course at the floor line above
        d = SD.smin(d, SD.rbox(X, Y, Z, ((xa + xb) / 2, y_out + 0.010, zb + 0.11), ((xb - xa) / 2 + 0.08, 0.025, 0.11), 0.008), 0.004)
        d = SD.smin(d, SD.rbox(X, Y, Z, ((x0 + x1) / 2, y_out + 0.018, zb + 0.55), ((x1 - x0) / 2, 0.04, 0.07), 0.015), 0.005)
        return d
    G = SD.Grid((x0 - 0.05, y_out - thick - 0.05, z0 - 0.05), (x1 + 0.05, y_out + 0.15, z1 + 0.05), vox)
    V, T = SD.mesh_from(G, f(G.X, G.Y, G.Z))
    alb = ashlar_albedo(V, y_out)
    # the reveal, sill and lintel are dressed stone (plain, slightly lighter)
    inrev = (V[:, 0] > xa - 0.12) & (V[:, 0] < xb + 0.12) & (V[:, 2] > za - 0.09) & (V[:, 2] < zb + 0.24)
    alb[inrev] = SH.lin3('#D8C6BC')
    return SH.add_part(name, V, T, alb, 'wall', cell=0.03)


def casement(name, y_in, xa, xb, za, zb, col='#EAE2D6', open_deg=70.0):
    """two casement leaves opened inward against the reveal (white painted frames with a glazing bar)"""
    w = (xb - xa) / 2
    for side, hx in (('L', xa), ('R', xb)):
        sg = 1 if side == 'L' else -1
        a = math.radians(open_deg)
        u = np.array([sg * math.cos(a), -math.sin(a), 0.0])       # along the leaf, from the hinge into the room
        o = np.array([hx, y_in, 0.0])

        def f(X, Y, Z, o=o, u=u):
            # leaf frame: a rectangle outline 4 cm wide, a mid bar; built in the leaf's plane
            px = (X - o[0]) * u[0] + (Y - o[1]) * u[1]
            n = np.array([-u[1], u[0], 0.0])
            py = (X - o[0]) * n[0] + (Y - o[1]) * n[1]
            pz = Z
            outer = SD.rbox(px, py, pz, (w / 2, 0.0, (za + zb) / 2), (w / 2, 0.022, (zb - za) / 2), 0.006)
            inner = SD.rbox(px, py, pz, (w / 2, 0.0, (za + zb) / 2), (w / 2 - 0.04, 0.05, (zb - za) / 2 - 0.04), 0.004)
            d = SD.smax(outer, -inner, 0.004)
            d = np.minimum(d, SD.rbox(px, py, pz, (w / 2, 0.0, (za + zb) / 2 + 0.12), (w / 2 - 0.02, 0.018, 0.016), 0.004))
            return d
        lo = np.minimum(o, o + u * w) - 0.06
        hi = np.maximum(o, o + u * w) + 0.06
        lo[2], hi[2] = za - 0.03, zb + 0.03
        PR.sdf_part(name + side, f, lo, hi, 0.006, col, cell=0.02)


def shutter(name, hinge_x, y_out, za, zb, width, side, col='#8E6E76', n_slats=None):
    """a louvred shutter folded back flat against the facade (KF01/KF12): a frame 6 cm wide, slats every 7 cm tilted
    35 deg, a mid rail; side = -1 opens to the left of the window, +1 to the right"""
    x0 = hinge_x if side > 0 else hinge_x - width
    x1 = x0 + width
    y = y_out + 0.025
    zc = (za + zb) / 2
    H = zb - za
    n = n_slats or int((H - 0.16) / 0.07)

    def f(X, Y, Z):
        outer = SD.rbox(X, Y, Z, ((x0 + x1) / 2, y, zc), (width / 2, 0.022, H / 2), 0.006)
        inner = SD.rbox(X, Y, Z, ((x0 + x1) / 2, y, zc), (width / 2 - 0.06, 0.05, H / 2 - 0.06), 0.004)
        d = SD.smax(outer, -inner, 0.004)
        d = np.minimum(d, SD.rbox(X, Y, Z, ((x0 + x1) / 2, y, zc), (width / 2 - 0.02, 0.020, 0.035), 0.005))   # mid rail
        R = SD.rot((1, 0, 0), 35.0)
        for i in range(n):
            zi = za + 0.08 + (i + 0.5) * (H - 0.16) / n
            if abs(zi - zc) < 0.05:
                continue
            d = np.minimum(d, SD.rbox(X, Y, Z, ((x0 + x1) / 2, y, zi), (width / 2 - 0.05, 0.004, 0.032), 0.003, R))
        return d
    PR.sdf_part(name, f, (x0 - 0.03, y - 0.06, za - 0.03), (x1 + 0.03, y + 0.06, zb + 0.03), 0.005, col, cell=0.02)


def window_box(name, xa, xb, z, y_out, n=26, flower='#E8A0B4', leaf='#5E7A5A'):
    """a planter on the sill with blossoms and leaves: places by the golden angle over the box (fixed), sizes by h()"""
    box = lambda X, Y, Z: SD.rbox(X, Y, Z, ((xa + xb) / 2, y_out + 0.08, z + 0.07), ((xb - xa) / 2 - 0.05, 0.08, 0.07), 0.01)
    PR.sdf_part(name + '_box', box, (xa, y_out - 0.05, z - 0.02), (xb, y_out + 0.2, z + 0.2), 0.008, '#7A5E58', cell=0.02)
    ga = math.pi * (3 - math.sqrt(5))
    L = []
    F = []
    for i in range(n):
        t = (i + 0.5) / n
        x = xa + 0.08 + (xb - xa - 0.16) * t
        r = 0.05 * math.sqrt(h(i, 1.1))
        a = i * ga
        p = np.array([x, y_out + 0.08 + r * math.cos(a), z + 0.17 + 0.07 * h(i, 2.3) + 0.04 * math.sin(a)])
        if i % 3 == 2:
            L.append((p, 0.030 + 0.010 * h(i, 4.4)))
        else:
            F.append((p + np.array([0, 0.03, 0.02]), 0.026 + 0.012 * h(i, 5.5)))

    def leaves(X, Y, Z):
        d = np.full(X.shape if hasattr(X, 'shape') else (1,), 1.0)
        for (p, r) in L:
            d = SD.smin(d, SD.ellipsoid(X, Y, Z, p, (r * 1.5, r, r * 0.6)), 0.01)
        return d

    def blooms(X, Y, Z):
        d = np.full(X.shape if hasattr(X, 'shape') else (1,), 1.0)
        for (p, r) in F:
            d = SD.smin(d, SD.sphere(X, Y, Z, p, r), 0.012)
        return d
    lo, hi = (xa, y_out - 0.05, z + 0.05), (xb, y_out + 0.26, z + 0.36)
    PR.sdf_part(name + '_leaves', leaves, lo, hi, 0.006, leaf, cell=0.02)
    PR.sdf_part(name + '_blooms', blooms, lo, hi, 0.006, flower, cell=0.02)


BOOKS = ['#8A4E4A', '#4E6A78', '#C9A46A', '#6E5A7E', '#A86E4E', '#5E7A62', '#D8C8AE', '#7A3E4E']


def shelf_with_books(name, x0, x1, y_wall, z, depth=0.24):
    """a wall shelf with books: widths 2.5-4.5 cm, heights 18-27 cm, colours from the book palette, all by h(); a
    gap and a leaning book every ninth, a small box at the end"""
    board = lambda X, Y, Z: SD.rbox(X, Y, Z, ((x0 + x1) / 2, y_wall + depth / 2, z - 0.015), ((x1 - x0) / 2, depth / 2, 0.015), 0.004)
    PR.sdf_part(name + '_board', board, (x0 - 0.02, y_wall - 0.02, z - 0.05), (x1 + 0.02, y_wall + depth + 0.02, z + 0.01), 0.006, '#6E4E3E', cell=0.03)
    x = x0 + 0.03
    i = 0
    while x < x1 - 0.18:
        w = 0.025 + 0.020 * h(i, 1.7)
        ht = 0.18 + 0.09 * h(i, 2.9)
        col = BOOKS[int(h(i, 3.3) * len(BOOKS)) % len(BOOKS)]
        lean = 12.0 if i % 9 == 8 else 0.0
        R = SD.rot((0, 1, 0), lean)
        c = np.array([x + w / 2, y_wall + 0.03 + 0.08, z + ht / 2])
        PR.sdf_part('%s_b%d' % (name, i), lambda X, Y, Z, c=c, w=w, ht=ht, R=R: SD.rbox(X, Y, Z, c, (w / 2, 0.08, ht / 2), 0.004, R),
                    c - 0.2, c + 0.2, 0.005, col, cell=0.02)
        x += w + (0.004 if i % 9 != 8 else 0.05)
        i += 1
    c = np.array([x1 - 0.09, y_wall + 0.12, z + 0.05])
    PR.sdf_part(name + '_box', lambda X, Y, Z: SD.rbox(X, Y, Z, c, (0.07, 0.08, 0.05), 0.006), c - 0.1, c + 0.1, 0.006, '#C8B49A', cell=0.02)


def trailing_plant(name, pot, n=22, leaf='#5E8A5E', pot_col='#B0705A'):
    """a pot on the shelf with a stem falling over its edge; leaves on the stem at fixed steps (angle by golden
    ratio, size tapering to the tip)"""
    pot = np.asarray(pot, float)
    PR.sdf_part(name + '_pot', lambda X, Y, Z: SD.smax(SD.capsule(X, Y, Z, pot, pot + (0, 0, 0.11), 0.06, 0.07),
                                                      -SD.capsule(X, Y, Z, pot + (0, 0, 0.05), pot + (0, 0, 0.2), 0.055), 0.004),
                pot - 0.1, pot + 0.2, 0.004, pot_col, cell=0.02)
    ga = math.pi * (3 - math.sqrt(5))
    pts = []
    for i in range(n):
        t = i / (n - 1)
        # the stem: up out of the pot, over the front edge, down
        p = pot + np.array([0.05 * math.sin(t * 3.0), 0.06 + 0.10 * math.sin(min(t, 0.5) * math.pi), 0.13 + 0.05 * math.sin(t * math.pi) - 0.55 * max(0.0, t - 0.25) ** 1.3])
        pts.append((p, i * ga, 0.045 * (1.0 - 0.45 * t)))

    def f(X, Y, Z):
        d = np.full(X.shape, 1.0)
        for (p, a, r) in pts:
            off = np.array([math.cos(a), 0.6 * math.sin(a), 0.2]) * r * 0.8
            d = SD.smin(d, SD.ellipsoid(X, Y, Z, p + off, (r, r * 0.55, r * 0.25), SD.rot((0, 0, 1), math.degrees(a))), 0.006)
        return d
    lo = pot - np.array([0.2, 0.1, 0.5]); hi = pot + np.array([0.2, 0.3, 0.3])
    PR.sdf_part(name + '_leaves', f, lo, hi, 0.005, leaf, cell=0.02)


def desk_lamp(name, base, head, shade_col='#E8B880'):
    """a desk lamp: round foot, a thin stem, a cone shade glowing from inside; returns the bulb position"""
    base = np.asarray(base, float); head = np.asarray(head, float)
    PR.sdf_part(name + '_stem', lambda X, Y, Z: SD.smin(SD.capsule(X, Y, Z, base, head, 0.008),
                                                       SD.rbox(X, Y, Z, base, (0.07, 0.07, 0.01), 0.008), 0.01),
                np.minimum(base, head) - 0.1, np.maximum(base, head) + 0.1, 0.004, '#6A5448', cell=0.02)
    sh = lambda X, Y, Z: SD.smax(np.abs(SD.capsule(X, Y, Z, head + (0, 0, 0.06), head - (0, 0, 0.05), 0.06, 0.11)) - 0.003,
                                 np.abs(Z - head[2] - 0.005) - 0.055, 0.003)
    PR.sdf_part(name + '_shade', sh, head - 0.14, head + 0.14, 0.003, SH.lin3(shade_col) * 1.05, 'glow')
    PR.sdf_part(name + '_bulb', lambda X, Y, Z: SD.sphere(X, Y, Z, head - (0, 0, 0.01), 0.025), head - 0.04, head + 0.04, 0.003,
                SH.lin3('#FFE6B8') * 3.0, 'glow')
    return head - np.array([0, 0, 0.02])


def picture(name, c, w, hgt, col_frame='#6E5040', col_art=('#C89A7A', '#7A8AA8')):
    """a framed picture on the back wall (a simple two-band landscape inside a wood frame)"""
    c = np.asarray(c, float)
    fr = lambda X, Y, Z: SD.smax(SD.rbox(X, Y, Z, c, (w / 2, 0.012, hgt / 2), 0.004), -SD.rbox(X, Y, Z, c + (0, 0.02, 0), (w / 2 - 0.03, 0.02, hgt / 2 - 0.03), 0.002), 0.002)
    PR.sdf_part(name + '_frame', fr, c - (w, 0.05, hgt), c + (w, 0.05, hgt), 0.004, col_frame, cell=0.02)
    PR.quad(name + '_sky', c + (0, 0.004, hgt * 0.12), (1, 0, 0), (0, 0, 1), w - 0.06, hgt * 0.5 - 0.03, col_art[0], nu=4, nv=4)
    PR.quad(name + '_land', c + (0, 0.004, -hgt * 0.2), (1, 0, 0), (0, 0, 1), w - 0.06, hgt * 0.36, col_art[1], nu=4, nv=4)


def branch(name, a, b, n=16, leaf='#4E6248', bark='#4A3A38', spread=0.28):
    """a foreground branch from a toward b with leaves along its last two thirds (KF01's framing leaves): leaf i sits
    at t = 0.33 + 0.67 i/n, turned by the golden angle round the branch, size tapering to the tip"""
    a = np.asarray(a, float); b = np.asarray(b, float)
    ax = b - a; L = np.linalg.norm(ax); ax /= L
    t1 = np.cross(ax, (0.0, 1.0, 0.0)); t1 /= np.linalg.norm(t1)
    t2 = np.cross(ax, t1)
    ga = math.pi * (3 - math.sqrt(5))
    leaves = []
    for i in range(n):
        t = 0.33 + 0.67 * i / max(n - 1, 1)
        ang = i * ga
        off = (math.cos(ang) * t1 + math.sin(ang) * t2) * spread * (0.6 + 0.4 * h(i, 2.2))
        leaves.append((a + ax * L * t + off, 0.042 * (1.0 - 0.35 * t) * (0.85 + 0.3 * h(i, 3.7)), ang))   # v2: smaller (0.07 read as cactus pads)

    def fb(X, Y, Z):
        return SD.capsule(X, Y, Z, a, b, 0.035, 0.012)

    def fl(X, Y, Z):
        d = np.full(X.shape, 1.0)
        for (p, r, ang) in leaves:
            d = np.minimum(d, SD.ellipsoid(X, Y, Z, p, (r * 2.0, r * 0.75, r * 0.2), SD.rot((0, 0, 1), math.degrees(ang)) @ SD.rot((1, 0, 0), 60.0)))
        return d
    lo = np.minimum(a, b) - spread - 0.2; hi = np.maximum(a, b) + spread + 0.2
    PR.sdf_part(name + '_bark', fb, lo, hi, 0.01, bark, cell=0.03)
    PR.sdf_part(name + '_leaves', fl, lo, hi, 0.008, leaf, cell=0.03)
