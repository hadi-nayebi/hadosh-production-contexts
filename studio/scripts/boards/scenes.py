"""Shared scene builders for the boards (key frames and line boards)."""
import math
import numpy as np
from gpdraw import mix_hex, FW, FH
import world as Wd
from world import P
import sets as St
import campath
from boardkit import F

def sig(u):
    """the film's signature ease, cubic Bézier (0.45, 0, 0.25, 1), for characters"""
    u = min(max(u, 0.0), 1.0)
    lo, hi = 0.0, 1.0
    for _ in range(40):
        s = (lo+hi)/2
        x = 3*(1-s)**2*s*0.45+3*(1-s)*s*s*0.25+s**3
        if x < u:
            lo = s
        else:
            hi = s
    s = (lo+hi)/2
    return 3*(1-s)*s*s*1.0+s**3


def deck_top(t):
    """the deck top over time (rev 4 on the v8 take: §2.1, A1, A11, lines 5, 25-26, 35-36)"""
    if t < 12.95:
        return 1400.0
    if t < 14.21:
        return 602.4+797.6*(1-sig((t-12.95)/1.2))
    if t < 82.3:
        return 602.4+797.6*sig((t-14.21)/2.5)
    if t < 120.0:
        return 602.4+797.6*(1-S5((t-82.3)/0.8))
    if t < 124.9:
        return 602.4
    return 602.4+797.6*sig((t-124.9)/2.5)


def S5(u):
    """the camera-and-time quintic ease (line 5 reversed in Act 3)"""
    u = min(max(u, 0.0), 1.0)
    return u*u*u*(10-15*u+6*u*u)


def film_cleared(t):
    """Act 3: from 1:22.9 the film clears outward from C10's ground track (y +80 m) at 6 km/s"""
    if t < 82.9:
        return None
    r = 6000.0*(t-82.9)
    return lambda x, y: abs(y-80.0) < r


def roofs_new_town(b):
    return b.kind == 'new'


def all_roofs(b):
    return b.kind in ('new', 'mid', 'old', 'town')


def bead_row(cv, cam, t):
    """the hero line at rest against the base: 'near', 'me', '?' are beads; 'hamburger'
    splits into ham, bur, ger on 'piece' (0:08.07, gaps opening over 0.6 s). Capsule diameter 14.1 m, glyph
    line height 12.27 m (§2.1), gaps 0.3 diameter."""
    lh = 600/48.9
    dia = Wd.glyph_bead_d(600)
    toks = ['ham', 'bur', 'ger', 'near', 'me', '?']
    open_ = min(max((t-8.07)/0.6, 0), 1)   # 'hamburger' cracks on 'piece' (0:08.07), gaps opening over 0.6 s
    lens = [F['lora'].width(s, lh)+0.35*lh for s in toks]
    lens = [max(L, dia) for L in lens]
    gaps = [0.3*dia*open_, 0.3*dia*open_, 0.3*dia, 0.3*dia, 0.3*dia]
    total = sum(lens)+sum(gaps)
    y = -total/2
    zc = 600-dia/2
    for i, s in enumerate(toks):
        c = np.array([Wd.XW, y+lens[i]/2, zc])
        Wd.draw_capsule(cv, cam, c, [0, 1, 0], [0, 0, 1], s, F['lora'], lh, dia, measure=f'bead {s}' if s in ('ham', 'near') else None)
        y += lens[i]+(gaps[i] if i < 5 else 0)
    cv.notes.append(f'bead row length {total:.1f} m')


def city_lights(cv, cam, maxd=9000):
    """far lit windows as points (the waterfront strip under the deck)"""
    for bl in Wd.CITY:
        c = bl.c
        d = float(np.linalg.norm(c-cam.pos))
        if d > maxd or d < 600:
            continue
        cc = cam.to_cam(c)
        if cc[2] < 1:
            continue
        for k in range(3):
            if Wd.hsh(bl.i, bl.j, 70+k) < 0.55:
                yy = bl.y0+(bl.y1-bl.y0)*Wd.hsh(bl.i, bl.j, 80+k)
                zz = bl.h*(0.2+0.6*Wd.hsh(bl.i, bl.j, 90+k))
                cv.dot((bl.x1+0.5, yy, zz), Wd.haze(P['win_lit'], d, 8000), 2.0, depth=d-1, layer=5)


SENTENCE = 'Chapter One. It rained.'
COLUMN_Y = 60.0           # rev 4 (R4-5): one column, centred 60 m north of the river's line


