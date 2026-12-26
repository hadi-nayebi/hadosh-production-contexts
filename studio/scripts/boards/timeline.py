"""The film as one world in time (shot plan revision 5).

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
import r5_act1 as A1            # noqa: E402

LAW = 45.0                      # word line height = height / 45 (revision 5)
U, V = np.array([0, 1.0, 0]), np.array([0, 0, 1.0])
XW = Wd.XW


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


# ================================================================== the deck in time
T_SHRINK, T_FILM, T_GREW, T_SWELL_END = 12.65, 13.55, 14.21, 16.71
T_POWER_END, T_FILM_BACK, T_CLEAR = 83.61, 84.61, 85.0
T_SEED600, T_FILM_COAST, SWELL2 = 122.83, 125.2, (125.3, 127.6)
FILM = 602.4


def deck_top(t):
    if t < T_SHRINK:
        return 1400.0
    if t < T_FILM:
        return FILM+797.6*(1-sig((t-T_SHRINK)/(T_FILM-T_SHRINK)))
    if t < T_GREW:
        return FILM
    if t < T_SWELL_END:
        return FILM+797.6*sig((t-T_GREW)/(T_SWELL_END-T_GREW))
    if t < T_POWER_END:
        return 1400.0
    if t < T_FILM_BACK:          # Act 2 plays backward: line 5's swell in reverse (1.0 s)
        return FILM+797.6*(1-S5(t-T_POWER_END))
    if t < SWELL2[0]:
        return FILM
    if t < SWELL2[1]:            # Act 4: the swell, line 5's curve, seen side-on
        return FILM+797.6*sig((t-SWELL2[0])/(SWELL2[1]-SWELL2[0]))
    return 1400.0


def deck_present(t):
    return not (T_CLEAR <= t < T_SEED600)


def film_edge(t):
    """Act 4: the newborn cloud spreads east as a film from the 2017 window to the cliff line"""
    return -700.0+(Wd.FACE+700.0)*sig((t-T_SEED600)/(T_FILM_COAST-T_SEED600))


def deck_cleared(t):
    if T_FILM_BACK <= t < T_CLEAR:
        r = 60000.0*((t-T_FILM_BACK)/(T_CLEAR-T_FILM_BACK))**2
        return lambda x, y: abs(y-80.0) < r and not (abs(x-THREAD_A[0]) < 160 and abs(y-THREAD_A[1]) < 160)
    if T_SEED600 <= t < T_FILM_COAST:
        e = film_edge(t)
        return lambda x, y: x > e
    return None


def break_at(t):
    return Wd.BREAK_POLY if 47.0 <= t < T_CLEAR else None


# ================================================================== Act 1: the strip (R5-8)
FS = '/usr/share/fonts/truetype/freefont/'
ZH = '/usr/share/fonts/truetype/wqy/wqy-zenhei.ttc'
SNIP = [('2 cups flour, 1 tsp salt', FS+'FreeSans.ttf'),
        ('\u0627\u0644\u0639\u0644\u0645 \u0646\u0648\u0631', FS+'FreeSerif.ttf'),
        ('\u5b66\u800c\u65f6\u4e60\u4e4b', ZH),
        ('\u0938\u0924\u094d\u092f\u092e\u0947\u0935 \u091c\u092f\u0924\u0947', FS+'FreeSerif.ttf'),
        ('\u0412\u043e\u0439\u043d\u0430 \u0438 \u043c\u0438\u0440', FS+'FreeSerif.ttf'),
        ('\u0393\u03bd\u1ff6\u03b8\u03b9 \u03c3\u03b5\u03b1\u03c5\u03c4\u03cc\u03bd', FS+'FreeSerif.ttf'),
        ('Call me Ishmael.', FS+'FreeSerifItalic.ttf'),
        ('The Nile is a major river in Africa.', FS+'FreeSerif.ttf'),
        ('CITY COUNCIL APPROVES NEW BRIDGE', FS+'FreeSansBold.ttf'),
        ('Has anyone fixed this error?', FS+'FreeSans.ttf'),
        ('for i in range(10):', FS+'FreeMono.ttf')]
EM_STRIP, ROW, GAP_EM = 58.0, 75.0, 1.5
_SF = {}


def _sf(path):
    if path not in _SF:
        _SF[path] = ShapedFont(path)
    return _SF[path]


def _strip_layout():
    """(start y, end y, snippet index) for one repeat; the frame centre (y 0) falls on the short
    snippets in other scripts, so the wide shows Arabic, Chinese, Devanagari, Cyrillic and Greek
    whole, with the recipe and the novel cut by the frame edges"""
    pos, y = [], 0.0
    for i, (s, p) in enumerate(SNIP):
        w = _sf(p).width_em(s)*EM_STRIP
        pos.append((y, y+w, i))
        y += w+GAP_EM*EM_STRIP
    rep = y
    mid = (pos[1][0]+pos[5][1])/2
    return [(a-mid, b-mid, i) for (a, b, i) in pos], rep


STRIP, REPEAT = _strip_layout()


def rows_total(t):
    """the strip and its copies, in rows of the strip (1 = the strip itself, 10.67 at rest)"""
    if t < A1.T_AGAIN:
        return 1.0
    dt = min(t-A1.T_AGAIN, A1.T_FULL-A1.T_AGAIN)
    return 1.0+9.67*float(A1.front(dt))/A1.ROWS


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
    base_off = 18.5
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
    strip_row(cv, cam, 600.0, (0.0, hfill), ya, yb, tclip=(-1e9, hfill) if f < 0.999 else None, depth=d,
              measure='strip (recognition)')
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
        cv.line([(x+1.6, ya, 675.0), (x+1.6, min(head, yb), 675.0)], P['honey_deep'], w=4.0, depth=d+197.9, layer=5)
        if t < 26.4:
            for k, (L, a, w) in enumerate(((420, 0.25, 26), (180, 0.55, 14), (60, 1.0, 7))):
                cv.line([(x+2, head-L, 675.5), (x+2, head, 675.5)], P['warm_white'], w=w, alpha=a, depth=d+197-k*0.01, layer=5, soft=0.6)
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


def sheets(cv, cam, t):
    """lines 6-7: words drift up out of the waterfront towns and turn into small sheets of paper-light as
    they rise, streaming to the cliff's foot where the strip builds (17.38-24.3)"""
    if not (16.9 <= t < 24.5) or cam.pos[0] <= Wd.FACE:
        return
    ya, yb = _face_span(cam, 1.1)
    ztop = 600+ROW*strip_fill(t)
    n = 0
    for k in range(700):
        r = 16.9+k*0.0105
        a = t-r
        if not (0 <= a < 2.2) or r > 23.6:
            continue
        y = ya+(yb-ya)*Wd.hsh(k, 211)
        x0 = 1640+190*Wd.hsh(k, 212)
        u = sig(a/2.2)
        z = 25+(ztop-25)*u
        x = x0+(Wd.FACE+6-x0)*u
        p = np.array([x, y, z])
        dd = float(np.linalg.norm(p-cam.pos))
        if z < 160:
            Wd.word_texture(cv, cam, p, z/LAW, z/LAW*cam.fpx/dd, dd, seed=k)
        else:
            s_ = 6+5*Wd.hsh(k, 215)
            tl = 0.25*(Wd.hsh(k, 216)-0.5)
            al = 0.9*(1-rmp(a, 1.9, 2.2))
            cv.poly([p+np.array([0, -s_/2, -s_*(0.35+tl)]), p+np.array([0, s_/2, -s_*(0.35-tl)]),
                     p+np.array([0, s_/2, s_*(0.35+tl)]), p+np.array([0, -s_/2, s_*(0.35-tl)])],
                    fill=P['cream'], alpha=al, depth=dd, layer=5)
        n += 1


