"""Quadrillion key frames: the shared world (city, river, coast, deck, sky, region) as grey-box meshes."""
import math
import numpy as np
import bpy
import kfw as K
import geo as G
from kfw import lin, mix, Geo, h01

C = dict(
    ground=lin('#3C383B'), street=lin('#353235'), pave=lin('#47424A'), grass=lin('#4A5444'), grass_far=lin('#434B40'),
    water=lin('#59627F'), water_lit=lin('#7C7A92'), sea=lin('#4A506A'), embank=lin('#6A6262'),
    new=lin('#7E7672'), new2=lin('#8A817A'), mid_ochre=lin('#86705A'), mid_sage=lin('#6E7462'), mid_cream=lin('#8C8272'),
    brick=lin('#7C4E40'), brick2=lin('#6E463C'), slate=lin('#4A4248'), roof=lin('#4C484E'), roof_plant=lin('#5A565C'),
    win_lit=lin('#F0CF98'), win_lit2=lin('#E6B880'), win_tv=lin('#A9B8C8'), win_dark=lin('#38333A'),
    tree=lin('#3E4A3C'), tree2=lin('#46523F'), trunk=lin('#3A302C'), lamp=lin('#F6DCA6'), car=lin('#4E4C56'),
    car_light=lin('#F8E6C0'), crane=lin('#8C6E52'), container=[lin('#7A5048'), lin('#5A6A72'), lin('#8A7A54'), lin('#5E6A56')],
    hills=lin('#4C4652'), suburb=lin('#5A5254'),
    # the deck
    under_core=lin('#4A3C44'), under_seam=lin('#86591A'), under_far=lin('#6E5560'), under_belly=lin('#7A5A3C'),
    face_top=lin('#EAD8D0'), face_foot=lin('#5A4A58'), face_lobe=lin('#5E4D58'), face_crease=lin('#9A8C9E'),
    top_cap=lin('#DCC6C2'), top_trough=lin('#8C7686'), top_glow=lin('#C9A07A'),
    honey=lin('#E8A94A'), thread=lin('#A9783C'), bead=lin('#FFE9C0'), cream=lin('#FCF3E0'), ink=lin('#3A2E26'),
    paper=lin('#EFE6D2'), strip=lin('#D8C4A8'), electric=lin('#CFE0F2'),
    land_night=lin('#2A2A31'), sea_night=lin('#1E2130'),
)


# ------------------------------------------------------------------ ground, river, embankments
def build_ground():
    g = Geo()
    # local land (west of the quay) and the sea
    g.face([(-12000, -14000, 0), (G.QUAY_X, -14000, 0), (G.QUAY_X, 14000, 0), (-12000, 14000, 0)], C['ground'], lit=False)
    g.face([(G.QUAY_X, -30000, -0.5), (30000, -30000, -0.5), (30000, 30000, -0.5), (G.QUAY_X, 30000, -0.5)], C['sea'], lit=False)
    # river water and its walls, in 10 m slices
    xs = np.arange(-6000, G.QUAY_X + 1, 10.0)
    for x0, x1 in zip(xs[:-1], xs[1:]):
        y0a, y0b = G.river_y(x0) - G.river_w(x0), G.river_y(x0) + G.river_w(x0)
        y1a, y1b = G.river_y(x1) - G.river_w(x1), G.river_y(x1) + G.river_w(x1)
        # water a little lighter toward the west (it mirrors the afterglow)
        wc = mix(C['water'], C['water_lit'], min(1.0, max(0.0, (-x0 - 200) / 2500.0)) * 0.6)
        g.face([(x0, y0a, 0.3), (x1, y1a, 0.3), (x1, y1b, 0.3), (x0, y0b, 0.3)], wc, lit=False)
        if x0 > -2600:
            for side in (-1, 1):
                ya0 = G.river_y(x0) + side * G.river_w(x0); ya1 = G.river_y(x1) + side * G.river_w(x1)
                yb0 = G.bank_line(x0, side); yb1 = G.bank_line(x1, side)
                # quay top (promenade + road), raised 3 m over the water
                g.face([(x0, ya0, 3), (x1, ya1, 3), (x1, yb1, 3), (x0, yb0, 3)] if side > 0 else
                       [(x0, yb0, 3), (x1, yb1, 3), (x1, ya1, 3), (x0, ya0, 3)], C['pave'], lit=False)
                # the river wall
                pts = [(x0, ya0, 0.3), (x1, ya1, 0.3), (x1, ya1, 3), (x0, ya0, 3)]
                if side < 0:
                    pts = [(x1, ya1, 0.3), (x0, ya0, 0.3), (x0, ya0, 3), (x1, ya1, 3)]
                g.face(pts, C['embank'])
    # city streets base slightly above ground
    g.face([(-2600, -1600, 0.05), (G.QUAY_X, -1600, 0.05), (G.QUAY_X, 1600, 0.05), (-2600, 1600, 0.05)], C['street'], lit=False)
    # meadows on the south bank
    x0, x1 = G.MEADOWS
    xs = np.arange(x0, x1 + 1, 20.0)
    for a, b in zip(xs[:-1], xs[1:]):
        g.face([(a, -700, 0.15), (b, -700, 0.15), (b, G.bank_line(b, -1), 0.15), (a, G.bank_line(a, -1), 0.15)], C['grass'], lit=False)
    # paths across the meadows (lighter lines)
    for i in range(3):
        px = x0 + 120 + i * 170
        g.face([(px, -690, 0.2), (px + 4, -690, 0.2), (px + 30, G.bank_line(px, -1), 0.2), (px + 26, G.bank_line(px, -1), 0.2)], C['pave'], lit=False)
    # hills to the west: a low ridge, 60-140 m, 7-11 km out
    hg = Geo()
    ys = np.linspace(-20000, 20000, 81)
    xs = np.linspace(-11000, -6500, 10)
    def hz(x, y):
        t = (x + 6500) / -4500.0
        return max(0.0, math.sin(math.pi * min(1, t) ** 0.8)) * (90 + 50 * math.sin(y / 2300.0) + 20 * math.sin(y / 700.0 + 1))
    for i in range(len(xs) - 1):
        for j in range(len(ys) - 1):
            p = [(xs[i], ys[j]), (xs[i + 1], ys[j]), (xs[i + 1], ys[j + 1]), (xs[i], ys[j + 1])]
            hg.face([(x, y, hz(x, y)) for x, y in p], C['hills'])
    K.to_mesh('ground', g)
    K.to_mesh('hills', hg)


