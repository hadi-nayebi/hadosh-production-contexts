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
    """the deck top over time (§2.1, lines 5, 25-26, 35-36)"""
    if t < 13.1:
        return 1400.0
    if t < 14.4:
        return 602.4+797.6*(1-sig((t-13.1)/1.2))
    if t < 76.2:
        return 602.4+797.6*sig((t-14.4)/2.5)
    if t < 84.4:
        return 1400.0
    if t < 121.3:
        return 602.4+797.6*(1-sig((t-84.4)/0.8))
    if t < 126.2:
        return 602.4
    return 602.4+797.6*sig((t-126.2)/2.5)


def roofs_new_town(b):
    return b.kind == 'new'


def all_roofs(b):
    return b.kind in ('new', 'mid', 'old', 'town')


def bead_row(cv, cam, t):
    """the hero line at rest against the base: 'near', 'me', '?' are beads; 'hamburger'
    splits into ham, bur, ger at 0:08.3 (gaps opening). Capsule diameter 14.1 m, glyph
    line height 12.27 m (§2.1), gaps 0.3 diameter."""
    lh = 600/48.9
    dia = Wd.bead_d(600)
    toks = ['ham', 'bur', 'ger', 'near', 'me', '?']
    open_ = min(max((t-8.3)/0.4, 0), 1)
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


SENTS = ['Chapter One. It rained.', 'How do I fix a leaking tap?', 'Once there was a lighthouse',
         'Paris is the capital of France.', 'Preheat the oven to 180 °C.', 'Great hotel, friendly staff.']


def ribbon(cv, cam, rows=10.67, gap=60.0, y_first=None, row_filled=None, text=True, tidemark_to=None):
    """the people's-text ribbon on the cliff face: rows 75 m, ink 61 m, the six sentences
    repeated along the coast in fixed columns."""
    lh = 61.0
    x = Wd.FACE+1.0
    widths = [F['lora'].width(s, lh) for s in SENTS]
    period = sum(widths)+gap*6
    if y_first is None:
        y_first = -72.0-widths[0]/2
    full = int(math.floor(rows))
    frac = rows-full
    def dist(y, z):
        return float(np.linalg.norm(np.array([x, y, z])-cam.pos))
    for r in range(full+(1 if frac > 0.01 else 0)):
        z0 = 600+75*r
        z1 = z0+75*(1 if r < full else frac)
        # paper-light band (translucent cream) in 150 m segments, each just in front of the face
        for ya in np.arange(-9000.0, 450.0, 150.0):
            yb = min(ya+150.0, 450.0)
            dd = dist((ya+yb)/2, 1000.0)   # the face strips' own reference point (mid-height of the 600-1400 m face)
            if dd > 40000:
                continue
            cv.poly([(x, ya, z0), (x, yb, z0), (x, yb, z1), (x, ya, z1)], fill=P['cream'], alpha=0.82, depth=dd+200, layer=5)
            if r < full or frac > 0.6:
                cv.line([(x+0.5, ya, z1), (x+0.5, yb, z1)], '#FFF8E6', w=2.5, depth=dd+199.9, layer=5)
        if text and (r < full or frac > 0.85):
            # sentences in fixed columns (same in every row)
            y = y_first-period
            while y < 450:
                for i, s in enumerate(SENTS):
                    if y+widths[i] > -2500 and y < 450-5:
                        zt = z0+(75-lh)/2+lh*0.22
                        dtxt = min(dist(yy, 1000.0) for yy in np.linspace(y-150, min(y+widths[i], 450)+150, 24))+199.0
                        if y+widths[i] > 450:
                            # the deck ends: keep only the whole words that fit on the face
                            words, keep = s.split(' '), ''
                            for wd in words:
                                trial = (keep+' '+wd).strip()
                                if y+F['lora'].width(trial, lh) <= 440:
                                    keep = trial
                            if keep:
                                cv.text(keep, F['lora'], np.array([x+1.0, y, zt]), [0, 1, 0], [0, 0, 1], lh,
                                        P['ink'], align='left', depth=dtxt, layer=5)
                        else:
                            cv.text(s, F['lora'], np.array([x+1.0, y, zt]), [0, 1, 0], [0, 0, 1], lh, P['ink'],
                                    align='left', depth=dtxt, layer=5,
                                    measure='ribbon ink' if (r == 0 and i == 0 and abs(y-y_first) < 1) else None)
                    y += widths[i]+gap