# ================================================================== Act 1: the hero line (R5-3, R5-4)
HERO = 'hamburger near me?'
T_ENTER = 0.75                  # she presses Enter (plan 0.9; moved so the line is out by K1 at 1.0)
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
        if t < 1.1:                                    # lifting off the laptop into the opening
            lift = sig((t-T_ENTER)/0.25)
            src = np.array([XW-1.5, 0.45, 20.95])
            o = src+(np.array([x0, 0.0, 0.0])-src)*lift
            o[2] = 0.0
        s_ = 0.15+0.85*lift
        for (txt, a, z, m) in (('hamburger', a1, z1, 'hero line'), ('near me?', a2, z2, None)):
            zz = (20.95+(z-20.95)*lift) if t < 1.1 else z
            yy = o[1]+a*s_
            cv.text(txt, f, np.array([o[0], yy, zz]), U, V, lh*s_, P['cream'], valign='center', align='left',
                    depth=float(np.linalg.norm(np.array([o[0], yy, zz])-cam.pos))-0.5, measure=m if lift >= 0.999 else None)
        return
    if t < T_WORD:
        o = np.array([x0, 0.0, min(h, 600.0-0.55*h/LAW)])     # it eases to rest against the base, never into it
        cv.text(HERO, f, o, U, V, lh, P['cream'], valign='center', measure='hero line')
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
    for i, (s, a, b) in enumerate(TOKS):
        start = xs[a]+sum(adv[a:b])/2                  # each bead forms where its glyphs stood
        t0 = T_WORD if i >= 3 else T_PIECE
        if t < t0:
            continue
        m = sig((t-t0)/0.6)                             # ...and the gaps open over 0.6 s
        c = start+(slot[i]-start)*m
        # hang 1.2 s touching the base, then sink into it over 0.6 s
        sink = sig((t-t0-1.2)/0.6)
        if sink >= 0.999:
            continue
        z = zc+dia*1.02*sink
        Wd.draw_capsule(cv, cam, np.array([xr, c, z]), U, V, s, f, lh, dia,
                        measure=('beads (em)' if (i == 3 and sink == 0) else None))
    if t < T_PIECE:
        # "hamburger" still one word at rest, in place (eased left as near, me, ? open their gaps)
        sh = (min(slot[3]-lens[3]/2-gap, xs[0]+sum(adv[0:9]))-(xs[0]+sum(adv[0:9])))*sig((t-T_WORD)/0.6)
        o = np.array([xr, xs[0]+min(sh, 0.0), zc-lh*0.28])
        cv.text('hamburger', f, o, U, V, lh, P['cream'], align='left', measure='hamburger at rest')


# ================================================================== Act 2: her block's rooms (R5-10, R5-11)
LH22 = 22.0/LAW                  # word size at the windows: line height 0.489 m (em 68 px at 13.5 m, 45 mm)
LAPTOP = {0.0: (XW-1.55, 0.45, 20.95), 4.5: (XW-1.5, 4.7, 21.2), 9.0: (XW-1.56, 8.7, 21.15), 13.5: (XW-1.56, 14.05, 20.9)}
# per room: (beads leave the skylight / gather, form start, read start, read end, shrink end, lines, token count)
ANSWERS = [(0.0, 43.90, 43.90, 44.20, 45.70, 46.20, ('Quay Diner', '400 m'), 5, 'her answer'),
           (4.5, 46.70, 46.70, 47.00, 48.20, 48.70, ('Running late.',), 3, 'room 2 answer'),
           (9.0, 48.15, 48.15, 48.45, 49.95, 50.40, ('12-month lease', "60 days' notice"), 9, 'room 3 summary'),
           (13.5, 51.95, 51.95, 52.25, 53.45, 53.90, ('I arrive', 'on Tuesday.'), 6, 'room 4 English')]