# ------------------------------------------------------------------ buildings
def windows(g, x0, x1, y0, y1, z0, z1, floor_h, face, seed, lit_frac=0.45, pitch=3.6, ww=1.5, wh=1.6, sill=0.9):
    """window quads on one face of a box ('s','n','e','w'), offset 0.06 m outward"""
    nf = int((z1 - z0 - 0.5) // floor_h)
    if face in 'sn':
        L = x1 - x0; nwin = max(1, int(L // pitch))
        off = (L - nwin * pitch) / 2 + pitch / 2
        y = y0 - 0.06 if face == 's' else y1 + 0.06
        for f in range(nf):
            zb = z0 + f * floor_h + sill
            for k in range(nwin):
                xc = x0 + off + k * pitch
                r = h01(seed, f, k, 7)
                col = C['win_lit'] if r < lit_frac * 0.86 else (C['win_tv'] if r < lit_frac else C['win_dark'])
                if r < lit_frac * 0.3:
                    col = C['win_lit2']
                if face == 's':
                    g.face([(xc - ww / 2, y, zb), (xc + ww / 2, y, zb), (xc + ww / 2, y, zb + wh), (xc - ww / 2, y, zb + wh)], col, lit=False)
                else:
                    g.face([(xc + ww / 2, y, zb), (xc - ww / 2, y, zb), (xc - ww / 2, y, zb + wh), (xc + ww / 2, y, zb + wh)], col, lit=False)
    else:
        L = y1 - y0; nwin = max(1, int(L // pitch))
        off = (L - nwin * pitch) / 2 + pitch / 2
        x = x1 + 0.06 if face == 'e' else x0 - 0.06
        for f in range(nf):
            zb = z0 + f * floor_h + sill
            for k in range(nwin):
                yc = y0 + off + k * pitch
                r = h01(seed, f, k, 9)
                col = C['win_lit'] if r < lit_frac * 0.86 else (C['win_tv'] if r < lit_frac else C['win_dark'])
                if r < lit_frac * 0.3:
                    col = C['win_lit2']
                if face == 'e':
                    g.face([(x, yc - ww / 2, zb), (x, yc + ww / 2, zb), (x, yc + ww / 2, zb + wh), (x, yc - ww / 2, zb + wh)], col, lit=False)
                else:
                    g.face([(x, yc + ww / 2, zb), (x, yc - ww / 2, zb), (x, yc - ww / 2, zb + wh), (x, yc + ww / 2, zb + wh)], col, lit=False)


def gable(g, x0, x1, y0, y1, z, rise, col, along='x'):
    """pitched roof over a box top; ridge along x or y"""
    if along == 'x':
        ym = (y0 + y1) / 2
        g.face([(x0, y0, z), (x1, y0, z), (x1, ym, z + rise), (x0, ym, z + rise)], col)
        g.face([(x1, y1, z), (x0, y1, z), (x0, ym, z + rise), (x1, ym, z + rise)], col)
        g.face([(x0, y1, z), (x0, y0, z), (x0, ym, z + rise)], col)
        g.face([(x1, y0, z), (x1, y1, z), (x1, ym, z + rise)], col)
    else:
        xm = (x0 + x1) / 2
        g.face([(x1, y0, z), (x1, y1, z), (xm, y1, z + rise), (xm, y0, z + rise)], col)
        g.face([(x0, y1, z), (x0, y0, z), (xm, y0, z + rise), (xm, y1, z + rise)], col)
        g.face([(x0, y0, z), (x1, y0, z), (xm, y0, z + rise)], col)
        g.face([(x1, y1, z), (x0, y1, z), (xm, y1, z + rise)], col)


ROOFS = []     # (x, y, roof z, district) for rain threads


def excluded(x0, x1, y0, y1):
    """True where a lot must stay empty (river, meadows, plant, harbour, hero sites)"""
    for xx in (x0, (x0 + x1) / 2, x1):
        for side in (-1, 1):
            b = G.bank_line(xx, side)
            if side > 0 and y0 < b and y1 > G.river_y(xx):
                return True
            if side < 0 and y1 > b and y0 < G.river_y(xx):
                return True
    if G.MEADOWS[0] < x1 and x0 < G.MEADOWS[1] and y1 < G.river_y((x0 + x1) / 2) and y0 > -720:
        return True
    if G.PLANT['x0'] - 160 < x1 and G.PLANT['y0'] - 420 < y1 and y0 < G.PLANT['y1'] + 120:
        return True        # the station's grounds run down to the sea: coal yard, cooling-water inlet, no blocks
    for (a, b), (c, d) in [(p, q) for L in G.PYLONS for p, q in zip(L[:-1], L[1:])]:
        # keep the pylon corridors clear (20 m either side)
        for t in (0.0, 0.25, 0.5, 0.75, 1.0):
            px, py = a + (c - a) * t, b + (d - b) * t
            if x0 - 20 < px < x1 + 20 and y0 - 20 < py < y1 + 20:
                return True
    hx0, hx1, hy0, hy1 = G.HARBOUR
    if hx0 < x1 and x0 < hx1 and hy0 < y1 and y0 < hy1:
        return True
    bx0, bx1, by0, by1, _ = G.BLOCK
    if bx0 - 6 < x1 and x0 < bx1 + 6 and by0 - 1 < y1 and y0 < by1 + 8:
        return True
    o = G.OFFICE
    if o['x0'] - 4 < x1 and x0 < o['x1'] + 4 and o['y0'] - 1 < y1 and y0 < o['y1'] + 6:
        return True
    if x1 > G.QUAY_X - 18:
        return True
    return False


def district(x):
    if x > G.NEW_TOWN[0]:
        return 'new'
    if x > G.MID_CITY[0]:
        return 'mid'
    if x > G.OLD_TOWN[0]:
        return 'old'
    return 'sub'


def building(g, gw, x0, x1, y0, y1, h, dist, seed, with_windows):
    fh = 3.2 if dist != 'old' else 3.6
    if dist == 'new':
        col = mix(C['new'], C['new2'], h01(seed, 1))
    elif dist == 'mid':
        col = [C['mid_ochre'], C['mid_sage'], C['mid_cream']][int(h01(seed, 2) * 3)]
    elif dist == 'old':
        col = mix(C['brick'], C['brick2'], h01(seed, 3))
    else:
        col = C['suburb']
    # ground floor slightly darker plinth with shopfronts (new town and mid city)
    g.box(x0, x1, y0, y1, 0, h, col, sides='nsewt', cols={'t': C['roof']})
    if dist == 'new' and h > 20 and h01(seed, 5) < 0.6:
        # set-back top storey
        g.box(x0 + 3, x1 - 3, y0 + 3, y1 - 3, h, h + 3.2, col, cols={'t': C['roof']})
    if dist in ('new', 'mid'):
        # roof plant / water tank
        if h01(seed, 6) < 0.7:
            cx = x0 + (x1 - x0) * (0.3 + 0.4 * h01(seed, 7)); cy = y0 + (y1 - y0) * (0.3 + 0.4 * h01(seed, 8))
            g.box(cx - 2.5, cx + 2.5, cy - 2, cy + 2, h, h + 2.6, C['roof_plant'])
        # cornice
        g.box(x0 - 0.4, x1 + 0.4, y0 - 0.4, y1 + 0.4, h - 0.6, h, mix(col, C['cream'], 0.12))
    if dist == 'old':
        gable(g, x0, x1, y0, y1, h, min(6.0, (y1 - y0) * 0.35), C['slate'], along='x' if (x1 - x0) > (y1 - y0) else 'y')
        if h01(seed, 9) < 0.6:  # chimney
            cx = x0 + (x1 - x0) * 0.25
            g.box(cx - 0.8, cx + 0.8, y0 + 2, y0 + 3.4, h, h + 5.5, C['brick2'])
    if with_windows:
        lit = 0.45 if dist != 'sub' else 0.3
        for f in 'nsew':
            windows(gw, x0, x1, y0, y1, 0.0 if dist == 'old' else 4.0, h - 0.8, fh, f, seed * 4 + 'nsew'.index(f),
                    lit_frac=lit, pitch=3.6 if dist != 'old' else 3.2, ww=1.5 if dist != 'old' else 1.1,
                    wh=1.6 if dist != 'old' else 1.8)
    ROOFS.append(((x0 + x1) / 2, (y0 + y1) / 2, h + (3.2 if dist == 'old' else 0.0), dist, (x1 - x0) * (y1 - y0)))


def build_city():
    g = Geo(); gw = Geo(); gfar = Geo()
    sx, sy, street = 72.0, 60.0, 13.0
    seed = 0
    for i, X in enumerate(np.arange(-2600, 60, sx)):
        for j, Y in enumerate(np.arange(-1500, 1500, sy)):
            bx0, bx1 = X + street / 2, X + sx - street / 2
            by0, by1 = Y + street / 2, Y + sy - street / 2
            dist = district((bx0 + bx1) / 2)
            # trim the block to the bank line where it meets the river
            for side in (-1, 1):
                b = max(G.bank_line(x, side) for x in (bx0, (bx0 + bx1) / 2, bx1)) if side > 0 else \
                    min(G.bank_line(x, side) for x in (bx0, (bx0 + bx1) / 2, bx1))
                r = G.river_y((bx0 + bx1) / 2)
                if side > 0 and by0 < b and by1 > b and (by0 + by1) / 2 > r:
                    by0 = b
                if side < 0 and by1 > b and by0 < b and (by0 + by1) / 2 < r:
                    by1 = b
            if by1 - by0 < 10:
                continue
            # lots along x
            nl = 2 + int(h01(i, j, 1) * 3) if dist != 'sub' else 1
            edges = [bx0] + [bx0 + (bx1 - bx0) * (k + 0.15 * (h01(i, j, k, 2) - 0.5) + 0.0) / nl for k in range(1, nl)] + [bx1]
            for k in range(nl):
                lx0, lx1 = edges[k] + 0.0, edges[k + 1]
                # deep blocks split into front and back
                halves = [(by0, by1)] if by1 - by0 < 30 or dist == 'sub' else [(by0, (by0 + by1) / 2 - 2), ((by0 + by1) / 2 + 2, by1)]
                for hh, (ly0, ly1) in enumerate(halves):
                    seed += 1
                    if excluded(lx0, lx1, ly0, ly1):
                        continue
                    r = h01(i, j, k, hh, 3)
                    if dist == 'new':
                        h = 19 + 11 * r
                        if abs(ly0 - G.bank_line((lx0 + lx1) / 2, 1)) < 1 or abs(ly1 - G.bank_line((lx0 + lx1) / 2, -1)) < 1:
                            h = 24 + 6 * r  # river fronts: a steady 7-9 storey line
                    elif dist == 'mid':
                        h = 13 + 8 * r
                    elif dist == 'old':
                        h = 10 + 6 * r
                    else:
                        h = 7 + 5 * r
                    near_river = abs((ly0 + ly1) / 2 - G.river_y((lx0 + lx1) / 2)) < 420 and (lx0 + lx1) / 2 > -2300
                    building(gfar if dist == 'sub' else g, gw, lx0 + 0.5, lx1 - 0.5, ly0 + 0.5, ly1 - 0.5, h, dist, seed, near_river)
    # landmark towers (skyline variety; never brighter than a token)
    for n, (x, y, h) in enumerate(G.LANDMARKS):
        w = 16 + 6 * h01(n, 4)
        building(g, gw, x - w, x + w, y - w * 0.7, y + w * 0.7, h, 'new', 9000 + n, True)
        g.box(x - w * 0.6, x + w * 0.6, y - w * 0.45, y + w * 0.45, h, h + 9, mix(C['new2'], C['cream'], 0.1))
    # suburbs beyond the city: lower, no windows, out to 6 km
    for i, X in enumerate(np.arange(-6000, -2600, 120)):
        for j, Y in enumerate(np.arange(-4000, 4000, 110)):
            if h01(i, j, 77) < 0.35:
                continue
            cx, cy = X + 60, Y + 55
            if abs(cy - G.river_y(cx)) < 80:
                continue
            w = 25 + 25 * h01(i, j, 78)
            building(gfar, gw, cx - w, cx + w, cy - w * 0.6, cy + w * 0.6, 7 + 6 * h01(i, j, 79), 'sub', 50000 + i * 100 + j, False)
    for X in np.arange(-2600, 40, 140):
        for Y in list(np.arange(-4000, -1500, 120)) + list(np.arange(1500, 4000, 120)):
            if h01(int(X), int(Y), 5) < 0.3 or X > -40:
                continue
            w = 24 + 20 * h01(int(X), int(Y), 6)
            building(gfar, gw, X - w, X + w, Y - w * 0.6, Y + w * 0.6, 9 + 10 * h01(int(X), int(Y), 7), 'sub', int(X * 7 + Y), False)
    K.to_mesh('city', g)
    K.to_mesh('city_windows', gw)
    K.to_mesh('city_far', gfar)


def build_trees_lamps_bridges():
    g = Geo()
    for side in (-1, 1):
        for x in np.arange(-2300, -20, 13.0):
            if G.MEADOWS[0] < x < G.MEADOWS[1] and side < 0:
                continue
            if any(abs(x - b) < 14 for b in G.BRIDGES):
                continue
            if side > 0 and -1380 < x < -1318:
                continue      # a small square opens on the lane in front of the 2017 building: no trees there
            y = G.river_y(x) + side * (G.river_w(x) + 4.0)
            r = 3.2 + 0.8 * h01(int(x), side, 1)
            col = C['tree'] if h01(int(x), side, 2) < 0.5 else C['tree2']
            g.rod((x, y, 3), (x, y, 6.5), 0.22, 0.18, C['trunk'], n=5)
            g.sphere((x, y, 8.2 + r * 0.3), r, col, nu=8, nv=5, sz=1.05)
    # trees on the meadows: clumps
    for k in range(70):
        x = G.MEADOWS[0] + 30 + (G.MEADOWS[1] - G.MEADOWS[0] - 60) * h01(k, 11)
        y = -680 + (G.bank_line(x, -1) + 640) * h01(k, 12)
        r = 4 + 3 * h01(k, 13)
        g.rod((x, y, 0), (x, y, 4), 0.3, 0.25, C['trunk'], n=5)
        g.sphere((x, y, 5 + r * 0.6), r, C['tree2'], nu=8, nv=5)
    K.to_mesh('trees', g)
    lg = Geo()
    # street lamps along both quays in the new town and the old town lane
    for side in (-1, 1):
        for x in np.arange(-2200, -30, 26.0):
            y = G.river_y(x) + side * (G.river_w(x) + 9.0)
            lg.rod((x, y, 3), (x, y, 8.2), 0.09, 0.07, C['car'], n=4)
            lg.box(x - 0.35, x + 0.35, y - 0.35, y + 0.35, 8.0, 8.7, C['lamp'], lit=False)
    K.to_mesh('lamps', lg, haze=True)
    bg = Geo()
    for bx in G.BRIDGES:
        y0, y1 = G.bank_line(bx, -1) + 4, G.bank_line(bx, 1) - 4
        bg.box(bx - 9, bx + 9, y0, y1, 6.5, 8.0, lin('#6A6064'), sides='nsewtb')
        bg.box(bx - 9, bx - 8.4, y0, y1, 8.0, 9.2, lin('#7A7070'))
        bg.box(bx + 8.4, bx + 9, y0, y1, 8.0, 9.2, lin('#7A7070'))
        for k in range(1, 4):
            py = y0 + (y1 - y0) * k / 4
            bg.box(bx - 6, bx + 6, py - 2, py + 2, 0.3, 6.5, lin('#5E5658'))
        # cars on the bridge with headlights
        for k in range(3):
            cy = y0 + (y1 - y0) * (0.2 + 0.3 * k)
            bg.box(bx - 5 + 4 * (k % 2), bx - 3 + 4 * (k % 2), cy - 2.2, cy + 2.2, 8.0, 9.5, C['car'])
    K.to_mesh('bridges', bg)


def build_harbour():
    g = Geo()
    hx0, hx1, hy0, hy1 = G.HARBOUR
    g.box(hx0, hx1, hy0, hy1, 0, 2.5, lin('#4E4A4C'), sides='nsewt')
    # warehouses
    for k in range(4):
        x0 = hx0 + 20 + k * 70
        g.box(x0, x0 + 50, hy0 + 40, hy0 + 140, 2.5, 13, lin('#6C625A'), cols={'t': lin('#4E4A4E')})
    # container stacks
    for k in range(24):
        x = -150 + (k % 8) * 16; y = -360 + (k // 8) * 30
        for s in range(1 + int(h01(k, 3) * 3)):
            g.box(x, x + 12, y, y + 2.6, 2.5 + s * 2.6, 5.1 + s * 2.6, C['container'][int(h01(k, s) * 4)])
    # three cranes on the quay edge, booms out over the water
    for n, y in enumerate((-140.0, -230.0, -320.0)):
        x = 25.0
        for dx in (-6, 6):
            for dy in (-5, 5):
                g.rod((x + dx, y + dy, 2.5), (x + dx * 0.7, y + dy * 0.7, 34), 0.6, 0.5, C['crane'], n=4)
        g.box(x - 8, x + 8, y - 6, y + 6, 34, 40, C['crane'])
        boom = 42.0 if n != 1 else 30.0
        g.box(x - 30, x + boom, y - 1.2, y + 1.2, 40, 42.5, C['crane'])
        g.rod((x + boom - 4, y, 40), (x + boom - 4, y, 20), 0.15, 0.15, lin('#3A3438'), n=4)
    # a ship at the quay (hull, deck house with lit windows)
    g.box(45, 68, -320, -190, -0.5, 9, lin('#3C3A44'), sides='nsewt', cols={'t': lin('#5A5258')})
    g.box(48, 65, -315, -290, 9, 21, lin('#D0C6BE'))
    for z in (12, 15, 18):
        g.face([(65.06, -313, z), (65.06, -292, z), (65.06, -292, z + 1.4), (65.06, -313, z + 1.4)], C['win_lit'], lit=False)
    # breakwater and lighthouse
    pts = [(40, -470), (150, -440), (280, -380), (430, -300)]
    for (a, b), (c, d) in zip(pts[:-1], pts[1:]):
        L = math.hypot(c - a, d - b); ux, uy = (c - a) / L, (d - b) / L; nx, ny = -uy * 7, ux * 7
        g.face([(a - nx, b - ny, 3), (c - nx, d - ny, 3), (c + nx, d + ny, 3), (a + nx, b + ny, 3)], lin('#5E585A'), lit=False)
        g.face([(c + nx, d + ny, 0), (a + nx, b + ny, 0), (a + nx, b + ny, 3), (c + nx, d + ny, 3)], lin('#6A6264'))
    # the rocky point south of the harbour and its light
    hx, hy, rx, ry, hh = G.HEADLAND
    na, nr = 28, 6
    for i in range(na):
        for k in range(nr):
            pts = []
            for (ii, kk) in ((i, k), (i + 1, k), (i + 1, k + 1), (i, k + 1)):
                a = 2 * math.pi * ii / na
                rr = 1 - kk / nr
                wob = 1 + 0.12 * math.sin(3 * a + 1) + 0.07 * math.sin(7 * a)
                pts.append((hx + rx * rr * wob * math.cos(a) - (220 if math.cos(a) < -0.3 else 0) * rr, hy + ry * rr * wob * math.sin(a),
                            hh * (1 - rr ** 1.6) * (0.8 + 0.2 * math.sin(5 * a)) if kk > 0 else 0.0))
            g.face(pts[::-1], mix(lin('#4E4A44'), lin('#5E6A4E'), kk / nr))
    hlx, hly = G.HEAD_LIGHT
    hz0 = hh * 0.55
    g.rod((hlx, hly, hz0), (hlx, hly, hz0 + 24), 3.6, 2.6, lin('#DCD4D0'), n=12)
    g.rod((hlx, hly, hz0 + 9), (hlx, hly, hz0 + 12), 3.25, 3.1, lin('#8A3A34'), n=12, caps=False)
    g.rod((hlx, hly, hz0 + 24), (hlx, hly, hz0 + 27), 2.0, 2.0, lin('#FFF0C8'), n=10)
    g.rod((hlx, hly, hz0 + 27), (hlx, hly, hz0 + 29), 2.5, 0.4, lin('#5A4A48'), n=10)
    g.box(hlx - 12, hlx - 4, hly - 5, hly + 5, hz0 - 2, hz0 + 5, lin('#D8D0C8'))
    lx, ly = G.LIGHTHOUSE
    g.rod((lx, ly, 3), (lx, ly, 29), 4.2, 3.0, lin('#D8D0CC'), n=12)
    g.rod((lx, ly, 13), (lx, ly, 16), 3.75, 3.6, lin('#8A3A34'), n=12, caps=False)
    g.rod((lx, ly, 29), (lx, ly, 32.5), 2.2, 2.2, lin('#FFF0C8'), n=10)
    g.rod((lx, ly, 32.5), (lx, ly, 34.5), 2.8, 0.4, lin('#5A4A48'), n=10)
    K.to_mesh('harbour', g)
    # the ferry, out at sea, heading for the river mouth
    f = Geo()
    fx, fy = 820.0, -760.0
    f.obox((fx, fy, 2.5), (-0.8, 0.6, 0), (-0.6, -0.8, 0), (0, 0, 1), 30, 7, 3.5, lin('#E6DED8'))
    f.obox((fx + 2, fy - 1.5, 8.0), (-0.8, 0.6, 0), (-0.6, -0.8, 0), (0, 0, 1), 18, 5.5, 2.2, lin('#D2C8C2'))
    for s in (-1, 1):
        for k in range(8):
            t = -14 + k * 4
            cx = fx + 2 + t * -0.8 + s * 5.6 * -0.6
            cy = fy - 1.5 + t * 0.6 + s * 5.6 * -0.8
            f.obox((cx, cy, 8.2), (-0.8, 0.6, 0), (-0.6, -0.8, 0), (0, 0, 1), 1.3, 0.12, 0.8, C['win_lit'], lit=False)
    K.to_mesh('ferry', f)


# ------------------------------------------------------------------ the power station and its grid
def build_plant():
    g = Geo()
    P = G.PLANT
    brick = lin('#7A4A3E')
    g.box(P['x0'], P['x1'], P['y0'], P['y1'], 0, P['h'], brick, cols={'t': lin('#4A4046')})
    # sawtooth roof lights
    for k in range(6):
        x = P['x0'] + 8 + k * 20
        g.face([(x, P['y0'] + 2, P['h']), (x + 12, P['y0'] + 2, P['h']), (x + 12, P['y1'] - 2, P['h']), (x, P['y1'] - 2, P['h'])], lin('#4A4046'))
        g.face([(x + 12, P['y0'] + 2, P['h']), (x + 12, P['y1'] - 2, P['h']), (x + 12, P['y1'] - 2, P['h'] + 6), (x + 12, P['y0'] + 2, P['h'] + 6)], C['win_lit'], lit=False)
        g.face([(x, P['y0'] + 2, P['h']), (x + 12, P['y0'] + 2, P['h'] + 6), (x + 12, P['y1'] - 2, P['h'] + 6), (x, P['y1'] - 2, P['h'])], lin('#544A50'))
    # tall arched windows on the north and east faces (lit in line 22)
    gw = Geo()
    for k in range(11):
        x = P['x0'] + 8 + k * 11.5
        gw.face([(x + 4, P['y1'] + 0.1, 6), (x, P['y1'] + 0.1, 6), (x, P['y1'] + 0.1, 26), (x + 4, P['y1'] + 0.1, 26)], C['win_lit'], lit=False)
        gw.face([(x, P['y0'] - 0.1, 6), (x + 4, P['y0'] - 0.1, 6), (x + 4, P['y0'] - 0.1, 26), (x, P['y0'] - 0.1, 26)], C['win_lit'], lit=False)
    for k in range(4):
        y = P['y0'] + 8 + k * 12
        gw.face([(P['x1'] + 0.1, y, 6), (P['x1'] + 0.1, y + 4, 6), (P['x1'] + 0.1, y + 4, 26), (P['x1'] + 0.1, y, 26)], C['win_lit'], lit=False)
    # boiler house to the west, conveyor, coal yard
    g.box(P['x0'] - 45, P['x0'], P['y0'] + 4, P['y1'] - 4, 0, 48, lin('#6E443A'), cols={'t': lin('#4A4046')})
    g.box(P['x0'] - 140, P['x0'] - 70, P['y0'] - 40, P['y1'] + 10, 0, 6, lin('#2E2B2E'))
    g.obox((P['x0'] - 60, P['y1'] - 10, 26), (0.85, 0, 0.52), (0, 1, 0), (-0.52, 0, 0.85), 36, 2, 2, lin('#5A5054'))
    for sx, sy in P['stacks']:
        g.rod((sx, sy, 0), (sx, sy, P['stack_h']), 7.0, 4.2, lin('#8A7E7A'), n=14)
        for z in (P['stack_h'] - 12, P['stack_h'] - 4):
            g.rod((sx, sy, z), (sx, sy, z + 1.5), 4.6, 4.6, lin('#5C3A34'), n=14, caps=False)
    # substation: gantries and transformers
    sx, sy = G.SUBSTATION
    g.box(G.PLANT['x0'] - 20, G.PLANT['x1'] + 30, G.PLANT['y0'] - 40, G.PLANT['y1'] + 50, 0, 0.4, lin('#45403F'), sides='t')
    for k in range(4):
        g.box(sx - 18 + k * 10, sx - 13 + k * 10, sy - 14, sy - 6, 0, 5, lin('#6A6A70'))
        g.rod((sx - 16 + k * 10, sy - 20, 0), (sx - 16 + k * 10, sy - 20, 16), 0.4, 0.4, lin('#8A8A92'), n=4)
    g.box(sx - 20, sx + 22, sy - 20.4, sy - 19.6, 15, 16, lin('#8A8A92'))
    for k, (hx, hy, r) in enumerate(((-230.0, -900.0, 26.0), (-180.0, -950.0, 20.0), (-250.0, -980.0, 18.0))):
        g.sphere((hx, hy, 0), r, lin('#2C2A2E'), nu=12, nv=6, sz=0.38)
    for (tx, ty) in ((-140.0, -830.0), (-110.0, -860.0)):
        g.rod((tx, ty, 0), (tx, ty, 14), 11, 11, lin('#8E8A88'), n=16)
    g.box(-60.0, 130.0, -905.0, -893.0, 0, 6, lin('#5A5254'), sides='nsewt')
    g.obox((-160.0, -899.0, 14.0), (1, 0, 0), (0, 1, 0), (0, 0, 1), 110, 1.8, 1.8, lin('#5A5054'))
    g.box(85.0, 205.0, -940.0, -912.0, -0.5, 8.0, lin('#3A3840'), sides='nsewt', cols={'t': lin('#4E4A50')})
    g.box(182.0, 200.0, -936.0, -916.0, 8.0, 18.0, lin('#C8C0B8'))
    for k in range(4):
        g.box(100 + k * 20, 112 + k * 20, -936, -916, 8.0, 9.5, lin('#2C2A2E'))
    g.box(-20.0, 40.0, -800.0, -760.0, 0, 3.0, lin('#6A6262'))
    K.to_mesh('plant', g)
    K.to_mesh('plant_windows', gw)


def pylon(g, x, y, yaw, h=46.0, col=None):
    col = col or lin('#9A98A0')
    c, s = math.cos(yaw), math.sin(yaw)
    R = lambda dx, dy: (x + dx * c - dy * s, y + dx * s + dy * c)
    for dx in (-4, 4):
        for dy in (-4, 4):
            a = R(dx, dy); b = R(dx * 0.18, dy * 0.18)
            g.rod((a[0], a[1], 0), (b[0], b[1], h), 0.35, 0.25, col, n=4)
    for z, w in ((h * 0.62, 11.0), (h * 0.80, 9.0), (h * 0.96, 6.5)):
        a = R(0, -w); b = R(0, w)
        g.rod((a[0], a[1], z), (b[0], b[1], z), 0.35, 0.35, col, n=4)
    # lattice hint: two diagonals per face
    for dy in (-4, 4):
        a = R(-4, dy); b = R(1.5, dy * 0.6)
        g.rod((a[0], a[1], 2), (b[0], b[1], h * 0.45), 0.18, 0.18, col, n=4)
    return [(R(0, sgn * w)[0], R(0, sgn * w)[1], z) for z, w in ((h * 0.62, 10.0), (h * 0.80, 8.0)) for sgn in (-1, 1)]


def build_grid():
    g = Geo(); gwire = Geo()
    for line in G.PYLONS:
        # pylons every ~150 m along the polyline
        pts = []
        for (a, b), (c, d) in zip(line[:-1], line[1:]):
            L = math.hypot(c - a, d - b); n = max(1, int(round(L / 150.0)))
            for k in range(n):
                pts.append((a + (c - a) * k / n, b + (d - b) * k / n, math.atan2(d - b, c - a)))
        pts.append((line[-1][0], line[-1][1], pts[-1][2]))
        arms = [pylon(g, x, y, yaw + math.pi / 2) for x, y, yaw in pts]
        for A, B in zip(arms[:-1], arms[1:]):
            for pa, pb in zip(A, B):
                # sagging wire in 6 segments
                prev = pa
                for k in range(1, 7):
                    t = k / 6
                    p = (pa[0] + (pb[0] - pa[0]) * t, pa[1] + (pb[1] - pa[1]) * t, pa[2] + (pb[2] - pa[2]) * t - 7 * math.sin(math.pi * t))
                    gwire.rod(prev, p, 0.32, 0.32, C['electric'], n=4, caps=False, lit=False)
                    prev = p
    for sx, sy in G.SUBSTATIONS:
        for k in range(3):
            g.box(sx - 12 + k * 9, sx - 6 + k * 9, sy - 6, sy + 2, 0, 5, lin('#6A6A70'))
        g.box(sx - 14, sx + 16, sy - 9, sy - 8.4, 0, 15, lin('#8A8A92'))
    K.to_mesh('pylons', g)
    K.to_mesh('wires', gwire)


# ------------------------------------------------------------------ her block and the 2017 building shells
def build_hero_shells():
    g = Geo(); gw = Geo()
    x0, x1, y0, y1, par = G.BLOCK
    stone = lin('#8C847E')
    # ground floor: shopfronts (a cafe under her window), lit
    g.box(x0, x1, y0, y1, 0, 4.0, lin('#5E5856'), sides='ewn')
    g.face([(x0, y0, 0), (x1, y0, 0), (x1, y0, 0.6), (x0, y0, 0.6)], lin('#5E5856'))
    for k in range(6):
        sx = x0 + 2 + k * 9
        gw.face([(sx, y0 - 0.05, 0.6), (sx + 7, y0 - 0.05, 0.6), (sx + 7, y0 - 0.05, 3.4), (sx, y0 - 0.05, 3.4)],
                C['win_lit'] if k in (2, 3) else lin('#8A7A68'), lit=False)
        g.face([(sx - 2, y0 - 0.05, 3.4), (sx + 9, y0 - 0.05, 3.4), (sx + 9, y0 - 0.05, 4.0), (sx - 2, y0 - 0.05, 4.0)], lin('#5E5856'))
    # awning over the cafe
    g.obox(((x0 + 2 + 2 * 9 + x0 + 2 + 3 * 9 + 7) / 2, y0 - 1.2, 3.6), (1, 0, 0), (0, 0.9, 0.44), (0, -0.44, 0.9), 8.2, 1.3, 0.05, lin('#8A4E42'))
    # upper storeys: side and back walls whole; south face built around the openings
    g.box(x0, x1, y0, y1, 4.0, par, stone, sides='ewnt', cols={'t': C['roof']})
    g.box(x0 - 0.5, x1 + 0.5, y0 - 0.6, y1 + 0.5, par - 0.4, par + 0.3, mix(stone, C['cream'], 0.2), sides='nsewt')
    # skylights over the top-floor rooms
    for k, xc in G.ROOMS.items():
        g.box(xc - 0.8, xc + 0.8, y0 + 2.0, y0 + 3.4, par, par + 0.5, lin('#9AA4B4'))
    for side in ('ew',):
        for f in 'ew':
            windows(gw, x0, x1, y0, y1, 4.0, par - 1, 3.15, f, 4400 + 'ew'.index(f), pitch=4.5, ww=2.0, wh=2.0, sill=0.85)
    for f in range(1, 7):
        zf = 4.0 + (f - 1) * 3.15
        top = f == 6
        sill, head = (zf + 0.45, zf + 3.0) if top else (zf + 0.85, zf + 3.05)
        # wall band below the sill and above the head
        g.face([(x0, y0, zf), (x1, y0, zf), (x1, y0, sill), (x0, y0, sill)], stone)
        g.face([(x0, y0, head), (x1, y0, head), (x1, y0, zf + 3.15), (x0, y0, zf + 3.15)], stone)
        # string course
        g.box(x0, x1, y0 - 0.25, y0, sill - 0.12, sill, mix(stone, C['cream'], 0.25), sides='st')
        xs = [x0] + sorted(G.ROOMS.values()) + [x1]
        # windows on the 4.5 m pitch across the whole face
        wcs = [c for c in np.arange(-172.5, -122.0, 4.5)]
        prev = x0
        for wc in wcs:
            a, b = wc - 1.1, wc + 1.1
            g.face([(prev, y0, sill), (a, y0, sill), (a, y0, head), (prev, y0, head)], stone)
            # reveal depth 0.3 m
            for (p, q) in ((a, a), (b, b)):
                pass
            if top and any(abs(wc - rc) < 0.1 for rc in G.ROOMS.values()):
                # opening: reveals; casement leaves opened flat against the facade
                g.box(a, b, y0, y0 + 0.3, sill - 0.05, sill, lin('#A09890'), sides='t')
                g.face([(a, y0 + 0.3, sill), (a, y0, sill), (a, y0, head), (a, y0 + 0.3, head)], mix(stone, C['ground'], 0.3))
                g.face([(b, y0, sill), (b, y0 + 0.3, sill), (b, y0 + 0.3, head), (b, y0, head)], mix(stone, C['ground'], 0.3))
                # French window: casements open inward (folded flat inside the reveal); a slim railing across
                for s in (-1, 1):
                    e = a if s < 0 else b
                    # leaves folded back flat against the inside wall either side of the opening
                    g.box(min(e, e + s * 1.05), max(e, e + s * 1.05), y0 + 0.31, y0 + 0.36, sill, head - 0.05, lin('#C8C2B8'), sides='n')
                g.box(a, b, y0 - 0.04, y0 + 0.02, zf + 1.0, zf + 1.05, lin('#3A363A'), sides='nsewtb')
                for k in range(1, 8):
                    xx = a + (b - a) * k / 8
                    g.box(xx - 0.012, xx + 0.012, y0 - 0.03, y0 + 0.01, sill, zf + 1.0, lin('#3A363A'), sides='s')
            else:
                r = h01(int(wc * 10), f, 31)
                col = C['win_lit'] if r < 0.42 else (C['win_tv'] if r < 0.5 else C['win_dark'])
                gw.face([(a, y0 - 0.04, sill), (b, y0 - 0.04, sill), (b, y0 - 0.04, head), (a, y0 - 0.04, head)], col, lit=False)
                g.face([(a, y0 - 0.02, sill), (b, y0 - 0.02, sill), (b, y0 - 0.02, sill + 0.08), (a, y0 - 0.02, sill + 0.08)], stone)
            prev = b
        g.face([(prev, y0, sill), (x1, y0, sill), (x1, y0, head), (prev, y0, head)], stone)
        # small balconies on floors 2 and 4 (variety)
        if f in (2, 4):
            for wc in wcs[1::3]:
                g.box(wc - 1.4, wc + 1.4, y0 - 1.2, y0, sill - 0.25, sill - 0.05, stone, sides='nsewtb')
                g.box(wc - 1.4, wc + 1.4, y0 - 1.25, y0 - 1.15, sill - 0.05, sill + 0.9, lin('#4A4448'), sides='nsewt')
    # the 2017 building: three-storey brick office with a modest stone door case, bikes, a lamp
    o = G.OFFICE
    br = lin('#A88E70')      # the 2017 building: an ochre plaster front among brick, its identity on the lane
    g.box(o['x0'], o['x1'], o['y0'], o['y1'], 0, o['h'], br, sides='ewn')
    g.box(o['x0'] - 0.3, o['x1'] + 0.3, o['y0'] - 0.35, o['y0'], o['h'] - 0.7, o['h'], lin('#C8B898'), sides='nsewtb')
    g.box(o['x0'] - 0.3, o['x1'] + 0.3, o['y0'] - 0.25, o['y0'], 3.3, 3.6, lin('#C8B898'), sides='st')
    gable(g, o['x0'], o['x1'], o['y0'], o['y1'], o['h'], 5.0, C['slate'], along='x')
    rx0 = G.ROOM_O[0]
    y0 = o['y0']
    # south face: build around the two office windows on floor 2; other windows flat (warmer: 2017 light)
    rows = [(0.0, 3.5), (3.5, 7.0), (7.0, 10.2), (10.2, o['h'])]
    for fi, (za, zb) in enumerate(rows):
        sill, head = za + 0.9, za + 2.4
        g.face([(o['x0'], y0, za), (o['x1'], y0, za), (o['x1'], y0, sill), (o['x0'], y0, sill)], br)
        g.face([(o['x0'], y0, head), (o['x1'], y0, head), (o['x1'], y0, zb), (o['x0'], y0, zb)], br)
        if fi == 2:
            ops = [(rx0 + a, rx0 + b) for a, b in G.OFF_WIN]
        else:
            ops = []
        wins = [(o['x0'] + 0.1 + k * 3.6, o['x0'] + 1.3 + k * 3.6) for k in range(7)]   # on the office windows' pitch
        prev = o['x0']
        for (a, b) in wins:
            isop = any(abs(a - p) < 0.6 for p, q in ops)
            if isop:
                a, b = [(p, q) for p, q in ops if abs(a - p) < 0.6][0]
            g.face([(prev, y0, sill), (a, y0, sill), (a, y0, head), (prev, y0, head)], br)
            if isop:
                g.face([(a, y0 + 0.35, sill), (a, y0, sill), (a, y0, head), (a, y0 + 0.35, head)], lin('#5E3E34'))
                g.face([(b, y0, sill), (b, y0 + 0.35, sill), (b, y0 + 0.35, head), (b, y0, head)], lin('#5E3E34'))
                g.box(a, b, y0 - 0.12, y0 + 0.35, sill - 0.1, sill, lin('#B0A090'), sides='st')
                for s in (-1, 1):
                    e = a if s < 0 else b
                    g.box(min(e, e + s * 0.6), max(e, e + s * 0.6), y0 - 0.1, y0 - 0.05, sill + 0.05, head - 0.05, lin('#E0DACE'), sides='s')
            elif fi == 0 and abs(a - (OFFICE_DOOR := o['x0'] + 0.1 + 3 * 3.6)) < 0.1:
                g.face([(a - 0.3, y0 - 0.05, 0), (b + 0.3, y0 - 0.05, 0), (b + 0.3, y0 - 0.05, 2.6), (a - 0.3, y0 - 0.05, 2.6)], lin('#3E3A3A'), lit=False)
                g.box(a - 0.7, b + 0.7, y0 - 0.3, y0, 2.6, 3.0, lin('#B8AC9C'))
            else:
                r = h01(int(a * 10), fi, 17)
                col = lin('#B89A70') if r < 0.15 else C['win_dark']
                gw.face([(a, y0 - 0.04, sill), (b, y0 - 0.04, sill), (b, y0 - 0.04, head), (a, y0 - 0.04, head)], col, lit=False)
            prev = b
        g.face([(prev, y0, sill), (o['x1'], y0, sill), (o['x1'], y0, head), (prev, y0, head)], br)
    # sign plate beside the door (texture, unreadable), bikes at the door, a lamp post on the lane
    dx = o['x0'] + 0.1 + 3 * 3.6
    g.box(dx + 1.6, dx + 2.4, y0 - 0.06, y0, 1.6, 2.1, lin('#C8B890'), sides='s')
    for k in range(3):
        bx = dx - 3.5 - k * 0.9
        g.rod((bx, y0 - 1.0, 0.35), (bx, y0 - 2.6, 0.35), 0.33, 0.33, lin('#2E2C30'), n=8, caps=False)
        g.rod((bx, y0 - 1.6, 0.4), (bx, y0 - 2.0, 1.0), 0.03, 0.03, lin('#4A5A6A'), n=4)
    K.to_mesh('hero_shells', g)
    K.to_mesh('hero_windows', gw)


# ------------------------------------------------------------------ the deck (one company's month)
def _axis(lo, hi, dlo, dhi, step, grow=1.15, maxstep=350.0):
    """non-uniform axis: step inside [dlo, dhi], growing geometrically outside"""
    a = list(np.arange(dlo, dhi + 0.01, step))
    s = step; x = dlo
    while x > lo:
        s = min(s * grow, maxstep); x -= s; a.insert(0, max(x, lo))
    s = step; x = a[-1]
    while x < hi:
        s = min(s * grow, maxstep); x += s; a.append(min(x, hi))
    return np.array(a)


def _domes(X, Y, spacing, radius, height, seed, jitter=0.45, var=0.6, p=0.5):
    """sum of soft domes on a jittered grid (cumulus heads / hanging pouches), vectorised"""
    out = np.zeros_like(X)
    gi = np.floor(X / spacing).astype(int); gj = np.floor(Y / spacing).astype(int)
    for di in (-2, -1, 0, 1, 2):
        for dj in (-2, -1, 0, 1, 2):
            ci = gi + di; cj = gj + dj
            hx = _hash2(ci, cj, seed); hy = _hash2(ci, cj, seed + 1); hh = _hash2(ci, cj, seed + 2)
            cx = (ci + 0.5 + (hx - 0.5) * 2 * jitter) * spacing
            cy = (cj + 0.5 + (hy - 0.5) * 2 * jitter) * spacing
            R = radius * (0.7 + 0.6 * hh)
            r2 = ((X - cx) ** 2 + (Y - cy) ** 2) / R ** 2
            v = np.clip(1 - r2, 0, 1) ** p * height * (1 - var + var * hh) * (R / radius)
            out = np.maximum(out, v)
    return out


def _hash2(i, j, s):
    x = (i * 374761393 + j * 668265263 + s * 2147483647) & 0xFFFFFFFF
    x = ((x ^ (x >> 13)) * 1274126177) & 0xFFFFFFFF
    x = x ^ (x >> 16)
    return (x & 0xFFFFFF) / float(0x1000000)


def _grid_mesh(name, xs, ys, Z, colfn, keep, flip=False, origin_z=0.0):
    """height-field grid -> mesh; colfn(cx, cy, cz, nrm) -> (M,4) colours; keep(cx, cy) -> bool mask"""
    X, Y = np.meshgrid(xs, ys, indexing='ij')
    nx, ny = X.shape
    P = np.stack([X, Y, Z - origin_z], -1)
    a = P[:-1, :-1]; b = P[1:, :-1]; c = P[1:, 1:]; d = P[:-1, 1:]
    quads = np.stack([a, b, c, d], 2).reshape(-1, 4, 3)
    if flip:
        quads = quads[:, ::-1]
    cen = quads.mean(1)
    n = np.cross(quads[:, 1] - quads[:, 0], quads[:, 2] - quads[:, 0])
    n /= np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-9)
    m = keep(cen[:, 0], cen[:, 1])
    quads = quads[m]; cen = cen[m]; n = n[m]
    cols = colfn(cen[:, 0], cen[:, 1], cen[:, 2] + origin_z, n)
    g = Geo()
    g.P = [tuple(p) for p in quads.reshape(-1, 3)]
    g.cnt = [4] * len(quads)
    g.col = [tuple(c) for c in cols]
    ob = K.to_mesh(name, g)
    ob.location.z = origin_z
    return ob


def _deck_keep(cx, cy):
    inside = np.vectorize(G.deck_inside)(cx, cy)
    bx, by, br = G.BREAK
    return inside & (np.hypot(cx - bx, cy - by) > br)


def build_deck():
    xs = _axis(-13000, G.FACE_X, -2700, G.FACE_X, 18.0)
    ys = _axis(-19000, 13000, -3200, 3400, 18.0)
    X, Y = np.meshgrid(xs, ys, indexing='ij')
    # local cell size, to fade relief where cells are coarse
    dx = np.gradient(xs)[:, None] * np.ones_like(Y); dy = np.ones_like(X) * np.gradient(ys)[None, :]
    cell = np.maximum(dx, dy)
    fade = np.clip(40.0 / cell, 0, 1)
    # underside: hanging pouches 60-90 m across, 10-26 m deep; the seams between them stay at the base
    pouch = _domes(X, Y, 70.0, 46.0, 15.0, 11, p=1.0) * fade
    Zu = G.BASE - pouch
    def under_col(cx, cy, cz, n):
        t = np.clip((G.BASE - cz) / 15.0, 0, 1)
        core = np.array(C['under_core']); seam = np.array(C['under_seam']); belly = np.array(C['under_belly'])
        far = np.array(C['under_far'])
        s = np.clip(1 - t / 0.25, 0, 1)[:, None]        # honey only in the thin seams
        c = core[None] * (1 - s * 0.7) + seam[None] * s * 0.7
        lw = np.clip(n @ K.SUN, 0, 1)[:, None]          # the bellies' west sides catch the afterglow
        c = c * (1 - 0.3 * lw) + belly[None] * 0.3 * lw
        dist = np.hypot(cx + 300, cy)[:, None]
        f = np.clip((dist - 1500) / 6000, 0, 1)
        c = c * (1 - f) + far[None] * f
        c[:, 3] = 1
        return c
    _grid_mesh('deck_under', xs, ys, Zu, under_col, _deck_keep, flip=True)
    # top: cumulus heads (a few towers near the coast), lit caps toward the afterglow, shaded troughs
    heads = _domes(X, Y, 170.0, 120.0, 80.0, 21) * np.clip(90.0 / cell, 0.35, 1)
    big = _domes(X, Y, 620.0, 330.0, 210.0, 31, var=0.9) * np.clip(160.0 / cell, 0.2, 1)
    margin = np.vectorize(G.deck_margin)(X, Y)
    taper = np.clip(margin / 1400.0, 0, 1)
    taper = taper * taper * (3 - 2 * taper)          # the deck's land and bay edges round down to its base
    Zt = G.BASE + (G.THICK + np.maximum(heads, big)) * taper
    def top_col(cx, cy, cz, n):
        cap = np.array(C['top_cap']); tr = np.array(C['top_trough']); glow = np.array(C['top_glow'])
        l = np.clip(0.55 + 0.9 * (n @ K.SUN - 0.3), 0, 1)[:, None]
        h = np.clip((cz - G.TOP) / 120.0, 0, 1)[:, None]
        c = tr[None] * (1 - l) + cap[None] * l
        c = c * (0.85 + 0.15 * h)
        c = c * 0.8 + glow[None] * 0.2 * (1 - h)   # the honey light glows through the thin troughs
        c[:, 3] = 1
        return c
    _grid_mesh('deck_top', xs, ys, Zt, top_col, _deck_keep, origin_z=G.BASE)
    # the east cliff face over the sea: cumulus towers, its foot flatter where the strip runs
    yf = _axis(-16500, 8000, -4000, 4000, 15.0)
    zf = np.linspace(G.BASE, G.TOP, 54)
    Yf, Zf = np.meshgrid(yf, zf, indexing='ij')
    cellf = np.gradient(yf)[:, None] * np.ones_like(Zf)
    bul = _domes(Yf, Zf, 130.0, 95.0, 90.0, 41, p=0.75) * np.clip(40.0 / cellf, 0, 1)
    footflat = np.clip((Zf - (G.BASE + 1.2 * G.ROW)) / 120.0, 0.08, 1)
    colflat = np.where((Yf > -420) & (Yf < 1620) & (Zf < G.TOP - 10), 0.18, 1.0)
    Xf = G.FACE_X + bul * footflat * colflat
    # the face's top row meets the deck top at the face line
    top_at = G.TOP + np.maximum(_domes(np.full_like(yf, G.FACE_X), yf, 170.0, 120.0, 80.0, 21),
                                _domes(np.full_like(yf, G.FACE_X), yf, 620.0, 330.0, 210.0, 31, var=0.9))
    tap = np.clip(np.array([G.deck_margin(G.FACE_X - 1, y) for y in yf]) / 1400.0, 0, 1)
    tap = tap * tap * (3 - 2 * tap)
    top_at = G.BASE + (top_at - G.BASE) * tap
    Zf2 = G.BASE + (Zf - G.BASE) / G.THICK * (top_at[:, None] - G.BASE)
    P = np.stack([Xf, Yf, Zf2 - G.BASE], -1)
    a = P[:-1, :-1]; b = P[1:, :-1]; c = P[1:, 1:]; d = P[:-1, 1:]
    quads = np.stack([a, d, c, b], 2).reshape(-1, 4, 3)
    n = np.cross(quads[:, 1] - quads[:, 0], quads[:, 2] - quads[:, 0])
    n /= np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-9)
    cen = quads.mean(1)
    hz = np.clip(cen[:, 2] / G.THICK, 0, 1)[:, None]
    top = np.array(C['face_top']); foot = np.array(C['face_foot']); crease = np.array(C['face_crease'])
    cols = foot[None] * (1 - hz ** 0.7) + top[None] * hz ** 0.7
    side = np.clip(np.abs(n[:, 1]) * 1.2 + np.clip(-n[:, 2], 0, 1) * 1.5, 0, 1)[:, None]   # creases and undersides darker, cooler
    cols = cols * (1 - 0.45 * side) + crease[None] * 0.45 * side * (0.45 + 0.4 * hz)
    up = np.clip(n[:, 2], 0, 1)[:, None]          # head tops catch the sky
    cols = cols * (1 - 0.3 * up) + top[None] * 0.3 * up
    cols[:, 3] = 1
    g = Geo(); g.P = [tuple(p) for p in quads.reshape(-1, 3)]; g.cnt = [4] * len(quads); g.col = [tuple(c) for c in cols]
    ob = K.to_mesh('deck_face', g); ob.location.z = G.BASE
    # the bay-side face (north edge of the deck), coarse
    g = Geo()
    xs2 = np.arange(-15000, G.FACE_X, 120.0)[:0]   # the bay side now rounds down (taper); no wall
    g.face([(0, 0, -5000), (1, 0, -5000), (1, 1, -5000)], C['face_foot'])
    for x0, x1 in zip(xs2[:-1], xs2[1:]):
        ya, yb = G.shore_y(x0) - 400, G.shore_y(x1) - 400
        g.face([(x1, yb, 0), (x0, ya, 0), (x0, ya, G.THICK), (x1, yb, G.THICK)], C['face_foot'])
    ob = K.to_mesh('deck_bayface', g); ob.location.z = G.BASE
    # the break's walls: soft lobed walls, warm at the foot from the city below, sky-lit near the top
    bx, by, br = G.BREAK
    g = Geo()
    na, nz = (72, 16) if br > 0 else (0, 0)
    for i in range(na):
        for k in range(nz):
            pts = []
            for (ii, kk) in ((i, k), (i + 1, k), (i + 1, k + 1), (i, k + 1)):
                th = 2 * math.pi * ii / na
                z = G.THICK * kk / nz
                rr = br + z * 0.28 + 26 * math.sin(3 * th + kk * 0.5) + 18 * math.sin(7 * th + 1.3 * kk) + 14 * math.sin(kk * 1.7 + th * 5)
                pts.append((bx + rr * math.cos(th), by + rr * math.sin(th), z))
            t = (k + 0.5) / nz
            col = mix(C['under_belly'], C['top_cap'], t ** 0.9)
            g.face(pts, col)
    if not g.cnt:
        g.face([(0, 0, -5000), (1, 0, -5000), (1, 1, -5000)], C['face_foot'])
    ob = K.to_mesh('deck_break', g); ob.location.z = G.BASE


def deck_thickness(k):
    """scale the deck's thickness (1 = today; 1/330 = May 2024)"""
    for n in ('deck_top', 'deck_face', 'deck_bayface', 'deck_break'):
        ob = bpy.data.objects[n]
        ob.scale.z = max(k, 1e-4)


def deck_visible(v):
    for n in ('deck_under', 'deck_top', 'deck_face', 'deck_bayface', 'deck_break'):
        bpy.data.objects[n].hide_render = not v


# ------------------------------------------------------------------ sky dome and the region
def build_sky():
    me = bpy.data.meshes.new('sky')
    import bmesh
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=96, v_segments=96, radius=1.0)
    for f in bm.faces:
        f.normal_flip()
    bm.to_mesh(me); bm.free()
    at = me.color_attributes.new('Col', 'FLOAT_COLOR', 'POINT')
    me.color_attributes.active_color = at
    ob = bpy.data.objects.new('sky', me)
    bpy.context.scene.collection.objects.link(ob)
    return ob


SKY = dict(west=lin('#EBC5A0'), west_hi=lin('#D9A9A0'), low=lin('#B7ABC0'), top=lin('#6F6B92'), east=lin('#7E7A9C'),
           east_low=lin('#A893A6'), space=lin('#1E1E34'), band_w=lin('#F0B88E'), band_e=lin('#5E6A9A'))


def colour_sky(cam_pos, R, dip=0.0, cool=0.0, open_sky=1.0):
    """sky colours by direction; dip = the horizon's depression angle (deg) for a high camera"""
    ob = bpy.data.objects['sky']
    ob.location = cam_pos
    ob.scale = (R, R, R)
    me = ob.data
    n = len(me.vertices)
    V = np.zeros(n * 3, np.float32); me.vertices.foreach_get('co', V); V = V.reshape(-1, 3)
    el = np.degrees(np.arcsin(np.clip(V[:, 2], -1, 1))) + dip
    west = np.clip(-V[:, 0] / np.maximum(np.hypot(V[:, 0], V[:, 1]), 1e-6), -1, 1)
    w = ((west + 1) / 2) ** 2.2
    S = {k: np.array(v) for k, v in SKY.items()}
    hor = S['east_low'][None] * (1 - w[:, None]) + S['west'][None] * w[:, None]
    t = np.clip(el / 28.0, 0, 1)[:, None] ** 0.55
    mid = S['east'][None] * (1 - w[:, None]) + S['low'][None] * w[:, None]
    col = hor * (1 - np.clip(t * 2, 0, 1)) + mid * np.clip(t * 2, 0, 1)
    col = col * (1 - np.clip((t - 0.5) * 2, 0, 1)) + S['top'][None] * np.clip((t - 0.5) * 2, 0, 1)
    if dip > 0.5:
        # from near space: a thin bright band at the limb, dark above
        band = S['band_e'][None] * (1 - w[:, None]) + S['band_w'][None] * w[:, None]
        tb = np.clip(el / 2.2, 0, 1)[:, None]
        col = band * (1 - tb) + S['space'][None] * tb
    if cool > 0:
        col = col * (1 - cool * 0.25) + np.array(lin('#8EA0C8'))[None] * cool * 0.25
    col[el < -0.2] = np.array(lin('#3A3640'))
    col[:, 3] = 1
    me.color_attributes['Col'].data.foreach_set('color', col.astype(np.float32).ravel())


def build_region():
    """the land and sea to the horizon (with the earth's curvature), dark at dusk-night"""
    Re = 6371000.0
    rs = np.concatenate([np.linspace(12000, 60000, 25), np.geomspace(62000, 900000, 40)])
    ths = np.linspace(0, 2 * math.pi, 181)
    g = Geo()
    ox, oy = -3000.0, 2000.0
    for i in range(len(rs) - 1):
        for j in range(len(ths) - 1):
            pts = []
            for (r, th) in ((rs[i], ths[j]), (rs[i + 1], ths[j]), (rs[i + 1], ths[j + 1]), (rs[i], ths[j + 1])):
                pts.append((ox + r * math.cos(th), oy + r * math.sin(th), -r * r / (2 * Re) - 3.0))
            cx = ox + (rs[i] + rs[i + 1]) / 2 * math.cos((ths[j] + ths[j + 1]) / 2)
            cy = oy + (rs[i] + rs[i + 1]) / 2 * math.sin((ths[j] + ths[j + 1]) / 2)
            col = C['sea_night'] if G.is_sea(cx, cy) else C['land_night']
            g.face(pts, col, lit=False)
    # the region near the city, under the local ground (shown alone in the high frames)
    xs = np.arange(-15000, 15001, 1000.0); ys = np.arange(-12000, 14001, 1000.0)
    for x in xs[:-1]:
        for y in ys[:-1]:
            if math.hypot(x + 500 - ox, y + 500 - oy) > 12500:
                continue
            col = C['sea_night'] if G.is_sea(x + 500, y + 500) else C['land_night']
            g.face([(x, y, -3.0), (x + 1000, y, -3.0), (x + 1000, y + 1000, -3.0), (x, y + 1000, -3.0)], col, lit=False)
    K.to_mesh('region', g, haze=False)


def _town_centres():
    """towns along the coast, the bay's shore, three rivers and two railways (deterministic)"""
    T = []
    for k, y in enumerate(np.arange(-60000, 7000, 4200.0)):
        T.append((-600 - 800 * h01(k, 1), y + 900 * h01(k, 2), 0.5 + 0.8 * h01(k, 3)))
    for k, x in enumerate(np.arange(-80000, 0, 5000.0)):
        T.append((x, G.shore_y(x) - 900 - 600 * h01(k, 4), 0.5 + 0.9 * h01(k, 5)))
    for k, x in enumerate(np.arange(-90000, 60000, 5500.0)):
        T.append((x, G.NORTH_SHORE + 3000 * math.sin(x / 9000.0) + 1500 + 900 * h01(k, 14), 0.4 + 0.8 * h01(k, 15)))
    # rivers inland (ours runs west; two more)
    for k, x in enumerate(np.arange(-9000, -120000, -6000.0)):
        T.append((x, 1200 * math.sin(x / 9000.0) + 800 * h01(k, 6), 0.4 + 0.6 * h01(k, 7)))
    for k, s in enumerate(np.arange(0, 1, 1 / 14)):
        T.append((-20000 - 90000 * s, -30000 + 18000 * math.sin(s * 5) - 30000 * s, 0.35 + 0.6 * h01(k, 8)))
    for k, s in enumerate(np.arange(0, 1, 1 / 12)):
        T.append((-30000 - 70000 * s, 5000 + 6000 * math.sin(s * 7), 0.35 + 0.5 * h01(k, 9)))
    # three large cities far off
    T += [(-150000, -40000, 3.2), (-120000, 60000, 2.4), (-60000, -110000, 2.8), (40000, 70000, 2.0)]
    # our city
    T.append((-1200, 0, 1.6))
    return T


def build_lights():
    """electric lights (blue-white) and the token lights that grow inside them (honey)"""
    Re = 6371000.0
    ge = Geo(); gt = Geo()
    T = _town_centres()
    # fill in: a town every 6-9 km over the land (hash grid), denser near the coast and rivers
    for i in range(-40, 30):
        for j in range(-30, 40):
            x = i * 7000 + 3000 * (h01(i, j, 21) - 0.5); y = j * 7000 + 3000 * (h01(i, j, 22) - 0.5)
            if G.is_sea(x, y) or h01(i, j, 23) < 0.25:
                continue
            T.append((x, y, 0.25 + 0.7 * h01(i, j, 24) ** 2))
    def light(g, x, y, q, col, dz=2.0):
        z = -((x + 3000) ** 2 + (y - 2000) ** 2) / (2 * Re) + dz
        g.face([(x - q, y - q, z), (x + q, y - q, z), (x + q, y + q, z), (x - q, y + q, z)], col, lit=False)
    for n, (tx, ty, s) in enumerate(T):
        R = 1100 * s
        cnt = int(90 * s * s + 25)
        for k in range(cnt):
            r = R * h01(n, k, 1) ** 1.8       # dense centres, sparse edges
            a = 2 * math.pi * h01(n, k, 2)
            x = tx + r * math.cos(a); y = ty + r * math.sin(a)
            if G.is_sea(x, y):
                continue
            q = 90 + 90 * h01(n, k, 3)
            light(ge, x, y, q, C['electric'])
            if h01(n, k, 4) < 0.6:
                ang = 2 * math.pi * h01(n, k, 5)
                light(gt, x + q * 1.8 * math.cos(ang), y + q * 1.8 * math.sin(ang), q * 1.15, C['honey'], 3.0)
    # roads and railways: lines of faint lights between neighbouring towns
    P = sorted(T, key=lambda t: t[0])
    for n, (ax, ay, s) in enumerate(T):
        best = sorted(T, key=lambda t: (t[0] - ax) ** 2 + (t[1] - ay) ** 2)[1:3]
        for (bx, by, s2) in best:
            L = math.hypot(bx - ax, by - ay)
            if L > 16000:
                continue
            for k in range(int(L / 900)):
                t = (k + 0.5) / max(1, int(L / 900))
                x, y = ax + (bx - ax) * t, ay + (by - ay) * t
                if not G.is_sea(x, y):
                    light(ge, x, y, 45, mix(C['electric'], C['land_night'], 0.35), 1.5)
    K.to_mesh('lights_elec', ge, haze=False)
    K.to_mesh('lights_tok', gt, haze=False)


def build_all():
    build_ground(); build_city(); build_trees_lamps_bridges(); build_harbour(); build_plant(); build_grid()
    build_hero_shells(); build_deck(); build_sky(); build_region(); build_lights()
