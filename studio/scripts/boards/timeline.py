"""The film as one world in time (shot plan revision 6).

world_at(cv, cam, t) draws everything the plan puts in the world at film time t, from the
camera of campath.cam_at(t). Every board is a still of it at the board's time, and every
animatic frame is the same function at its own time, so the boards are registered on one
world and nothing pops or doubles where one board hands over to the next (R5-25, F29).

Times are the recorded v8 take's on the film clock (word onsets from v8_times --words).
"""
import math
import sys
import numpy as np
from shapely.geometry import Polygon as SPoly
from gpdraw import mix_hex
import world as Wd
from world import P
import sets as St
import campath
from boardkit import F
from shaped import ShapedFont

sys.path.insert(0, '/home/claude/q4/wt/studio/scripts/plan_checks')
import c1_c2 as P12             # noqa: E402
import r5_act1 as A1            # noqa: E402  (the copies' fill front, unchanged)
import r7_act4 as A7            # noqa: E402  (revision 7: the seed before 2:02.8)
import r8_act4 as A8            # noqa: E402  (revision 8, R8-7: the seed and the film as one growth)

LAW = 45.0                      # word line height = height / 45 (revision 5)
U, V = np.array([0, 1.0, 0]), np.array([0, 0, 1.0])
XW = Wd.XW


def _sm(u):
    """smoothstep on [0, 1] (animatic v5: shrinks and grows whose per-drawing ratio must stay under 1.25)"""
    u = min(max(u, 0.0), 1.0)
    return u*u*(3-2*u)


def sig(u):
    """the film's signature ease, cubic Bezier (0.45, 0, 0.25, 1), for characters"""
    u = min(max(u, 0.0), 1.0)
    lo, hi = 0.0, 1.0
    for _ in range(36):
        s = (lo+hi)/2
        x = 3*(1-s)**2*s*0.45+3*(1-s)*s*s*0.25+s**3
        if x < u:
            lo = s
        else:
            hi = s
    s = (lo+hi)/2
    return 3*(1-s)*s*s+s**3


def S5(u):
    u = min(max(u, 0.0), 1.0)
    return u*u*u*(10-15*u+6*u*u)


def rmp(t, a, b):
    return min(max((t-a)/(b-a), 0.0), 1.0)

def faded(cv, a, fn, *args, **kw):
    """draw fn(...) with every stroke's alpha multiplied by a (revision 8: the region-to-city handover)"""
    if a <= 0.005:
        return
    n0 = len(cv.items)
    fn(*args, **kw)
    if a < 0.995:
        for it in cv.items[n0:]:
            it['alpha'] *= a


def city_k(cam, t):
    """revision 8 (R8-8, R8-13): the handover between the region map and the city's geometry, by height: above 2.4 km
    (1:11.7-1:21.4) this city is region-scale land and lights under the translucent deck glow (no pale square of blocks
    and ground tiles); below 1.7 km it is the city; between, one fade (1:10.6-1:11.7 up, 1:21.4-1:22.4 down)"""
    if not (66.0 <= t < 84.0):
        return 1.0
    if t >= 78.0:
        # revision 8.1 (session 2, G2 on v6: 67 % of pixels changed in one drawing at 1:21.8): on the way down the
        # handover runs by the clock over 1:21.0-1:22.8 (1.8 s, at most 0.10 a drawing), not by height over 2.4-1.7 km
        # (0.19 a drawing): with the valley's opening now wider than the frame the city fills the frame while it hands
        # over, where v5's crust had hidden most of it
        return S5((t-81.0)/1.8)
    return S5((2400.0-cam.pos[2])/700.0)


_ALTK = {'t': None}
ALTK_T = (77.9, 80.55)


def alt_k(cam):
    """the altitude palette key (night sky and land high up, dusk low down). The C10 descent falls from 20 km to
    4 km in 1.6 s (79.0-80.6), which turned the whole frame from night to dusk in about a second (v4 measure: a
    whole-frame step at 1:19.2). Revision 7 animatic v4: over the descent the key follows the clock instead,
    a smoothstep from 77.9 (after the electric growth has read) to 80.55 (where the camera passes 4 km), never
    above the altitude key, so the change takes 2.65 s and stays continuous at both ends"""
    k = rmp(cam.pos[2], 4000.0, 20000.0)
    t = _ALTK['t']
    if t is not None and ALTK_T[0] <= t < ALTK_T[1]:
        u = min(max((t-ALTK_T[0])/(ALTK_T[1]-ALTK_T[0]), 0.0), 1.0)
        k = min(k, 1.0-u*u*(3-2*u))
    elif t is not None and ALTK_T[1] <= t < 82.0:
        k = min(k, 0.0)
    return k



# ================================================================== the deck in time
# revision 6 (R6-4, R6-5, R6-6): the thickness is one curve and one drawing model. Every change is a
# quintic (C2 at both ends): the sink 0:12.50-0:13.70, the film held, the swell 0:14.21-0:16.71; the
# rewind's sink 1:23.61-1:24.75; Act 4's swell 2:05.3-2:07.6 grown from the film by the same curve.
T_SHRINK, T_FILM, T_GREW, T_SWELL_END = 12.50, 13.70, 14.21, 16.71
T_POWER_END, T_FILM_BACK, T_CLEAR = 83.61, 84.75, 85.2
T_SEED600, T_FILM_COAST, SWELL2 = 122.80, 125.3, (125.3, 127.6)
FILM = 602.4


def deck_top(t):
    if t < T_SHRINK:
        return 1400.0
    if t < T_FILM:
        return FILM+797.6*(1-S5((t-T_SHRINK)/(T_FILM-T_SHRINK)))
    if t < T_GREW:
        return FILM
    if t < T_SWELL_END:
        return FILM+797.6*S5((t-T_GREW)/(T_SWELL_END-T_GREW))
    if t < T_POWER_END:
        return 1400.0
    if t < T_FILM_BACK:          # Act 2 plays backward: the deck sinks to the film (1.14 s)
        return FILM+797.6*(1-S5((t-T_POWER_END)/(T_FILM_BACK-T_POWER_END)))
    if t < SWELL2[0]:
        return FILM
    if t < SWELL2[1]:            # Act 4: the swell, line 5's curve, seen side-on
        return FILM+797.6*S5((t-SWELL2[0])/(SWELL2[1]-SWELL2[0]))
    return 1400.0


def deck_present(t):
    return not (T_CLEAR <= t < T_SEED600)


def film_r(t):
    """revision 8 (R8-7, r8_act4): the film is the seed's base spreading as a disc round the seed's centre: its radius from
    the seed's own half-width (168 m) by one quintic to the cliff line at 2:05.3, on north and south along the coast to
    4.2 km by 2:06.3, then out of frame (60 km by 2:07.6); None before 2:02.8"""
    if t < A8.FILM0:
        return None
    if t < A8.T_NS:
        return float(A8.radius8(t))
    return 4200.0+(60000.0-4200.0)*S5((t-A8.T_NS)/1.3)


FILM_XC, FILM_YC = float(A8.XC), float(A8.YC)


def in_film(x, y, t, margin=0.0):
    r = film_r(t)
    return r is not None and math.hypot(x-FILM_XC, y-FILM_YC) < r-margin and x < Wd.FACE


def film_edge(t):
    """the film's easternmost reach (for the few checks that need one number)"""
    r = film_r(t)
    return min(FILM_XC+r, Wd.FACE) if r is not None else -704.0


def deck_cleared(t):
    if T_FILM_BACK <= t < T_CLEAR:
        r = 9000.0*S5((t-T_FILM_BACK)/(T_CLEAR-T_FILM_BACK))
        return lambda x, y: abs(y-80.0) < r and not (abs(x-THREAD_A[0]) < 160 and abs(y-THREAD_A[1]) < 160)
    if T_SEED600 <= t < SWELL2[1]:
        return lambda x, y: not in_film(x, y, t)
    return None


def break_at(t):
    return Wd.BREAK_POLY if 47.0 <= t < T_CLEAR else None


# ================================================================== Act 1: the strip (R5-8)
FS = '/usr/share/fonts/truetype/freefont/'
LS = '/usr/share/fonts/truetype/liberation/'
ZH = '/usr/share/fonts/truetype/wqy/wqy-zenhei.ttc'
# revision 6 (R6-2): one row alternating familiar kinds and other scripts, south to north, measured from
# the fonts (r6_act1.py): Arabic, a novel's first line, Chinese, a recipe, Cyrillic, code, Greek, a
# headline, a forum post, Devanagari, an encyclopedia line (53.4 em, repeating every 3.10 km)
SNIP = [('\u0646\u0648\u0631', FS+'FreeSerif.ttf'),
        ('Call me Ishmael.', FS+'FreeSerifItalic.ttf'),
        ('\u65b0\u95fb', ZH),
        ('2 cups flour', FS+'FreeSans.ttf'),
        ('\u043c\u0438\u0440', FS+'FreeSerif.ttf'),
        ('x = 42;', FS+'FreeMonoBold.ttf'),     # animatic v5: bold (FreeMono's hairline strokes read at 3.4-4.1:1; same advance)
        ('\u03bb\u03cc\u03b3\u03bf\u03c2', FS+'FreeSerif.ttf'),
        ('STORM HITS', LS+'LiberationSans-Bold.ttf'),
        ('+1 same bug', FS+'FreeSans.ttf'),
        ('\u0938\u0924\u094d\u092f', FS+'FreeSerif.ttf'),
        ('The Nile flows north.', FS+'FreeSerif.ttf')]
EM_STRIP, ROW, GAP_EM = 60.0, 75.0, 0.7          # em 60 m (plan 58 m): keeps em >= 63 px while C3 looks down 15 deg
STRIP_Y0 = -572.0               # the row's first snippet starts here (revision 8, R8-5: 170 m further north)
_SF = {}


def _sf(path):
    if path not in _SF:
        _SF[path] = ShapedFont(path)
    return _SF[path]


def _strip_layout():
    """(start y, end y, snippet index) for one repeat (r6_act1.py's layout): at y 0 the frame holds the
    novel line, the recipe and the code with Arabic, Chinese and Cyrillic; the truck north carries Greek,
    the headline and the forum post through title-safe"""
    pos, y = [], STRIP_Y0
    for i, (s, p) in enumerate(SNIP):
        w = _sf(p).width_em(s)*EM_STRIP
        pos.append((y, y+w, i))
        y += w+GAP_EM*EM_STRIP
    return pos, y-STRIP_Y0


STRIP, REPEAT = _strip_layout()


def rows_total(t):
    """the strip and its copies, in rows of the strip (1 = the strip itself, 10.67 at rest)"""
    if t < A1.T_AGAIN:
        return 1.0
    dt = min(t-A1.T_AGAIN, A1.T_FULL-A1.T_AGAIN)
    return 1.0+9.67*float(A1.front(dt))/A1.ROWS


# revision 8 (R8-11): no halo behind text (§2.3 rule 3). Instead, inside each text's clear zone (its glyph box plus one
# em on screen) the underside is held at luminance 0.10 (#7C4F10; its 95th percentile 0.11 or less: no pocket, lobe belly
# or wisp shows through), feathered over one more em to the surrounding underside (r8_contrast.py)
ZONE_COL = '#86570F'          # luminance 0.119 (5.0:1 for the cream); the rendered underside round it is about 0.125


def _zone_shape(box, e):
    """the clear zone grown by e px, as a soft ellipse round the box (it contains the box), never a rectangle"""
    from shapely.geometry import Polygon as _Pg
    x0, y0, x1, y1 = box
    cx, cy = (x0+x1)/2, (y0+y1)/2
    rx, ry = (x1-x0)/2*1.2+e, (y1-y0)/2*1.35+e
    return _Pg([(cx+rx*math.cos(q), cy+ry*math.sin(q)) for q in np.linspace(0, 2*math.pi, 72, endpoint=False)])


ZONE_DISC = False              # revision 8.1 (R81-1): the disc is gone (it read as a dark patch, V5-01); see Wd.BELLY_A
# revision 8.1 (R81-1): the words set against the underside (the hero line and its pieces, "river" once lifted) are light
# cream, the same hue 10 % lighter (luminance 0.88 against cream's 0.80): 4.5:1 against a ring at 0.156 rather than 0.138
CREAM_LIGHT = '#FCF3E0'          # revision 8.2 (R82-4): was #FAF0DA (luminance 0.88 -> 0.90; still under the warm-white #FFF4E0)
RAIN_CULL = False             # revision 8.1 (R81-1): rain passes behind "river" (a culled column read as a banner, V5-01)


CLOSE_THREAD, CLOSE_BEAD, CLOSE_THIN = 0.2, 0.25, 0.6    # (session 2: beads 0.55 -> 0.25: at 2:21.1 the beads set the ring, 4.39:1)


def closing_rain(t):
    """revision 8.1 (R81-1, V5-01): from "turn" the lens pulls focus to "river" (18 m) and the rain behind it, 0.1-7 km
    away, goes out of focus, the whole frame alike, over the word's lift (2:19.26-2:20.46): a thin thread spread by the
    blur keeps 20 % of its brightness, a bead (a point, which blurs into a soft disc) 25 %; the rain also eases to 60 %
    of its threads (each thread fading on its own hash over its own share of the ramp). Nothing is culled round the
    word: no column, no zone. Returns (thread factor, bead factor, kept fraction)"""
    u = _sm(rmp(t, T_TURN-0.4, T_TURN+0.8))
    return 1.0-(1.0-CLOSE_THREAD)*u, 1.0-(1.0-CLOSE_BEAD)*u, 1.0-(1.0-CLOSE_THIN)*u


def clear_zone_dark(cv, cam, box, em):
    """revision 8 (superseded by 8.1): darken the underside inside a text's clear zone; box = glyph box + 1 em (screen px)"""
    if box is None or cam.pos[2] >= Wd.BASE or not ZONE_DISC:
        return
    geom = SBox(Wd.DECK_X[0], Wd.DECK_Y[0], Wd.FACE, Wd.DECK_Y[1])
    rings = _screen_rings(cam, geom, Wd.BASE)
    if not rings:
        return
    from shapely.ops import unary_union as _uu
    under = _uu(rings)
    steps = [(0.0, 1.0), (0.4, 0.82), (0.8, 0.64), (1.2, 0.48), (1.6, 0.34), (2.0, 0.22), (2.5, 0.11)]
    prev = None
    for k, (f, a) in enumerate(steps):
        z = _zone_shape(box, f*em)
        ring = z if prev is None else z.difference(prev)
        prev = z
        g = ring.intersection(under)
        for pg in getattr(g, 'geoms', [g]):
            if pg.is_empty or not hasattr(pg, 'exterior'):
                continue
            for piece in _no_holes(pg):
                cv.spoly(list(piece.exterior.coords)[:-1], fill=ZONE_COL, alpha=a, layer=1, depth=2e9-20-k*0.1)


def strip_fill(t):
    return sig((t-17.38)/(24.3-17.38))


def _face_span(cam, margin=1.25):
    D = cam.pos[0]-Wd.FACE
    half = D*18.0/cam.focal*margin+200
    return cam.pos[1]-half, cam.pos[1]+half


def strip_row(cv, cam, z0, zband=(0.0, ROW), ya=None, yb=None, text=True, tclip=None, depth=None, alpha=0.6, measure=None):
    """one row of the strip on the cliff face: the paper-light band (40 % translucent) from z0+zband[0]
    to z0+zband[1], with the identical row of real public text in dark ink (em 58 m)"""
    x = Wd.FACE+1.0
    d = depth if depth is not None else float(np.linalg.norm(np.array([x, cam.pos[1], z0+40])-cam.pos))
    za, zb = z0+zband[0], z0+zband[1]
    if zb-za > 0.3:
        cv.poly([(x, ya, za), (x, yb, za), (x, yb, zb), (x, ya, zb)], fill=P['cream'], alpha=alpha, depth=d+200, layer=5)
    if not text:
        return
    base_off = 22.5                 # the baseline 0.30 of the row above its foot: descenders never clipped (R2-28)
    k0 = math.floor((ya-STRIP[0][0])/REPEAT)-1
    first = True
    for k in range(k0, k0+4):
        for (a, b, i) in STRIP:
            a2, b2 = a+k*REPEAT, b+k*REPEAT
            if b2 < ya or a2 > yb:
                continue
            s, p = SNIP[i]
            lo, hi = (tclip if tclip else (-1e9, 1e9))
            vc = (lo-base_off, hi-base_off)
            _sf(p).draw(cv, s, np.array([x+1.0, a2, z0+base_off]), U, V, EM_STRIP, P['ink'], depth=d+199, vclip=vc,
                        measure=(measure if (first and measure and a2 < cam.pos[1] < b2+400) else None))
            if a2 < cam.pos[1] < b2+400:
                first = False


def strip(cv, cam, t):
    """the strip (17.38-), its glint and tidemark (line 8), the band of light (line 8), the copies (lines 9-10)"""
    if not (17.38 <= t < 40.0) or cam.pos[0] <= Wd.FACE+20:
        return
    ya, yb = _face_span(cam)
    x = Wd.FACE+1.0
    d = float(np.linalg.norm(np.array([x, cam.pos[1], 900])-cam.pos))
    f = strip_fill(t)
    tot = rows_total(t)
    full = int(math.floor(tot+1e-9))
    # the strip itself, filling from the cliff's foot (its text revealed as the band fills)
    hfill = ROW*f
    # measured only once the fill has passed the text's cap height (before that the row is still being revealed and
    # cannot be read whole; v4 measure: the box was logged from 17.38 over the unrevealed row)
    strip_row(cv, cam, 600.0, (0.0, hfill), ya, yb, tclip=(-1e9, hfill) if f < 0.999 else None, depth=d,
              measure='strip (recognition)' if hfill >= 22.5+0.72*EM_STRIP else None)
    # completed copies and the copy in flight
    for k in range(1, int(math.ceil(tot-1e-9))):
        if tot >= k+1:
            strip_row(cv, cam, 600.0+ROW*k, (0.0, ROW), ya, yb, depth=d-0.01*k)
        else:
            u = tot-k                       # the copy in flight lifts off the row below and rises
            zb = 600.0+ROW*(k-1+u)
            top = 600.0+ROW*k
            strip_row(cv, cam, zb, (top-zb, ROW), ya, yb, tclip=(top-zb, 1e9), depth=d-0.01*k)
    ztop = 600.0+ROW*(f if tot <= 1.0 else tot)
    # feathered top edge (the figure is an estimate)
    for k, a in enumerate((0.32, 0.18, 0.08)):
        cv.poly([(x, ya, ztop+k*5), (x, yb, ztop+k*5), (x, yb, ztop+(k+1)*5), (x, ya, ztop+(k+1)*5)], fill=P['cream'], alpha=a,
                depth=d+200.5, layer=5)
    # tidemarks between completed rows (deep honey-brown, 4.0:1 on the strip)
    for k in range(1, full):
        z = 600.0+ROW*k
        cv.line([(x+1.5, ya, z), (x+1.5, yb, z)], P['honey_deep'], w=3.0, depth=d+198, layer=5)
    yl, yr = cam.pos[1]-(cam.pos[0]-Wd.FACE)*18/cam.focal, cam.pos[1]+(cam.pos[0]-Wd.FACE)*18/cam.focal
    # line 8: the glint runs along the strip's top edge, crossing centre on "tenth" (25.45)
    if t >= 24.95:
        u = 0.5*rmp(t, 24.95, 25.45)+0.5*rmp(t, 25.45, 26.2)
        head = yl-60+(yr-yl+120)*u
        cv.line([(x+1.6, ya, 675.0), (x+1.6, min(head, yb), 675.0)], P['honey_deep'], w=6.0, depth=d+197.9, layer=5)
        if t < 26.4:
            # revision 6 (R6-3): a warm-white core 14 px with a 40 px glow, the brightest pixel in frame
            fa = 1.0-rmp(t, 26.2, 26.4)
            for k, (L, a, w, c_, sf) in enumerate(((560, 0.75, 40, '#E8A94A', 0.45), (320, 0.9, 26, '#F6C877', 0.25), (160, 1.0, 14, P['warm_white'], 0.0),
                                                  (60, 1.0, 7, '#FFFFFF', 0.0))):
                cv.line([(x+2, head-L, 675.5), (x+2, head, 675.5)], c_, w=w, alpha=a*fa, depth=d+197-k*0.01, layer=5, soft=sf)
            cv.dot(np.array([x+2.5, head, 675.5]), '#FFFFFF', 20.0, depth=d+196.9, layer=5, alpha=fa)
    # line 8: a soft band of brighter honey light climbs the wall from the tidemark to the top
    if 25.9 <= t < 27.7:
        zb_ = 675.0+(1390.0-675.0)*sig((t-25.9)/1.6)
        fade = 1.0-rmp(t, 27.3, 27.7)
        for k, (hh, a) in enumerate(((70, 0.18), (36, 0.3), (14, 0.45))):
            cv.poly([(x+0.5, ya, zb_-hh), (x+0.5, yb, zb_-hh), (x+0.5, yb, zb_+hh), (x+0.5, ya, zb_+hh)], fill='#F6C878',
                    alpha=a*fade, depth=d+199.5-k*0.01, layer=5)
    # line 9: the strip's top edge brightens before the copy lifts on "again"
    if 27.5 <= t < 28.6:
        a = rmp(t, 27.5, 28.11)*(1-rmp(t, 28.11, 28.6))
        cv.line([(x+2, ya, 675.0), (x+2, yb, 675.0)], P['warm_white'], w=6.0, alpha=0.9*a, depth=d+196, layer=5, soft=0.5)