def window_text(cv, cam, lines, yc, col, scale=1.0, centre=None, font=None, lh=None, measure=None):
    font = font or F['lora']
    lh = (lh or LH22)*scale
    c = np.array([XW+0.12, yc, 22.0]) if centre is None else np.asarray(centre, float)
    n = len(lines)
    for i, ln in enumerate(lines):
        z = c[2]+(n-1)/2*lh-i*lh-0.3*lh
        o = np.array([c[0], c[1], z])
        cv.text(ln, font, o, U, V, lh, col, depth=float(np.linalg.norm(o-cam.pos))-0.6, measure=measure if i == 0 else None)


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
    if t < tf:
        return
    form = rmp(t, tf, tf+0.3)
    col = mix_hex(P['honey'], P['cream'], form)
    if t <= te:
        window_text(cv, cam, lines, yc, col, scale=0.6+0.4*sig(form), measure=(name if tr <= t <= te else None))
        return
    u = sig((t-te)/(ts-te))
    dev = np.array(LAPTOP.get(yc, (XW-1.5, yc, 21.0)))
    c = np.array([XW+0.12, yc, 22.0])+(dev-np.array([XW+0.12, yc, 22.0]))*u
    window_text(cv, cam, lines, yc, P['cream'], scale=1.0-0.85*u, centre=c)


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
    poses[13.5] = 'card' if 49.4 <= t < 51.0 else ('nod' if t >= 52.3 else 'type')
    poses[4.5] = 'phone' if 44.6 <= t < 46.2 else 'type'
    return ex, poses, warm


def room_overlays(cv, cam, t):
    """things that leave or reach the windows in lines 14-18 (drawn after the block)"""
    for spec in ANSWERS:
        answer(cv, cam, t, spec)
    # room 2: her voice leaves as three sound-rings rising out of the window and up (44.9-45.5)
    if 44.9 <= t < 45.6:
        u = sig((t-44.9)/0.6)
        rings(cv, cam, (XW+0.15, 4.5, 22.3+4.0*u), r0=0.28+0.25*u, alpha=1.0-0.4*u)
    # room 3: the long lease lifts off as a tall fan of a dozen pages (46.35-46.95)
    if 46.2 <= t < 47.05:
        for k in range(12):
            u = sig(rmp(t, 46.35+0.02*k, 46.85+0.02*k))
            if u <= 0:
                continue
            c = np.array([XW+0.15+0.02*k, 9.0-0.5+0.09*k, 21.4+0.12*k+4.2*u])
            ww, hh = 0.55, 0.75
            d = float(np.linalg.norm(c-cam.pos))-0.6-0.001*k
            cv.poly([c+np.array([0, -ww/2, -hh/2]), c+np.array([0, ww/2, -hh/2]), c+np.array([0, ww/2, hh/2]), c+np.array([0, -ww/2, hh/2])],
                    fill=P['cream'], line='#B9AE98', w=1.5, depth=d)
            for r in range(6):
                zz = c[2]+hh/2-0.12-r*0.1
                cv.line([(c[0]+0.01, c[1]-0.2, zz), (c[0]+0.01, c[1]+0.2-0.12*Wd.hsh(k, r, 8), zz)], '#B9AE98', w=1.5, depth=d-1e-4)
    # room 4: the Spanish lifts off the postcard into the opening (recognition), holds, rises out
    if 49.95 <= t < 50.8:
        grow = sig(rmp(t, 49.95, 50.15)); out = sig(rmp(t, 50.45, 50.75))
        lh = 0.3656*F['hand'].line_em
        c = np.array([XW+0.12, 13.5, 22.0+3.5*out])
        src = np.array([XW-1.1, 13.9, 21.0])
        c = src+(c-src)*grow if grow < 1 else c
        window_text(cv, cam, ['Llego el martes.'], 13.5, P['cream'], scale=0.25+0.75*grow, centre=c, font=F['hand'], lh=lh,
                    measure='Spanish (recognition)' if grow >= 0.999 and out < 1e-3 else None)
    # line 18: in room 3 a new input lifts off the monitor (texture); new threads onto the roof
    if 52.4 <= t < 53.4:
        u = sig(rmp(t, 52.4, 53.2))
        c = np.array([XW+0.1, 9.2, 21.6+3.5*u])
        d = float(np.linalg.norm(c-cam.pos))-0.6
        cv.poly([c+np.array([0, -0.25, -0.33]), c+np.array([0, 0.25, -0.33]), c+np.array([0, 0.25, 0.33]), c+np.array([0, -0.25, 0.33])],
                fill=P['cream'], alpha=0.9, depth=d)
    if t >= 52.34:
        for yk in (9.0, 13.5, 4.5):
            Wd.thread(cv, cam, XW-2.5, yk, 600.0, Wd.BLOCK['roof']+0.3, nseg=14)
            Wd.shaft_beads(cv, cam, XW-2.5, yk, Wd.BLOCK['roof']+0.3, t+yk*0.1, fade=False, dia=0.3)


# ================================================================== the rain, the warmth and the flows in time
T_RAIN, T_LAND = 39.87, 41.07


def first_rain_roof(b):
    return b.i == -1 or (b.kind == 'new' and Wd.hsh(b.i, b.j, 13) < 0.45)


def ring_time(b):
    """line 19: the wave of sound-rings over the district, then the threads onto the same roofs"""
    return 53.9+1.6*Wd.hsh(b.i, b.j, 191)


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
        return (lambda b: first_rain_roof(b) or (wave_roof(b) and t >= ring_time(b)+0.7)), 99, 1, 1.0, False, None
    if t < T_POWER_END:
        bright = 1.0-0.65*rmp(t, 60.9, 61.5)+0.65*rmp(t, 64.5, 65.1)
        return all_roofs, 99, 1, bright, False, None
    if t < 85.0:
        # the rewind: beads climb back up their threads and the threads go out from the frame's edges inward
        u = rmp(t, T_POWER_END, 85.0)
        keep = (lambda sx, sy, x, y: max(abs(sx-960)/960, abs(sy-540)/540) < 1.25*(1-u)+0.02)
        return all_roofs, 99, 1, 1.0, True, keep
    if t < T_SEED600:
        return None                  # until the cloud reaches 600 m only its first drop falls (first_drop)
    if t < SWELL2[0]:
        # sparse showers from the film onto a few old-town roofs, then more, only under the film
        f = 0.015+0.2*rmp(t, T_SEED600, 125.2)**2
        e = film_edge(t)
        return (lambda b: (b.i == -3 or Wd.hsh(b.i, b.j, 13) < f) and b.c[0] < e), 99, 2, 1.0, False, None
    if t < SWELL2[1]:
        f = 0.36+0.64*sig((t-SWELL2[0])/(SWELL2[1]-SWELL2[0]))
        return (lambda b: Wd.hsh(b.i, b.j, 13) < f), 99, 1, 1.0, False, None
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