def ribbon(cv, cam, rows=10.67, text=True, marks=None, copy_lift=None):
    """the people's-text ribbon on the cliff face (rev 4, R4-5): bands of paper-light 75 m tall,
    40 % translucent so the honey wall glows through, carrying one sentence column
    ("Chapter One. It rained.", ink 61 m) centred 60 m north of the river's line; the rest of
    every band is blank, so no word is ever cut. Fine cream tidemarks between rows; the top
    edge of the ribbon is feathered (the figure is an estimate)."""
    lh = 61.0
    x = Wd.FACE+1.0
    w = F['lora'].width(SENTENCE, lh)
    def dist(y, z):
        return float(np.linalg.norm(np.array([x, y, z])-cam.pos))
    full = int(math.floor(rows+1e-6))
    frac = rows-full
    nrow = full+(1 if frac > 0.01 else 0)
    ztop = 600+75*rows
    for r in range(nrow):
        z0 = 600+75*r
        z1 = z0+75*(1 if r < full else frac)
        for ya in np.arange(-9000.0, 450.0, 150.0):
            yb = min(ya+150.0, 450.0)
            dd = dist((ya+yb)/2, 1000.0)
            if dd > 40000:
                continue
            cv.poly([(x, ya, z0), (x, yb, z0), (x, yb, z1), (x, ya, z1)], fill=P['cream'], alpha=0.6, depth=dd+200, layer=5)
            if r < (full if marks is None else marks):
                cv.line([(x+0.5, ya, z1), (x+0.5, yb, z1)], '#FFF8E6', w=3.0, depth=dd+199.9, layer=5)
        if text and (r < full or frac > 0.85):
            zt = z0+(75-lh)/2+lh*0.22
            # in front of every band segment (the bands' own depths run from their nearest segment)
            dtxt = min(dist(yy, 1000.0) for yy in np.arange(-8925.0, 450.0, 150.0))+199.0
            cv.text(SENTENCE, F['lora'], np.array([x+1.0, COLUMN_Y, zt]), [0, 1, 0], [0, 0, 1], lh, P['ink'],
                    depth=dtxt, layer=5, measure='sentence column' if r == 0 else None)
    if copy_lift is not None:
        # a copy of the row (the same sentence in the same column) rising up the face from row 1
        z0 = 600+75*copy_lift
        for ya in np.arange(-9000.0, 450.0, 150.0):
            yb = min(ya+150.0, 450.0)
            dd = dist((ya+yb)/2, 1000.0)
            cv.poly([(x+0.3, ya, z0), (x+0.3, yb, z0), (x+0.3, yb, z0+75), (x+0.3, ya, z0+75)], fill=P['cream'], alpha=0.6, depth=dd+150, layer=5)
        zt = z0+(75-lh)/2+lh*0.22
        cv.text(SENTENCE, F['lora'], np.array([x+1.3, COLUMN_Y, zt]), [0, 1, 0], [0, 0, 1], lh, P['ink'],
                depth=min(dist(yy, 1000.0) for yy in np.arange(-8925.0, 450.0, 150.0))+149.0, layer=5)
    # the feathered top edge of row 1 (only while the ribbon is one row)
    if rows <= 1.05:
        for k, a in enumerate((0.35, 0.2, 0.1)):
            za, zb = ztop+k*5, ztop+(k+1)*5
            for ya in np.arange(-9000.0, 450.0, 150.0):
                yb = min(ya+150.0, 450.0)
                dd = dist((ya+yb)/2, 1000.0)
                cv.poly([(x, ya, za), (x, yb, za), (x, yb, zb), (x, ya, zb)], fill=P['cream'], alpha=a, depth=dd+200.5, layer=5)


def column_px(cam):
    """the sentence column's span on screen (px from centre) at the row-1 height"""
    lh = 61.0
    w = F['lora'].width(SENTENCE, lh)
    a = cam.px(np.array([Wd.FACE+1, COLUMN_Y-w/2, 640.0]))
    b = cam.px(np.array([Wd.FACE+1, COLUMN_Y+w/2, 640.0]))
    e = cam.px(np.array([Wd.FACE, 450.0, 640.0]))
    return a[0]-960, b[0]-960, e[0]-960


# ------------------------------------------------------------------ rain and words over time (rev 4 times)
T_RAIN = 39.87          # the first beads leave the base (line 12)


def is_dormer(b):
    return b.i == -2