SHEET_T = (16.9, 24.3)


def sheets(cv, cam, t):
    """lines 6-7 (revision 6, R6-1): words lift from the lit windows of the coast and the city under the
    deck (1.2-3.4 km from the camera) and turn into sheets of paper-light as they rise; a sheet is its
    height / 7.5 tall (word law: 20 px from about 150 m up, 50-75 px as it joins the strip), about 120
    in frame at once, converging on the cliff's foot at the frame centre where the strip builds"""
    if not (SHEET_T[0] <= t < 24.9) or cam.pos[0] <= Wd.FACE:
        return
    DUR = 2.6
    ABS = 24.3          # revision 8 (R8-15): the strip's fill completes; the sheets still in flight land and are absorbed
    for k in range(400):
        r = SHEET_T[0]-1.2+k*0.0215              # release times, about 46 a second
        a = t-r
        if not (0 <= a < DUR) or r > SHEET_T[1]-1.4:
            continue
        cy0 = campath.cam_at(max(r, 13.2))[0][1]
        cy1 = campath.cam_at(min(r+DUR, 35.3))[0][1]
        # a window in the coast's towns under the deck, inside the camera's view at release
        x0 = -390.0+2200.0*Wd.hsh(k, 212)
        spread = 0.62*(Wd.FACE+1120.0-x0)*18.0/24.0
        y0 = cy0+spread*(Wd.hsh(k, 211)-0.5)*2
        z0 = 14.0+10.0*Wd.hsh(k, 213)
        # the destination: the cliff's foot near the frame centre, where the strip builds; a sheet arrives
        # hanging just under the base line and is taken into the strip (it never crosses the strip's text)
        zend = 600.0-0.5*600.0/7.5-2.0
        y1 = cy1+1200.0*(Wd.hsh(k, 214)-0.5)
        u = sig(a/DUR)
        shrink = 1.0
        if r+DUR > ABS:
            # in flight when the fill completes: it lands, shrinking into the strip over 0.4-0.6 s, the last by 0:24.9
            s0 = ABS-0.2+0.2*Wd.hsh(k, 217)
            s1 = min(s0+0.4+0.2*Wd.hsh(k, 218), 24.9)
            g = sig(rmp(t, s0, s1))
            u = u+(1.0-u)*g
            shrink = 1.0-g
            if shrink <= 0.02:
                continue
        z = z0*math.exp(math.log(zend/z0)*u)                # an exponential rise, like every word
        x = x0+(Wd.FACE-3.0-x0)*u**1.4
        y = y0+(y1-y0)*u
        p = np.array([x, y, z])
        cc = cam.to_cam(p)
        if cc[2] < 10:
            continue
        dd = float(np.linalg.norm(cc))
        al = 1.0-rmp(a, DUR-0.35, DUR)
        if z < 70:
            Wd.word_texture(cv, cam, p, z/LAW*shrink, z/LAW*shrink*cam.fpx/cc[2], dd, seed=k, alpha=0.95*al)
            continue
        hh = z/7.5*shrink                                   # the word law for a sheet
        ww = hh*0.72
        tl = 0.18*(Wd.hsh(k, 216)-0.5)
        r_, up = cam.right, np.array([0.0, 0.0, 1.0])
        q = [p-r_*ww/2-up*hh/2+up*hh*tl, p+r_*ww/2-up*hh/2-up*hh*tl, p+r_*ww/2+up*hh/2-up*hh*tl, p-r_*ww/2+up*hh/2+up*hh*tl]
        cv.poly(q, fill=P['cream'], line='#C9BEA6' if hh*cam.fpx/cc[2] > 14 else None, w=1.2, alpha=0.95*al, depth=dd, layer=5)
        px = hh*cam.fpx/cc[2]
        if px > 16:                                         # ruled lines of grey text (texture)
            for j in range(5):
                zz = p[2]+hh*(0.32-0.14*j)
                L = ww*(0.62+0.2*Wd.hsh(k, 220+j))
                cv.line([p-r_*L/2+up*(zz-p[2]), p+r_*L/2+up*(zz-p[2])], '#A79C88', w=max(1.2, 0.06*px), alpha=al, depth=dd-0.01, layer=5)


# ================================================================== Act 1: the hero line (R5-3, R5-4)
HERO = 'hamburger near me?'
T_ENTER = 0.55                  # she presses Enter; the line lifts off her screen over 0.45 s, out by K1 (1.0)
HERO_LIFT_END = 1.55            # revision 8.1 (R81-5): the lift runs 1.0 s, growing geometrically (V5-05)
T_WORD, T_PIECE = 7.283, 8.067
TOKS = [('ham', 0, 3), ('bur', 3, 6), ('ger', 6, 9), ('near', 10, 14), ('me', 15, 17), ('?', 17, 18)]


def hero_layout(lh):
    """x offset (metres, along +y) of each character of the one-line hero line, centred on y 0"""
    f = F['lora']
    adv = [f.width(c, lh) for c in HERO]
    W = sum(adv)
    xs = np.cumsum([0]+adv[:-1])-W/2
    return xs, adv, W


def hero_line(cv, cam, t):
    """the one hero-line object: her typed line lifting off the screen (0.9), at window scale in two
    centred lines (to 1.8), re-flowing into one line on overlapping eases (1.8-2.6) so the second
    line never crosses the first, rising (word law / 45) to rest against the base on "word" (7.28),
    splitting into beads at the base surface (near, me, ? on "word"; ham, bur, ger on "piece"); the
    beads hang touching the base for 1.2 s, then sink into it."""
    if t < T_ENTER:
        return
    f = F['lora']
    h = P12.h(t)
    lh = h/LAW
    x0 = XW+0.35 if h < 40 else XW
    if t < 2.6:
        w1 = f.width('hamburger', lh); w2 = f.width('near me?', lh); sp = f.width(' ', lh)
        W = w1+sp+w2
        uh = sig((t-1.8)/0.55)
        uv = sig((t-2.0)/0.6)
        a1 = -w1/2+(-W/2+w1/2)*uh                     # hamburger eases left (left edge)
        a2 = (-w2/2)*(1-uh)+(W/2-w2)*uh                # near me? eases right (left edge)...
        zc = h
        z1 = zc+lh/2*(1-uv)
        z2 = zc-lh/2*(1-uv)                            # ... then up beside it
        lift = 1.0
        o = np.array([x0, 0.0, 0.0])
        al = 1.0
        if t < HERO_LIFT_END:                          # lifting off the laptop into the opening (R2-23)
            # revision 8.1 (R81-5, V5-05): it lifts over 1.0 s (0:00.55-0:01.55), growing geometrically from 0.25 of its
            # window size (at most 1.23 x per drawing; it grew 2.0 x in one drawing at 0:00.8) and fading in over its
            # first 0.25 s off the screen, so it never pops
            # (revision 8.2, V6-19: on a gentler ease, half linear and half smoothstep, peak rate 1.25 x the mean, so with the
            # camera's move it stays well inside 1.25 x per drawing on screen)
            _u = rmp(t, T_ENTER, HERO_LIFT_END)
            lift = 0.5*_u+0.5*_sm(_u)
            src = np.array([XW-1.5, 0.45, 20.95])
            o = src+(np.array([x0, 0.0, 0.0])-src)*lift
            o[2] = 0.0
            al = rmp(t, T_ENTER, T_ENTER+0.25)
        s_ = 0.25**(1.0-lift)
        for (txt, a, z, m) in (('hamburger', a1, z1, 'hero line'), ('near me?', a2, z2, None)):
            zz = (20.95+(z-20.95)*lift) if t < HERO_LIFT_END else z
            yy = o[1]+a*s_
            cv.text(txt, f, np.array([o[0], yy, zz]), U, V, lh*s_, CREAM_LIGHT, valign='center', align='left',
                    depth=float(np.linalg.norm(np.array([o[0], yy, zz])-cam.pos))-0.5, measure=m if lift >= 0.999 else None,
                    alpha=al)
        return
    if t < T_WORD:
        o = np.array([x0, 0.0, min(h, 600.0-0.55*h/LAW)])     # it eases to rest against the base, never into it
        cv.text(HERO, f, o, U, V, lh, CREAM_LIGHT, valign='center', measure='hero line')
        return
    # at rest against the base (600 m): the line's top touches the base
    lh = 600.0/LAW
    xs, adv, W = hero_layout(lh)
    dia = Wd.glyph_bead_d(600.0)
    zc = 600.0-dia/2
    xr = XW
    # the capsule row the six beads settle into (glyph width + 0.35 line height, gaps 0.3 diameter)
    lens = [max(f.width(s, lh)+0.35*lh, dia) for (s, a, b) in TOKS]
    gap = 0.3*dia
    Wr = sum(lens)+gap*5
    slot, yy = [], -Wr/2
    for L in lens:
        slot.append(yy+L/2); yy += L+gap
    shift = hero_shift(t, xs, adv, slot, lens, gap)
    shift_p = hero_shift(T_PIECE, xs, adv, slot, lens, gap)
    cen = []
    for i, (s_, a, b) in enumerate(TOKS):
        start = xs[a]+sum(adv[a:b])/2+(shift_p if i < 3 else 0.0)   # each bead forms where its glyphs stood
        t0 = T_WORD if i >= 3 else T_PIECE
        m = sig((t-t0)/0.6) if t >= t0 else 0.0                     # ...and the gaps open over 0.6 s
        cen.append((start+(slot[i]-start)*m, m, t0))
    # revision 8 (R8-15): each capsule's length is its full margin (glyph + 0.35 line height) but never reaches its
    # neighbour's: the capsules' outlines form round each piece first (touching), then the gaps open
    Ls = []
    for i, (s_, a, b) in enumerate(TOKS):
        c, m, t0 = cen[i]
        Lf = f.width(s_, lh)+(0.35 if i >= 3 else -0.0+0.35*m)*lh
        Lf = max(Lf, dia) if i >= 3 else Lf
        lim = 1e9
        for j in (i-1, i+1):
            if 0 <= j < len(TOKS) and t >= cen[j][2]:
                lim = min(lim, 2*(abs(cen[j][0]-c)-0.5*Ls[j] if j < i else abs(cen[j][0]-c)/2))
        Ls.append(max(min(Lf, lim), 0.3*dia))
    for i, (s_, a, b) in enumerate(TOKS):
        c, m, t0 = cen[i]
        if t < t0:
            continue
        # hang 1.2 s touching the base, then flatten into glints over 0.4 s: the part above the base is hidden, so the
        # bead shortens from below into the base line, its glyph fading (R2-18, R8-15: never a one-drawing vanish)
        sink = sig((t-t0-1.2)/0.4)
        if sink >= 0.995:
            continue
        vs = 1.0-sink
        z = 600.0-dia/2*vs
        form = sig(rmp(t, t0, t0+0.3))      # animatic v5 (G9 0:07.3, 0:08.1): every capsule forms over 0.3 s (near, me, ?
        #                                      had none: their words turned into capsules in one drawing)
        Wd.draw_capsule(cv, cam, np.array([xr, c, z]), U, V, s_, f, lh, dia, vs=vs, L=Ls[i], alpha=form, ink=form,
                        measure=('beads (em)' if (i == 3 and sink == 0) else None))
    if t < T_WORD+0.3:
        # animatic v5: "near", "me" and "?" hand over to their capsules over 0.3 s, in place, as "hamburger" does
        for i, (s_, a, b) in enumerate(TOKS):
            if i >= 3:
                cv.text(s_, f, np.array([xr, xs[a], zc-lh*0.28]), U, V, lh, CREAM_LIGHT, align='left',
                        alpha=1.0-rmp(t, T_WORD, T_WORD+0.3))
    if t < T_PIECE+0.3:
        # "hamburger" still one word at rest, in place (eased left as near, me, ? open their gaps); on "piece" it hands
        # over to its three capsules over 0.3 s (animatic v5; was 0.2 s)
        o = np.array([xr, xs[0]+shift, zc-lh*0.28])
        cv.text('hamburger', f, o, U, V, lh, CREAM_LIGHT, align='left', measure='hamburger at rest' if t < T_PIECE else None,
                alpha=1.0-rmp(t, T_PIECE, T_PIECE+0.3))


def hero_shift(t, xs, adv, slot, lens, gap):
    return min(min(slot[3]-lens[3]/2-gap, xs[0]+sum(adv[0:9]))-(xs[0]+sum(adv[0:9])), 0.0)*sig((t-T_WORD)/0.6)


def hero_box(cam, t, with_em=False):
    """the hero line's screen box plus one em on screen (revision 6, R6-19: no background word in it)"""
    if t < T_ENTER or t > 9.4:
        return None
    f = F['lora']
    if t < T_WORD:
        h = P12.h(t); lh = h/LAW
        o = np.array([XW, 0.0, min(h, 600.0-0.55*h/LAW)])
        W = f.width(HERO, lh); H = lh*(2.2 if t < 2.6 else 1.1)
    else:
        lh = 600.0/LAW; o = np.array([XW, 0.0, 600.0-lh*0.6]); W = f.width(HERO, lh)*1.25; H = lh*1.3
    c = cam.px(o)
    if c[2] <= 1.0:
        return None
    k = cam.fpx/c[2]
    em = lh/1.28*k
    if with_em:
        return (c[0]-W/2*k-em, c[1]-H/2*k-em, c[0]+W/2*k+em, c[1]+H/2*k+em), em
    return (c[0]-W/2*k-em, c[1]-H/2*k-em, c[0]+W/2*k+em, c[1]+H/2*k+em)


# ================================================================== Act 2: her block's rooms (R5-10, R5-11)
LH22 = 22.0/LAW                  # word size at the windows: line height 0.489 m (em 68 px at 13.5 m, 45 mm)
LAPTOP = {0.0: (XW-1.55, 0.45, 20.95), 4.5: (XW-1.5, 4.7, 21.2), 9.0: (XW-1.56, 8.7, 21.15), 13.5: (XW-1.56, 14.05, 20.9)}
# per room: (beads leave the skylight / gather, form start, read start, read end, shrink end, lines, token count)
# revision 6 (R6-12, r6_rooms_c11): each answer forms only after its input has left the frame and its beads
# have fallen the fixed 1.2 s; room 2's "Running late." is whole on "text" (46.41), room 3's pages lift on
# "a long document" (47.15), room 4's beads gather in his opening on "in" and the English is whole
# inside "another" (51.75)
# revision 7 (R7-11, R7-12, r7_rooms): room 2's beads gather only after her last ring has left the opening (46.10),
# "Running late." whole on "text" (46.40); room 3's beads leave once the lease's pages have cleared the opening (47.24),
# land 48.44, the summary whole at 48.74 before "summary" ends
# animatic v5 (G9: each answer shrank onto its device 1.7 x in one drawing and its last 0.15-scale drawing vanished):
# the shrink end is 0.3 s later (0.8 s), the scale falls geometrically to 0.3 and the text is absorbed into the screen
# (fading over the last 40 %), so no drawing shrinks it more than 1.25 x and nothing vanishes
ANSWERS = [(0.0, 43.90, 43.90, 44.20, 45.70, 46.50, ('Quay Diner', '400 m'), 5, 'her answer'),
           (4.5, 46.05, 46.10, 46.41, 47.61, 48.41, ('Running late.',), 3, 'room 2 answer'),
           (9.0, 48.44, 48.44, 48.75, 50.25, 51.05, ('12-month lease', "60 days' notice"), 9, 'room 3 summary'),
           (13.5, 51.45, 51.45, 51.75, 52.95, 53.75, ('I arrive', 'on Tuesday.'), 6, 'room 4 English')]


def window_text(cv, cam, lines, yc, col, scale=1.0, centre=None, font=None, lh=None, measure=None, alpha=1.0):
    font = font or F['lora']
    lh = (lh or LH22)*scale
    c = np.array([XW+0.12, yc, 22.0]) if centre is None else np.asarray(centre, float)
    n = len(lines)
    for i, ln in enumerate(lines):
        z = c[2]+(n-1)/2*lh-i*lh-0.3*lh
        o = np.array([c[0], c[1], z])
        cv.text(ln, font, o, U, V, lh, col, depth=float(np.linalg.norm(o-cam.pos))-0.6, measure=measure if i == 0 else None,
                alpha=alpha)


def answer(cv, cam, t, spec):
    """beads drop through the skylight and gather in the window opening; the answer forms there in
    honey and cools to cream (0.3 s), holds for its reading time, then shrinks onto the device"""
    yc, tb, tf, tr, te, ts, lines, n, name = spec
    if t < tb-0.35 or t > ts:
        return
    if t < tf+0.3:
        # beads falling inside the room past the head of the opening, then gathering
        for k in range(n):
            ph = k/n
            fall = rmp(t, tb-0.35+0.05*k, tb-0.05+0.05*k)
            gath = rmp(t, tf, tf+0.25)
            p0 = np.array([XW-1.1, yc+0.9*(ph-0.5), 24.2-2.2*sig(fall)])
            p1 = np.array([XW+0.05, yc+1.6*(ph-0.5), 22.0+0.25*math.sin(7*ph)])
            p = p0+(p1-p0)*sig(fall)
            alpha = 1.0-gath
            if fall > 0 and alpha > 0.02:
                Wd.draw_bead(cv, cam, p, 0.20, alpha=alpha, depth=float(np.linalg.norm(p-cam.pos))-0.8)
    if t < tf-0.15:
        return
    form = rmp(t, tf, tf+0.3)
    # revision 8.2 (R82-7, V6-10): it fades in over 0.34 s and cools from honey to cream over 0.44 s (it went from faint to
    # full in about one drawing), growing from 0.7 over the same 0.34 s; it is whole, cool and opaque at its read start
    # tr = tf + 0.3 (R82-4: on the encoded film a part-honey, part-faded first read drawing measured 2.6-4.4:1)
    fa = rmp(t, tf-0.05, tf+0.29)
    # (revision 8.2, R82-4: the window texts in light cream: on the encoded film the room answers measured 4.32-4.48:1)
    col = mix_hex(P['honey'], CREAM_LIGHT, rmp(t, tf-0.15, tf+0.29))
    if t <= te:
        window_text(cv, cam, lines, yc, col, scale=0.7**(1.0-_sm(fa)), measure=(name if tr <= t <= te else None),
                    alpha=fa)
        return
    u = _sm((t-te)/(ts-te))
    dev = np.array(LAPTOP.get(yc, (XW-1.5, yc, 21.0)))
    c = np.array([XW+0.12, yc, 22.0])+(dev-np.array([XW+0.12, yc, 22.0]))*u
    window_text(cv, cam, lines, yc, CREAM_LIGHT, scale=0.4**u, centre=c, alpha=1.0-rmp(u, 0.6, 1.0))


def rings(cv, cam, p, r0=0.25, n=3, alpha=1.0, w=4.0):
    """speech: three soft cream sound-rings (no words)"""
    p = np.asarray(p, float)
    d = float(np.linalg.norm(p-cam.pos))-0.6
    for k in range(n):
        r = r0*(1+0.6*k)
        pts = [p+np.array([0, r*math.cos(a), r*math.sin(a)]) for a in np.linspace(0.35, math.pi-0.35, 14)]
        cv.line(pts, P['cream'], w=max(1.5, w-0.8*k), depth=d-0.01*k, alpha=alpha*(1-0.15*k))


def room_extras(t):
    """the per-room actions of lines 14-18 (C5), as extras for St.opening_block"""
    ex, poses, warm = {}, {}, {}
    # warmth: a room warms as its answer forms
    for spec in ANSWERS:
        warm[spec[0]] = rmp(t, spec[2], spec[2]+0.4)
    if t >= 41.07:
        warm[0.0] = max(warm.get(0.0, 0.0), 0.35*rmp(t, 41.07, 41.6))
    if 52.34 <= t:
        warm['lower'] = rmp(t, 52.4, 53.2)
    poses[0.0] = 'look' if 44.2 <= t < 46.6 else 'type'
    poses[13.5] = 'card' if 49.2 <= t < 50.2 else ('nod' if t >= 52.0 else 'type')
    poses[4.5] = 'phone' if 44.25 <= t < 46.6 else 'type'
    return ex, poses, warm