def ring_wave(cv, cam, t, maxd=3000):
    """line 19: sound-rings rise from windows across the district, just before their threads land"""
    if not (53.6 <= t < 56.6):
        return
    for b in Wd.CITY:
        if not wave_roof(b):
            continue
        tr = ring_time(b)
        a = t-tr
        if not (0 <= a < 0.9):
            continue
        c = np.array([b.x1+0.5, (b.y0+b.y1)/2, b.h*0.7])
        d = float(np.linalg.norm(c-cam.pos))
        if d > maxd or cam.to_cam(c)[2] < 5:
            continue
        u = a/0.9
        rings(cv, cam, c+np.array([0, 0, 6*u]), r0=1.2+1.4*u, alpha=1-u, w=3.0)


T_ANSWERED = 57.635


def answer_blocks(cv, cam, t, maxd=4500):
    """line 20: small cream answer-blocks light in windows across the city in one instant"""
    if not (T_ANSWERED <= t < 60.2):
        return
    a = 1.0-rmp(t, 59.4, 60.2)
    for b in Wd.CITY:
        if b.kind not in ('new', 'mid', 'old') or Wd.hsh(b.i, b.j, 201) > 0.45:
            continue
        c = np.array([b.x1+0.4, b.y0+(b.y1-b.y0)*(0.25+0.5*Wd.hsh(b.i, b.j, 202)), b.h*(0.45+0.35*Wd.hsh(b.i, b.j, 203))])
        d = float(np.linalg.norm(c-cam.pos))
        cc = cam.to_cam(c)
        if d > maxd or cc[2] < 5 or cam.pos[0] < b.x1:
            continue
        px = 2.2*cam.fpx/cc[2]
        if px < 2.5:
            cv.dot(c, P['cream'], 2.6, depth=d-0.4, alpha=a)
        else:
            cv.poly([c+np.array([0, -1.1, -0.6]), c+np.array([0, 1.1, -0.6]), c+np.array([0, 1.1, 0.6]), c+np.array([0, -1.1, 0.6])],
                    fill=P['cream'], alpha=a, depth=d-0.4)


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
    if t < 120.4:
        return 0.0, False
    if t < 127.6:
        return 0.15+0.15*rmp(t, 120.4, 127.6), False
    return 0.3, False


# ================================================================== region and planet (C8-C10; R5-14, R5-15)
import scenes as Sc            # noqa: E402  (sph, the region's towns, their lights and routes)
from shapely.geometry import Point as SPt, box as SBox, MultiPolygon  # noqa: E402
from shapely.ops import unary_union  # noqa: E402
from shapely.prepared import prep  # noqa: E402

LOCAL_DECK = SBox(Wd.DECK_X[0], Wd.DECK_Y[0], Wd.DECK_X[1], Wd.DECK_Y[1])


def _land():
    ys = np.linspace(-900000, 900000, 400)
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
    return u.intersection(LAND).simplify(800)


COVER_ALL = _cover()


def _deck_region():
    """this coast's deck as seen from above (C8-C10): to the hills and inland, its west edge 25 km inland
    following the inhabited land (organic, never a straight edge)"""
    ys = np.linspace(-60000, 60000, 121)
    west = [(-25000.0+3500*math.sin(y/7300.0)+1800*math.sin(y/2900.0+1.0), y) for y in ys]
    lim = SPoly(west+[(Wd.FACE, 60000.0), (Wd.FACE, -60000.0)])
    core = SBox(-9000.0, -22000.0, Wd.FACE, 22000.0)
    g = COVER_ALL.union(core).intersection(lim).buffer(-800, 8).buffer(800, 8)
    return g.intersection(SBox(-40000, -60000, Wd.FACE, 60000)).simplify(150)


DECK_REGION = _deck_region()
COVER = COVER_ALL.difference(DECK_REGION)
COVER_P = prep(COVER)
DECK_TOP_COL = mix_hex(P['deck_lit'], P['deck_glow'], 0.35)


def cover_alpha(t):
    """the honey layer: today's world until "the industrial revolution" (74.63), fading over 1.2 s"""
    return 1.0-sig(rmp(t, 74.63, 75.83))


def local_alpha(t):
    """this coast's deck: part of the honey layer until 74.63; from "cognitive" (79.36) its honey
    point, seen closer, is the deck again (fully back by 1:21.6, at today's thickness)"""
    if t < 79.36:
        return cover_alpha(t)
    return sig(rmp(t, 79.36, 81.6))


def electric_growth(t):
    """the electric lights: today's until the hush; a dozen early industrial cities from 74.6; spreading
    along coasts, rivers and routes from "multiplied" (75.85-78.35)"""
    if t < 73.6:
        return 1.0
    if t < 75.85:
        return 1.0-rmp(t, 73.6, 74.6)
    return sig(rmp(t, 75.85, 78.35))


def honey_strength(t):
    return 0.8*sig(rmp(t, 79.36, 83.3))


def footprint(cam, alt, grow=1.18):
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
        for piece in pieces:
            if len(pieces) > 1:
                piece = piece.buffer(0.8, 2)          # pieces overlap by a pixel: no seam between them
            cv.spoly(list(piece.exterior.coords)[:-1], fill=col, alpha=alpha, layer=layer, depth=depth)