def rain_state(t):
    """which roofs it rains on at time t (§4 lines 12-25, 35-37), and how densely.
    Returns (select, age, every) or None."""
    if t < T_RAIN:
        return None
    if t < 52.3:
        # the first shafts over the new town; the dormer row's roofs stay dry (they take skylight shafts)
        return (lambda b: b.kind == 'new' and not is_dormer(b)), t-T_RAIN, 1
    if t < 56.37:
        return (lambda b: b.kind == 'new' or (b.kind == 'mid' and b.c[0] > 300)), 99, 1
    if t < 82.3:
        return all_roofs, 99, 1
    if t < 83.1:
        return (lambda b: Wd.hsh(b.i, b.j, 13) < 1-(t-82.3)/0.8), 99, 2
    if t < 123.5:
        return None
    if t < 124.9:
        # the newborn cloud's sparse showers onto a few old-town roofs, then more, spreading east with the film
        f = 0.25*min(1, (t-123.5)/1.4)
        front = seed_front(t)
        return (lambda b: Wd.hsh(b.i, b.j, 13) < f and b.c[0] < front), 99, 2
    if t < 127.4:
        f = 0.25+0.75*sig((t-124.9)/2.5)
        return (lambda b: Wd.hsh(b.i, b.j, 13) < f), 99, (2 if f < 0.6 else 1)
    return all_roofs, 99, 1


def warm_state(t):
    st = rain_state(t)
    if st is None:
        return None
    return st[0]


# ------------------------------------------------------------------ the newborn cloud (Act 3-4, R4-7)
SEED_X, SEED_Y = -706.0, 82.0
KAPPA = 0.42


def seed_state(t):
    """(centre z, radius) of the newborn cloud: its height above the north east window is 0.42 x
    the camera's distance from the window (C12-C13), reaching the deck's 600 m at 2:04.4"""
    d = campath.window_distance(t)
    z = min(8.65+KAPPA*d, 600.0)
    r = max(4.0, 0.12*d) if d > 0 else 0.0
    return z, min(r, 160.0)


def seed_front(t):
    """the film's east edge: the footprint spreads east from 2:02.0 and reaches the coast by 2:05.0"""
    return -650.0+(Wd.FACE+650.0)*sig((t-122.0)/3.0)


def draw_seed(cv, cam, t, grow=1.0):
    """the newborn honey cloud above the 2017 roof: a small, wide, flat-based cumulus (several soft
    lumps, never a dome on a stalk), lit from within in honey, its top caught by the dusk light"""
    z, r = seed_state(t)
    if r <= 0:
        return z, r
    r *= grow
    c = np.array([SEED_X, SEED_Y, z])
    d = float(np.linalg.norm(c-cam.pos))
    u, v = cam.right, np.array([0, 0, 1.0])
    lumps = [(-0.95, 0.28), (-0.55, 0.42), (-0.1, 0.5), (0.35, 0.44), (0.8, 0.33), (1.15, 0.2)]
    def top(xr):
        h = 0.0
        for (cx, rr) in lumps:
            q = (xr-cx)/rr
            if abs(q) < 1:
                h = max(h, rr*0.9*math.sqrt(1-q*q))
        return h
    xs = np.linspace(-1.35, 1.38, 56)
    outline = [c+u*(r*x)+v*(r*top(x)) for x in xs]+[c+u*(r*1.38)-v*0.02*r, c-u*(r*1.35)-v*0.02*r]
    cv.poly(outline, fill=P['deck_glow'], alpha=0.95, depth=d, layer=5)
    # dusk light on the upper lumps, honey glow low inside
    upper = [c+u*(r*x)+v*(r*max(top(x)*0.55, top(x)-0.12)) for x in xs[::-1]]
    cv.poly([c+u*(r*x)+v*(r*top(x)) for x in xs]+upper, fill=P['deck_mid'], alpha=0.85, depth=d-0.01, layer=5)
    glow = [c+u*(0.9*r*math.cos(q))+v*(0.14*r*math.sin(q)+0.12*r) for q in np.linspace(0, 2*math.pi, 24)]
    cv.poly(glow, fill=P['honey'], alpha=0.7, depth=d-0.02, layer=5)
    cv.line([c+u*(r*x)+v*(r*top(x)) for x in xs], '#E9DDD6', w=2.5, depth=d-0.03, layer=5)
    return z, r