def room_overlays(cv, cam, t):
    """things that leave or reach the windows in lines 14-18 (drawn after the block)"""
    for spec in ANSWERS:
        answer(cv, cam, t, spec)
    # each answer's beads come down the thread above its roof (base -> roof, the fixed 1.2 s) before they
    # drop through the skylight into the room
    for spec in ANSWERS:
        yc, tb, n = spec[0], spec[1], spec[7]
        if tb-1.45 <= t < tb+0.1:
            roof = Wd.BLOCK['roof']+0.3
            Wd.thread(cv, cam, XW-2.5, yc, 600.0, roof, nseg=14, alpha=0.3*min(1.0, rmp(t, tb-1.45, tb-1.25)))
            fp, _ = Wd.fall_profile(roof)
            for k in range(n):
                tau = t-(tb-1.2)-0.05*k
                if 0.0 <= tau <= 1.2:
                    z, v = fp(tau)
                    Wd.draw_bead(cv, cam, (XW-2.5, yc, max(z, roof)), Wd.bead_d(max(z, roof)), smear=v/240.0, fade=True)
    # room 2 (revision 7, R7-11): speech transcribed as it is spoken: she lifts her phone at 0:44.25 and speaks
    # 0:44.45-0:45.70; a sound-ring (0.30 m: 53 px) leaves her phone every 0.25 s and rises out of the opening at
    # 3.5 m/s toward the roof and her thread, so three rings are rising above the window on "voice"
    for k in range(6):
        t0 = 44.45+0.25*k
        if t0 <= t < t0+1.25:
            a_ = t-t0
            z = 21.9+3.5*a_
            rings(cv, cam, (XW+0.15, 4.5+0.25, z), r0=0.15, n=1, alpha=1.0-rmp(a_, 0.9, 1.25), w=4.5)
    # room 3 (revision 7, R7-12): the lease's pages begin to lift 0.55 s before the line (46.60), a tall fan of a dozen
    # pages rising at 4.5 m/s, above the window through "a long document", out of the frame top by 47.61
    # revision 8.2 (R82-7, V6-09): the pages lift off the laptop and grow from 0.45 of their size into the opening over 0.45 s
    # (at most 1.2 x per drawing), fading in over 0.3 s; ten pages 0.02 s apart, each tilted its own way and fanned wider,
    # alternating sides, so they read as loose pages (a full-size stack appeared in one drawing and read as a slab)
    if 46.6 <= t < 47.9:
        lap = np.array(LAPTOP[9.0])
        for k in range(10):
            t0 = 46.60+0.02*k
            if t < t0:
                continue
            a_ = t-t0
            g_ = _sm(min(a_/0.45, 1.0))
            rise = 4.5*(a_-0.075) if a_ > 0.15 else 4.5*a_*a_/0.3
            side = 1.0 if k % 2 == 0 else -1.0
            tgt = np.array([XW+0.15+0.02*k, 9.0+side*0.14*((k+1)//2), 21.4+0.10*k+rise])
            c = lap+(tgt-lap)*g_
            sc_ = 0.45**(1.0-g_)
            ww, hh = 0.55*sc_, 0.75*sc_
            th = math.radians(20.0*(Wd.hsh(k, 9) - 0.5))
            ey = np.array([0.0, math.cos(th), math.sin(th)]); ez = np.array([0.0, -math.sin(th), math.cos(th)])
            al = rmp(a_, 0.0, 0.3)
            d = float(np.linalg.norm(c-cam.pos))-0.6-0.001*k
            cv.poly([c-ey*ww/2-ez*hh/2, c+ey*ww/2-ez*hh/2, c+ey*ww/2+ez*hh/2, c-ey*ww/2+ez*hh/2],
                    fill=P['cream'], line='#B9AE98', w=1.5, depth=d, alpha=al, line_alpha=al)
            for r in range(6):
                o_ = c+np.array([0.01, 0, 0])+ez*(hh/2-(0.12+r*0.1)*sc_)
                cv.line([o_-ey*0.2*sc_, o_+ey*(0.2-0.12*Wd.hsh(k, r, 8))*sc_], '#B9AE98', w=1.5, depth=d-1e-4, alpha=al)
    # room 4: on "Words" (49.36) the Spanish line lifts off the postcard into the opening (recognition text,
    # shown 49.4-50.0 while room 3's summary is read) and rises out by 50.25
    # animatic v5 (G9: it left the opening above the frame's top in one drawing): it rises out over 0.6 s, fading as it
    # goes (absorbed, not cut)
    if 49.30 <= t < 50.75:
        grow = _sm(rmp(t, 49.30, 49.75)); out = _sm(rmp(t, 50.15, 50.75))
        lh = 0.3656*F['hand'].line_em
        c = np.array([XW+0.12, 13.5, 22.0+3.5*out])
        src = np.array([XW-1.1, 13.9, 21.0])
        c = src+(c-src)*grow if grow < 1 else c
        window_text(cv, cam, ['Llego el martes.'], 13.5, CREAM_LIGHT, scale=0.55**(1.0-grow), centre=c, font=F['hand'], lh=lh,
                    measure='Spanish (recognition)' if grow >= 0.999 and out < 1e-3 else None,
                    alpha=min(1.0-out, rmp(grow, 0.0, 0.4)))
    # line 18 (revision 7, R7-19; revision 8, R8-17): nothing lifts out of room 3; the jobs begin again as new threads land
    # on the roof and two windows on the floor below warm by one step (warm['lower']) and take their answers (short cream
    # lines: texture); no bead is ever outside a thread (those floors have no skylight)
    for (yk, tk) in ((4.5, 52.55), (9.0, 52.85)):
        if tk <= t < tk+1.6:
            zc = 22.0-3.3
            a_ = rmp(t, tk+0.4, tk+0.7)*(1.0-rmp(t, tk+1.2, tk+1.6))
            if a_ > 0:
                for r_ in range(2):
                    zz = zc+0.15-0.3*r_
                    d = float(np.linalg.norm(np.array([XW+0.1, yk, zz])-cam.pos))-0.6
                    cv.line([(XW+0.12, yk-0.55, zz), (XW+0.12, yk+0.45-0.3*r_, zz)], P['cream'], w=4.0, alpha=a_, depth=d)
    if t >= 52.34:
        for yk in (9.0, 13.5, 4.5):
            Wd.thread(cv, cam, XW-2.5, yk, 600.0, Wd.BLOCK['roof']+0.3, nseg=14)
            Wd.shaft_beads(cv, cam, XW-2.5, yk, Wd.BLOCK['roof']+0.3, t+yk*0.1, fade=False, dia=0.3)


# ================================================================== the rain, the warmth and the flows in time
T_RAIN, T_LAND = 39.87, 41.07


def first_rain_roof(b):
    return b.i == -1 or (b.kind == 'new' and Wd.hsh(b.i, b.j, 13) < 0.45)


def ring_time(b):
    """line 19 (revision 6, R6-10): the wave of sound-rings starts at the facades nearest the camera (her
    block's lower floors and the riverside blocks either side, 0:53.9) and runs outward to the far blocks
    (0:55.2); each roof's threads land 0.4 s behind its rings"""
    d = math.hypot(b.c[0]-XW, b.c[1]-6.0)
    return 53.9+1.3*min(d/1400.0, 1.0)+0.08*Wd.hsh(b.i, b.j, 191)


def wave_roof(b):
    return (b.kind in ('new', 'mid')) and b.c[0] > -300 and not first_rain_roof(b)


def all_roofs(b):
    return b.kind in ('new', 'mid', 'old', 'town', 'bay')


def rain_state(t):
    """(select, age, every, bright, back, keep) of the rain at time t, or None"""
    if t < T_RAIN:
        return None
    if t < 53.9:
        return first_rain_roof, t-T_RAIN, 1, 1.0, False, None
    if t < 56.37:
        return (lambda b: first_rain_roof(b) or (wave_roof(b) and t >= ring_time(b)-0.8)), 99, 1, 1.0, False, None
    if t < T_POWER_END:
        # line 22 (revision 6, R6-8): the stage turns down for the current (rain to 25 %, 1:00.9-1:01.5), and
        # brightens back to full over 0.6 s on "the token stream" (1:04.51)
        bright = 1.0-0.75*rmp(t, 60.9, 61.5)+0.75*rmp(t, 64.51, 65.11)
        if 60.9 <= t < 67.8:          # revision 7 (R7-4): no thread lands within 150 m of the plume
            return (lambda b: all_roofs(b) and not Wd.near_plume(b.c[0], b.c[1])), 99, 1, bright, False, None
        return all_roofs, 99, 1, bright, False, None
    if t < 86.6:
        # the rewind (revision 7, R7-14): beads climb back up their threads and each thread's tip runs up it to the base
        return all_roofs, 99, 1, 1.0, True, {'t0': T_POWER_END, 'now': t}
    if t < T_SEED600:
        return None                  # until the cloud reaches 600 m only its first drop falls (first_drop)
    if t < SWELL2[0]:
        # sparse showers from the film onto a few old-town roofs, then more, only under the film
        f = 0.015+0.2*rmp(t, T_SEED600, 125.2)**2
        return (lambda b: (b.i == -3 or Wd.hsh(b.i, b.j, 13) < f) and in_film(b.c[0], b.c[1], t, 60.0)), 99, 2, 1.0, False, None
    if t < SWELL2[1]:
        f = 0.36+0.64*sig((t-SWELL2[0])/(SWELL2[1]-SWELL2[0]))
        return (lambda b: Wd.hsh(b.i, b.j, 13) < f and in_film(b.c[0], b.c[1], t, 60.0)), 99, 1, 1.0, False, None
    return all_roofs, 99, 1, 1.0, False, None


def warm_state(t):
    st = rain_state(t)
    if st is None:
        return None
    if st[4]:                                   # rooms cool through the rewind
        u = rmp(t, T_POWER_END, 85.0)
        return lambda b: Wd.hsh(b.i, b.j, 17) > u
    sel = st[0]
    if t < 56.37:
        return lambda b: sel(b) and (b.i == -1 or t > T_LAND+0.4*Wd.hsh(b.i, b.j, 19))
    return sel


def lit_windows_east(b):
    """the lit windows on a block's east face (draw_windows' clusters), as their centres"""
    nf = max(1, int(b.h//3.3)-1)
    ny = max(1, int((b.y1-b.y0)//3.2))
    out = []
    for f_ in range(1, nf+1):
        for c_ in range(ny):
            if Wd.hsh(b.i*7+c_//3, b.j*5+f_//2, 3) < 0.45:
                out.append((f_, c_, np.array([b.x1+0.3, b.y0+(b.y1-b.y0-ny*3.2)/2+c_*3.2+1.6, f_*3.3+1.8])))
    return out


def ring_wave(cv, cam, t, maxd=3000):
    """line 19 (revision 6, R6-10): a wave of sound-rings rises from every lit window on the facades in
    view, 25-38 px across (18-29 px by the line's end as the camera rises), nearest first"""
    if not (53.6 <= t < 56.6):
        return
    for b in Wd.CITY:
        if not ((b.kind in ('new', 'mid') and b.c[0] > -300) or b.i == -1):
            continue
        tr = ring_time(b) if b.i != -1 else 53.9
        a = t-tr
        if not (0 <= a < 0.9) or cam.pos[0] < b.x1:
            continue
        for (f_, c_, q) in lit_windows_east(b):
            if (f_+c_) % 2:
                continue
            if True:
                cc = cam.to_cam(q)
                if cc[2] < 5 or cc[2] > maxd:
                    continue
                sx, sy = cc[0]/cc[2]*cam.fpx, cc[1]/cc[2]*cam.fpx
                if abs(sx) > 1000 or abs(sy) > 580:
                    continue
                u = a/0.9
                tgt = max(25.0, 38.0-13.0*rmp(t, 53.9, 55.7))*min(1.0, 260.0/cc[2])   # px across: 25-38 on the near facades (R7-21)
                if tgt < 5.0:
                    continue
                r0 = tgt/2*cc[2]/cam.fpx/1.6
                rings(cv, cam, q+np.array([0, 0, 8*r0*u]), r0=r0*(0.8+0.4*u), n=2, alpha=1-u, w=3.5)


T_ANSWERED = 57.635


def answer_blocks(cv, cam, t, maxd=4500):
    """line 20 (revision 7, R7-13, r7_rooms): a brightness event at frame scale: on "answered" a front of light crosses the
    city from the near new town to the old town in 1.0 s; each answer window (a third of the lit ones) jumps from
    luminance 0.10 to 0.65 with a soft halo three times its size (never under 6 px), holds 1.2 s, then settles to 0.35"""
    if not (T_ANSWERED <= t < 60.6):
        return
    fade = 1.0-rmp(t, 59.8, 60.6)
    for b in Wd.CITY:
        if b.kind not in ('new', 'mid', 'old'):
            continue
        ts = T_ANSWERED+1.0*min(max((XW-b.c[0])/(XW+1200.0), 0.0), 1.0)
        if t < ts or cam.pos[0] < b.x1:
            continue
        a = rmp(t, ts, ts+0.12)
        k = 1.0-0.55*rmp(t, ts+1.2, ts+1.6)                # 0.65 peak, settling to about 0.35
        col = mix_hex('#7E7466', '#F2E8D2', k)
        cb = cam.to_cam(b.c)
        if cb[2] < 5 or cb[2] > maxd:
            continue
        ppm = cam.fpx/cb[2]
        dcen = float(np.linalg.norm(cb))
        if ppm*1.6 < 3.0:
            # far: the block's answer windows as one bright point with its halo (6 px or more)
            p = np.array([b.x1+0.4, (b.y0+b.y1)/2, b.h*0.6])
            cv.dot(p, '#F2E8D2', 6.0+6.0*k, depth=dcen-0.39, alpha=0.35*a*fade)
            cv.dot(p, col, 3.2, depth=dcen-0.4, alpha=a*fade)
            continue
        for (f_, c_, q) in lit_windows_east(b):
            if Wd.hsh(b.i, b.j*31+f_*7+c_, 205) > 0.34:
                continue
            d = float(np.linalg.norm(q-cam.pos))
            wpx = 1.6*ppm
            cv.dot(q+np.array([0.2, 0, 0]), '#F2E8D2', max(6.0, 3.0*wpx), depth=d-0.39, alpha=0.3*a*fade*k)
            cv.poly([q+np.array([0.1, -0.8, -0.9]), q+np.array([0.1, 0.8, -0.9]), q+np.array([0.1, 0.8, 0.9]), q+np.array([0.1, -0.8, 0.9])],
                    fill=col, alpha=a*fade, depth=d-0.4)
            if wpx > 12:
                for r_ in range(2):                         # an answer: two short written lines (texture)
                    zz = q[2]+0.25-0.4*r_
                    cv.line([(q[0]+0.15, q[1]-0.55, zz), (q[0]+0.15, q[1]+0.35-0.3*r_, zz)], '#8C7A5E', w=max(1.2, 0.08*ppm), alpha=a*fade, depth=d-0.41)


def words_state(t):
    """density of far words rising over streets, and whether time runs back"""
    if t < 0.0:
        return 0.0, False
    if t < 9.5:
        return 0.95, False
    if t < 17.38:
        return 0.7, False
    if t < 39.4:
        return 0.45, False
    if t < T_POWER_END:
        return 0.35, False
    if t < 85.0:
        return 0.35*(1-rmp(t, 84.4, 85.0)), True
    if t < T_SEED600:
        return 0.0, False                # revision 7: no cloud overhead yet, so no words rise into empty sky
    if t < 127.6:
        return 0.15+0.15*rmp(t, T_SEED600, 127.6), False
    return 0.3, False


# ================================================================== region and planet (C8-C10; R5-14, R5-15)
import scenes as Sc            # noqa: E402  (sph, the region's towns, their lights and routes)
from shapely.geometry import Point as SPt, box as SBox, MultiPolygon, LineString  # noqa: E402
from shapely.ops import unary_union  # noqa: E402
from shapely.prepared import prep  # noqa: E402

LOCAL_DECK = SBox(Wd.DECK_X[0], Wd.DECK_Y[0], Wd.DECK_X[1], Wd.DECK_Y[1])


def _land():
    ys = np.r_[np.linspace(-900000, -20000, 220), np.linspace(-20000, 64000, 700)[1:], np.linspace(64000, 900000, 220)[1:]]
    pts = [(Wd.shore_x(y), y) for y in ys]+[(-1.2e6, 900000), (-1.2e6, -900000)]
    return SPoly(pts).buffer(0)


LAND = _land()


def _cover():
    """the honey layer at region scale (revision 5): one continuous soft glow over the inhabited land,
    with dark gaps over sea, hills and empty land, never circles: the union of every town's
    surroundings, clipped to the land, with this coast's deck in it"""
    blobs = []
    for (x, y, rk, kind) in Sc.TOWNS:
        r = 6000.0+rk*2600.0
        blobs.append(SPt(x, y).buffer(r, 10))
    u = unary_union(blobs).buffer(4000, 6).buffer(-3000, 6)
    # revision 8.1 (R81-4, V5-04): closed over 16 km (the pockets of empty land between towns read as hard dark polygons,
    # oil slicks or lakes in the region view) and simplified at 120 m, not 800 m (800 m cut the coast into straight
    # steps 2-5 km long)
    u = u.buffer(8000, 8).buffer(-8000, 8)
    u = u.intersection(LAND).simplify(120)
    # and no hole in it within 120 km of this coast (the one 26 km across at x -56 km was the "dark polygon" of 1:13.8)
    parts = []
    for p_ in getattr(u, 'geoms', [u]):
        parts.append(SPoly(p_.exterior.coords, [h.coords for h in p_.interiors if SPoly(h.coords).centroid.x < -120000.0]))
    return unary_union(parts)


COVER_ALL = _cover()


def _deck_region():
    """this coast's deck as seen from above (C8-C10): to the hills and inland, its west edge 25 km inland
    following the inhabited land (organic, never a straight edge)"""
    ys = np.linspace(-60000, 60000, 121)
    west = [(-25000.0+3500*math.sin(y/7300.0)+1800*math.sin(y/2900.0+1.0), y) for y in ys]
    # revision 8 (R8-13): it ends 500 m off the natural coast (a lobed cloud edge), never a straight line over the sea
    lim = SPoly(west+[(Wd.FACE, 60000.0), (Wd.FACE, -60000.0)]).buffer(0)
    lim = lim.intersection(LAND.buffer(500.0, 8))
    # revision 8.1 (R81-4, V5-04): the core's west edge is lobed (a straight edge at x -9 km showed as a hard dark polygon
    # in the region view), and the region is closed over 3 km so no uncovered pocket of land is left inside it
    ys2 = np.linspace(-22000, 22000, 89)
    core = SPoly([(-9000.0+1600*math.sin(y/4100.0)+700*math.sin(y/1700.0+2.0), y) for y in ys2]+[(Wd.FACE, 22000.0), (Wd.FACE, -22000.0)]).buffer(0)
    g = COVER_ALL.union(core).buffer(3000, 12).buffer(-3000, 12).intersection(lim).buffer(-800, 8).buffer(800, 8)
    return g.intersection(SBox(-40000, -60000, Wd.FACE, 60000)).simplify(60)


DECK_REGION = _deck_region()
COVER_UNION = COVER_ALL.union(DECK_REGION)          # revision 8.1: the glow's feather runs only along its outer edges
COVER = COVER_ALL.difference(DECK_REGION)
COVER_P = prep(COVER)
DECK_TOP_COL = mix_hex(P['deck_lit'], P['deck_glow'], 0.35)
REGION_GLOW = '#E2B675'          # revision 8 (R8-13): the deck top at region scale, a translucent honey glow


# revision 8 (R8-8): this city at region scale is its own blocks' lights (one in three), so the handover to its geometry
# keeps every light in place
HERE_LIGHTS = [(float(b.c[0])+60*(Wd.hsh(b.i, b.j, 646)-0.5), float(b.c[1])+60*(Wd.hsh(b.i, b.j, 647)-0.5)) for b in Wd.CITY
               if b.kind in ('new', 'mid', 'old', 'town', 'bay')
               and Wd.hsh(b.i, b.j, 645) < 0.22*math.exp(-(math.hypot(b.c[0]-150.0, b.c[1]*1.1)/1600.0)**2)]
TIDE = (74.63, 76.60)          # revision 7 (R7-6): the honey draws back across the land like a tide
_TIDE = {}


def tide_edge(cam, t):
    """r7_c7_c9 part 4: the receding honey's front, as ground x (far edge, near edge) of its soft edge (about 320 px of
    gradient): its screen y runs from the limb down past the frame's bottom over 1:14.63-1:16.6 (one cubic sweep), so
    the far land is uncovered first and this coast last; None before or after"""
    if not (TIDE[0] <= t < TIDE[1]):
        return None
    z = max(cam.pos[2], 1.0)
    dip = math.degrees(math.acos(Sc.R_E/(Sc.R_E+z)))
    ylimb = math.tan(math.radians(-dip-cam.pitch))*cam.fpx
    u = (t-TIDE[0])/(TIDE[1]-TIDE[0])
    yf = ylimb-(ylimb+700.0)*(u*u*(3-2*u))

    def gx(y):
        ang = cam.pitch+math.degrees(math.atan(y/cam.fpx))
        if ang >= -0.05:
            return -1e9
        return cam.pos[0]-z/math.tan(math.radians(-ang))
    return gx(yf+160.0), gx(yf-160.0)


def cover_at(x, t, edge):
    """the honey layer's strength at ground x: 1 before the tide, its soft front during it, 0 after"""
    if t < TIDE[0]:
        return 1.0
    if edge is None:
        return 0.0
    xf, xn = edge
    xf = max(xf, xn-60000.0)
    if x >= xn:
        return 1.0
    if x <= xf:
        return 0.0
    return (x-xf)/max(xn-xf, 1e-6)


def cover_alpha(t):
    """the honey layer: today's world until "the industrial revolution" (74.63), then drawn back as a tide (to 76.6)"""
    return 1.0 if t < TIDE[0] else (0.5 if t < TIDE[1] else 0.0)


def local_alpha(t):
    """this coast's deck seen from above: opaque glow until the tide; from "cognitive" its glow builds in place
    from the honey points (honey_cover)"""
    if t < 79.36:
        return cover_alpha(t)
    return honey_cover(t)/0.6


def honey_cover(t):
    """revision 8 (R8-8, r8_c8_c10): the deck top's cover over this coast, built in place out of the honey in the lights:
    0 for 2.0 s after "cognitive" (the night land with honey growing in its lights, no cloud), then one ease 0 -> 0.6 over
    1:21.0-1:22.4 (0.09 at 1:21.4, 0.38 at 1:21.8)"""
    return 0.0 if t < 81.0 else 0.6*S5((t-81.0)/1.4)


def electric_growth(t):
    """the electric lights: today's until the hush; a dozen early industrial cities from 74.6; spreading along
    coasts, rivers and railways from "multiplied" through "physical power" to 1:18.6 (revision 7, R7-7)"""
    if t < 73.6:
        return 1.0
    if t < 75.85:
        return 1.0-rmp(t, 73.6, 74.6)
    return S5(rmp(t, 75.85, 78.60))


def honey_strength(t):
    """revision 6/7 (R6-7, R7-6): honey points bloom inside the blue lights on "cognitive" (1:19.36) and grow in
    place as the camera comes down"""
    return 0.45*sig(rmp(t, 79.36, 79.9))+0.45*sig(rmp(t, 79.9, 82.5))


# ---- revision 7 (R7-7): the night land drawn to read: relief (hill shading, field and forest tones), rivers, the coast
def _relief():
    import random
    dark, light = [], []
    for k in range(520):
        r = 3000.0+650000.0*Wd.hsh(k, 601)**1.9
        a = math.radians(92.0+176.0*Wd.hsh(k, 602))
        x, y = r*math.cos(a), r*math.sin(a)
        if not LAND.contains(SPt(x, y)):
            continue
        size = 700.0+0.08*r
        rot = math.pi*Wd.hsh(k, 603)
        el = 1.5+1.6*Wd.hsh(k, 604)
        pts = []
        for q in np.linspace(0, 2*math.pi, 18)[:-1]:
            rr = size*(1+0.25*math.sin(3*q+k)+0.12*math.cos(5*q+2*k))
            px, py = rr*el*math.cos(q), rr*math.sin(q)
            pts.append((x+px*math.cos(rot)-py*math.sin(rot), y+px*math.sin(rot)+py*math.cos(rot)))
        (dark if Wd.hsh(k, 605) < 0.55 else light).append(SPoly(pts).buffer(0))
    D = unary_union(dark).intersection(LAND)
    L = unary_union(light).difference(D).intersection(LAND)
    return D.simplify(150), L.simplify(150)


def _rivers():
    """seven rivers meandering inland from the coast (and this city's own river beyond the city)"""
    out = []
    starts = [(None, 0.0), (-9000.0, 1), (-62000.0, 2), (-148000.0, 3), (14000.0, 4), (-235000.0, 5), (96000.0, 6)]
    for (y0, k) in starts:
        if y0 is None:
            pts = [(x, Wd.river_y(x)) for x in np.arange(1850.0, -8000.0, -400.0)]
            x, y, ang = pts[-1][0], pts[-1][1], math.pi
        else:
            x, y = Wd.shore_x(y0), y0
            pts = [(x, y)]
            ang = math.pi+(Wd.hsh(k, 611)-0.5)*0.6
        L = 90000.0+160000.0*Wd.hsh(k, 612)
        s = 0.0
        j = 0
        while s < L:
            step = 1200.0+0.02*s
            ang += (Wd.hsh(k, j, 613)-0.5)*0.55
            ang = min(max(ang, math.pi-0.9), math.pi+0.9)
            x += step*math.cos(ang); y += step*math.sin(ang)
            pts.append((x, y)); s += step; j += 1
        out.append(pts)
    return out


RELIEF_D, RELIEF_L = _relief()
RIVERS = _rivers()


def _in_front(cam, P_, near=200.0):
    c = cam.to_cam(P_)
    return c[2] > near and abs(c[0]/c[2]*cam.fpx) < 1300 and abs(c[1]/c[2]*cam.fpx) < 900


def night_land(cv, cam, t, growth):
    """the land's relief, its rivers and its coast at region scale, and the strings of light along coasts and rivers
    that grow with the electric light (revision 7, R7-7)"""
    k = alt_k(cam)
    land = mix_hex(P['land_far'], '#3D3833', k)
    # revision 8: softer relief (hill shading reads as land, never camouflage patches)
    ra_ = 0.2+0.8*rmp(cam.pos[2], 3000.0, 12000.0)       # close to the ground the km-scale patches fade (never shards)
    draw_cover(cv, cam, RELIEF_D, mix_hex(land, '#000000', 0.2), ra_, alt=0.0, depth=1e12-0.452, layer=0)
    draw_cover(cv, cam, RELIEF_L, mix_hex(land, '#FFFFFF', 0.06), ra_, alt=0.0, depth=1e12-0.453, layer=0)
    rc = mix_hex(mix_hex(P['river'], P['sky_low'], 0.4), '#4C5672', k)
    for pts in RIVERS:
        run = []
        for (x, y) in pts:
            q = Sc.sph(x, y, 3.0)
            if _in_front(cam, q):
                run.append(q)
            else:
                if len(run) > 1:
                    cv.line(run, rc, w=2.2, depth=1e12-0.455, layer=0, alpha=0.85)
                run = []
        if len(run) > 1:
            cv.line(run, rc, w=2.2, depth=1e12-0.455, layer=0, alpha=0.85)
    # the coastline: a pale line where the land meets the sea
    run = []
    for y in np.arange(-320000.0, 170000.0, 1500.0):
        q = Sc.sph(Wd.shore_x(y), y, 2.0)
        if _in_front(cam, q):
            run.append(q)
        elif len(run) > 1:
            cv.line(run, mix_hex(land, '#9AA0B0', 0.35), w=2.0, depth=1e12-0.456, layer=0, alpha=0.9); run = []
        else:
            run = []
    if len(run) > 1:
        cv.line(run, mix_hex(land, '#9AA0B0', 0.35), w=2.0, depth=1e12-0.456, layer=0, alpha=0.9)
    if growth <= 0.02:
        return
    # strings of light along the coast and the rivers, added as the light grows (fixed hash order)
    ec = mix_hex(P['electric'], P['warm_white'], 0.25)
    for j, y in enumerate(np.arange(-300000.0, 160000.0, 1600.0)):
        if Wd.hsh(j, 621) > growth*0.85:
            continue
        q = Sc.sph(Wd.shore_x(y)-250.0-500.0*Wd.hsh(j, 622), y, 10.0)
        if _in_front(cam, q, 400.0):
            cc = cam.to_cam(q)
            cv.dot(q, ec, 3.0, depth=float(np.linalg.norm(cc))-30, layer=5, alpha=0.75)
    for r_, pts in enumerate(RIVERS):
        for j, (x, y) in enumerate(pts[::2]):
            if Wd.hsh(r_, j, 623) > growth*0.7:
                continue
            q = Sc.sph(x, y, 10.0)
            if _in_front(cam, q, 400.0):
                cc = cam.to_cam(q)
                cv.dot(q, ec, 2.6, depth=float(np.linalg.norm(cc))-30, layer=5, alpha=0.7)


def _gap_floors():
    """the ground seen through each hill gap while the camera rises above the deck (1:10.4-1:14.6): each gap's outline
    carried down its line of sight from the camera to the ground (the gap is 1.4 km up, so the ground seen through it
    lies beyond it), unioned over the climb; the lit ground is drawn there"""
    out = []
    for g in Wd.GAPS:
        parts = []
        for t in np.arange(70.4, 74.71, 0.15):
            o = campath.cam_at(t)[0]
            pts = []
            for (x, y) in list(g.exterior.coords)[:-1]:
                k = o[2]/max(o[2]-1400.0, 1.0)
                pts.append((o[0]+(x-o[0])*k, o[1]+(y-o[1])*k))
            parts.append(SPoly(pts).buffer(0))
        out.append(unary_union(parts).buffer(200.0, 6))
    return out


GAP_FLOORS = _gap_floors()


def gap_floors(cv, cam, t, fade=None):
    """revision 8.1 (R81-4, V5-04, story lines 23-24): through each hill gap the land below, seen down through the cloud
    as a lit town would be: the opening is painted with the night ground (opaque, so the region glow needs no hole
    there; its holes were split along full-height screen lines that showed as seams, V5-22), and on it, fixed on the
    ground and drawn where the opening shows them (vis, with the parallax of the 1,400 m deck top), soft relief, a
    river winding across, two roads with lamps every 240 m, and towns and hamlets on a 1.2 km grid, in cream and electric
    blue-white points (core 6-7 px); the cloud's walls and heads are Wd.gap_rims, drawn over it. fade(x) is the tide's
    cover at x (the painted opening fades with it, showing the real land)"""
    if cam.pos[2] < 1400:
        return
    o = cam.pos
    top = 1400.0
    DZ = -1e6-30.0
    for gi, g_ in enumerate(Wd.GAPS_TOP):
        fa = 1.0 if fade is None else fade(g_.centroid.x)
        if fa <= 0.02:
            continue
        cc = cam.to_cam(np.array([g_.centroid.x, g_.centroid.y, top]))
        if cc[2] < 200:
            continue
        d = float(np.linalg.norm(cc))
        ppm = cam.fpx/cc[2]
        kk = o[2]/max(o[2]-top, 1.0)
        vis = SPoly([(o[0]+(x-o[0])*kk, o[1]+(y-o[1])*kk) for (x, y) in list(g_.exterior.coords)[:-1]])
        visp = prep(vis)
        # (revision 8.1, session 2: the opening's floor feathered over its outer 300 m, three nested fills, so its edge
        # is the cloud thinning, never a hard dark outline; the night ground's colour, as the land past the cover)
        for kf, (ins, af_) in enumerate(((0.0, 0.2), (60.0, 0.22), (130.0, 0.25), (210.0, 0.3), (300.0, 0.4), (400.0, 0.5))):
            gf = g_.buffer(-ins, 6) if ins else g_
            for pg_ in getattr(gf, 'geoms', [gf]):
                if pg_.is_empty or not hasattr(pg_, 'exterior'):
                    continue
                cv.poly([(x, y, top-1.0) for (x, y) in list(pg_.exterior.coords)[:-1]], fill='#3A3530', alpha=af_*fa,
                        depth=DZ+0.001*(6-kf), layer=5)
        gx0, gy0, gx1, gy1 = g_.bounds
        X0, X1, Y0, Y1 = gx0-12000.0, gx1+800.0, gy0-2500.0, gy1+2500.0
        cyc = 0.5*(gy0+gy1)
        for ix in range(int(X0//900), int(X1//900)+1):      # soft relief: rounded hill shadows and lit slopes, fixed
            for iy in range(int(Y0//900), int(Y1//900)+1):
                hx = (ix+Wd.hsh(ix, iy, 635))*900.0; hy = (iy+Wd.hsh(ix, iy, 636))*900.0
                rr = 180.0+220.0*Wd.hsh(ix, iy, 637)
                if not vis.buffer(rr*1.6).contains(SPt(hx, hy)):
                    continue
                blob = SPoly([(hx+rr*1.5*math.cos(q)*(1+0.2*math.sin(3*q+ix)), hy+rr*math.sin(q)) for q in np.linspace(0, 2*math.pi, 16)]).intersection(vis)
                for pg in getattr(blob, 'geoms', [blob]):
                    if pg.is_empty or not hasattr(pg, 'exterior'):
                        continue
                    cv.poly([(px_, py_, 22.0) for (px_, py_) in list(pg.exterior.coords)[:-1]], fill='#46413B' if (ix+iy) % 2 else '#26231F',
                            alpha=0.5*fa, depth=DZ-1.0, layer=5)
        rv = [(x_, cyc+0.25*(gy1-gy0)*math.sin(x_/1700.0+gi)+0.1*(gy1-gy0)*math.sin(x_/530.0)) for x_ in np.linspace(X0, X1, 120)]
        rvg = vis.intersection(LineString(rv))
        for ln_ in getattr(rvg, 'geoms', [rvg]):
            if ln_.is_empty or not hasattr(ln_, 'coords'):
                continue
            cv.line([(px_, py_, 12.0) for (px_, py_) in ln_.coords], mix_hex(P['river_hi'], P['electric'], 0.25), w=max(4.0, 30.0*ppm),
                    alpha=0.8*fa, depth=DZ-2.0, layer=5)
        for r_ in range(0):                                # (session 2: no roads; their lamps in a line read as a hull's seam)
            for x in np.arange(X0, X1, 240.0):
                y = cyc+(r_-0.5)*0.7*(gy1-gy0)+260*math.sin(x/2300.0+gi+2*r_)
                if not visp.contains(SPt(x, y)):
                    continue
                p = np.array([x, y, 8.0])
                cv.dot(p, P['win_lit'], 14.0, depth=DZ-3.0, layer=5, alpha=0.15*fa)
                cv.dot(p, mix_hex(P['win_lit'], P['warm_white'], 0.5), 6.0, depth=DZ-3.1, layer=5, alpha=fa)
        for ix in range(int(X0//1200), int(X1//1200)+1):   # towns and hamlets on a fixed 1.2 km grid
            for iy in range(int(Y0//1200), int(Y1//1200)+1):
                hx = (ix+0.2+0.6*Wd.hsh(ix, iy, 633+gi))*1200.0; hy = (iy+0.2+0.6*Wd.hsh(ix, iy, 634+gi))*1200.0
                big = Wd.hsh(ix, iy, 635+gi) > 0.6
                if not vis.buffer(500.0).contains(SPt(hx, hy)):
                    continue
                nn, sx, sy = (30, 560.0, 440.0) if big else (12, 240.0, 200.0)
                for j in range(nn):
                    x = hx+sx*(Wd.hsh(ix*97+j, iy, 631)-0.5)*2*abs(Wd.hsh(ix, iy*89+j, 638)); y = hy+sy*(Wd.hsh(ix, iy*97+j, 632)-0.5)*2
                    if visp.contains(SPt(x, y)):
                        elec = Wd.hsh(ix*31+j, iy, 639) < 0.45
                        cc_ = P['electric'] if elec else mix_hex(P['win_lit'], P['warm_white'], 0.6)
                        # (session 2: smaller points, 4-5 px with a 10 px glow: at 7 px with a 16 px glow a town
                        # merged into one white patch, read as foam or snow)
                        cv.dot(np.array([x, y, 6.0]), cc_, 10.0, depth=DZ-3.2, layer=5, alpha=0.10*fa)
                        cv.dot(np.array([x, y, 6.0]), cc_, 5.0 if big else 4.0, depth=DZ-3.3, layer=5, alpha=fa)


def haze(col, d, D):
    return Wd.haze(col, d, D)


def footprint(cam, alt, grow=1.6):
    """the part of the plane z = alt the frame sees (expanded a little), as a flat polygon: every point in
    it lies in front of the camera, so it can be projected whole"""
    from shapely.geometry import MultiPoint
    hz = math.sqrt(2*Sc.R_E*max(cam.pos[2], 1.0))*0.95
    tv, th = 10.125/cam.focal*grow, 18.0/cam.focal*grow
    pts = []
    for (a, b) in [(-1, -1), (-1, 0), (-1, 1), (0, 1), (1, 1), (1, 0), (1, -1), (0, -1), (0, 0)]:
        for (aa, bb) in [(a, b), (a*0.5, b), (a, b*0.5)]:
            dv = cam.fwd+aa*tv*cam.up+bb*th*cam.right
            dz = dv[2]
            if dz*(alt-cam.pos[2]) > 0:
                s_ = (alt-cam.pos[2])/dz
                p = cam.pos+s_*dv
                if math.hypot(p[0]-cam.pos[0], p[1]-cam.pos[1]) <= hz:
                    pts.append((p[0], p[1]))
                    continue
            hd = np.array([dv[0], dv[1]])
            n = np.linalg.norm(hd)
            if n > 1e-6:
                pts.append((cam.pos[0]+hd[0]/n*hz, cam.pos[1]+hd[1]/n*hz))
    if len(pts) < 3:
        return None
    return MultiPoint(pts).convex_hull


def _screen_rings(cam, geom, alt):
    """project flat world geometry onto the sphere at alt, as screen-space rings clipped to the canvas"""
    from shapely.geometry import Polygon
    fp = footprint(cam, alt)
    if fp is None or geom.is_empty:
        return []
    g = geom.intersection(fp)
    if g.is_empty:
        return []
    g = g.segmentize(max(50.0, math.sqrt(fp.area)/60))
    polys = [g] if isinstance(g, Polygon) else [p for p in getattr(g, 'geoms', []) if isinstance(p, Polygon)]
    canvas = SBox(-380, -380, 2300, 1460)
    out = []
    for pg in polys:
        def proj(ring):
            q = []
            for (x, y) in ring.coords:
                c = cam.px(Sc.sph(x, y, alt))
                if c[2] <= 0.5:
                    return None
                q.append((float(c[0]), float(c[1])))
            return q
        ext = proj(pg.exterior)
        if ext is None or len(ext) < 3:
            continue
        holes = [h for h in (proj(r) for r in pg.interiors) if h and len(h) >= 3]
        sp = Polygon(ext, holes).buffer(0).intersection(canvas)
        if sp.is_empty:
            continue
        out += [sp] if isinstance(sp, Polygon) else [p for p in getattr(sp, 'geoms', []) if isinstance(p, Polygon)]
    return out


def draw_cover(cv, cam, geom, col, alpha, alt=1400.0, depth=1e10, layer=1):
    """a flat surface over the world (the honey layer, this coast's deck top, the film), drawn as whole
    screen-space polygons (no tile seams when it fades)"""
    if alpha <= 0.01:
        return
    for sp in _screen_rings(cam, geom, alt):
        pieces = _no_holes(sp)
        # revision 6 (R2-19): the hole-free pieces of one surface share one fill id, so they fill as one
        # shape (overlapping pieces doubled a translucent cover along every cut: hairline seams)
        fid = cv.fid; cv.fid += 1
        for piece in pieces:
            cv.spoly(list(piece.exterior.coords)[:-1], fill=col, alpha=alpha, layer=layer, depth=depth, fid=fid)


def _no_holes(pg, depth=0):
    """split a polygon with holes into pieces without (GP mis-fills a large polygon with a hole).
    revision 8.1 (R81-4, V5-22): a hole is opened by a 0.25 px slit from it to the nearer of the polygon's top and bottom
    edges, not by cutting the whole polygon along a full-height line (the two pieces' shared edge showed as a seam from
    the frame's top to its bottom, read as guide lines over the region map)"""
    from shapely.geometry import LineString, Polygon
    from shapely.ops import split
    if not pg.interiors or depth > 12:
        return [pg]
    hole = Polygon(pg.interiors[0])
    cx = hole.centroid.x
    b = pg.bounds
    # (revision 8.1, session 2: the slit runs the shortest way out of the polygon, of 16 directions, so its seam is as
    # short as it can be; up or down only, it ran the frame's height from the break hole, a faint line at mid-frame)
    c0 = hole.centroid
    ext = LineString(list(pg.exterior.coords))
    R = 4.0*max(b[2]-b[0], b[3]-b[1])+100.0
    best = None
    for k in range(16):
        q = 2*math.pi*k/16
        ray = LineString([(c0.x, c0.y), (c0.x+R*math.cos(q), c0.y+R*math.sin(q))])
        ip = ray.intersection(ext)
        if ip.is_empty:
            continue
        dist = min(c0.distance(g_) for g_ in getattr(ip, 'geoms', [ip]))
        if best is None or dist < best[0]:
            best = (dist, q)
    q = best[1] if best else -math.pi/2
    L_ = (best[0] if best else R)+10.0
    ux, uy = math.cos(q), math.sin(q)
    nx_, ny_ = -uy*0.125, ux*0.125
    ex, ey = c0.x+ux*L_, c0.y+uy*L_
    slit = Polygon([(c0.x+nx_, c0.y+ny_), (ex+nx_, ey+ny_), (ex-nx_, ey-ny_), (c0.x-nx_, c0.y-ny_)])
    opened = pg.difference(slit)
    gs_ = [g for g in getattr(opened, 'geoms', [opened]) if isinstance(g, Polygon) and g.area > 1.0]
    if gs_ and sum(len(g.interiors) for g in gs_) < len(pg.interiors):
        out = []
        for g in gs_:
            out += _no_holes(g, depth+1)
        return out
    parts = split(pg, LineString([(cx, b[1]-10), (cx, b[3]+10)]))
    out = []
    for g in getattr(parts, 'geoms', [parts]):
        if isinstance(g, Polygon) and g.area > 1.0:
            out += _no_holes(g, depth+1)
    return out


def region_sky(cv, cam):
    """the sky by altitude: the dusk sky low down, deep blue with a thin blue band at the limb from
    about 20 km; the sun a soft band along the western limb, never a disc"""
    alt = cam.pos[2]
    k = alt_k(cam)
    dip = math.degrees(math.acos(Sc.R_E/(Sc.R_E+alt)))
    yh = 540+math.tan(math.radians(cam.pitch+dip))*cam.fpx
    top = mix_hex(P['sky_top'], '#1C2347', k); mid = mix_hex(P['sky_mid'], '#25305A', k); low = mix_hex(P['sky_low'], '#2D3E74', k)
    X0, X1 = -400, 2320
    cv.spoly([(X0, -400), (X1, -400), (X1, yh), (X0, yh)], fill=top, layer=0, depth=1e12-1)
    cv.spoly([(X0, yh-260), (X1, yh-260), (X1, yh), (X0, yh)], fill=mid, layer=0, depth=1e12-0.98)
    cv.spoly([(X0, yh-90), (X1, yh-90), (X1, yh), (X0, yh)], fill=low, layer=0, depth=1e12-0.96)
    cv.spoly([(X0, yh-28), (X1, yh-28), (X1, yh), (X0, yh)], fill=mix_hex(P['afterglow'], '#4E6FAE', k), layer=0, depth=1e12-0.9)
    cv.spoly([(X0, yh-9), (X1, yh-9), (X1, yh+1), (X0, yh+1)], fill=mix_hex(P['afterglow'], '#8FAEDC', k), layer=0, depth=1e12-0.85)
    if k > 0.3:
        # the sun just past the western limb: a soft warm band hugging it (no disc)
        for j, (wd, hh, a) in enumerate(((900, 34, 0.16), (520, 18, 0.24), (240, 8, 0.4))):
            pts = [(960+60+wd*s, yh-hh*(1-s*s)) for s in np.linspace(-1, 1, 24)]+[(960+60+wd, yh+1), (960+60-wd, yh+1)]
            cv.spoly(pts, fill='#E4C3A0', alpha=a*min(1.0, (k-0.3)/0.4), layer=0, depth=1e12-0.5+j*0.01)
    sea = mix_hex(P['sea'], '#11162A', k)
    cv.spoly([(X0, yh), (X1, yh), (X1, 1480), (X0, 1480)], fill=sea, layer=0, depth=1e12-0.4)
    return yh


def region_sea(cv, cam):
    """revision 6: the land as one surface projected on the sphere over the sea-coloured ground (the
    strips of revision 5 left hairline seams, R2-19)"""
    k = alt_k(cam)
    land = mix_hex(P['land_far'], '#3D3833', k)
    draw_cover(cv, cam, LAND, land, 1.0, alt=0.0, depth=1e12-0.45, layer=0)
    return


def _region_sea_r5(cv, cam):
    k = rmp(cam.pos[2], 4000.0, 20000.0)
    coast = []
    for y in np.linspace(-400000, 400000, 500):
        q = cam.px(Sc.sph(Wd.shore_x(y), y))
        if q[2] > 1.0:
            coast.append((float(q[0]), float(q[1])))
    if not coast:
        return
    coast.sort()
    pts = [(-400, coast[0][1])]+[c for c in coast if -400 < c[0] < 2320]+[(2320, coast[-1][1])]
    col = mix_hex(P['sea'], '#11162A', k)
    for (xa, ya), (xb, yb) in zip(pts[:-1], pts[1:]):
        if xb-xa < 0.5:
            continue
        cv.spoly([(xa, min(ya, 1470)), (xb, min(yb, 1470)), (xb, 1480), (xa, 1480)], fill=col, layer=0, depth=1e12-0.3)


_RL = {}


def _region_order_and_routes():
    """animatic v5 (G9 1:15.5, 1:16.3: towns lit up, and strings of light between them were re-routed, in one drawing):
    the order in which towns light is fixed, by their apparent size from the camera at 1:16.5 (it was re-sorted from
    every drawing's camera, so towns swapped in and out), and the routes are fixed too (each town to its two nearest
    neighbours among all towns), each drawn only as bright as the dimmer of its two towns"""
    if not _RL:
        from gpdraw import Cam
        p, pi, ya, f = campath.cam_at(76.5)
        cam0 = Cam(p, pi, ya, f)
        n = len(Sc.TOWNS)

        def apparent(i):
            x, y, rk = Sc.TOWNS[i][0], Sc.TOWNS[i][1], Sc.TOWNS[i][2]
            q = cam0.px(Sc.sph(x, y, 40))
            if q[2] > 500 and 60 <= q[0] <= 1860 and 140 <= q[1] <= 1040:
                return rk*1000.0*cam0.fpx/q[2]
            return -1.0
        ap = [apparent(i) for i in range(n)]
        order = sorted(range(n), key=lambda i: (-ap[i] if ap[i] > 0 else 1e9, -Sc.TOWNS[i][2]))
        rank = {i: r for r, i in enumerate(order)}
        routes = []
        T = Sc.TOWNS
        for i, (x, y, rk, kind) in enumerate(T):
            dd = sorted(((math.hypot(x-x2, y-y2), j) for j, (x2, y2, r2, k2) in enumerate(T) if j != i))[:2]
            for (L, j) in dd:
                if j < i or L > 140000:
                    continue
                x2, y2 = T[j][0], T[j][1]
                nx, ny = -(y2-y)/L, (x2-x)/L
                bend = (Wd.hsh(i, j, 121)-0.5)*0.35*L
                route = []
                for s_ in np.linspace(0, 1, max(6, int(L/2500))):
                    w = math.sin(math.pi*s_)*bend+0.04*L*math.sin(6*s_+i)*math.sin(math.pi*s_)
                    route.append((x+(x2-x)*s_+nx*w, y+(y2-y)*s_+ny*w))
                routes.append((i, j, route))
        _RL.update(order=order, rank=rank, routes=routes)
    return _RL


def region_lights(cv, cam, t, electric, honey):
    n = len(Sc.TOWNS)
    # the dozen early industrial cities are the largest towns in view (revision 6: they must be seen);
    # the growth then adds the rest by size; animatic v5: each town fades in (or out) over 0.33 s of the growth
    RL = _region_order_and_routes()
    kf = 0.12*n
    shown_f = 12.0+(n+kf-12.0)*electric

    def wt(i):
        r = RL['rank'][i]
        return 1.0 if r < 12 else min(max((shown_f-r)/kf, 0.0), 1.0)
    sel_idx = [i for i in RL['order'] if wt(i) > 0.004]
    sel = [Sc.TOWNS[i] for i in sel_idx]
    edge = _TIDE.get('edge')
    ca = cover_alpha(t)
    la_ = local_alpha(t) if t < 79.36 else 0.0
    for (i, j, route) in RL['routes']:
        wr = min(wt(i), wt(j))
        if wr <= 0.004:
            continue
        for (x, y) in route[1:-1]:
            p = Sc.sph(x, y, 30)
            c = cam.to_cam(p)
            if c[2] < 500:
                continue
            cx_ = cover_at(x, t, edge)
            uc = ca > 0.02 and cx_ > 0.02 and COVER_P.contains(SPt(x, y))
            dim = 1.0-0.55*cx_ if uc else 1.0
            cv.dot(p, P['electric'], 2.4, depth=(-1e6-110 if uc else float(np.linalg.norm(c))-40), layer=5, alpha=0.6*dim*wr)
    kc = city_k(cam, t)
    for idx, (x, y, rk, kind) in zip(sel_idx, sel):
        here = (x == 0.0 and y == 0.0)
        if here and (66.0 <= t < 84.0):
            if kc >= 0.995:
                continue                     # this city is drawn as a city when the camera is low (revision 8: by city_k)
        elif math.hypot(x-cam.pos[0], y-cam.pos[1]) < 2500 and cam.pos[2] < 6000:
            continue                         # this city is drawn as a city when the camera is low
        c = Sc.sph(x, y, 40)
        cc = cam.to_cam(c)
        if cc[2] < 500:
            continue
        d = float(np.linalg.norm(cc))
        rpx = rk*1000*cam.fpx/cc[2]
        cx_ = cover_at(x, t, edge)
        uc = ca > 0.02 and cx_ > 0.02 and COVER_P.contains(SPt(x, y))
        ud = la_ > 0.02 and cx_ > 0.02 and DECK_REGION.contains(SPt(x, y))
        under = uc or ud
        dim = (1.0-0.4*cx_ if under else 1.0)*wt(idx)
        if here and (66.0 <= t < 84.0):
            dim *= 1.0-kc
        # revision 7 (R7-7): every settlement a cluster 12 px or more across, with a soft halo
        hal = max(12.0, min(70.0, 1.8*rpx))
        hc = mix_hex(P['electric'], '#7F98C0', 0.4)
        hd = (-1e6-99+d*1e-7 if under else d-68)
        if not here:                          # (revision 8: never one bright point at the city's centre)
            cv.dot(c, hc, hal, depth=hd, layer=5, alpha=0.04*dim)
            cv.dot(c, hc, hal*0.55, depth=hd-1e-8, layer=5, alpha=0.07*dim)
        pts = Sc._town_points(idx, x, y, rk, kind)[:max(3, int(len(Sc._town_points(idx, x, y, rk, kind))*0.45))]
        if under:
            d = -1e6-100+d*1e-6          # seen dimmed through the honey layer
        if here:
            pts = HERE_LIGHTS
        if rpx > 6 and not here:
            # a bright core where the lights are densest
            cv.dot(c, mix_hex(P['electric'], P['warm_white'], 0.5), min(9.0, 2.0+0.12*rpx), depth=d-69, layer=5, alpha=dim)
        if rpx < 3:
            # a small settlement still reads as a cluster 12 px across: a few points round its core
            cc0 = cam.px(c)
            for j in range(5):
                a_ = 6.283*Wd.hsh(idx, j, 641); r_ = 5.0*math.sqrt(Wd.hsh(idx, j, 642))
                cv.spoly([(cc0[0]+r_*math.cos(a_)+dx, cc0[1]+r_*math.sin(a_)+dy) for (dx, dy) in ((-1.2, -1.2), (1.2, -1.2), (1.2, 1.2), (-1.2, 1.2))],
                         fill=P['electric'], layer=5, depth=d-70-j*1e-6, alpha=dim)
        elif here:
            # this city's own lights (its blocks), each a soft point with a halo; far off, a subset like any town
            stp = 1 if rpx > 250 else max(1, len(pts)//max(3, int(rpx*1.2)))
            for (px_, py_) in pts[::stp]:
                q = Sc.sph(px_, py_, 40)
                cv.dot(q, hc, 9.0, depth=d-69.5, layer=5, alpha=0.12*dim*min(1.0, rpx/120.0))
                cv.dot(q, mix_hex(P['electric'], P['warm_white'], 0.4), 3.0, depth=d-70, layer=5, alpha=dim)
        else:
            step = 1 if rpx > 25 else max(1, len(pts)//max(3, int(rpx*2)))
            for (px_, py_) in pts[::step]:
                cv.dot(Sc.sph(px_, py_, 40), P['electric'], 2.0 if rpx < 40 else 2.6, depth=d-70, layer=5, alpha=dim)
        if honey > 0 and here:
            # revision 8 (R8-8): in this city the honey grows inside its lights, never as one point at its centre
            for j, (px_, py_) in enumerate(pts):
                if Wd.hsh(j, 7, 648) > 0.3+0.7*honey:
                    continue
                q = Sc.sph(px_, py_, 40)
                cv.dot(q, P['honey'], 6.0+8.0*honey, depth=d-91.9, layer=5, alpha=0.18*dim*min(1.0, honey*2.0))
                cv.dot(q, mix_hex(P['honey'], P['warm_white'], 0.3), 2.4+2.2*honey, depth=d-92, layer=5, alpha=dim*min(1.0, honey*2.0))
        elif honey > 0:
            # warm honey points bloom inside the lit places, smaller than the blue; under this coast's deck
            # they pool into its glow (the deck's top carries the towns' light pattern)
            hr = max(2.0, min(16.0, 0.35*rpx*honey*(1.6 if under else 1.0)))
            cv.dot(c, P['honey'], hr*2.0, depth=d-90, layer=5, alpha=0.3*min(1.0, honey*2))
            cv.dot(c, mix_hex(P['honey'], P['warm_white'], 0.25), hr, depth=d-91, layer=5, alpha=min(1.0, honey*2.2))
            if rpx > 4:
                for (px_, py_) in pts[::3][:24]:
                    cv.dot(Sc.sph(px_, py_, 40), P['honey'], 2.2+1.8*honey, depth=d-92, layer=5, alpha=min(1.0, honey*2.0))


def deck_light_pattern(cv, cam, t, top, la, brk, edge=None):
    """revision 6 (R6-7): the returning deck's top carries the light pattern of the towns beneath it: pale-
    blue patches where the blocks are lit, honey pooling in them as the rain lands"""
    if cam.pos[2] > 9000:
        return
    hon = honey_strength(t)
    for b in Wd.CITY:
        if b.kind not in ('new', 'mid', 'old', 'town', 'bay') or (b.i+b.j) % 2:
            continue
        c = b.c
        if b.kind in ('new', 'mid', 'old') and Wd.hsh(b.i, b.j, 242) > math.exp(-(math.hypot(c[0]-200.0, c[1])/2300.0)**2):
            continue                                   # a soft-edged patch of light, never the grid's rectangle
        if Wd.in_break(c[0], c[1], brk):
            continue
        p = np.array([c[0], c[1], top+2.0])
        cc = cam.to_cam(p)
        if cc[2] < 300 or abs(cc[0]/cc[2]*cam.fpx) > 1000 or abs(cc[1]/cc[2]*cam.fpx) > 600:
            continue
        d = -1e6-80+float(np.linalg.norm(cc))*1e-6
        if edge is not None:                           # revision 8 (R8-15): the light pattern goes with the tide's soft edge
            la_ = la*cover_at(c[0], t, edge)
            if la_ <= 0.02:
                continue
        else:
            la_ = la
        if t < 79.36:
            cv.dot(p, P['electric'], 7.0, depth=d+1e-7, layer=5, alpha=0.12*la_)
            cv.dot(p, mix_hex('#C99A5A', P['electric'], 0.7), 3.6, depth=d, layer=5, alpha=0.7*la_)
        if Wd.hsh(b.i, b.j, 241) < hon:
            cv.dot(p, P['honey'], 2.6, depth=d-1e-7, layer=5, alpha=0.9*la_)


def above_deck(cv, cam, t, top):
    """above the deck (C8 from 1:10.05, C9, C10 to its descent; revision 7, R7-6, R7-7, R7-9): the land to the limb
    with its relief, rivers and coast; this coast's deck top (an opaque glow carrying its towns' light pattern, with the
    hill gaps open onto lit ground) and the honey layer over the inhabited land beyond its west edge, both drawn back
    as a tide on "the industrial revolution"; the electric light growing; on "cognitive" honey points blooming inside
    the lights and the deck top's glow building in place from them, translucent, so the towns read through it"""
    hi = cam.pos[2] > 6000
    region_sky(cv, cam)
    region_sea(cv, cam)
    edge = tide_edge(cam, t)
    _TIDE['edge'] = edge
    g_e = electric_growth(t)
    night_land(cv, cam, t, g_e if t >= 74.6 else 0.0)
    kk = alt_k(cam)
    land = mix_hex(P['land_far'], '#3D3833', kk)
    brk = break_at(t)
    btop = Wd.break_top_poly(top) if brk is not None else None
    g = DECK_REGION.difference(btop) if btop is not None else DECK_REGION
    g = g.difference(Wd.GAPS_TOP_U)            # (revision 8.1: the region view's openings)

    def tided(geom, col_full, alt, a0=1.0, holes=None):
        """the cover east of the tide's front, its soft edge in eight steps; a translucent glow (a0) through which the
        land and its towns' lights read"""
        # revision 8.1 (R81-4, V5-04): the glow thins over its last 1.8 km toward every edge (four nested covers 600 m
        # apart), so an uncovered stretch of empty land reads as the cloud thinning, never as a hard dark polygon
        NF = 4
        af = 1.0-(1.0-a0)**(1.0/NF)
        geoms = [geom]+[COVER_UNION.buffer(-600.0*k, 6).intersection(geom) for k in range(1, NF)]
        if holes is not None:          # (the gaps and the break keep their own soft edges: no feather round them)
            geoms = [gk.difference(holes) for gk in geoms]
        if t < TIDE[0]:
            for k, gk in enumerate(geoms):
                draw_cover(cv, cam, gk, col_full(1.0), af, alt=alt, depth=-1e6+0.0001*k, layer=5)
            return
        if edge is None:
            return
        xf, xn = edge
        xf = max(xf, xn-60000.0)
        amp = min(0.06*(xn-xf)+600.0, 3000.0)
        ys_ = np.linspace(cam.pos[1]-400000, cam.pos[1]+400000, 321)

        def strip(xa, xb):
            w = lambda y, x0: x0+amp*math.sin(y/9000.0)+0.5*amp*math.sin(y/3100.0+1.0)
            return SPoly([(w(y, xa), y) for y in ys_]+[(w(y, xb), y) for y in ys_[::-1]]).buffer(0)
        # revision 8: the soft edge as nested covers (each threshold eastward), so no two translucent pieces share an
        # edge (adjacent ones drew a line at every step)
        NB = 12
        aj = 1.0-(1.0-a0)**(1.0/NB)
        aj = 1.0-(1.0-a0)**(1.0/(NB*NF))
        for j in range(NB):
            xa = xf+(xn-xf)*(j+0.5)/NB
            st_ = strip(xa, 1e7)
            for k, gk in enumerate(geoms):
                draw_cover(cv, cam, gk.intersection(st_), col_full(1.0), aj, alt=alt, depth=-1e6+0.001*(NB-j)+0.0001*k, layer=5)

    if t < TIDE[1]:
        # revision 8 (R8-13): at region scale the deck top is a translucent honey glow (0.45) over the land, through which
        # its relief, rivers, roads, coast and towns' lights read; billowed cloud only near the camera (draw_deck's lumps)
        tided(COVER, lambda a: REGION_GLOW, top, 0.42)
        tided(DECK_REGION, lambda a: REGION_GLOW, top, 0.45, holes=btop)
        deck_light_pattern(cv, cam, t, top, 1.0, brk, edge=(edge if t >= TIDE[0] else None))
        region_billows(cv, cam, t, top, btop, fade=(None if t < TIDE[0] else (lambda x: cover_at(x, t, edge))))
        if cam.pos[2] < 14000:
            ga = 1.0 if t < TIDE[0] else None
            Wd.gap_rims(cv, cam, top, fade=(None if ga else (lambda x: cover_at(x, t, edge))))
            gap_floors(cv, cam, t, fade=(None if ga else (lambda x: cover_at(x, t, edge))))
    elif t >= 79.36:
        cov = honey_cover(t)
        if cov > 0.005:
            # revision 8.1 (R81-2, V5-02): the returning cover thins over its last 750 m toward the valley's rim (four
            # nested covers 250 m apart), so the rim never shows as the hard edge of a hole in the cover while the
            # valley's walls are still forming (1:21.0-1:21.8 it drew a porthole as large as the frame)
            hg = honey_glow(t).intersection(g)
            if btop is not None:
                af = 1.0-(1.0-cov)**0.25
                for k in range(4):
                    gk = hg.difference(btop.buffer(250.0*k, 8)) if k else hg
                    draw_cover(cv, cam, gk, mix_hex('#D9A65A', P['honey'], 0.3), af, alt=top, depth=-1e6+0.0001*k, layer=5)
            else:
                draw_cover(cv, cam, hg, mix_hex('#D9A65A', P['honey'], 0.3), cov, alt=top, depth=-1e6, layer=5)
            deck_light_pattern(cv, cam, t, top, cov/0.6, brk)
    # (revision 8.1: the hill village is now one of the towns gap_floors draws through the opening; Wd.village_lights drew
    # its points unclipped over the cloud, a white blob on the deck top and in the gap, R81-4)
    region_lights(cv, cam, t, g_e, honey_strength(t))


DECK_REGION_P = prep(DECK_REGION)
GAPS_PAD = prep(Wd.GAPS_TOP_U.buffer(180.0))


def region_billows(cv, cam, t, top, btop=None, fade=None):
    """revision 8.1 (R81-4, V5-04; story lines 23-24: the deck top read as a sand plain): at region scale the deck top
    reads as cloud seen from above, a field of soft cumulus heads, each a brighter rounded top with its shadowed trough
    on its east side (the low sun is in the west), on fixed world grids of 500, 1,000, 2,000 and 4,000 m cells, each grid
    cross-faded in and out by distance (a head is about 0.06-0.12 of its distance across), so no head pops as the
    camera climbs; faint (0.10-0.16), so the land and its lights still read through the glow; none in the gaps or the
    break, none past this coast's deck; fade(x) is the tide's cover"""
    if cam.pos[2] < top+300.0:
        return
    fp = footprint(cam, top, grow=1.15)
    if fp is None:
        return
    fpp = prep(fp)
    bp = prep(btop.buffer(200.0)) if btop is not None else None
    lit = mix_hex(REGION_GLOW, '#FFF1D6', 0.55)
    trough = '#9C7650'
    o = cam.pos
    x0, y0, x1, y1 = fp.bounds
    for si, s_ in enumerate((500.0, 1000.0, 2000.0, 4000.0)):
        dlo, dhi = s_/0.14, s_/0.05
        for ix in range(int(math.floor(max(x0, DECK_REGION.bounds[0])/s_)), int(math.ceil(min(x1, DECK_REGION.bounds[2])/s_))):
            for iy in range(int(math.floor(y0/s_)), int(math.ceil(y1/s_))):
              for kq in range(2):
                h1 = Wd.hsh(ix*3+kq, iy, 660+si)
                if kq == 1 and h1 < 0.4:
                    continue
                cx = (ix+0.1+0.8*Wd.hsh(ix*3+kq, iy, 664+si))*s_; cy = (iy+0.1+0.8*Wd.hsh(ix*3+kq, iy, 668+si))*s_
                d = math.sqrt((cx-o[0])**2+(cy-o[1])**2+(top-o[2])**2)
                if d < dlo*0.7 or d > dhi*1.3:
                    continue
                w = min(1.0, max(0.0, (d-dlo*0.7)/(0.6*dlo)))*min(1.0, max(0.0, (dhi*1.3-d)/(0.6*dhi)))
                w *= min(1.0, max(0.0, (60000.0-d)/25000.0))
                if w <= 0.02:
                    continue
                pt = SPt(cx, cy)
                if not fpp.contains(pt) or not DECK_REGION_P.contains(pt) or GAPS_PAD.contains(pt) or (bp is not None and bp.contains(pt)):
                    continue
                fa = 1.0 if fade is None else fade(cx)
                if fa <= 0.02:
                    continue
                r = s_*(0.16+0.30*h1)
                k = ix*7+iy+kq*13
                pts = [(cx+r*math.cos(q)*(1+0.14*math.sin(3*q+k)), cy+r*0.8*math.sin(q)*(1+0.12*math.cos(2*q+k))) for q in np.linspace(0, 2*math.pi, 12)[:-1]]
                # (session 2: a deeper trough and a smaller, brighter lit cap toward the low western sun, so each reads as a
                # rounded head with a shadow, not a flat pale spot on sand)
                cv.poly([(x_+0.40*r, y_, top+3) for (x_, y_) in pts], fill=haze(trough, d, 40000), alpha=0.20*w*fa,
                        depth=-1e6-40+d*1e-5+si*1e-7, layer=5)
                cv.poly([(cx+(x_-cx)*0.85-0.08*r, cy+(y_-cy)*0.85, top+4) for (x_, y_) in pts], fill=haze(REGION_GLOW, d, 40000),
                        alpha=0.16*w*fa, depth=-1e6-41+d*1e-5+si*1e-7, layer=5)
                cv.poly([(cx+(x_-cx)*0.55-0.22*r, cy+(y_-cy)*0.55, top+5) for (x_, y_) in pts], fill=haze(lit, d, 40000),
                        alpha=0.22*w*fa, depth=-1e6-42+d*1e-5+si*1e-7, layer=5)


def honey_glow(t):
    """revision 7 (R7-6): the deck top's returning glow, built in place round the honey points of this coast's towns,
    densest first; never a layer entering from a frame edge"""
    key = round(t, 2)
    if _GLOW.get('t') == key:
        return _GLOW['g']
    circles = []
    for (x, y, w) in GLOW_SEEDS:
        u = S5((t-81.0-(1.0-w)*0.4)/1.0)          # revision 8: from 1:21.0, densest first, in place
        if u <= 0.01:
            continue
        circles.append(SPt(x, y).buffer((120.0+520.0*w)*u, 8))
    gl = unary_union(circles) if circles else SPoly()
    _GLOW.update(t=key, g=gl)
    return gl


def _glow_seeds():
    out = []
    for b in Wd.CITY:
        if b.kind not in ('new', 'mid', 'old', 'town', 'bay') or Wd.hsh(b.i, b.j, 251) > (0.16 if b.kind in ('new', 'mid', 'old') else 0.5):
            continue
        w = math.exp(-(math.hypot(b.c[0]-200.0, b.c[1])/2600.0)**2) if b.kind in ('new', 'mid', 'old') else 0.45
        out.append((float(b.c[0]), float(b.c[1]), 0.35+0.65*w))
    for (x, y, rk, kind) in Sc.TOWNS:
        if DECK_REGION.contains(SPt(x, y)) and math.hypot(x, y) > 2500:
            out.append((x, y, min(1.0, 0.4+0.2*rk)))
    return out


GLOW_SEEDS = _glow_seeds()
_GLOW = {}


# ================================================================== Act 3: the rewind and the trail (R5-16)
THREAD_A = np.array([-690.0, -20.0, 602.4])      # the film's last light, 100 m south of C10's track, above the window
THREAD_B = np.array([-700.0, 80.0, 8.55])        # the south east window


def trail(cv, cam, t):
    """from 1:24.61 the film's last light runs down the one thread left to the 2017 window"""
    # revision 8.2 (R82-7, V6-08): the trail is one of the rain's threads from the start of the rewind: drawn faint, like any
    # thread, from 1:23.9, it stays when the others have gone; from 1:24.75 its honey light runs down it with the bead,
    # easing out as it nears the window (1:24.75-1:25.55). (It appeared whole at 1:25.1, the bead crossing the frame in one
    # drawing.)
    if not (83.9 <= t < 91.5):
        return
    full = [THREAD_A+(THREAD_B-THREAD_A)*s for s in np.linspace(0, 1, 40)]
    cv.line(full, P['honey'], w=3, depth=1.1, alpha=0.3*rmp(t, 83.9, 84.4))
    if t < T_FILM_BACK:
        return
    x_ = rmp(t, T_FILM_BACK, T_FILM_BACK+0.8)
    u = 1.0-(1.0-x_)**3
    pts = [THREAD_A+(THREAD_B-THREAD_A)*s for s in np.linspace(0, u, 40)]
    cv.line(pts, P['honey'], w=5, depth=1.0, alpha=0.85)
    cv.line(pts, P['warm_white'], w=2, depth=0.9)
    if t < T_FILM_BACK+1.1:
        Wd.draw_bead(cv, cam, pts[-1], 6.0 if cam.pos[2] > 300 else 1.0, depth=0.8, alpha=1.0-rmp(t, T_FILM_BACK+0.8, T_FILM_BACK+1.1))
        Wd.draw_bead(cv, cam, THREAD_A, 9.0, depth=0.85, alpha=1.0-rmp(t, T_CLEAR, T_CLEAR+0.3))


def sill_glow(cv, cam, t):
    if 85.0 <= t < 92.0:
        p = np.array([-700.02, 80.0, 7.92])
        d = float(np.linalg.norm(p-cam.pos))
        cv.poly([p+np.array([0, 0.45*math.cos(a), 0.12*math.sin(a)+0.1]) for a in np.linspace(0, 2*math.pi, 18)],
                fill=P['honey'], alpha=0.35, depth=d-0.05)


# ================================================================== Act 3: the stream and the newborn cloud
STREAM_TGT = [(-708.24, 79.0+a, 7.0+0.69) for a in (2.33, 2.91)]     # revision 7 (R7-8): the diagram's bottom layer, each stack
WIN_S, WIN_N = (-700.0, 80.0, 8.55), (-700.0, 83.0, 8.55)


def _bez(p0, p1, p2, n):
    return [p0*(1-u)**2+2*p1*(1-u)*u+p2*u*u for u in np.linspace(0, 1, n)]


def stream_paths():
    """line 33 (revision 6, R6-15): from 36 lit windows of the neighbours (18 each side, two floors), along the
    lane-side facade, in through the two open east windows (north neighbours into the north window, south
    into the south). The paths are nested so none crosses another: on each side the farther a window, the farther out
    from the facade and the higher its arc; upper-floor arcs ride above lower-floor ones. (Revision 8: the paths end at
    the windows; the room's two broad streams are ROOM_STREAMS.)"""
    out = []
    for j, (wy, wz) in enumerate(St.NEIGHBOUR_WINDOWS):
        north = wy > 85
        win = np.array(WIN_N if north else WIN_S)
        dist = abs(wy-win[1])
        upper = wz > 7.0
        rk = (dist-3.0)/13.0
        src = np.array([-699.45, wy, wz])
        off = 0.5+2.2*rk+(0.35 if upper else 0.0)
        zc = 8.55+0.3+0.7*rk+(0.9 if upper else -0.7)
        mid = np.array([-700.0+off, (wy+win[1])/2, zc])
        # revision 8.2 (R82-8, V6-11): the lines end spread over the opening (+-0.5 m across, +-0.35 m up), not at one point
        # (36 lines meeting at one point heaped into an illegible pile outside the window)
        sp = np.array([0.0, 0.5*(2*Wd.hsh(j, 541)-1), 0.35*(2*Wd.hsh(j, 542)-1)])
        out.append(np.array(_bez(src, mid, win+np.array([0.15, 0, 0.0])+sp, 26)+[win+np.array([-0.35, 0, 0.0])+sp]))
    return out


def room_streams():
    """revision 8 (R8-12): inside the 2017 room, two broad streams of lines of text, one from each east window, arcing over
    the reading table 1.1-1.6 m above the floor and down into the bottom layers of the two stacks (0.62-0.80 m up on the
    board), where each line shrinks into its layer; 10 lanes a stream, side by side (revision 8.1; was 14)"""
    out = []
    for si, (win, tg) in enumerate(((WIN_S, STREAM_TGT[0]), (WIN_N, STREAM_TGT[1]))):
        for k in range(10):                     # (revision 8.1, R81-7: 10 lanes a stream, was 14)
            fy = (k-4.5)/4.5
            p0 = np.array(win)+np.array([-0.4, 0.42*fy, -0.45+0.2*Wd.hsh(si, k, 521)])
            # (revision 8.1, R81-7, V5-06: the lanes' arcs spread over 0.45 m of height, alternate lanes high and low, so
            # side-by-side words don't overlap where the lanes come together)
            hz = 7.0+1.0+0.45*((k*3) % 10)/9.0+0.05*Wd.hsh(si, k, 522)
            mid = np.array([-704.0, (p0[1]+tg[1])/2+0.25*fy, hz+0.12])
            end = np.array([tg[0]+0.06, tg[1]+0.22*fy, 7.0+0.62+0.18*((k*3) % 7)/6])    # (8.1: spread over the layers)
            out.append(np.array(_bez(p0, mid, end, 30)))
    return out


STREAMS = stream_paths()
ROOM_STREAMS = room_streams()
STREAM_T = 2.6                   # seconds a line takes from its window to the drawing
ROOM_T = 2.4                     # seconds a line takes from the window to its stack
ROOM_WORDS = ['the house', 'das Haus', 'la maison', 'is open', 'ist offen', 'est ouvert', 'the cat', 'die Katze', 'le chat',
              'on the mat', 'auf der Matte', 'good morning', 'guten Morgen', 'bonjour', 'the river', 'der Fluss', 'la rivière',
              'thank you', 'danke', 'merci', 'it rains', 'es regnet', 'il pleut', 'next week', 'nächste Woche']


def stream(cv, cam, t):
    """line 33: outside, lines of text stream along the lane-side facade from the neighbours' windows into the two open
    east windows (revision 8, R8-12: each a word-shape by its size, never a spike); inside, two broad streams of real words
    arc over the reading table into the stacks' bottom layers (40 or more in frame at any moment of 1:53.6-1:55.8); the
    stream thins as the newborn cloud grows (from 1:57.0)"""
    T0 = 113.08-1.3                    # released 1.3 s early, so the text pours in through the windows on "a model of language"
    if not (113.08 <= t < 120.6):
        return
    thin = 1.0-0.7*rmp(t, 117.0, 120.4)
    Q = []                             # revision 8.2 (R82-8): every word queued, then the overlap fade, then drawn
    # animatic v5 (G9 1:57-2:00): the line count no longer falls with the thinning (each drop re-spaced every line in
    # one drawing); each line has its own threshold and fades out over about 0.5 s as the stream thins past it
    for i, pts in enumerate(STREAMS):
        n = int(STREAM_T*0.75*10)
        for k in range(n):
            a_thin = min(max((thin-Wd.hsh(i, k, 525))/0.1+1.0, 0.0), 1.0) if thin < 1.0 else 1.0
            if a_thin <= 0.01:
                continue
            u = ((k+0.5)/n+0.25*Wd.hsh(i, k, 507)/n+t/(STREAM_T*0.75)) % 1.0
            if t-T0 < u*STREAM_T*0.75:
                continue
            m = u*(len(pts)-1); a = int(min(m, len(pts)-2)); f = m-a
            p = pts[a]*(1-f)+pts[a+1]*f
            c = cam.to_cam(p)
            if c[2] <= 0.9:
                continue
            d = float(np.linalg.norm(c))
            lh = 0.11
            px = lh*cam.fpx/c[2]
            if px < 1.2:
                continue
            dv = pts[a+1]-pts[a]; dv = dv/max(np.linalg.norm(dv), 1e-6)
            # (revision 8.2, R82-8: each line shrinks to 0.35 over the last 40 % of its path and fades over the last 30 %, so
            # the lines meet the window small and faint)
            sh = 0.35**_sm(rmp(u, 0.6, 1.0))
            lh, px = lh*sh, px*sh
            if px < 1.2:
                continue
            af = min(1.0, u*8.0, (1.0-u)*10.0, (px-1.2)/1.0)*a_thin*(1.0-_sm(rmp(u, 0.7, 1.0)))  # in at the neighbour's window, out at the 2017 one
            seed_ = i*13+k
            wd_ = Wd.WORDS8[int(Wd.hsh(seed_, 9, 306)*len(Wd.WORDS8)) % len(Wd.WORDS8)]
            Q.append(dict(d=d, em=px/1.28, box=_word_box(cam, c, wd_, lh, px), al=0.95*af,
                          draw=(lambda a_, p=p, lh=lh, px=px, d=d, seed_=seed_, dv=dv: Wd.word_texture(cv, cam, p, lh, px, d, alpha=a_, seed=seed_, dv=dv))))
    # inside: the two broad streams of real words (em 0.045 m)
    T1 = 113.08-0.6
    for i, pts in enumerate(ROOM_STREAMS):
        n = 5
        for k in range(n):
            a_thin = min(max((thin-Wd.hsh(i, k, 526))/0.1+1.0, 0.0), 1.0) if thin < 1.0 else 1.0
            if a_thin <= 0.01:
                continue
            # revision 8.1 (R81-7, V5-06): each lane runs a golden-ratio share of a spacing out of phase with its neighbour
            # (all lanes ran in step, so the words marched side by side in rows and piled where the lanes converged)
            u = ((k+0.5)/n+((i*0.618) % 1.0)/n+0.15*Wd.hsh(i, k, 523)/n+t/ROOM_T) % 1.0
            if t-T1 < u*ROOM_T:
                continue
            m = u*(len(pts)-1); a = int(min(m, len(pts)-2)); f = m-a
            p = pts[a]*(1-f)+pts[a+1]*f
            c = cam.to_cam(p)
            if c[2] <= 1.8:                                  # a line brushing past the lens is out of focus: not drawn
                continue
            # each line shrinks into its layer (revision 8.1, R81-7: from 0.55 of its path, geometrically to 0.15 and fading
            # over its last 25 %, so the lines meeting at the stacks are small and faint, never a heap of large words)
            sh = 0.15**_sm(rmp(u, 0.55, 1.0))
            lh = 0.045*1.28*sh
            px = lh*cam.fpx/c[2]
            if px < 2.0:
                continue
            d = float(np.linalg.norm(c))
            wd = ROOM_WORDS[(i*7+k*3+int(Wd.hsh(i, k, 524)*5)) % len(ROOM_WORDS)]
            # animatic v5 (G9 1:53-1:56): one fade for every cull (the lens, the size, the thinning) and a cross-fade
            # from the word-shape to the real words over em 12-16 px (it switched at 14 px in one drawing)
            af = min(1.0, u*8, max(c[2]-1.8, 0.0)/0.6, (px-2.0)/1.5)*a_thin*(1.0-rmp(u, 0.75, 1.0))   # (8.1: near cull 1.8-2.4 m)
            wt_ = min(max((px/1.28-12.0)/4.0, 0.0), 1.0)
            wt_ = wt_*wt_*(3-2*wt_)

            def _dr(a_, wd=wd, p=p, lh=lh, px=px, d=d, wt_=wt_, seed_=i*31+k):
                if wt_ > 0.005:
                    cv.text(wd, F['lora'], p, cam.right, np.array([0.0, 0.0, 1.0]), lh, P['cream'], valign='center', depth=d,
                            alpha=a_*wt_)
                if wt_ < 0.995:
                    Wd.word_texture(cv, cam, p, lh, px, d, alpha=a_*(1-wt_), seed=seed_, real=False)
            Q.append(dict(d=d, em=px/1.28, box=_word_box(cam, c, wd, lh, px), al=af, draw=_dr))
    _overlap_fade(Q)
    for q in Q:
        if q['al'] > 0.005:
            q['draw'](q['al'])


def _word_box(cam, cc, wd, lh, px):
    """a word's screen box (px at 1080p) from its camera-space centre, its line height (m) and its size on screen"""
    try:
        wpx = F['lora'].width(wd, lh)*px/lh
    except Exception:
        wpx = 0.55*len(wd)*px
    x = cc[0]/cc[2]*cam.fpx; y = cc[1]/cc[2]*cam.fpx
    return (x-wpx/2, y-px*0.4, x+wpx/2, y+px*0.4)


def _overlap_fade(Q):
    """revision 8.2 (R82-8, V6-11): words over 30 px em never overlap. Nearest first, each word's strength falls with the
    share of its box that the nearer words already drawn cover (weighted by their strength): none at 10 %, gone at 45 %;
    a continuous fade as the words move, never a switch"""
    Q.sort(key=lambda q: q['d'])
    acc = []
    for q in Q:
        if q['em'] >= 30.0 and q['al'] > 0.005:
            x0, y0, x1, y1 = q['box']
            A = max((x1-x0)*(y1-y0), 1.0)
            cov = 0.0
            for (b, w) in acc:
                ix = min(x1, b[2])-max(x0, b[0]); iy = min(y1, b[3])-max(y0, b[1])
                if ix > 0 and iy > 0:
                    cov += w*ix*iy/A
            q['al'] *= min(max((0.45-cov)/0.35, 0.0), 1.0)
        if q['em'] >= 20.0 and q['al'] > 0.05:
            acc.append((q['box'], min(q['al'], 1.0)))


SEED_X, SEED_Y = -704.0, 83.0          # the 2017 building's roof centre
ROOF17 = 11.5
T_SEED, T_COLUMN = 118.4, 117.5
MOTE_SRC = [(-704.0, 83.0, 12.0, 1.0), (-699.9, 80.0, 8.9, 0.5), (-699.9, 83.0, 8.9, 0.5)]   # roof, the two lit windows


def seed_state(t):
    """revision 7 (R7-1, r7_act4): (base height, centre x, centre y, width, height) of the newborn cloud: born 14 m
    north of the building at 1:58.4, then up the wind's line (north 0.7 x its height over the roof, east 0.15 x),
    flat-based and wider than tall (2.5 x, 3 x from 2:01.5), its base held about 250 px above the frame centre"""
    s = A7.seed(min(t, A8.FILM0-1e-6))
    if s is None:
        return None
    H, c, w, h = s
    if t >= A8.FILM0:                     # revision 8 (R8-7): the head runs on as one curve, widening and flattening
        w, h = A8.head8(t)
        return 600.0, FILM_XC, FILM_YC, float(w), float(h)
    return H, float(c[0]), float(c[1]), w, h


def _mote_dest(t):
    s = seed_state(max(t, T_SEED+0.05))
    return np.array([s[1], s[2], s[0]+0.3*s[4]])


def honey_rising(cv, cam, t):
    """line 34 (revision 7, R7-1): on "Today," (1:56.84) the drawing's light glows in the two windows; from 1:57.5 it
    leaves the roof and the two lit windows as motes (line 2's vocabulary: points of honey light 6-14 px, three widths
    apart or more), rising faster as they climb and leaning 35 deg north-east with the wind (a fan opening to the
    right), ending in the seed from 1:58.4; the stream thins to none by 2:00.2: never a column"""
    if not (116.84 <= t < 120.6):
        return
    a = rmp(t, 116.84, 117.4)*(1-rmp(t, 119.6, 120.4))
    for yw in (80.0, 83.0):
        p = np.array([-699.98, yw, 8.55])
        d = float(np.linalg.norm(p-cam.pos))
        cv.poly([p+np.array([0, 0.5*s1, 0.65*s2]) for (s1, s2) in ((-1, -1), (1, -1), (1, 1), (-1, 1))], fill=P['honey'], alpha=0.35*a, depth=d-0.02)
    if t < T_COLUMN:
        return
    LIFE = 1.3
    for k in range(110):
        src = MOTE_SRC[k % 3]
        r = T_COLUMN+(k//3)*0.07+0.05*Wd.hsh(k, 401)     # each source releases about 14 a second
        if r > 119.0 and Wd.hsh(k, 402) < (r-119.0)/1.0:   # the stream thins from 1:59.0 to none by 2:00.0
            continue
        if r > 120.0:
            continue
        u = (t-r)/LIFE
        if not (0.0 <= u < 1.0):
            continue
        p0 = np.array(src[:3])+np.array([0.0, 0.6*(Wd.hsh(k, 403)-0.5)*(2.5 if k % 3 == 0 else 1.0), 0.0])
        dst = _mote_dest(r+LIFE)
        # height: exponential, faster as it climbs (like every rising word); along the wind's line: the horizontal
        # offset follows the height (35 deg lean, north-east), with a spread that closes as it nears the seed
        zz = p0[2]*math.exp(math.log(max(dst[2], p0[2]+1.0)/p0[2])*sig(u))
        fr = (zz-p0[2])/max(dst[2]-p0[2], 1e-3)
        spread = (1-fr)*fr*(6.0+0.15*(zz-p0[2]))
        p = np.array([p0[0]+(dst[0]-p0[0])*fr, p0[1]+(dst[1]-p0[1])*fr+spread*(Wd.hsh(k, 404)-0.5)*2, zz])
        cc = cam.to_cam(p)
        if cc[2] <= cam.near:
            continue
        al = a*(1.0-rmp(u, 0.85, 1.0))*min(1.0, u*8)
        px = 6.0+8.0*Wd.hsh(k, 405)
        dd = float(np.linalg.norm(cc))
        cv.dot(p, P['honey'], px*2.2, depth=dd+0.01, layer=5, alpha=0.28*al)
        cv.dot(p, mix_hex(P['honey'], P['warm_white'], 0.35), px, depth=dd, layer=5, alpha=al)


def _seed_outline(W, H, n=72, seed=0):
    """a flat-based cumulus wider than tall: a flat soft base, five or six low heads, the tallest off-centre"""
    heads = [(-0.36, 0.17, 0.55), (-0.17, 0.20, 0.8), (0.03, 0.22, 1.0), (0.22, 0.18, 0.78), (0.38, 0.14, 0.5)]
    xs = np.linspace(-0.5, 0.5, n)
    top = []
    for x in xs:
        hh = 0.08
        for (cx, q, a) in heads:
            w_ = (x-cx)/q
            if abs(w_) < 1:
                hh = max(hh, a*math.sqrt(1-w_*w_))
        edge = min(1.0, (0.5-abs(x))/0.06)
        top.append((x*W, H*hh*(0.35+0.65*edge)))
    return top, heads


def draw_seed(cv, cam, t):
    """the newborn cloud (revision 7, R7-1): flat-based, wider than tall, soft, up and to the right of the building in
    open sky, drifting north-east and widening as it forms; from 2:02.8 it is the film's billowed head (300 m tall,
    1.2 km or more wide) sitting on the sheet, seen above the ceiling's front until the camera rises past 600 m"""
    if not (T_SEED <= t < SWELL2[0]+0.7):
        return
    s = seed_state(t)
    H, cx, cy, W, Hh = s
    # revision 8.1 (R81-3, V5-13): it is seen being born: it gathers from the motes over 2.2 s (1:58.8-2:01.0), first a
    # faint wisp, its width growing geometrically from 0.15 of its own and its body filling in, so it enters the frame
    # (about 1:59.0) still small and forming and widens in frame, never arriving whole
    # (session 2: the gathering starts as the motes arrive, 0.4 s after the first, so it enters the frame at 1:59.0 as a
    # faint wisp at 0.18 of its width and forms and widens in frame to 2:01.0; at most 1.14 x per drawing)
    # revision 8.2 (R82-9, V6-14): it gathers from wisps. Its width grows only from 0.45 of its own (at most 1.1 x per
    # drawing); thin wisps of light gather first where the motes arrive (1:58.7 on), drifting together along the wind; the
    # body forms out of them from 1:59.3, its heads rising out of a flat layer (height from 0.12 of their own) instead of
    # the finished shape scaling up; the wisps are absorbed as it forms. (8.1 scaled the finished cumulus up from 0.15.)
    grow = _sm(rmp(t, T_SEED+0.3, T_SEED+2.6))
    form = _sm(rmp(t, T_SEED+0.9, T_SEED+2.6))
    rise = _sm(rmp(t, T_SEED+1.1, T_SEED+2.6))
    fade = (1.0-rmp(t, SWELL2[0], SWELL2[0]+0.7))
    W0, H0 = W, Hh
    W *= 0.45**(1.0-grow)
    Hh *= 0.12+0.88*rise
    # revision 8.2 (R82-1, V6-01): the head flattens into the layer as the film spreads (2:03.9-2:04.7), so seen from level
    # and just above no bump sits on the film
    flat = _sm(rmp(t, 123.9, 124.7))
    Hh *= 1.0-0.65*flat
    fade *= 1.0-flat
    c = np.array([cx, cy, H])
    d = float(np.linalg.norm(c-cam.pos))
    uvec, v = cam.right, np.array([0, 0, 1.0])
    wa = _sm(rmp(t, T_SEED+0.3, T_SEED+0.9))*(1.0-0.85*form)
    if wa > 0.01 and fade > 0.0:
        g_ = grow
        for k in range(7):
            hk = Wd.hsh(k, 931)
            xk = W0*(-0.48+0.96*(k+0.3+0.4*hk)/7.0)*(1.35-0.35*g_)+W0*0.04*(t-T_SEED)    # drifting together, with the wind
            zk = H0*(0.08+0.45*Wd.hsh(k, 932))*(1.0-0.4*g_)
            Lk = W0*(0.22+0.14*Wd.hsh(k, 933))*(0.7+0.3*g_)
            th = H0*0.05*(0.6+0.8*g_)
            pts = []
            for xx in np.linspace(-1.0, 1.0, 15):
                y_ = th*(1.0-xx*xx)**0.8*(1.0+0.25*math.sin(3*xx+k))
                pts.append(c+uvec*(xk+Lk*0.5*xx)+v*(zk+y_))
            for xx in np.linspace(1.0, -1.0, 15)[1:-1]:
                y_ = th*0.55*(1.0-xx*xx)**0.8
                pts.append(c+uvec*(xk+Lk*0.5*xx)+v*(zk-y_))
            cv.poly(pts, fill=P['deck_glow'], alpha=(0.22+0.18*g_)*wa*fade, depth=d+0.03+0.001*k, layer=5)
    top, heads = _seed_outline(W, Hh)
    body = [c+uvec*x+v*z for (x, z) in top]+[c+uvec*(W*0.5), c-uvec*(W*0.5)]
    halo = [c+uvec*x*1.05+v*(z*1.08+0.02*Hh) for (x, z) in top]+[c+uvec*(W*0.53)-v*0.03*Hh, c-uvec*(W*0.53)-v*0.03*Hh]
    cv.poly(halo, fill=P['deck_glow'], alpha=0.35*fade*form, depth=d+0.02, layer=5)   # (8.2: no outline before the body)          # the soft edge
    cv.poly(body, fill=P['deck_glow'], alpha=0.95*fade*form, depth=d, layer=5)
    lit = [c+uvec*x+v*z for (x, z) in top]+[c+uvec*x+v*max(z-0.28*Hh, 0.12*Hh) for (x, z) in top[::-1]]
    cv.poly(lit, fill='#EBD0B0', alpha=0.8*fade*form, depth=d-0.01, layer=5)                  # dusk light on the heads
    for (hx, q, a_) in heads:                                                            # a soft crease under each head
        cr = [c+uvec*(W*(hx+q*0.8*math.cos(a2)))+v*(Hh*a_*0.45+Hh*0.05*math.sin(a2)) for a2 in np.linspace(math.pi*1.1, math.pi*1.9, 8)]
        cv.line(cr, '#B07A3A', w=3.0, alpha=0.35*fade*form, depth=d-0.015, layer=5)
    base = [c+uvec*(W*0.46*math.cos(q))+v*(Hh*0.07*math.sin(q)+Hh*0.06) for q in np.linspace(0, 2*math.pi, 28)]
    # (revision 8.1, session 2: the flat honey belly goes as the film takes over as its base, 2:02.8-2:03.3: under the
    # head it drew the saucer's disc)
    cv.poly(base, fill=P['honey'], alpha=0.55*fade*form*(1.0-rmp(t, A8.FILM0, A8.FILM0+0.5)), depth=d-0.02, layer=5)


def first_drop(cv, cam, t):
    """on "one ability" (2:02.3) the first bead falls from the young cloud's flat base onto the roof under it (1.2 s)"""
    if not (122.3 <= t < 123.6):
        return
    H, cx, cy, W, Hh = seed_state(t)
    b = min(Wd.CITY, key=lambda bl: math.hypot(bl.c[0]-cx, bl.c[1]-cy))
    x, y, zr = float(b.c[0]), float(b.c[1]), float(b.h)+0.3
    Wd.thread(cv, cam, x, y, H, zr, nseg=12)
    u = rmp(t, 122.3, 123.5)
    zb = H+(zr-H)*u*u*(3-2*u)
    Wd.draw_bead(cv, cam, (x, y, zb), Wd.bead_d(zb), fade=True)


def _lobe(s_, k=0):
    """the film front's lobing along its arc length s_ (m): 0-1"""
    return 0.5+0.3*math.sin(s_/55.0+1.3*math.sin(s_/130.0)+k)+0.2*math.sin(s_/23.0+2*k)


def _film_shape(q, t):
    """revision 8.1 (R81-3, V5-03): while the film is small and seen from below its outline is a ragged cloud sheet, not
    a disc: its radius falls to 0.66-0.86 of the disc's in uneven lobes away from due east (the coast side keeps the
    plan's radius, so the film still reaches the cliff line at 2:05.3); the raggedness eases out over 2:04.0-2:05.0, as
    the film becomes the plan's arc front seen from above"""
    # revision 8.2 (R82-1, V6-01): the raggedness no longer eases out (it smoothed the outline into a closed arc front and,
    # seen from level and just above, a plate or lens); the outline stays ragged at every height and time
    return 1.0-(0.10*(1-math.cos(2*q+0.0))+0.07*(1-math.cos(3*q))+0.05*(1-math.cos(5*q)))


def film_disc(t, inset=0.0, z=FILM):
    """the film's outline: a disc round the seed's centre with a lobed edge (cumulus heads every 60-150 m), clipped at the
    cliff line; a shapely polygon in world xy"""
    r = film_r(t)
    if r is None or r-inset <= 5.0:
        return None
    n = int(min(720, max(72, 2*math.pi*r/40.0)))
    pts = []
    for q in np.linspace(0, 2*math.pi, n, endpoint=False):
        rr = r*_film_shape(q, t)-inset+18.0*_lobe(r*q)
        if rr <= 5.0:
            rr = 5.0
        pts.append((FILM_XC+rr*math.cos(q), FILM_YC+rr*math.sin(q)))
    return SPoly(pts).buffer(0).intersection(SBox(-1e6, -1e6, Wd.FACE, 1e6))


def _film_front_pts(cam, t, near=6000.0):
    """points along the film's front arc in front of the camera: (point, outward normal, arc length)"""
    r = film_r(t)
    out = []
    if r is None:
        return out
    n = int(min(1440, max(72, 2*math.pi*r/45.0)))
    for q in np.linspace(0, 2*math.pi, n, endpoint=False):
        rr = r*_film_shape(q, t)+18.0*_lobe(r*q)
        p = np.array([FILM_XC+rr*math.cos(q), FILM_YC+rr*math.sin(q), FILM])
        if p[0] > Wd.FACE:
            continue
        c = cam.to_cam(p)
        if c[2] < 30 or float(np.linalg.norm(c)) > near or abs(c[0]/c[2]*cam.fpx) > 1300 or abs(c[1]/c[2]*cam.fpx) > 900:
            continue
        out.append((p, np.array([math.cos(q), math.sin(q), 0.0]), r*q))
    return out


def film_sheet(cv, cam, t, below, z=None):
    """revision 8 (R8-7): the thin film, the seed's own base spreading. From below it is lit, translucent honey, densest
    under the seed and fading to nothing at its edge (no rim round it, so never a disc, tray or saucer), its near front
    lobed, with soft heads and hanging lobes only along the near arc; from above a bright translucent honey sheet, the
    towns' lights showing through, its arc front lobed with low heads and a warm lit rim"""
    disc = film_disc(t)
    if disc is None or disc.is_empty:
        return
    r = film_r(t)
    zz = (FILM-2.4 if below else FILM) if z is None else z
    if below:
        # revision 8.1 (R81-3, V5-03): seven nested layers, the outermost at 0.03, so the sheet's outline is a haze thinning
        # to nothing, never a drawn ellipse (with the ragged outline of _film_shape)
        insets = [0.0, 0.08, 0.17, 0.27, 0.38, 0.50, 0.63]
        alphas = [0.0, 0.0, 0.02, 0.04, 0.06, 0.07, 0.08]       # (session 2: fainter; the puffs carry the film, film_puffs)
        for k, f_ in enumerate(insets):
            g = film_disc(t, f_*r)
            if g is None or g.is_empty:
                continue
            draw_cover(cv, cam, g, '#D7A158', alphas[k], alt=zz, depth=-2e5-k*0.01, layer=5)
    else:
        # revision 8.2 (R82-1, V6-01): from above too the sheet is only a faint haze in nested layers, the outermost clear,
        # under the puffs (film_puffs); its three bright layers drew a translucent lens with a hard outline over the city
        insets = [0.0, 0.08, 0.17, 0.27, 0.38, 0.50, 0.63]
        alphas = [0.0, 0.0, 0.02, 0.035, 0.05, 0.06, 0.07]
        for k, f_ in enumerate(insets):
            g = film_disc(t, f_*r)
            if g is None or g.is_empty:
                continue
            draw_cover(cv, cam, g, '#F0C27E', alphas[k], alt=zz, depth=-1e6+5-k*0.01, layer=5)
        return                       # (8.2: no row of heads along the front and no rim line from above: a closed front)
    up = np.array([0.0, 0.0, 1.0])
    rim = []
    for (p, nrm, s_) in _film_front_pts(cam, t):
        p = p.copy(); p[2] = zz
        hor = cam.pos-p; hor[2] = 0.0
        if float(np.dot(nrm, hor)) <= 0.0:                 # only the arc facing the camera carries heads, lobes, a rim
            continue
        c = cam.to_cam(p)
        d = float(np.linalg.norm(c))
        tang = np.array([-nrm[1], nrm[0], 0.0])
        lb = _lobe(s_, 1)
        w = 60.0+90.0*lb
        hh = 14.0+(20.0 if below else 16.0)*_lobe(s_, 2)
        ks = int(s_//45.0)
        if (ks % 2 == 0) if not below else (Wd.hsh(ks, 3, 611) < 0.45):     # from below: irregular, never a row
            head = [p+tang*w/2*math.cos(a)+up*hh*math.sin(a)-nrm*14.0 for a in np.linspace(0, math.pi, 9)]
            cv.poly(head, fill='#E4B472' if below else '#F0CB92', alpha=0.3 if below else 0.45,
                    depth=(d+0.5 if below else -1e6-2+d*1e-6), layer=5)
        if below and Wd.hsh(ks, 4, 612) < 0.3:
            wl = w*(0.2+0.3*Wd.hsh(ks, 5, 613))
            lobe = [p+tang*wl*math.cos(a)-up*(8.0+16.0*lb)*math.sin(a) for a in np.linspace(0, math.pi, 8)]
            cv.poly(lobe, fill='#C48C46', alpha=0.25, depth=d+0.6, layer=5)
        rim.append(p+up*1.0)
    # animatic v5 (seen from under its height the disc's near arc is its upper edge in frame, and a bright rim and a row
    # of heads along it drew a saucer's crown, a dome on top being the seed): from below no rim, the heads faint, the
    # hanging lobes stronger, so its edge reads as the underside of cloud
    if len(rim) > 2 and not below:
        run = [rim[0]]
        for q in rim[1:]+[None]:
            if q is None or np.linalg.norm(q-run[-1]) > 200.0:
                if len(run) > 1:
                    cv.line(run, P['warm_white'], w=3.0, alpha=0.35 if below else 0.6, depth=(1.0 if below else -1e6-3), layer=5)
                if q is not None:
                    run = [q]
            else:
                run.append(q)


def film_puffs(cv, cam, t, zz):
    """revision 8.1 (R81-3, V5-03; session 2): seen from below, the spreading film is a field of soft cloud puffs at its
    height, each a billboard 70-150 m wide and 25-55 m tall (a small cumulus head with a honey-lit belly), on a fixed
    110 m world grid inside the film's ragged outline; each grows in over 0.5 s after the film's edge has passed it and
    is fainter toward the edge, so the film reads edge-on as a gathering layer of small clouds, never a flat ellipse
    with a dome on it (a saucer or a ringed planet)"""
    r = film_r(t)
    if r is None or r < 20.0:
        return
    G = 110.0
    u = cam.right
    up = np.array([0.0, 0.0, 1.0])
    above = cam.pos[2] > zz+3.0
    # revision 8.2 (R82-1): the same puffs from above (the film's look at every height); only cells within 7 km of the
    # camera are visited (the film reaches 60 km in the swell)
    DV = 7000.0
    ixa = int(max(FILM_XC-r, cam.pos[0]-DV)//G)-1; ixb = int(min(FILM_XC+r, cam.pos[0]+DV, Wd.FACE)//G)+1
    iya = int(max(FILM_YC-r, cam.pos[1]-DV)//G)-1; iyb = int(min(FILM_YC+r, cam.pos[1]+DV)//G)+1
    for ix in range(ixa, ixb+1):
        for iy in range(iya, iyb+1):
            px_ = (ix+0.15+0.7*Wd.hsh(ix, iy, 801))*G
            py_ = (iy+0.15+0.7*Wd.hsh(ix, iy, 802))*G
            if px_ > Wd.FACE:
                continue
            dx, dy = px_-FILM_XC, py_-FILM_YC
            dist = math.hypot(dx, dy)
            q = math.atan2(dy, dx)
            redge = r*_film_shape(q, t)
            if dist >= redge:
                continue
            # the age since the edge passed: the edge's radius was `dist` at t_pass (the shape no longer depends on t,
            # revision 8.2, so t_pass inverts film_r)
            age = t-_film_t_of_r(dist/_film_shape(q, t))
            # (revision 8.2, R82-1: over the outer 900 m each puff drops out on its own threshold, so the layer's edge breaks
            # into scattered puffs and never draws a smooth front or an oval outline; at 450 m its envelope still read as an oval)
            ek = min(max(((redge-dist)/900.0-0.85*Wd.hsh(ix, iy, 807))/0.15, 0.0), 1.0)
            k = _sm(min(age/0.5, 1.0))*ek*(0.55+0.45*Wd.hsh(ix, iy, 803))
            if k <= 0.02:
                continue
            p = np.array([px_, py_, zz-6.0+10.0*Wd.hsh(ix, iy, 804)])
            cc = cam.to_cam(p)
            if cc[2] < 30.0 or cc[2] > DV or abs(cc[0]) > cc[2]*1.2*960.0/cam.fpx+150.0:
                continue
            d = float(np.linalg.norm(cc))
            w = (70.0+80.0*Wd.hsh(ix, iy, 805))*(0.6+0.4*k)
            hh = (25.0+30.0*Wd.hsh(ix, iy, 806))*(0.6+0.4*k)
            head = [p+u*w/2*math.cos(a)*(1+0.12*math.sin(3*a+ix))+up*hh*math.sin(a)*(1+0.1*math.cos(2*a+iy))
                    for a in np.linspace(0, math.pi, 10)]
            belly = [p+u*w/2*math.cos(a)-up*hh*0.25*math.sin(a) for a in np.linspace(0, math.pi, 8)]
            cv.poly(head+belly[::-1][1:-1], fill='#E2B47A', alpha=0.42*k, depth=d, layer=5)
            cv.poly([p+u*w*0.3*math.cos(a)+up*(hh*0.35+hh*0.4*math.sin(a)) for a in np.linspace(0, math.pi, 8)],
                    fill='#F1D6AE', alpha=(0.4 if above else 0.3)*k, depth=d-0.1, layer=5)
            if not above:                 # (from above the belly is hidden under the heads)
                cv.poly(belly, fill='#C98D48', alpha=0.3*k, depth=d-0.05, layer=5)


def film_from_below(cv, cam, t):
    """revision 8 (R8-7): while the camera is under the film's height (2:02.8-2:04.64) the spreading film is a lit ceiling
    forming over the roofs; revision 8.1 (R81-3): a field of soft puffs over a faint translucent haze"""
    film_sheet(cv, cam, t, below=True)
    film_puffs(cv, cam, t, FILM-2.4)


def film_from_above(cv, cam, t, z=None):
    """2:04.64-2:05.3: from above the film is a ragged layer of small clouds arriving at the coast (revision 8.2, R82-1: the
    puffs over a faint haze; it was a bright translucent sheet with a lobed rim, a tray or a lens); in the swell the same
    puffs ride the thickening top (z)"""
    if z is None and (not (T_SEED600 <= t < SWELL2[0]) or cam.pos[2] <= 603):
        return
    film_sheet(cv, cam, t, below=False, z=z)
    film_puffs(cv, cam, t, FILM if z is None else z)


_FT = {}


def _film_t_of_r(rr):
    """the time the film's radius reached rr (revision 8.2: a table of film_r inverted)"""
    if 'tab' not in _FT:
        ts = np.linspace(A8.FILM0, SWELL2[1], 2400)
        rs = np.array([film_r(x) for x in ts])
        _FT['tab'] = (np.maximum.accumulate(rs), ts)
    rs, ts = _FT['tab']
    return float(np.interp(rr, rs, ts))


# ================================================================== Act 4: her block again, the message, "river"
MSG = ('Meet me by the river', 'at six.')
T_MSG = 136.9                     # she types from 2:16.9; the message lifts off the laptop (revision 6)
T_TURN = campath.LIFT             # "river" lifts on "turn" (139.66)


def act4_rooms(t):
    """line 38 (revision 6, R6-17): two windows close enough to read what people do: the family's (room 2)
    and hers. On "use it" (2:14.81) the son asks his phone and it writes back (a block of cream lines lifts
    from it at window scale, texture) as a thread lands on their roof; on "live through it" (2:15.77) his
    mother, the woman of line 15, lifts a dish across the table to his father. The young man's flat is a lit
    window only."""
    rooms = {-4.5: 'empty', 0.0: 'woman', 4.5: 'family', 9.0: 'lease', 13.5: 'oldman'}
    poses = {4.5: ('pass' if 135.77 <= t < 137.4 else 'type', 'phone' if 134.3 <= t < 135.9 else 'type'), 0.0: 'type'}
    warm = {-4.5: 0.3, 0.0: 0.4, 4.5: 0.4+0.4*rmp(t, 134.9, 135.4), 9.0: 0.3, 13.5: 0.3, 'lower': 0.6}

    def reply(cv, cam, d0):
        """revision 8 (R8-9): the phone's reply is recognition text, real words at window scale: "Bus 12 / at 7:40." in
        cream, rising off his phone on "use it" (2:14.81), held 1.2 s, then shrinking back onto it (em 78-84 px)"""
        # animatic v5 (G9 2:16.6: it shrank 2 x in one drawing and vanished at 0.2 scale; it also arrived at 0.2 scale):
        # it grows over 0.64 s and shrinks over 0.8 s geometrically between 0.4 and 1 (never 1.25 x in a drawing),
        # fading in and out at the small end; still held 1.2 s whole
        if not (134.81 <= t < 137.05):
            return
        # (revision 8.1, session 2: grown over 0.64 s as before (at most 1.23 x per drawing), held 1.2 s, absorbed in place
        # over 2:16.65-2:17.05, set at y 3.80, so it has gone before the truck south brings the window's edge to
        # title-safe; it moved right toward the phone as it shrank and was cut at 2:17.0)
        grow = _sm(rmp(t, 134.81, 135.45))
        back = _sm(rmp(t, 136.65, 137.05))
        ph = np.array([XW-0.05, 4.5+0.95+0.12, 20.95+0.75])
        # revision 8.1 (R81-5, V5-08): it rises to the window's south half (y 4.25, was 4.95), so the truck south can't carry
        # its right edge past title-safe (1,824 px) before it has shrunk onto the phone
        home = np.array([XW+0.1, 3.80, 22.35])
        k = grow
        c = ph+(home-ph)*k
        lh = LH22*0.4**(1.0-k)
        al_ = rmp(k, 0.0, 0.4)
        if back > 0.0:          # (session 2: it is absorbed in place over 0.4 s, shrinking to 0.6 (at most 1.21 x per drawing),
            c = home+(ph-home)*0.2*back          # toward the phone only a fifth of the way; shrinking onto the phone carried
            lh = LH22*0.6**back                  # it into the frame's edge as the truck south began)
            al_ = 1.0-back
        lines = ('Bus 12', 'at 7:40.')
        for i, ln in enumerate(lines):
            z = c[2]+lh*(0.5-i)-0.3*lh
            o = np.array([c[0], c[1], z])
            cv.text(ln, F['lora'], o, U, V, lh, CREAM_LIGHT, depth=float(np.linalg.norm(o-cam.pos))-0.5,
                    measure='son\'s reply (recognition)' if (i == 0 and k >= 0.999 and back <= 0.0) else None, alpha=al_)
    return rooms, poses, warm, {4.5: reply}


def msg_y():
    """the message is laid out so "river" sits right of the opening (north of y +1.5 m), over the shaded
    facade (revision 6, R6-20: 4.99:1 there, never over the lit window head)"""
    f = F['lora']
    W1 = f.width(MSG[0], LH22); wr = f.width('river', LH22)
    return max(0.0, 1.55-W1/2+wr)


def message(cv, cam, t):
    """line 39: her message lifts off the laptop and floats just in front of the open window at window
    scale; it holds until "turn", when "river" lifts out and the rest settles back onto her screen"""
    if not (T_MSG <= t < T_TURN+1.25):
        return
    f = F['lora']
    lh = LH22
    # revision 8.1 (R81-5, V5-05, V5-07): it lifts over 1.0 s growing geometrically from 0.25 (at most 1.23 x per drawing;
    # it grew 2.3 x in one drawing at 2:17.1), fading in over its first 0.25 s; on "turn" the rest settles back onto her
    # screen over the full 0.8 s, shrinking geometrically to 0.3 (at most 1.25 x per drawing; it fell 1.68 x per drawing
    # and 5.5 x in 0.4 s) and absorbed into the screen over the last 40 % of the settle, never collapsing
    _u = rmp(t, T_MSG, T_MSG+1.0)
    lift = 0.5*_u+0.5*_sm(_u)            # (revision 8.2, V6-19: the gentler ease; on screen it grew 1.27 x per drawing)
    # revision 8.2 (R82-6, V6-07): the settle runs 1.2 s on a gentler ease (half linear, half smoothstep: peak rate 1.25 x
    # the mean, was 1.5 x over 0.8 s), so with the camera's pass-back it shrinks within 1.25 x per drawing on screen
    # (over 1.0 s it measured 1.26 x at 2:20.2, the pass-back adding its share)
    ub = rmp(t, T_TURN, T_TURN+1.2)
    back = 0.5*ub+0.5*_sm(ub)
    dev = np.array(LAPTOP[0.0])
    home = np.array([XW+0.3, msg_y(), 22.0])
    c = dev+(home-dev)*lift
    if back > 0:
        c = home+(dev-home)*back
    s_ = 0.25**(1.0-lift)*0.3**back
    al = rmp(t, T_MSG, T_MSG+0.25)*(1.0-rmp(back, 0.6, 1.0))
    W1 = f.width(MSG[0], lh)
    for i, ln in enumerate(MSG):
        z = c[2]+lh*s_*(0.5-i)-0.3*lh*s_
        if i == 0 and t >= T_TURN:
            ln = 'Meet me by the'
            o = np.array([c[0], c[1]-W1*s_/2, z])
            cv.text(ln, f, o, U, V, lh*s_, CREAM_LIGHT, align='left', depth=float(np.linalg.norm(o-cam.pos))-0.5, alpha=al)
            continue
        o = np.array([c[0], c[1], z])
        cv.text(ln, f, o, U, V, lh*s_, CREAM_LIGHT, depth=float(np.linalg.norm(o-cam.pos))-0.5,
                measure='message' if (i == 0 and lift >= 0.999 and back < 1e-3) else None, alpha=al)


def river_word(cv, cam, t):
    """line 40: on "turn" the single word "river" lifts out of the line and rises (word law / 45),
    the camera rising with it; it never reaches the cloud, never splits, no numbers appear"""
    if t < T_TURN:
        return None
    f = F['lora']
    W1 = f.width(MSG[0], LH22); wr = f.width('river', LH22)
    y0 = msg_y()+W1/2-wr/2                 # where "river" sat in the first line
    z0 = 22.0+LH22*0.5-0.3*LH22+LH22*0.28
    h = campath.river_word_h(t)
    s = sig(rmp(t, T_TURN, T_TURN+0.8))
    lh = h/LAW
    sy = sig(rmp(t, T_TURN+0.4, T_TURN+2.4))          # it drifts toward the frame centre only once it is above the roof
    o = np.array([XW+0.3, y0*(1-sy), h+(z0-22.0)*(1-s)])
    cv.text('river', f, o, U, V, lh, CREAM_LIGHT, valign='center', depth=float(np.linalg.norm(o-cam.pos))-0.5,
            measure='river')
    return river_box(cam, t)


def river_box(cam, t, with_em=False):
    """revision 7 (R7-17): "river"'s screen box plus one em on screen (its clear zone: no thread, bead or rising word
    inside it, culled, from "turn" to the fade)"""
    if t < T_TURN:
        return None
    f = F['lora']
    W1 = f.width(MSG[0], LH22); wr = f.width('river', LH22)
    y0 = msg_y()+W1/2-wr/2
    z0 = 22.0+LH22*0.5-0.3*LH22+LH22*0.28
    h = campath.river_word_h(t)
    s = sig(rmp(t, T_TURN, T_TURN+0.8))
    lh = h/LAW
    sy = sig(rmp(t, T_TURN+0.4, T_TURN+2.4))
    o = np.array([XW+0.3, y0*(1-sy), h+(z0-22.0)*(1-s)])
    w = f.width('river', lh)
    a = cam.px(o-np.array([0, w/2, lh*0.55])); c = cam.px(o+np.array([0, w/2, lh*0.55]))
    if a[2] <= 0.5 or c[2] <= 0.5:
        return None
    em = lh/1.28*cam.fpx/float(np.linalg.norm(o-cam.pos))
    bx = (min(a[0], c[0])-em, min(a[1], c[1])-em, max(a[0], c[0])+em, max(a[1], c[1])+em)
    return (bx, em) if with_em else bx


# ================================================================== the office (C10 end - C12)
def board_stage(t):
    """the board in time (revision 6, R6-14): line 31's motif drawn first (1:42.50-1:43.40), the stacks drawn
    round it from "a new architecture" (1:43.95-1:44.80), every fan glinting on "around attention" (1:44.79)"""
    return dict(trans=True, next=True, callout=rmp(t, 105.2, 105.9),
                erase_t=t,                     # revision 8.1 (R81-6): the eraser's one path, St.ERASE (1:41.25-1:43.15)
                motif=rmp(t, 102.50, 103.40),
                diagram=rmp(t, 103.95, 104.80),
                cup1=rmp(t, 99.13, 99.6),
                glint=sig(rmp(t, 104.79, 105.09))*(1.0-sig(rmp(t, 105.9, 106.4))),   # animatic v5: eased, no switch
                arcs=[rmp(t, 107.9+0.325*k, 108.5+0.325*k) for k in range(5)],
                cup2=rmp(t, 109.82, 110.1),
                alive=rmp(t, 112.30, 113.3))


def office(cv, cam, t):
    Wd.sky(cv, cam)
    St.office_interior(cv, cam, board=St.board_drawings(board_stage(t)), paper=True)
    if t < 92.5:
        p = np.array([-700.9, 80.0, 7.75])        # the trail's end: a faint honey warmth on the page edge nearest the window
    sill_glow(cv, cam, t)
    stream(cv, cam, t)


def window_close(cv, cam, t):
    yc = 80.0 if t < 100 else 83.0
    Wd.sky(cv, cam)
    St.window_2017_close(cv, cam, yc=yc, stage=board_stage(t), warm=0.5+0.5*rmp(t, 112.3, 113.3))
    trail(cv, cam, t)
    sill_glow(cv, cam, t)
    stream(cv, cam, t)
    honey_rising(cv, cam, t)


# ================================================================== the outdoor world
def block_near(cam):
    return math.hypot(cam.pos[0]-XW, cam.pos[1]-4.5) < 700 and cam.pos[2] < 800


def outdoor(cv, cam, t, notes=True):
    z = cam.pos[2]
    brk = break_at(t)
    top = deck_top(t)
    clr = deck_cleared(t)
    if z > 6000 and not (72.0 <= t < 81.5):
        # (revision 7: between 1:12 and 1:21.5 the city and the deck are drawn at every height, so the switch at 6 km
        # can't pop the city in or out of view under the glow)
        above_deck(cv, cam, t, top)
        return
    tight = 43.4 <= t < 52.6          # C5: her block's top floor fills the frame
    kc = city_k(cam, t)
    if not (z > 1400 and 67.0 <= t < 90):
        Wd.sky(cv, cam)
    if not tight:
        lc = mix_hex(P['land_far'], '#3D3833', alt_k(cam)) if (z > 4000 and 72.0 <= t < 81.5) else None
        # (revision 8.1, session 2: the haze distance and the city's draw distance blend with the height over 1.7-2.3 km;
        # they switched at 2 km, a whole-frame step of 58-67 % of pixels at 1:21.9 once the valley no longer hid the city)
        hz_ = 6000.0+9000.0*rmp(z, 1700.0, 2300.0)
        faded(cv, kc, Wd.ground, cv, cam, haze_D=hz_, hills=(z < 1400), land_col=lc, sea=(lc is None))
    old_near = math.hypot(cam.pos[0]+700, cam.pos[1]-80) < 3000 and t > 80
    bnear = block_near(cam) and (t < 62 or t > 127)
    skip = (lambda bl: bl.i == -1 or bl.i == -3) if (bnear or old_near) else None
    tint = Wd.window_tint(t) if 60.9 <= t < 67.5 else (old_town_tint(t) if 79.0 <= t < 85.2 else None)
    if not tight:
        faded(cv, kc, Wd.draw_city, cv, cam, maxd=9000.0+5000.0*rmp(z, 1700.0, 2300.0), windows=True, warm=warm_state(t), skip=skip,
              haze_D=6000.0+9000.0*rmp(z, 1700.0, 2300.0), tint=tint)
        faded(cv, kc, Wd.draw_station, cv, cam, t)
        if 60.5 <= t < 70.0:
            faded(cv, kc, Wd.draw_grid, cv, cam, t, pulses=(Wd.T_ELECTRON <= t < Wd.T_TOKEN+0.3))
        elif 80.0 <= t < 85.2 and z < 2600:
            # (revision 8.1, R81-9, V5-11: they fade over 1:24.6-1:25.2 as the rewind thins the town to 2017; they vanished
            # in one drawing at 1:25.2)
            faded(cv, kc*(1.0-_sm(rmp(t, 84.6, 85.2))), Wd.draw_grid, cv, cam, 999.0, pulses=False)
    if deck_present(t) and not (TIDE[0] <= t < 79.36):     # (from the tide to "cognitive" the honey layer is gone)
        if T_SEED600 <= t < T_FILM_COAST:
            if z > 603:
                film_from_above(cv, cam, t)
            else:
                film_from_below(cv, cam, t)
        else:
            if 79.36 <= t < 83.6 and z > 600:
                # revision 8 (R8-8): the returning deck builds in place out of the lights; its valley's walls rise with it
                # from the base, opaque shaded cloud (no seams, no mesh), never rising above the surrounding cloud
                gr = honey_cover(t)/0.6
                if gr > 0.01:
                    # the walls condense in place at their full height (alpha), opaque once formed
                    Wd.break_walls(cv, cam, top, brk, alpha=gr, valley=True, puff_k=1.0-_sm(rmp(t, 83.1, 83.6)))   # (8.1: the puffs fade before the handover to draw_deck at 1:23.6)
            else:
                fyl = None
                if T_FILM_COAST <= t < SWELL2[1]:         # revision 8: the face only where the film has reached the coast
                    r_ = film_r(t)
                    hw_ = math.sqrt(max(r_*r_-(Wd.FACE-FILM_XC)**2, 0.0))
                    fyl = (FILM_YC-hw_, FILM_YC+hw_)
                Wd.draw_deck(cv, cam, top=top, brk=brk, cleared=clr, glint=(film_glint(cam, t)),
                             top_fill=(z <= 1400 or t >= 90) and fyl is None, face_ylim=fyl,
                             valley=(79.36 <= t < T_CLEAR))     # animatic v5 (G9 1:23.6): the valley keeps its walls' colour
                if fyl is not None and z > top:
                    film_from_above(cv, cam, t, z=top)            # revision 8.2 (R82-1): puffs, never a lens
    if z > 1400 and t < 90:
        above_deck(cv, cam, t, top)
    strip(cv, cam, t)
    sheets(cv, cam, t)
    if t < 10.0:
        hero_line(cv, cam, t)
        word_pockets(cv, cam, t)
        hb = hero_box(cam, t, with_em=True)
        if hb:
            clear_zone_dark(cv, cam, *hb)
    if t >= T_TURN:
        rb = river_box(cam, t, with_em=True)
        if rb:
            clear_zone_dark(cv, cam, *rb)
    dens, back = words_state(t)
    if dens > 0 and not tight:
        region = (lambda x, y: not (1500 < x < 1800 and abs(y) < 200)) if t > 139 else None
        if T_SEED600 <= t < SWELL2[1]:
            region = (lambda x, y: in_film(x, y, t, 150.0))          # words rise only into the film overhead
        tw = T_POWER_END-0.5*(t-T_POWER_END) if back else t          # the rewind plays at half speed
        # (revision 8.1, session 2: from "turn" the rising words behind "river" go out of focus with the rain, to the
        # beads' 25 %; their points set the ring round "river" at 2:21.1, 4.39:1)
        kw_ = kc*(closing_rain(t)[1] if (t >= T_TURN-0.4 and not RAIN_CULL) else 1.0)
        faded(cv, kw_, Wd.draw_rising_words, cv, cam, density=dens, maxd=5000, t=tw, back=back, region=region,
              clear=(hero_box(cam, t) if t < 10 else river_box(cam, t)))
    avoid = None
    if bnear:
        if t < 62:
            ex, poses, warm = room_extras(t)
            St.opening_block(cv, cam, warm=warm, poses=poses, extras=ex)
            if 43.0 <= t < 54.5:
                room_overlays(cv, cam, t)
        else:
            rooms, poses, warm, ex = act4_rooms(t)
            St.opening_block(cv, cam, rooms=rooms, warm=warm, poses=poses, extras=ex)
            message(cv, cam, t)
            avoid = river_word(cv, cam, t)
            if not RAIN_CULL:
                avoid = None
    if old_near:
        St.office_exterior(cv, cam, windows_warm=0.5+0.5*rmp(t, 112.3, 113.3), board=St.board_drawings(board_stage(t)))
    st = rain_state(t)
    if st and not tight:
        sel, age, every, bright, bk, keep = st
        stats = {}
        tr = T_POWER_END+0.5*(t-T_POWER_END) if bk else t            # the rewind plays the rain at half speed
        front = None
        # revision 8 (R8-8): from the tide until the cloud has formed again there is no rain (no cloud to rain from)
        ra = kc*(min(1.0, honey_cover(t)/0.6) if TIDE[0] <= t < T_POWER_END else 1.0)
        thin, dof = 1.0, (1.0, 1.0)
        if t >= T_TURN-0.4 and not RAIN_CULL:
            tk, bk_, thin = closing_rain(t)
            dof = (tk, bk_)
        faded(cv, ra, Wd.draw_rain, cv, cam, sel, t=tr, maxd=7000, age=age, every=every, brk=brk, stats=stats, avoid=avoid,
              bright=bright, back=bk, keep=keep, spacing=(22.0 if z > 150 else 16.0), front=front, thin=thin, dof=dof)
        if notes:
            cv.notes.append(f"rain threads drawn: {stats.get('threads', 0)} (brightness {bright:.2f})")
    ring_wave(cv, cam, t)
    answer_blocks(cv, cam, t)
    trail(cv, cam, t)
    sill_glow(cv, cam, t)
    stream(cv, cam, t)
    honey_rising(cv, cam, t)
    draw_seed(cv, cam, t)
    first_drop(cv, cam, t)


def old_town_tint(t):
    """line 25's end (revision 6, R6-7): under the far wall the old town is electric-lit (pale blue-white
    windows), and honey windows bloom among them as the rain lands; through the rewind they cool back"""
    elec = mix_hex(P['win_lit'], P['electric'], 0.55)

    def f(b):
        if b.kind != 'old':
            return None
        tw = 81.8+1.6*Wd.hsh(b.i, b.j, 231)
        k = rmp(t, tw, tw+0.5)
        if t >= T_POWER_END:
            k *= 1.0-rmp(t, T_POWER_END+0.8*Wd.hsh(b.i, b.j, 232), T_POWER_END+0.8*Wd.hsh(b.i, b.j, 232)+0.5)
        return mix_hex(elec, P['win_warm'], k)
    return f


def word_pockets(cv, cam, t):
    """revision 6 (R6-22): glow pockets in the underside brighten where the rising words enter the base
    (0:04.5-0:09.5)"""
    if not (4.5 <= t < 9.5) or cam.pos[2] >= 600:
        return
    k = rmp(t, 4.5, 5.5)*(1-rmp(t, 9.0, 9.5))
    for (x, y, i, j) in Wd.LANES:
        if Wd.hsh(i, j, 60) > 0.5:
            continue
        p = np.array([x, y, 600.0])
        cc = cam.to_cam(p)
        if cc[2] < 50 or cc[2] > 6000 or abs(cc[0]/cc[2]*cam.fpx) > 1100 or abs(cc[1]/cc[2]*cam.fpx) > 650:
            continue
        ph = 0.5+0.5*math.sin(2.2*t+6.28*Wd.hsh(i, j, 233))
        # (revision 8.1, session 2: half as strong (1.2-2.8 -> 0.7-1.4): with no clear zone a pulsing pocket behind "me?"
        # lifted the ring to 4.08:1 at 0:06.3-0:06.4)
        # (revision 8.2, R82-4: a quarter of revision 8's strength, 0.35-0.7; at half the ring round the hero line on the
        # encoded film was 4.36-4.41:1 at 0:06.3-0:06.4)
        Wd.deck_pocket(cv, cam, x, y, 38.0+30*Wd.hsh(i, j, 234), strength=k*(0.35+0.35*ph))


def film_glint(cam, t):
    """line 5: a warm-white glint runs along the 2024 film while it stands alone (13.55-14.21)"""
    if not (T_FILM <= t < T_GREW+0.1):
        return None
    yl, yr = _face_span(cam, 1.0)
    return yl+(yr-yl)*rmp(t, T_FILM, T_GREW)


def world_at(cv, cam, t):
    """the whole world at film time t, as the plan sets it"""
    _ALTK['t'] = t
    x, y, z = cam.pos
    in_office = x < -700.3 and 78.5 < y < 84.5 and z < 10.5
    near_window = -700.3 <= x < -695.5 and 78.5 < y < 84.5 and z < 13.0
    if in_office:
        office(cv, cam, t)
    elif near_window:
        window_close(cv, cam, t)
    else:
        outdoor(cv, cam, t)