def _no_holes(pg, depth=0):
    """split a polygon with holes into pieces without (GP mis-fills a large polygon with a hole)"""
    from shapely.geometry import LineString, Polygon
    from shapely.ops import split
    if not pg.interiors or depth > 12:
        return [pg]
    cx = pg.interiors[0].centroid.x
    b = pg.bounds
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
    k = rmp(alt, 4000.0, 20000.0)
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
    land = mix_hex(P['land_far'], '#3D3833', k)
    cv.spoly([(X0, yh), (X1, yh), (X1, 1480), (X0, 1480)], fill=land, layer=0, depth=1e12-0.4)
    return yh


def region_sea(cv, cam):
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


def region_lights(cv, cam, t, electric, honey):
    n = len(Sc.TOWNS)
    order = sorted(range(n), key=lambda i: -Sc.TOWNS[i][2])
    shown = max(12, int(n*electric))
    sel_idx = order[:shown]
    sel = [Sc.TOWNS[i] for i in sel_idx]
    ca = cover_alpha(t)
    for route in Sc._corridors(sel):
        for (x, y) in route[1:-1]:
            p = Sc.sph(x, y, 30)
            c = cam.to_cam(p)
            if c[2] < 500:
                continue
            dim = 0.45 if (ca > 0.5 and COVER_P.contains(SPt(x, y))) else 1.0
            cv.dot(p, P['electric'], 2.0, depth=float(np.linalg.norm(c))-40, layer=5, alpha=0.45*dim)
    for idx, (x, y, rk, kind) in zip(sel_idx, sel):
        if math.hypot(x-cam.pos[0], y-cam.pos[1]) < 2500 and cam.pos[2] < 6000:
            continue                         # this city is drawn as a city when the camera is low
        c = Sc.sph(x, y, 40)
        cc = cam.to_cam(c)
        if cc[2] < 500:
            continue
        d = float(np.linalg.norm(cc))
        rpx = rk*1000*cam.fpx/cc[2]
        under = (ca > 0.5 and COVER_P.contains(SPt(x, y))) or (local_alpha(t) > 0.5 and DECK_REGION.contains(SPt(x, y)))
        dim = 0.4 if under else 1.0
        pts = Sc._town_points(idx, x, y, rk, kind)[:max(3, int(len(Sc._town_points(idx, x, y, rk, kind))*0.45))]
        if under:
            d = -1e6-100+d*1e-6          # seen dimmed through the honey layer
        if rpx > 6:
            # a bright core where the lights are densest
            cv.dot(c, mix_hex(P['electric'], P['warm_white'], 0.5), min(9.0, 2.0+0.12*rpx), depth=d-69, layer=5, alpha=dim)
        if rpx < 3:
            cv.dot(c, P['electric'], 2.5, depth=d-70, layer=5, alpha=dim)
        else:
            step = 1 if rpx > 25 else max(1, len(pts)//max(3, int(rpx*2)))
            for (px_, py_) in pts[::step]:
                cv.dot(Sc.sph(px_, py_, 40), P['electric'], 2.0 if rpx < 40 else 2.6, depth=d-70, layer=5, alpha=dim)
        if honey > 0:
            # warm honey points inside the lit places, smaller than the blue
            hr = max(2.0, min(14.0, 0.35*rpx*honey))
            cv.dot(c, P['honey'], hr*1.8, depth=d-90, layer=5, alpha=0.25)
            cv.dot(c, P['honey'], hr, depth=d-91, layer=5)


def above_deck(cv, cam, t, top):
    """above the deck (C8 from 1:10.05, C9, C10 to its descent): this coast's deck top, the honey layer
    over the inhabited land beyond it, the lights"""
    la = local_alpha(t)
    hi = cam.pos[2] > 6000
    if hi:
        region_sky(cv, cam)
        region_sea(cv, cam)
    ca = cover_alpha(t)
    draw_cover(cv, cam, COVER, DECK_TOP_COL, 0.9*ca, alt=top, depth=-1e6, layer=5)
    if la > 0.01:
        brk = break_at(t)
        g = DECK_REGION.difference(brk) if brk is not None else DECK_REGION
        # this coast's deck top hides everything under it: drawn at the front of layer 5
        draw_cover(cv, cam, g, DECK_TOP_COL, la, alt=top, depth=-1e6, layer=5)
        if cam.pos[2] < 6000:
            Wd.deck_top_surface(cv, cam, top, brk=brk, alpha=la, fill=False)
    region_lights(cv, cam, t, electric_growth(t), honey_strength(t))


# ================================================================== Act 3: the rewind and the trail (R5-16)
THREAD_A = np.array([-690.0, -20.0, 602.4])      # the film's last light, 100 m south of C10's track, above the window
THREAD_B = np.array([-700.0, 80.0, 8.55])        # the south east window


def trail(cv, cam, t):
    """from 1:24.61 the film's last light runs down the one thread left to the 2017 window"""
    if not (T_FILM_BACK <= t < 91.5):
        return
    u = sig(rmp(t, T_FILM_BACK, T_CLEAR+0.1))
    pts = [THREAD_A+(THREAD_B-THREAD_A)*s for s in np.linspace(0, u, 40)]
    cv.line(pts, P['honey'], w=5, depth=1.0, alpha=0.85)
    cv.line(pts, P['warm_white'], w=2, depth=0.9)
    if t < T_CLEAR+0.3:
        Wd.draw_bead(cv, cam, pts[-1], 6.0 if cam.pos[2] > 300 else 1.0, depth=0.8)
        Wd.draw_bead(cv, cam, THREAD_A, 9.0, depth=0.85, alpha=1.0-rmp(t, T_CLEAR, T_CLEAR+0.3))


def sill_glow(cv, cam, t):
    if 85.0 <= t < 92.0:
        p = np.array([-700.02, 80.0, 7.92])
        d = float(np.linalg.norm(p-cam.pos))
        cv.poly([p+np.array([0, 0.45*math.cos(a), 0.12*math.sin(a)+0.1]) for a in np.linspace(0, 2*math.pi, 18)],
                fill=P['honey'], alpha=0.35, depth=d-0.05)


# ================================================================== Act 3: the stream and the newborn cloud
STREAM_TGT = [(-708.29, 79.0+a, 7.0+u) for (a, u) in ((2.37, 0.75), (2.77, 0.95), (2.37, 1.2), (2.77, 1.4), (2.37, 1.45), (2.77, 0.7))]
WIN_S, WIN_N = (-700.0, 80.0, 8.55), (-700.0, 83.0, 8.55)


def _bez(p0, p1, p2, n):
    return [p0*(1-u)**2+2*p1*(1-u)*u+p2*u*u for u in np.linspace(0, 1, n)]


def stream_paths():
    """line 33: from the lit windows of the neighbours on the lane-side facade, along the facade, in through
    the two open east windows (north neighbours into the north window, south into the south), into the
    drawing. The paths never cross."""
    out = []
    for j, wy in enumerate(St.NEIGHBOUR_WINDOWS):
        north = wy > 85
        win = np.array(WIN_N if north else WIN_S)
        k = j % 3
        src = np.array([-699.4, wy, 8.4+0.15*k])
        off = 1.2+0.9*k
        mid = np.array([-700.0+off, (wy+win[1])/2, 8.9+0.5*k])
        outside = _bez(src, mid, win+np.array([0.15, 0, 0.1*(k-1)]), 26)
        tg = np.array(STREAM_TGT[(j*2+1) % len(STREAM_TGT)])
        inside = _bez(win+np.array([-0.3, 0, 0.1*(k-1)]), (win+tg)/2+np.array([0, 0, -0.4+0.15*k]), tg, 22)
        out.append(outside+inside)
    return out


STREAMS = stream_paths()


def stream(cv, cam, t):
    """cream lines of glyph texture streaming along the paths (never capsules)"""
    if not (113.08 <= t < 120.6):
        return
    thin = 1.0-0.7*rmp(t, 117.0, 120.4)
    grow = rmp(t, 113.08, 113.7)
    for i, path in enumerate(STREAMS):
        pts = np.array(path)
        n = max(1, int(10*thin))
        for k in range(n):
            u = ((k+0.5)/n+0.3*Wd.hsh(i, k, 507)/n+0.22*t) % 1.0
            if u > grow*1.0+0.0 and t < 113.7:
                continue
            m = u*(len(pts)-1); a = int(min(m, len(pts)-2)); f = m-a
            p = pts[a]*(1-f)+pts[a+1]*f
            c = cam.to_cam(p)
            if c[2] <= 0.25:
                continue
            d = float(np.linalg.norm(c))
            lh = 0.11
            px = lh*cam.fpx/c[2]
            if px < 1.2:
                continue
            dv = pts[a+1]-pts[a]; dv = dv/max(np.linalg.norm(dv), 1e-6)
            _word_along(cv, cam, p, dv, lh, px, d, seed=i*13+k)


def _word_along(cv, cam, p, dv, lh, px, d, seed=0):
    """a short line of glyph texture laid along a stream's direction"""
    nw = 2+int(2*Wd.hsh(seed, 3, 311))
    xh = lh*0.4
    s0 = -0.5*sum(2.5+2*Wd.hsh(seed, k, 312) for k in range(nw))*xh
    w = max(1.8, min(px*0.35, 10.0))
    for k in range(nw):
        L = (2.5+2*Wd.hsh(seed, k, 312))*xh
        cv.line([p+dv*s0, p+dv*(s0+L)], P['cream'], w=w, depth=d, layer=5, alpha=0.95)
        s0 += L+xh


SEED_X, SEED_Y = -706.0, 82.0


def seed_state(t):
    d = campath.window_distance(t)
    z = min(8.65+0.42*d, 600.0)
    r = min(max(4.0, 0.12*d), 160.0) if d > 0 else 0.0
    return z, r


def honey_rising(cv, cam, t):
    """line 34: on "Today," the drawing's honey light rises through the building and lifts off its roof
    into the newborn cloud above it"""
    if not (116.84 <= t < 122.6):
        return
    z, r = seed_state(t)
    a = rmp(t, 116.84, 117.4)*(1-rmp(t, 121.8, 122.6))
    for k in range(40):
        x0, y0 = -711.5+11*Wd.hsh(k, 401), 71+21*Wd.hsh(k, 402)
        z0 = 11.5
        u = (Wd.hsh(k, 403)+0.45*t) % 1.0
        zz = z0+(max(z-0.3*r, z0+2)-z0)*u
        p = np.array([x0+(SEED_X-x0)*u*u, y0+(SEED_Y-y0)*u*u, zz])
        c = cam.to_cam(p)
        if c[2] <= cam.near:
            continue
        L = 0.06*(z-z0)+0.4
        cv.line([p, p+np.array([0, 0, L])], P['honey'], w=6.0, alpha=a*(0.6+0.4*(1-u)), depth=float(np.linalg.norm(c)), layer=5, soft=0.4)
    # the windows glow with the drawing's light
    for yw in (80.0, 83.0):
        p = np.array([-699.98, yw, 8.55])
        d = float(np.linalg.norm(p-cam.pos))
        cv.poly([p+np.array([0, 0.5*s1, 0.65*s2]) for (s1, s2) in ((-1, -1), (1, -1), (1, 1), (-1, 1))], fill=P['honey'], alpha=0.35*a, depth=d-0.02)


def draw_seed(cv, cam, t):
    """the newborn honey cloud above the 2017 roof (a small, wide, flat-based cumulus); its height above
    the window is 0.42 x the camera's distance; at 600 m (2:02.83) it becomes the film"""
    if not (117.2 <= t < 124.0):
        return
    z, r = seed_state(t)
    if r <= 0:
        return
    grow = rmp(t, 117.2, 118.4)
    fade = 1.0-rmp(t, T_SEED600+0.2, 124.0)
    c = np.array([SEED_X, SEED_Y, z])
    d = float(np.linalg.norm(c-cam.pos))
    rr = r*(0.4+0.6*grow)
    uvec, v = cam.right, np.array([0, 0, 1.0])
    lumps = [(-0.95, 0.28), (-0.55, 0.42), (-0.1, 0.5), (0.35, 0.44), (0.8, 0.33), (1.15, 0.2)]

    def top(xr):
        h = 0.0
        for (cx, q) in lumps:
            w = (xr-cx)/q
            if abs(w) < 1:
                h = max(h, q*0.9*math.sqrt(1-w*w))
        return h
    xs = np.linspace(-1.35, 1.38, 48)
    outline = [c+uvec*(rr*x)+v*(rr*top(x)) for x in xs]+[c+uvec*(rr*1.38)-v*0.02*rr, c-uvec*(rr*1.35)-v*0.02*rr]
    cv.poly(outline, fill=P['deck_glow'], alpha=0.95*fade, depth=d, layer=5)
    upper = [c+uvec*(rr*x)+v*(rr*max(top(x)*0.55, top(x)-0.12)) for x in xs[::-1]]
    cv.poly([c+uvec*(rr*x)+v*(rr*top(x)) for x in xs]+upper, fill=P['deck_mid'], alpha=0.85*fade, depth=d-0.01, layer=5)
    glow = [c+uvec*(0.9*rr*math.cos(q))+v*(0.14*rr*math.sin(q)+0.12*rr) for q in np.linspace(0, 2*math.pi, 24)]
    cv.poly(glow, fill=P['honey'], alpha=0.7*fade, depth=d-0.02, layer=5)


def first_drop(cv, cam, t):
    """on "one ability" (2:02.3) the first bead drops from the cloud onto the 2017 roof (1.2 s)"""
    if not (122.3 <= t < 123.6):
        return
    z, r = seed_state(t)
    zt = z-0.05*r
    Wd.thread(cv, cam, SEED_X, SEED_Y, zt, 11.5, nseg=12)
    u = rmp(t, 122.3, 123.5)
    zb = zt+(11.5-zt)*u*u*(3-2*u)
    Wd.draw_bead(cv, cam, (SEED_X, SEED_Y, zb), Wd.bead_d(zb), fade=True)


def film_from_above(cv, cam, t):
    """2:02.83-2:05.2: the film spreading east under the camera, seen from above: a thin bright honey sheet
    with a bright leading edge"""
    if not (T_SEED600 <= t < SWELL2[0]) or cam.pos[2] <= 603:
        return
    e = film_edge(t)
    g = DECK_REGION.intersection(SBox(-60000.0, -60000.0, e, 60000.0))
    draw_cover(cv, cam, g, P['deck_glow'], 0.38, alt=FILM, depth=-1e6, layer=5)
    ya, yb = cam.pos[1]-20000, cam.pos[1]+20000
    ys = np.linspace(ya, yb, 160)
    d = float(np.linalg.norm(np.array([e, cam.pos[1], FILM])-cam.pos))
    cv.line([(e, y, FILM) for y in ys], P['honey'], w=8.0, alpha=0.5, depth=-1e6-1, layer=5)
    cv.line([(e, y, FILM) for y in ys], P['warm_white'], w=2.5, depth=-1e6-2, layer=5)


# ================================================================== Act 4: her block again, the message, "river"
MSG = ('Meet me by the river', 'at six.')
T_MSG = 136.75                    # she types and the message lifts off the laptop ("And", 136.75)
T_TURN = campath.LIFT             # "river" lifts on "turn" (139.66)


def act4_rooms(t):
    """line 38: the young man's screen writes back (texture) as a thread lands on his roof; the family at
    dinner in room 2, one of them lifting a dish across the table"""
    rooms = {-4.5: 'young_man', 0.0: 'woman', 4.5: 'family', 9.0: 'lease', 13.5: 'oldman'}
    poses = {4.5: 'pass' if (134.9 <= t < 136.6) else 'type', 0.0: 'type'}
    warm = {-4.5: rmp(t, 134.9, 135.4), 0.0: 0.4, 4.5: 0.4, 9.0: 0.3, 13.5: 0.3, 'lower': 0.6}

    def reply(cv, cam, d0):
        if t < 134.9:
            return
        u = rmp(t, 134.9, 135.6)
        x = XW-0.05
        for k in range(5):
            if k/5 > u:
                break
            zz = 22.6-k*0.17
            L = 1.3*(0.55+0.45*Wd.hsh(k, 41))
            # a written line as word-shapes with gaps (glyph texture, R5-25: never a bar)
            px = 0.07*cam.fpx/max(cam.to_cam(np.array([x, -4.5, zz]))[2], 1)
            y0, nw = -4.5-0.75, 2+int(2*Wd.hsh(k, 42))
            ws = [0.6+0.8*Wd.hsh(k, 43+j) for j in range(nw)]
            sc_ = L/(sum(ws)+0.25*(nw-1))
            for j, wl in enumerate(ws):
                cv.line([(x, y0, zz), (x, y0+wl*sc_, zz)], P['cream'], w=max(1.6, 0.6*px), depth=d0-0.3)
                if px > 6:
                    q = y0+wl*sc_*Wd.hsh(k, 50+j)
                    cv.line([(x, q, zz), (x, q, zz+0.06)], P['cream'], w=max(1.2, 0.4*px), depth=d0-0.31)
                y0 += (wl+0.25)*sc_
    return rooms, poses, warm, {-4.5: reply}


def message(cv, cam, t):
    """line 39: her message lifts off the laptop and floats just in front of the open window at window
    scale; it holds until "turn", when "river" lifts out and the rest settles back onto her screen"""
    if not (T_MSG <= t < T_TURN+0.7):
        return
    f = F['lora']
    lh = LH22
    lift = sig(rmp(t, T_MSG, T_MSG+0.35))
    back = sig(rmp(t, T_TURN, T_TURN+0.6))
    dev = np.array(LAPTOP[0.0])
    home = np.array([XW+0.3, 0.0, 22.0])
    c = dev+(home-dev)*lift
    if back > 0:
        c = home+(dev-home)*back
    s_ = (0.15+0.85*lift)*(1-0.85*back)
    W1 = f.width(MSG[0], lh)
    for i, ln in enumerate(MSG):
        z = c[2]+lh*s_*(0.5-i)-0.3*lh*s_
        if i == 0 and t >= T_TURN:
            ln = 'Meet me by the'
            o = np.array([c[0], c[1]-W1*s_/2, z])
            cv.text(ln, f, o, U, V, lh*s_, P['cream'], align='left', depth=float(np.linalg.norm(o-cam.pos))-0.5)
            continue
        o = np.array([c[0], c[1], z])
        cv.text(ln, f, o, U, V, lh*s_, P['cream'], depth=float(np.linalg.norm(o-cam.pos))-0.5,
                measure='message' if (i == 0 and lift >= 0.999 and back < 1e-3) else None)


def river_word(cv, cam, t):
    """line 40: on "turn" the single word "river" lifts out of the line and rises (word law / 45),
    the camera rising with it; it never reaches the cloud, never splits, no numbers appear"""
    if t < T_TURN:
        return None
    f = F['lora']
    W1 = f.width(MSG[0], LH22); wr = f.width('river', LH22)
    y0 = -W1/2+W1-wr/2                     # where "river" sat in the first line
    z0 = 22.0+LH22*0.5-0.3*LH22+LH22*0.28
    h = campath.river_word_h(t)
    s = sig(rmp(t, T_TURN, T_TURN+0.8))
    lh = h/LAW
    o = np.array([XW+0.3, y0*(1-s), h+(z0-22.0)*(1-s)])
    cv.text('river', f, o, U, V, lh, P['cream'], valign='center', depth=float(np.linalg.norm(o-cam.pos))-0.5, measure='river')
    w = f.width('river', lh)
    a = cam.px(o-np.array([0, w/2+lh*0.5, lh])); c = cam.px(o+np.array([0, w/2+lh*0.5, lh]))
    return (min(a[0], c[0]), min(a[1], c[1]), max(a[0], c[0]), max(a[1], c[1]))


# ================================================================== the office (C10 end - C12)
def board_stage(t):
    return dict(trans=True, next=True, diagram=True, callout=True,
                cup1=rmp(t, 99.13, 99.6),
                glint=12.0*rmp(t, 104.79, 105.95),
                arcs=[rmp(t, 107.9+0.325*k, 108.5+0.325*k) for k in range(5)],
                cup2=rmp(t, 109.82, 110.1),
                alive=rmp(t, 112.30, 113.1))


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
    St.window_2017_close(cv, cam, yc=yc, stage=board_stage(t), warm=0.5+0.5*rmp(t, 112.3, 113.1))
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
    if z > 6000:
        above_deck(cv, cam, t, top)
        return
    tight = 43.4 <= t < 52.6          # C5: her block's top floor fills the frame
    Wd.sky(cv, cam)
    if not tight:
        Wd.ground(cv, cam, haze_D=6000 if z < 2000 else 15000)
    old_near = math.hypot(cam.pos[0]+700, cam.pos[1]-80) < 3000 and t > 80
    bnear = block_near(cam) and (t < 62 or t > 127)
    skip = (lambda bl: bl.i == -1 or bl.i == -3) if (bnear or old_near) else None
    tint = Wd.window_tint(t) if 61.0 <= t < 67.5 else None
    if not tight:
        Wd.draw_city(cv, cam, maxd=9000 if z < 2000 else 14000, windows=True, warm=warm_state(t), skip=skip,
                     haze_D=6000 if z < 2000 else 15000, tint=tint)
        Wd.draw_station(cv, cam, t)
        if 56.0 <= t < 70.0:
            Wd.draw_grid(cv, cam, t, pulses=(Wd.T_ELECTRON <= t < Wd.T_TOKEN+0.3))
    if deck_present(t):
        if T_SEED600 <= t < T_FILM_COAST:
            film_from_above(cv, cam, t)
        else:
            Wd.draw_deck(cv, cam, top=top, brk=brk, cleared=clr, glint=(film_glint(cam, t)), top_fill=(z <= 1400 or t >= 90))
    if z > 1400 and t < 90:
        above_deck(cv, cam, t, top)
    strip(cv, cam, t)
    sheets(cv, cam, t)
    if t < 10.0:
        hero_line(cv, cam, t)
    dens, back = words_state(t)
    if dens > 0 and not tight:
        region = (lambda x, y: not (1500 < x < 1800 and abs(y) < 200)) if (t > 139 or t < 9.5) else None
        Wd.draw_rising_words(cv, cam, density=dens, maxd=5000, t=t, back=back, region=region)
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
    if old_near:
        St.office_exterior(cv, cam, windows_warm=0.5+0.5*rmp(t, 112.3, 113.1))
    st = rain_state(t)
    if st and not tight:
        sel, age, every, bright, bk, keep = st
        stats = {}
        Wd.draw_rain(cv, cam, sel, t=t, maxd=7000, age=age, every=every, brk=brk, stats=stats, avoid=avoid,
                     bright=bright, back=bk, keep=keep, spacing=12.0 if z > 150 else 16.0)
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


def film_glint(cam, t):
    """line 5: a warm-white glint runs along the 2024 film while it stands alone (13.55-14.21)"""
    if not (T_FILM <= t < T_GREW+0.1):
        return None
    yl, yr = _face_span(cam, 1.0)
    return yl+(yr-yl)*rmp(t, T_FILM, T_GREW)


def world_at(cv, cam, t):
    """the whole world at film time t, as the plan sets it"""
    x, y, z = cam.pos
    in_office = x < -700.3 and 78.5 < y < 84.5 and z < 10.5
    near_window = -700.3 <= x < -695.5 and 78.5 < y < 84.5 and z < 13.0
    if in_office:
        office(cv, cam, t)
    elif near_window:
        window_close(cv, cam, t)
    else:
        outdoor(cv, cam, t)