def honey_rising(cv, cam, n=26, ztop=None, t=0.0):
    """line 34: honey light rising off the 2017 building's windows and roof into the newborn cloud"""
    for k in range(n):
        if k % 3 == 0:          # off the two lit windows, up the face
            x0, y0, z0 = -699.9, (80.0, 83.0)[k % 2], 9.2
        else:                   # off the roof
            x0, y0, z0 = -711.5+11*Wd.hsh(k, 401), 71+21*Wd.hsh(k, 402), 11.5
        u = (Wd.hsh(k, 403)+0.3*t) % 1.0
        z = z0+(ztop+2-z0)*u
        p = np.array([x0+(SEED_X-x0)*u*u, y0+(SEED_Y-y0)*u*u, z])
        cc = cam.to_cam(p)
        if cc[2] <= cam.near:
            continue
        L = 0.08*(ztop+2-z0)+0.3
        cv.line([p, p+np.array([0, 0, L])], P['honey'], w=6.0, alpha=0.7+0.3*(1-u), depth=float(np.linalg.norm(cc)), layer=5, soft=0.3)


def region_decks(cv, cam, top=1400.0, minr=6000.0):
    """at region scale: decks of the same kind over every inhabited place in view (footprints only)"""
    for (x, y, rk, kind) in TOWNS:
        if math.hypot(x, y) < minr:
            continue
        p = sph(x, y, top)
        d = float(np.linalg.norm(p-cam.pos))
        rr = (rk*1000+1500)*1.6
        ell = [sph(x+rr*math.cos(q)*(1+0.25*math.sin(3*q+x)), y+rr*math.sin(q)*(1+0.2*math.cos(2*q+y)), top) for q in np.linspace(0, 2*math.pi, 18)]
        cv.poly(ell, fill=Wd.haze('#DCCFD3', d, 90000), alpha=0.7, depth=d, layer=5)


def scene_city(cv, cam, t, words=0.5, rain=True, deck=True, far=True, grid=False, pulses=False, station=True,
               windows=True, maxd=9000, rain_maxd=6000, top=None, city_skip=None, word_region=None, lights=False,
               rain_override=None, haze_D=6000, word_maxd=6000, rain_region=None, stats=None, rain_avoid=None, spacing=16.0):
    """the city at dusk under the deck, as the plan sets it at time t"""
    brk = Wd.break_at(t)
    Wd.sky(cv, cam)
    Wd.ground(cv, cam, haze_D=haze_D)
    Wd.draw_city(cv, cam, maxd=maxd, windows=windows, warm=warm_state(t) if rain else None, skip=city_skip, haze_D=haze_D)
    if lights:
        city_lights(cv, cam)
    if station:
        Wd.draw_station(cv, cam)
    if grid:
        Wd.draw_grid(cv, cam, pulses=pulses, phase=t)
    if deck:
        tp = deck_top(t) if top is None else top
        Wd.draw_deck(cv, cam, top=tp, brk=brk)
        if far:
            Wd.draw_far_decks(cv, cam, top=1400 if tp > 700 else tp)
    st = rain_override if rain_override is not None else (rain_state(t) if rain else None)
    if st:
        sel, age, every = st
        Wd.draw_rain(cv, cam, sel, t=t, maxd=rain_maxd, age=age, every=every, brk=brk, region=rain_region, stats=stats, avoid=rain_avoid, spacing=spacing)
        if stats is not None:
            cv.notes.append(f"rain threads drawn: {stats.get('threads', 0)}")
    if words:
        Wd.draw_rising_words(cv, cam, density=words, maxd=word_maxd, t=t, region=word_region)


# ------------------------------------------------------------------ planet scale (K9, line 25)
R_E = 6371000.0


def sph(x, y, z=0.0):
    """map flat world coordinates onto the sphere (azimuthal equidistant about the city)"""
    s = math.hypot(x, y)
    if s < 1e-6:
        return np.array([x, y, z])
    a = s/R_E
    r = R_E+z
    return np.array([r*math.sin(a)*x/s, r*math.sin(a)*y/s, r*math.cos(a)-R_E])


def land_west(x, y):
    """land = west of the coast (and the bay), to the limb"""
    return x < Wd.shore_x(y)