# ------------------------------------------------------------------ rain and words over time
def rain_state(t):
    """which roofs it rains on at time t (§4 lines 12-25, 35-37), and how densely.
    Returns (select, age, every) or None."""
    if t < 40.5:
        return None
    if t < 55.3:
        return (lambda b: b.kind == 'new'), t-40.5, 1
    if t < 58.0:
        return (lambda b: b.kind in ('new', 'town') or (b.kind == 'mid' and b.c[0] > 300)), 99, 1
    if t < 84.4:
        return all_roofs, 99, 1
    if t < 121.3:
        return None
    if t < 126.2:
        # the 2024 film: sparse showers, spreading east with the seed
        return (lambda b: Wd.hsh(b.i, b.j, 13) < 0.25*min(1, (t-121.3)/3.8)), 99, 4
    if t < 128.7:
        f = 0.25+0.75*sig((t-126.2)/2.5)
        return (lambda b: Wd.hsh(b.i, b.j, 13) < f), 99, (2 if f < 0.7 else 1)
    return all_roofs, 99, 1


def warm_state(t):
    st = rain_state(t)
    if st is None:
        return None
    sel = st[0]
    return lambda b: sel(b)


def region_decks(cv, cam, top=1400.0, minr=6000.0):
    """at region scale: decks of the same kind over every inhabited place in view (footprints only)"""
    for (x, y, rk) in TOWNS:
        if math.hypot(x, y) < minr:
            continue
        p = sph(x, y, top)
        d = float(np.linalg.norm(p-cam.pos))
        rr = (rk*1000+1500)*1.6
        ell = [sph(x+rr*math.cos(q)*(1+0.25*math.sin(3*q+x)), y+rr*math.sin(q)*(1+0.2*math.cos(2*q+y)), top) for q in np.linspace(0, 2*math.pi, 18)]
        cv.poly(ell, fill=Wd.haze('#DCCFD3', d, 90000), alpha=0.7, depth=d, layer=5)


def scene_city(cv, cam, t, words=0.5, rain=True, deck=True, far=True, grid=False, pulses=False, station=True,
               windows=True, maxd=9000, rain_maxd=6000, top=None, city_skip=None, word_region=None, lights=False,
               rain_override=None, haze_D=6000, word_maxd=6000):
    """the city at dusk under the deck, as the plan sets it at time t"""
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
        Wd.draw_deck(cv, cam, top=tp)
        if far:
            Wd.draw_far_decks(cv, cam, top=1400 if tp > 700 else tp)
    st = rain_override if rain_override is not None else (rain_state(t) if rain else None)
    if st:
        sel, age, every = st
        Wd.draw_rain(cv, cam, sel, t=t, maxd=rain_maxd, age=age, every=every)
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
    """inhabited places at region scale: fixed list from the hash (clusters on plains and coasts)"""
    T = [(0.0, 0.0, 3.0)]               # this city (radius km)
    for k in range(520):
        r = 15000+760000*Wd.hsh(k, 101)**0.8
        a = math.radians(120+120*Wd.hsh(k, 102))     # west half-plane, spread north and south
        x, y = r*math.cos(a), r*math.sin(a)
        if not land_west(x, y):
            continue
        # hills between 20 and 60 km west stay empty (gaps over hills and empty land)
        if -60000 < x < -22000 and abs(y) < 30000:
            continue
        T.append((x, y, 2.0+8.0*Wd.hsh(k, 103)**2))
    # the coast's towns and the bay towns (km scale)
    for y in (-6000, -3500, 3000, 4200):
        T.append((Wd.shore_x(y)-600, y, 1.2))
    return T


TOWNS = towns_region()