def towns_region():
    """inhabited places at region scale: a fixed list from the hash (cities and towns on plains and
    coasts; gaps over the hills, the sea and empty land). Each: (x, y, radius km, kind)."""
    T = [(0.0, 0.0, 3.0, 'city')]               # this city
    for k in range(520):
        r = 15000+760000*Wd.hsh(k, 101)**0.8
        a = math.radians(120+120*Wd.hsh(k, 102))
        x, y = r*math.cos(a), r*math.sin(a)
        if not land_west(x, y):
            continue
        if -60000 < x < -22000 and abs(y) < 30000:
            continue
        rk = 2.0+8.0*Wd.hsh(k, 103)**2
        T.append((x, y, rk, 'city' if rk > 4.5 else 'town'))
    # the coast's towns: the lit coastline, south of the river mouth and round the bay
    for k, y in enumerate(np.arange(-300000, 160000, 9000)):
        if abs(y) < 2500:
            continue
        T.append((Wd.shore_x(y)-700-600*Wd.hsh(k, 104), y, 1.0+1.5*Wd.hsh(k, 105), 'town'))
    for y in (-6000, -3500, 3000, 4200):
        T.append((Wd.shore_x(y)-600, y, 1.2, 'town'))
    # revision 7 (R7-9): the bay's south shore (the coast bent 25 deg north of west, y 6-30 km), a town every 3-5 km
    s = 2000.0
    k = 0
    while s < 56000.0:
        y = 6000.0+s*math.sin(math.radians(25))
        T.append((Wd.shore_x(y)-500-400*Wd.hsh(k, 106), y-300, 0.8+1.0*Wd.hsh(k, 107), 'town'))
        s += 3000.0+2000.0*Wd.hsh(k, 108); k += 1
    return T


TOWNS = towns_region()


def _town_points(i, x, y, rk, kind):
    """a town's lights: a city 30-200 points with a soft glow, a town 3-20 (fixed hash)"""
    n = int(30+170*min(1, (rk-2)/8)) if kind == 'city' else int(3+17*min(1, rk/2.5))
    pts = []
    for k in range(n):
        rr = rk*1000*math.sqrt(Wd.hsh(i, k, 111))*(0.4+0.6*Wd.hsh(i, k, 113))
        q = 2*math.pi*Wd.hsh(i, k, 112)
        pts.append((x+rr*math.cos(q), y+rr*math.sin(q)))
    return pts


def _corridors(sel):
    """faint strings of tiny lights along routes between neighbouring towns (curved, never
    straight node-to-node lines)"""
    out = []
    for i, (x, y, rk, kind) in enumerate(sel):
        dd = sorted(((math.hypot(x-x2, y-y2), j) for j, (x2, y2, r2, k2) in enumerate(sel) if j != i))[:2]
        for (L, j) in dd:
            if j < i or L > 140000:
                continue
            x2, y2 = sel[j][0], sel[j][1]
            nx, ny = -(y2-y)/L, (x2-x)/L
            bend = (Wd.hsh(i, j, 121)-0.5)*0.35*L
            route = []
            for s in np.linspace(0, 1, max(6, int(L/2500))):
                w = math.sin(math.pi*s)*bend+0.04*L*math.sin(6*s+i)*math.sin(math.pi*s)
                route.append((x+(x2-x)*s+nx*w, y+(y2-y)*s+ny*w))
            out.append(route)
    return out


def planet(cv, cam, electric=1.0, decks=1.0, honey=0.0, sun=True):
    """Earth at night as people know it (rev 4, R4-17), from 45 km: a deep blue sky with no stars,
    a thin blue atmosphere band at the limb, the sun a soft glow just above the western limb;
    land a warm dark grey visibly lighter than the blue-black sea, the coast lit by its towns;
    lights in clusters sized by settlement, faint strings of lights along routes; soft
    low-contrast decks hugging each lit cluster (its lights dimmed through them); honey cores
    at each cluster's heart. electric: 0 = 12 early clusters, 1 = every lit place."""
    alt = cam.pos[2]
    dip = math.degrees(math.acos(R_E/(R_E+alt)))
    yh = 540+math.tan(math.radians(cam.pitch+dip))*cam.fpx
    # sky: deep blue, a thin blue atmosphere band along the limb
    cv.spoly([(-400, -400), (2320, -400), (2320, yh), (-400, yh)], fill='#1C2347', layer=0, depth=1e12-1)
    cv.spoly([(-400, yh-70), (2320, yh-70), (2320, yh), (-400, yh)], fill='#2D3E74', layer=0, depth=1e12-0.95)
    cv.spoly([(-400, yh-26), (2320, yh-26), (2320, yh), (-400, yh)], fill='#4E6FAE', layer=0, depth=1e12-0.9)
    cv.spoly([(-400, yh-9), (2320, yh-9), (2320, yh+1), (-400, yh+1)], fill='#8FAEDC', layer=0, depth=1e12-0.85)
    if sun:
        sx, sy = 960+120, yh-14
        for k, (r, a) in enumerate(((170, 0.14), (95, 0.24), (40, 0.45))):
            cv.spoly([(sx+r*math.cos(q), sy+0.45*r*math.sin(q)) for q in np.linspace(0, 2*math.pi, 30)],
                     fill='#E4C3A0', alpha=a, layer=0, depth=1e12-0.5+k*0.01)
    # land below the limb: warm dark grey; the terminator's last dusk lies along the far west
    # (screen-space fills: a polygon on the curved surface is not planar and GP folds its fill)
    cv.spoly([(-400, yh), (2320, yh), (2320, 1480), (-400, 1480)], fill='#3D3833', layer=0, depth=1e12-0.4)
    cv.spoly([(-400, yh), (2320, yh), (2320, yh+70), (-400, yh+70)], fill='#4A4441', layer=0, depth=1e12-0.39)
    cv.spoly([(-400, yh+70), (2320, yh+70), (2320, yh+120), (-400, yh+120)], fill='#433E3A', layer=0, depth=1e12-0.38)
    # sea: east of the coast and the bay, blue-black, from the projected coastline down
    coast = []
    for y in np.linspace(-400000, 400000, 400):
        q = cam.px(sph(Wd.shore_x(y), y))
        if q[2] > 1000:
            coast.append((float(q[0]), float(q[1])))
    if coast:
        coast.sort()
        pts = [(-400, coast[0][1])]+[c for c in coast if -400 < c[0] < 2320]+[(2320, coast[-1][1])]
        # as convex strips: GP's fill of this long concave polygon dropped wedges
        for (xa, ya), (xb, yb) in zip(pts[:-1], pts[1:]):
            if xb-xa < 0.5:
                continue
            cv.spoly([(xa, ya), (xb, yb), (xb, 1480), (xa, 1480)], fill='#11162A', layer=0, depth=1e12-0.3)
    cv.line([sph(x, Wd.river_y(x)) for x in np.linspace(-60000, 1850, 40)], '#2A3148', w=2.0, depth=1e10-2, layer=1)
    # the electric layer
    n = len(TOWNS)
    order = sorted(range(n), key=lambda i: -TOWNS[i][2])
    shown = max(12, int(n*electric))
    sel_idx = order[:shown]
    sel = [TOWNS[i] for i in sel_idx]
    dimmed = 0.55 if electric < 0.05 else 1.0
    for route in _corridors(sel):
        for k, (x, y) in enumerate(route[1:-1]):
            p = sph(x, y, 30)
            d = float(np.linalg.norm(p-cam.pos))
            if cam.to_cam(p)[2] < 1000:
                continue
            cv.dot(p, P['electric'], 2.0, depth=d-40, layer=5, alpha=0.45*dimmed)
    for idx, (x, y, rk, kind) in zip(sel_idx, sel):
        c = sph(x, y, 40)
        cc = cam.to_cam(c)
        if cc[2] < 1000:
            continue
        d = float(np.linalg.norm(cc))
        rpx = rk*1000*cam.fpx/cc[2]
        if kind == 'city' and rpx > 6:
            glow = [sph(x+rk*1300*math.cos(q), y+rk*1300*math.sin(q), 40) for q in np.linspace(0, 2*math.pi, 18)]
            cv.poly(glow, fill=P['electric'], alpha=0.06*dimmed, depth=d-60, layer=5)
        pts = _town_points(idx, x, y, rk, kind)
        if rpx < 3:
            cv.dot(c, P['electric'], 2.5, depth=d-70, layer=5, alpha=dimmed)
        else:
            step = 1 if rpx > 25 else max(1, len(pts)//max(3, int(rpx*2)))
            for (px_, py_) in pts[::step]:
                cv.dot(sph(px_, py_, 40), P['electric'], 2.0 if rpx < 40 else 2.6, depth=d-70, layer=5, alpha=dimmed)
        if decks > 0:
            rr = rk*1000*1.5+1200
            ell = [sph(x+rr*math.cos(q)*(1+0.18*math.sin(3*q+x)), y+rr*math.sin(q)*(1+0.15*math.cos(2*q+y)), 1200)
                   for q in np.linspace(0, 2*math.pi, 20)]
            cv.poly(ell, fill='#5A5560', alpha=0.22*decks, depth=d-80, layer=5)
        if honey > 0 and decks > 0:
            hr = max(2.0, min(24.0, 0.45*rpx*honey))
            cv.dot(c, P['honey'], hr*2.2, depth=d-90, layer=5, alpha=0.3)
            cv.dot(c, P['honey'], hr, depth=d-91, layer=5)