def planet(cv, cam, electric=1.0, decks=1.0, honey=0.0, terminator=True, early_points=False, sun=True):
    """Earth from 45 km: limb, deep blue sky (no stars), sea, land to the limb, the coast and bay,
    decks over inhabited regions, electric lights (blue-white web) and honey cores."""
    alt = cam.pos[2]
    dip = math.degrees(math.acos(R_E/(R_E+alt)))
    yh = 540+math.tan(math.radians(cam.pitch+dip))*cam.fpx
    # deep blue above the limb, a thin bright band at the limb
    cv.spoly([(-400, -400), (2320, -400), (2320, yh), (-400, yh)], fill='#2A3157', layer=0, depth=1e12-1)
    cv.spoly([(-400, yh-90), (2320, yh-90), (2320, yh), (-400, yh)], fill='#4B5480', layer=0, depth=1e12-0.9)
    cv.spoly([(-400, yh-25), (2320, yh-25), (2320, yh+2), (-400, yh+2)], fill='#9C8FA8', layer=0, depth=1e12-0.8)
    if sun:
        # the sun just above the western limb: a soft glow kept below the characters' brightness
        sx, sy = 960+120, yh-26
        for k, (r, a) in enumerate(((150, 0.18), (90, 0.3), (45, 0.55))):
            cv.spoly([(sx+r*math.cos(q), sy+0.6*r*math.sin(q)) for q in np.linspace(0, 2*math.pi, 30)],
                     fill='#E8C9A6', alpha=a, layer=0, depth=1e12-0.5+k*0.01)
    # surface below the limb: a base of night land, then the sea polygon east of the coast
    cv.spoly([(-400, yh), (2320, yh), (2320, 1480), (-400, 1480)], fill='#3C3A48', layer=0, depth=1e12-0.4)
    # sea: east of the coast/bay (drawn on the sphere)
    sea = []
    for y in np.linspace(-700000, 700000, 120):
        sea.append(sph(max(Wd.shore_x(y), -200000), y))
    sea += [sph(900000, 700000), sph(900000, -700000)]
    cv.poly(sea, fill='#262B3E', depth=1e10, layer=1)
    # terminator: the far west still catches dusk light
    if terminator:
        band = [sph(-500000, y) for y in np.linspace(-700000, 700000, 40)]+[sph(-900000, y) for y in np.linspace(700000, -700000, 40)]
        cv.poly(band, fill='#57526A', depth=1e10-1, layer=1)
    # river (thin line at this scale) and the coast line
    cv.line([sph(x, Wd.river_y(x)) for x in np.linspace(-60000, 1850, 40)], '#4E5574', w=2.0, depth=1e10-2, layer=1)
    cv.line([sph(Wd.shore_x(y), y) for y in np.linspace(-200000, 120000, 120)], '#6E6A82', w=2.0, depth=1e10-3, layer=1)
    for (x, y, rk) in TOWNS:
        p = sph(x, y)
        d = float(np.linalg.norm(p-cam.pos))
        if decks > 0:
            rr = (rk*1000+1500)*1.6
            ell = [sph(x+rr*math.cos(q)*(1+0.25*math.sin(3*q+x)), y+rr*math.sin(q)*(1+0.2*math.cos(2*q+y)), 1200) for q in np.linspace(0, 2*math.pi, 18)]
            cv.poly(ell, fill=mix_hex(Wd.haze('#B9AAB4', d, 400000, to='#5A5570'), '#3C3A48', 1-decks), alpha=0.42*decks+0.01,
                    depth=d-50, layer=5)
    # the electric web: links between neighbouring towns, then the lights
    if electric > 0:
        pts = [(x, y, rk) for (x, y, rk) in TOWNS]
        n = len(pts)
        shown = max(12, int(n*electric)) if not early_points else 12
        order = sorted(range(n), key=lambda i: -pts[i][2])[:shown]
        sel = [pts[i] for i in order]
        if not early_points:
            for i, (x, y, rk) in enumerate(sel):
                dd = sorted(((math.hypot(x-x2, y-y2), j) for j, (x2, y2, r2) in enumerate(sel) if j != i))[:2]
                for (_, j) in dd:
                    x2, y2, _ = sel[j]
                    q0, q1 = sph(x, y), sph(x2, y2)
                    d = float(np.linalg.norm((q0+q1)/2-cam.pos))
                    cv.line([q0, (q0+q1)/2, q1], '#7F93B0', w=1.5, alpha=0.8, depth=d-60, layer=5)
        for (x, y, rk) in sel:
            p = sph(x, y, 50)
            d = float(np.linalg.norm(p-cam.pos))
            pxr = min(12.0, max(2.5, 0.35*rk*1000*cam.fpx/d))
            cv.dot(p, P['electric'], pxr, depth=d-70, layer=5)
            if honey > 0:
                cv.dot(p, P['honey'], max(2.0, pxr*0.55*honey), depth=d-71, layer=5)
