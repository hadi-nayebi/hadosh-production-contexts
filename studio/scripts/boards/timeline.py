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
# revision 6 (R6-4, R6-5, R6-6): the thickness is one curve and one drawing model. Every change is a
# quintic (C2 at both ends): the sink 0:12.50-0:13.70, the film held, the swell 0:14.21-0:16.71; the
# rewind's sink 1:23.61-1:24.75; Act 4's swell 2:05.3-2:07.6 grown from the film by the same curve.
T_SHRINK, T_FILM, T_GREW, T_SWELL_END = 12.50, 13.70, 14.21, 16.71
T_POWER_END, T_FILM_BACK, T_CLEAR = 83.61, 84.75, 85.2
T_SEED600, T_FILM_COAST, SWELL2 = 122.80, 125.2, (125.3, 127.6)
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


def film_edge(t):
    """Act 4: the newborn cloud spreads east as a sheet from the 2017 window to the cliff line: one quintic
    ease-out, fastest as it leaves the old town (revision 6, R6-5)"""
    u = min(max((t-T_SEED600)/(T_FILM_COAST-T_SEED600), 0.0), 1.0)
    return -700.0+(Wd.FACE+700.0)*(1-(1-u)**5)


def deck_cleared(t):
    if T_FILM_BACK <= t < T_CLEAR:
        r = 9000.0*S5((t-T_FILM_BACK)/(T_CLEAR-T_FILM_BACK))
        return lambda x, y: abs(y-80.0) < r and not (abs(x-THREAD_A[0]) < 160 and abs(y-THREAD_A[1]) < 160)
    if T_SEED600 <= t < T_FILM_COAST:
        e = film_edge(t)
        return lambda x, y: x > e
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
        ('x = 42;', FS+'FreeMono.ttf'),
        ('\u03bb\u03cc\u03b3\u03bf\u03c2', FS+'FreeSerif.ttf'),
        ('STORM HITS', LS+'LiberationSans-Bold.ttf'),
        ('+1 same bug', FS+'FreeSans.ttf'),
        ('\u0938\u0924\u094d\u092f', FS+'FreeSerif.ttf'),
        ('The Nile flows north.', FS+'FreeSerif.ttf')]
EM_STRIP, ROW, GAP_EM = 60.0, 75.0, 0.7          # em 60 m (plan 58 m): keeps em >= 63 px while C3 looks down 15 deg
STRIP_Y0 = -742.0               # the row's first snippet starts here (m north of the river's line)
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
    if not (SHEET_T[0] <= t < 24.6) or cam.pos[0] <= Wd.FACE:
        return
    DUR = 2.6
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
            Wd.word_texture(cv, cam, p, z/LAW, z/LAW*cam.fpx/cc[2], dd, seed=k, alpha=0.95*al)
            continue
        hh = z/7.5                                          # the word law for a sheet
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
        if t < 1.1:                                    # lifting off the laptop into the opening (R2-23)
            lift = sig((t-T_ENTER)/0.45)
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
    shift = hero_shift(t, xs, adv, slot, lens, gap)
    shift_p = hero_shift(T_PIECE, xs, adv, slot, lens, gap)
    for i, (s, a, b) in enumerate(TOKS):
        start = xs[a]+sum(adv[a:b])/2+(shift_p if i < 3 else 0.0)   # each bead forms where its glyphs stood
        t0 = T_WORD if i >= 3 else T_PIECE
        if t < t0:
            continue
        m = sig((t-t0)/0.6)                             # ...and the gaps open over 0.6 s
        c = start+(slot[i]-start)*m
        # hang 1.2 s touching the base, then sink into it over 0.6 s: the part above the base is hidden,
        # so the bead shortens from below into the base line (R2-18: never a one-step vanish)
        sink = sig((t-t0-1.2)/0.6)
        if sink >= 0.995:
            continue
        vs = 1.0-sink
        z = 600.0-dia/2*vs
        Wd.draw_capsule(cv, cam, np.array([xr, c, z]), U, V, s, f, lh, dia, grow=(0.35 if i >= 3 else -0.12+0.47*m), vs=vs,
                        measure=('beads (em)' if (i == 3 and sink == 0) else None))
    if t < T_PIECE:
        # "hamburger" still one word at rest, in place (eased left as near, me, ? open their gaps)
        o = np.array([xr, xs[0]+shift, zc-lh*0.28])
        cv.text('hamburger', f, o, U, V, lh, P['cream'], align='left', measure='hamburger at rest')


def hero_shift(t, xs, adv, slot, lens, gap):
    return min(min(slot[3]-lens[3]/2-gap, xs[0]+sum(adv[0:9]))-(xs[0]+sum(adv[0:9])), 0.0)*sig((t-T_WORD)/0.6)


def hero_box(cam, t):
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
    return (c[0]-W/2*k-em, c[1]-H/2*k-em, c[0]+W/2*k+em, c[1]+H/2*k+em)


# ================================================================== Act 2: her block's rooms (R5-10, R5-11)
LH22 = 22.0/LAW                  # word size at the windows: line height 0.489 m (em 68 px at 13.5 m, 45 mm)
LAPTOP = {0.0: (XW-1.55, 0.45, 20.95), 4.5: (XW-1.5, 4.7, 21.2), 9.0: (XW-1.56, 8.7, 21.15), 13.5: (XW-1.56, 14.05, 20.9)}
# per room: (beads leave the skylight / gather, form start, read start, read end, shrink end, lines, token count)
# revision 6 (R6-12, r6_rooms_c11): each answer forms only after its input has left the frame and its beads
# have fallen the fixed 1.2 s; room 2's "Running late." is whole on "text" (46.41), room 3's pages lift on
# "a long document" (47.15), room 4's beads gather in his opening on "in" and the English is whole
# inside "another" (51.75)
ANSWERS = [(0.0, 43.90, 43.90, 44.20, 45.70, 46.20, ('Quay Diner', '400 m'), 5, 'her answer'),
           (4.5, 46.10, 46.10, 46.40, 47.60, 48.10, ('Running late.',), 3, 'room 2 answer'),
           (9.0, 48.95, 48.95, 49.25, 50.75, 51.20, ('12-month lease', "60 days' notice"), 9, 'room 3 summary'),
           (13.5, 51.45, 51.45, 51.75, 52.95, 53.40, ('I arrive', 'on Tuesday.'), 6, 'room 4 English')]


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
    poses[13.5] = 'card' if 49.2 <= t < 50.2 else ('nod' if t >= 52.0 else 'type')
    poses[4.5] = 'phone' if 43.8 <= t < 46.6 else 'type'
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
    # room 2: she speaks 44.0-44.7; three sound-rings (0.30 m across: 53 px) rise out of the window and up,
    # out of frame by 44.9, while her neighbour's answer is still being read
    for k, t0 in enumerate((44.0, 44.22, 44.44)):
        if t0 <= t < t0+0.46:
            u = sig((t-t0)/0.46)
            rings(cv, cam, (XW+0.15, 4.5+0.1, 22.4+3.6*u), r0=0.15+0.08*u, n=1, alpha=1.0-0.3*u, w=4.5)
    # room 3: on "a long document" (47.15) the whole lease lifts off as a tall fan of a dozen pages, out of
    # frame by 47.75
    if 47.1 <= t < 47.8:
        for k in range(12):
            u = sig(rmp(t, 47.15+0.012*k, 47.6+0.012*k))
            if u <= 0:
                continue
            c = np.array([XW+0.15+0.02*k, 9.0-0.5+0.09*k, 21.4+0.12*k+4.4*u])
            ww, hh = 0.55, 0.75
            d = float(np.linalg.norm(c-cam.pos))-0.6-0.001*k
            cv.poly([c+np.array([0, -ww/2, -hh/2]), c+np.array([0, ww/2, -hh/2]), c+np.array([0, ww/2, hh/2]), c+np.array([0, -ww/2, hh/2])],
                    fill=P['cream'], line='#B9AE98', w=1.5, depth=d)
            for r in range(6):
                zz = c[2]+hh/2-0.12-r*0.1
                cv.line([(c[0]+0.01, c[1]-0.2, zz), (c[0]+0.01, c[1]+0.2-0.12*Wd.hsh(k, r, 8), zz)], '#B9AE98', w=1.5, depth=d-1e-4)
    # room 4: on "Words" (49.36) the Spanish line lifts off the postcard into the opening (recognition text,
    # shown 49.4-50.0 while room 3's summary is read) and rises out by 50.25
    if 49.36 <= t < 50.3:
        grow = sig(rmp(t, 49.36, 49.5)); out = sig(rmp(t, 50.0, 50.25))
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
                tgt = (34.0-10.0*rmp(t, 53.9, 55.7))*min(1.0, 260.0/cc[2])   # px across: 25-38 on the near facades
                if tgt < 5.0:
                    continue
                r0 = tgt/2*cc[2]/cam.fpx/1.6
                rings(cv, cam, q+np.array([0, 0, 8*r0*u]), r0=r0*(0.8+0.4*u), n=2, alpha=1-u, w=3.5)


T_ANSWERED = 57.635


def answer_blocks(cv, cam, t, maxd=4500):
    """line 20 (revision 6, R6-10): on "answered" one brightness sweep crosses the city: cream answer-blocks
    light in a third of the lit windows, from the near new town to the old town in 1.0 s, each window's
    light rising 2.2 times"""
    if not (T_ANSWERED <= t < 60.2):
        return
    fade = 1.0-rmp(t, 59.4, 60.2)
    for b in Wd.CITY:
        if b.kind not in ('new', 'mid', 'old'):
            continue
        ts = T_ANSWERED+1.0*min(max((XW-b.c[0])/(XW+1200.0), 0.0), 1.0)
        if t < ts or cam.pos[0] < b.x1:
            continue
        a = fade*rmp(t, ts, ts+0.15)
        cb = cam.to_cam(b.c)
        if cb[2] < 5 or cb[2] > maxd:
            continue
        ppm = cam.fpx/cb[2]
        if ppm*1.6 < 3.0:
            # far: the block's lit windows brighten 2.2 times; it reads as the block brightening
            cv.dot(np.array([b.x1+0.4, (b.y0+b.y1)/2, b.h*0.6]), P['cream'], 3.4, depth=float(np.linalg.norm(cb))-0.4, alpha=a)
            continue
        for (f_, c_, q) in lit_windows_east(b):
            if Wd.hsh(b.i, b.j*31+f_*7+c_, 205) > 0.34:
                continue
            d = float(np.linalg.norm(q-cam.pos))
            cv.poly([q+np.array([0.1, -0.8, -0.9]), q+np.array([0.1, 0.8, -0.9]), q+np.array([0.1, 0.8, 0.9]), q+np.array([0.1, -0.8, 0.9])],
                    fill=mix_hex(P['win_lit'], P['cream'], 0.85), alpha=a, depth=d-0.4)
            for r_ in range(2):                         # an answer: two short written lines (texture)
                zz = q[2]+0.25-0.4*r_
                cv.line([(q[0]+0.15, q[1]-0.55, zz), (q[0]+0.15, q[1]+0.35-0.3*r_, zz)], '#8C7A5E', w=max(1.2, 0.08*ppm), alpha=a, depth=d-0.41)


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
    return sig(rmp(t, 79.36, 80.5))


def electric_growth(t):
    """the electric lights: today's until the hush; a dozen early industrial cities from 74.6; spreading
    along coasts, rivers and routes from "multiplied" (75.85-78.35)"""
    if t < 73.6:
        return 1.0
    if t < 75.85:
        return 1.0-rmp(t, 73.6, 74.6)
    return sig(rmp(t, 75.85, 78.35))


def honey_strength(t):
    """revision 6 (R6-7): honey points bloom inside the blue clusters on "cognitive" (1:19.36) and grow as
    the camera comes down"""
    return 0.45*sig(rmp(t, 79.36, 79.9))+0.45*sig(rmp(t, 79.9, 82.5))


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
        # revision 6 (R2-19): the hole-free pieces of one surface share one fill id, so they fill as one
        # shape (overlapping pieces doubled a translucent cover along every cut: hairline seams)
        fid = cv.fid; cv.fid += 1
        for piece in pieces:
            cv.spoly(list(piece.exterior.coords)[:-1], fill=col, alpha=alpha, layer=layer, depth=depth, fid=fid)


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
    sea = mix_hex(P['sea'], '#11162A', k)
    cv.spoly([(X0, yh), (X1, yh), (X1, 1480), (X0, 1480)], fill=sea, layer=0, depth=1e12-0.4)
    return yh


def region_sea(cv, cam):
    """revision 6: the land as one surface projected on the sphere over the sea-coloured ground (the
    strips of revision 5 left hairline seams, R2-19)"""
    k = rmp(cam.pos[2], 4000.0, 20000.0)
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


def region_lights(cv, cam, t, electric, honey):
    n = len(Sc.TOWNS)
    # the dozen early industrial cities are the largest towns in view (revision 6: they must be seen);
    # the growth then adds the rest by size
    def apparent(i):
        x, y, rk = Sc.TOWNS[i][0], Sc.TOWNS[i][1], Sc.TOWNS[i][2]
        q = cam.px(Sc.sph(x, y, 40))
        if q[2] > 500 and 60 <= q[0] <= 1860 and 140 <= q[1] <= 1040:
            return rk*1000.0*cam.fpx/q[2]
        return -1.0
    order = sorted(range(n), key=lambda i: (-apparent(i) if apparent(i) > 0 else 1e9, -Sc.TOWNS[i][2]))
    shown = max(12, int(n*electric))
    sel_idx = order[:shown]
    sel = [Sc.TOWNS[i] for i in sel_idx]
    ca = cover_alpha(t)
    la_ = local_alpha(t)
    for route in Sc._corridors(sel):
        for (x, y) in route[1:-1]:
            p = Sc.sph(x, y, 30)
            c = cam.to_cam(p)
            if c[2] < 500:
                continue
            uc = ca > 0.02 and COVER_P.contains(SPt(x, y))
            dim = 1.0-0.55*ca if uc else 1.0
            cv.dot(p, P['electric'], 2.0, depth=(-1e6-110 if uc else float(np.linalg.norm(c))-40), layer=5, alpha=0.45*dim)
    for idx, (x, y, rk, kind) in zip(sel_idx, sel):
        if math.hypot(x-cam.pos[0], y-cam.pos[1]) < 2500 and cam.pos[2] < 6000:
            continue                         # this city is drawn as a city when the camera is low
        c = Sc.sph(x, y, 40)
        cc = cam.to_cam(c)
        if cc[2] < 500:
            continue
        d = float(np.linalg.norm(cc))
        rpx = rk*1000*cam.fpx/cc[2]
        uc = ca > 0.02 and COVER_P.contains(SPt(x, y))
        ud = la_ > 0.02 and DECK_REGION.contains(SPt(x, y))
        under = uc or ud
        dim = 1.0-0.6*max(ca if uc else 0.0, la_ if ud else 0.0)
        if ud and t >= 79.36:
            dim = max(dim, 0.62)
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
            # warm honey points bloom inside the lit places, smaller than the blue; under this coast's deck
            # they pool into its glow (the deck's top carries the towns' light pattern)
            hr = max(2.0, min(16.0, 0.35*rpx*honey*(1.6 if under else 1.0)))
            cv.dot(c, P['honey'], hr*2.0, depth=d-90, layer=5, alpha=0.3*min(1.0, honey*2))
            cv.dot(c, mix_hex(P['honey'], P['warm_white'], 0.25), hr, depth=d-91, layer=5, alpha=min(1.0, honey*2.2))
            if rpx > 4:
                for (px_, py_) in pts[::3][:24]:
                    cv.dot(Sc.sph(px_, py_, 40), P['honey'], 2.2+1.8*honey, depth=d-92, layer=5, alpha=min(1.0, honey*2.0))


def deck_light_pattern(cv, cam, t, top, la, brk):
    """revision 6 (R6-7): the returning deck's top carries the light pattern of the towns beneath it: pale-
    blue patches where the blocks are lit, honey pooling in them as the rain lands"""
    if cam.pos[2] > 9000:
        return
    hon = honey_strength(t)
    for b in Wd.CITY:
        if b.kind not in ('new', 'mid', 'old', 'town', 'bay') or (b.i+b.j) % 2:
            continue
        c = b.c
        if Wd.hsh(b.i, b.j, 242) > math.exp(-(math.hypot(c[0]-200.0, c[1])/2300.0)**2):
            continue                                   # a soft-edged patch of light, never the grid's rectangle
        if Wd.in_break(c[0], c[1], brk):
            continue
        p = np.array([c[0], c[1], top+2.0])
        cc = cam.to_cam(p)
        if cc[2] < 300 or abs(cc[0]/cc[2]*cam.fpx) > 1000 or abs(cc[1]/cc[2]*cam.fpx) > 600:
            continue
        d = -1e6-80+float(np.linalg.norm(cc))*1e-6
        cv.dot(p, mix_hex('#C99A5A', P['electric'], 0.55), 3.2, depth=d, layer=5, alpha=0.55*la)
        if Wd.hsh(b.i, b.j, 241) < hon:
            cv.dot(p, P['honey'], 2.6, depth=d-1e-7, layer=5, alpha=0.9*la)


def above_deck(cv, cam, t, top):
    """above the deck (C8 from 1:10.05, C9, C10 to its descent): this coast's deck top, the honey layer
    over the inhabited land beyond it, the lights"""
    la = local_alpha(t)
    hi = cam.pos[2] > 6000
    if hi:
        region_sky(cv, cam)
        region_sea(cv, cam)
    ca = cover_alpha(t)
    # revision 6 (R2-19): covers are drawn opaque in a colour faded toward the land under them (a translucent
    # cover cut into hole-free pieces shows its cuts as hairlines)
    kk = rmp(cam.pos[2], 4000.0, 20000.0)
    land = mix_hex(P['land_far'], '#3D3833', kk)
    if ca > 0.02:
        draw_cover(cv, cam, COVER, mix_hex(land, DECK_TOP_COL, 0.9*ca), 1.0, alt=top, depth=-1e6, layer=5)
    if la > 0.01:
        brk = break_at(t)
        g = DECK_REGION.difference(brk) if brk is not None else DECK_REGION
        g = g.difference(Wd.GAPS_U)
        # this coast's deck top hides everything under it: drawn at the front of layer 5. Returning on
        # "cognitive" (revision 6, R6-7) it is a soft honey glow through which the towns' blue light
        # and the honey pooling in it show, never a flat slab
        back = t >= 79.36
        if back:
            draw_cover(cv, cam, g, mix_hex(land, '#D6A45E', la), 1.0, alt=top, depth=-1e6, layer=5)
            deck_light_pattern(cv, cam, t, top, la, brk)
        else:
            draw_cover(cv, cam, g, mix_hex(land, DECK_TOP_COL, la), 1.0, alt=top, depth=-1e6, layer=5)
        if cam.pos[2] < 6000:
            Wd.deck_top_surface(cv, cam, top, brk=brk, alpha=la, fill=False)
            Wd.gap_rims(cv, cam, top)
    Wd.village_lights(cv, cam)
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
    """line 33 (revision 6, R6-15): from 36 lit windows of the neighbours (18 each side, two floors), along the
    lane-side facade, in through the two open east windows (north neighbours into the north window, south
    into the south), into the drawing. The paths are nested so none crosses another: on each side the
    farther a window, the farther out from the facade and the higher its arc; upper-floor arcs ride above
    lower-floor ones."""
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
        outside = _bez(src, mid, win+np.array([0.15, 0, 0.0]), 26)
        tg = np.array(STREAM_TGT[j % len(STREAM_TGT)])
        inside = _bez(win+np.array([-0.3, 0, 0.0]), (win+tg)/2+np.array([0, 0, -0.3+0.2*(j % 3)]), tg, 22)
        out.append(np.array(outside+inside))
    return out


STREAMS = stream_paths()
STREAM_T = 2.6                   # seconds a line takes from its window to the drawing


def stream(cv, cam, t):
    """cream lines of glyph texture streaming along the paths (never capsules): each window releases 10 lines a
    second, so 150 or more lines are in frame at any moment of 1:53.1-1:58.0; the stream thins as the
    newborn cloud grows (from 1:57.0)"""
    T0 = 113.08-1.3                    # released 1.3 s early, so the text pours in through the windows on "a model of language"
    if not (113.08 <= t < 120.6):
        return
    thin = 1.0-0.7*rmp(t, 117.0, 120.4)
    for i, pts in enumerate(STREAMS):
        n = int(STREAM_T*10*thin)
        for k in range(n):
            u = ((k+0.5)/n+0.25*Wd.hsh(i, k, 507)/n+t/STREAM_T) % 1.0
            if t-T0 < u*STREAM_T:              # the first lines are still on their way
                continue
            m = u*(len(pts)-1); a = int(min(m, len(pts)-2)); f = m-a
            p = pts[a]*(1-f)+pts[a+1]*f
            c = cam.to_cam(p)
            if c[2] <= 0.9:                     # lines brushing past the lens are out of focus: not drawn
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
    if abs(float(np.dot(dv, cam.fwd))) > 0.7:          # a line flying straight away from the lens faces it
        dv = cam.right
    nw = 2+int(2*Wd.hsh(seed, 3, 311))
    xh = lh*0.4
    s0 = -0.5*sum(2.5+2*Wd.hsh(seed, k, 312) for k in range(nw))*xh
    w = max(1.8, min(px*0.3, 8.0))
    up = np.array([0.0, 0.0, 1.0])
    for k in range(nw):
        L = (2.5+2*Wd.hsh(seed, k, 312))*xh
        cv.line([p+dv*s0, p+dv*(s0+L)], P['cream'], w=w, depth=d, layer=5, alpha=0.95)
        if px > 9 and Wd.hsh(seed, k, 315) < 0.6:    # ascenders: word shapes, never bars
            for j in range(1+int(Wd.hsh(seed, k, 313)*2)):
                q = p+dv*(s0+L*Wd.hsh(seed, k*3+j, 314))
                cv.line([q, q+up*xh*0.6], P['cream'], w=max(1.4, w*0.5), depth=d-1e-4, layer=5, alpha=0.95)
        s0 += L+xh


SEED_X, SEED_Y = -706.0, 82.0
ROOF17 = 11.5
T_SEED, T_COLUMN = 118.4, 117.5


def _seed_table():
    """revision 6 (R6-16): the newborn cloud is born on the column 6 m above the roof at 1:58.4 and is held
    330 px above the frame centre, straight above the building, as the camera pulls back (its base kept at
    least 150 px above the horizon line); its height only ever rises; it reaches 600 m at 2:02.80.
    Returns rows (t, height, screen width px)."""
    rows, prev = [], ROOF17+6.0
    for t in np.arange(T_SEED, 123.2, 0.01):
        pos, pitch, yaw, f = campath.cam_at(t)
        fpx = f/36.0*1920
        wpx = 150.0+390.0*sig((t-T_SEED)/(T_SEED600-T_SEED))
        hpx = wpx/1.6
        yh = math.tan(math.radians(-pitch))*fpx                 # the horizon line, px above centre
        yc = max(330.0, yh+150.0+hpx/2)
        ang = math.degrees(math.atan(yc/fpx))+pitch
        dx = pos[0]-SEED_X
        h = pos[2]+dx*math.tan(math.radians(ang))
        prev = min(max(prev, h), 600.0)
        rows.append((t, prev, wpx))
    rows = np.array(rows)
    k = int(np.argmax(rows[:, 1] >= 599.9)) if (rows[:, 1] >= 599.9).any() else len(rows)-1
    if k:                                                     # reach 600 m exactly at 2:02.80 (one eased rise)
        t600 = rows[k, 0]
        sc = (T_SEED600-T_SEED)/(t600-T_SEED)
        rows[:, 0] = T_SEED+(rows[:, 0]-T_SEED)*sc
    return rows


SEED_TAB = _seed_table()


def seed_state(t):
    """(height, world width) of the newborn cloud"""
    if t < T_SEED:
        return ROOF17+6.0, 0.0
    h = float(np.interp(t, SEED_TAB[:, 0], SEED_TAB[:, 1]))
    wpx = float(np.interp(t, SEED_TAB[:, 0], SEED_TAB[:, 2]))
    pos, pitch, yaw, f = campath.cam_at(t)
    d = math.hypot(pos[0]-SEED_X, pos[2]-h)
    return h, wpx*d/(f/36.0*1920)


def honey_rising(cv, cam, t):
    """line 34: on "Today," (1:56.84) the drawing's honey light rises through the building, and from 1:57.5 a
    column of honey light a third of the roof wide rises off its roof (0.8 of the board's glow, unbroken)
    to the newborn cloud"""
    if not (116.84 <= t < 123.2):
        return
    a = rmp(t, 116.84, 117.4)*(1-rmp(t, 122.6, 123.2))
    # the windows glow with the drawing's light
    for yw in (80.0, 83.0):
        p = np.array([-699.98, yw, 8.55])
        d = float(np.linalg.norm(p-cam.pos))
        cv.poly([p+np.array([0, 0.5*s1, 0.65*s2]) for (s1, s2) in ((-1, -1), (1, -1), (1, 1), (-1, 1))], fill=P['honey'], alpha=0.35*a, depth=d-0.02)
    if t < T_COLUMN:
        return
    h, w = seed_state(t) if t >= T_SEED else (ROOF17+6.0+20.0*(t-T_COLUMN), 0.0)
    top = min(h, 600.0)
    grow = rmp(t, T_COLUMN, T_COLUMN+0.5)
    ztop = ROOF17+(top-ROOF17)*grow if t < T_SEED else top
    c = np.array([SEED_X, SEED_Y, (ROOF17+ztop)/2])
    d = float(np.linalg.norm(c-cam.pos))
    r_ = cam.right
    # a soft beam of light that widens as it rises into the cloud's base (light rising and spreading, never a
    # stem under a cap)
    wtop = max(4.0, 0.45*w) if t >= T_SEED else 4.0
    for k, (fr, al) in enumerate(((1.0, 0.10), (0.62, 0.16), (0.3, 0.34))):
        q = [np.array([SEED_X, SEED_Y, ROOF17])-r_*4.0*fr/2, np.array([SEED_X, SEED_Y, ROOF17])+r_*4.0*fr/2,
             np.array([SEED_X, SEED_Y, ztop])+r_*wtop*fr/2, np.array([SEED_X, SEED_Y, ztop])-r_*wtop*fr/2]
        cv.poly(q, fill=mix_hex(P['honey'], P['warm_white'], 0.2*k), alpha=al*a, depth=d+0.3-k*0.01, layer=5)
    # motes of light climbing the column
    for k in range(24):
        u = (Wd.hsh(k, 403)+0.6*t) % 1.0
        p = np.array([SEED_X, SEED_Y, ROOF17+(ztop-ROOF17)*u])+r_*1.2*(Wd.hsh(k, 404)-0.5)
        cc = cam.to_cam(p)
        if cc[2] <= cam.near:
            continue
        L = 0.05*(ztop-ROOF17)+0.3
        cv.line([p, p+np.array([0, 0, L])], P['honey'], w=5.0, alpha=a*(0.5+0.5*(1-u)), depth=float(np.linalg.norm(cc))-0.1, layer=5, soft=0.4)


def draw_seed(cv, cam, t):
    """the newborn cloud (revision 6, R6-16): a billowed cumulus of four heads, width 1.6 x its height, born
    on the column at 1:58.4; at 600 m (2:02.80) it becomes the sheet that spreads east"""
    if not (T_SEED <= t < T_SEED600+0.4):
        return
    h, W = seed_state(t)
    if W <= 0:
        return
    grow = sig(rmp(t, T_SEED, T_SEED+0.6))
    fade = 1.0-rmp(t, T_SEED600, T_SEED600+0.4)
    W *= 0.3+0.7*grow
    H = W/1.6
    c = np.array([SEED_X, SEED_Y, h])
    d = float(np.linalg.norm(c-cam.pos))
    uvec, v = cam.right, np.array([0, 0, 1.0])
    heads = [(-0.66, 0.26), (-0.26, 0.40), (0.16, 0.36), (0.6, 0.27)]

    def topf(xr):
        hh = 0.0
        for (cx, q) in heads:
            w_ = (xr-cx)/q
            if abs(w_) < 1:
                hh = max(hh, q*1.05*math.sqrt(1-w_*w_))
        return hh
    xs = np.linspace(-0.9, 0.86, 44)
    base = c-v*H*0.42
    body = [base+uvec*(W/2*x)+v*(H*topf(x)/0.48) for x in xs]+[base+uvec*(W/2*0.86), base-uvec*(W/2*0.9)]
    cv.poly(body, fill=P['deck_glow'], alpha=0.95*fade, depth=d, layer=5)
    # sunlit tops (the dusk sky lights the heads), honey glow in the belly, a flat soft base
    lit = [base+uvec*(W/2*x)+v*(H*topf(x)/0.48) for x in xs]+[base+uvec*(W/2*x)+v*(H*max(topf(x)/0.48-0.22, 0.2)) for x in xs[::-1]]
    cv.poly(lit, fill='#EBD0B0', alpha=0.8*fade, depth=d-0.01, layer=5)
    for (cx, q) in heads:                                  # a shadowed crease under each head
        cr = [base+uvec*(W/2*(cx+q*0.8*math.cos(a_)))+v*(H*(q*1.05/0.48*0.55)+H*0.06*math.sin(a_)) for a_ in np.linspace(math.pi*1.1, math.pi*1.9, 8)]
        cv.line(cr, '#B07A3A', w=3.0, alpha=0.45*fade, depth=d-0.015, layer=5)
    glow = [base+uvec*(W/2*0.7*math.cos(q))+v*(H*0.12*math.sin(q)+H*0.18) for q in np.linspace(0, 2*math.pi, 24)]
    cv.poly(glow, fill=P['honey'], alpha=0.65*fade, depth=d-0.02, layer=5)


def first_drop(cv, cam, t):
    """on "one ability" (2:02.3) the first bead drops from the cloud onto the 2017 roof (1.2 s)"""
    if not (122.3 <= t < 123.6):
        return
    z, r = seed_state(t)
    zt = z-0.42*r/1.6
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
    # revision 6 (R6-5): an opaque honey sheet (0.88) aloft at 600 m, never a haze over the ground; its
    # leading edge lit warm-white (6-10 px); rain threads hang from it to the roofs it has reached
    # the same drawing as the deck's top at 2.4 m (line 5's film), so the swell grows from it with no change
    Wd.deck_top_surface(cv, cam, FILM, cleared=(lambda x, y: x > e), x=(Wd.DECK_X[0], min(e, Wd.FACE)))
    ya, yb = cam.pos[1]-20000, cam.pos[1]+20000
    ys = np.linspace(ya, yb, 160)
    cv.line([(e, y, FILM) for y in ys], P['honey'], w=12.0, alpha=0.6, depth=-1e6-1, layer=5, soft=0.4)
    cv.line([(e, y, FILM) for y in ys], P['warm_white'], w=6.0, depth=-1e6-2, layer=5)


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
        if not (134.81 <= t < 137.2):
            return
        u = sig(rmp(t, 134.81, 135.5))
        fade = 1.0-rmp(t, 136.6, 137.2)
        # from the son's phone (y +5.57, at his face) up into the window opening, at window scale
        x = XW-0.05
        y0c, z0c = 4.5+0.95+0.12, 20.95+0.75
        yc_, zc_ = y0c+(4.5+0.55-y0c)*u, z0c+(22.35-z0c)*u
        sc_ = 0.25+0.75*u
        for k in range(4):
            zz = zc_+0.24*sc_*(1.5-k)
            L = 1.25*sc_*(0.55+0.45*Wd.hsh(k, 41))
            px = 0.07*cam.fpx/max(cam.to_cam(np.array([x, yc_, zz]))[2], 1)
            yy, nw = yc_-0.62*sc_, 2+int(2*Wd.hsh(k, 42))
            ws = [0.6+0.8*Wd.hsh(k, 43+j) for j in range(nw)]
            sc2 = L/(sum(ws)+0.25*(nw-1))
            for j, wl in enumerate(ws):
                cv.line([(x, yy, zz), (x, yy+wl*sc2, zz)], P['cream'], w=max(1.6, 0.6*px*sc_), alpha=fade, depth=d0-0.3)
                if px*sc_ > 6:
                    q = yy+wl*sc2*Wd.hsh(k, 50+j)
                    cv.line([(x, q, zz), (x, q, zz+0.06*sc_)], P['cream'], w=max(1.2, 0.4*px*sc_), alpha=fade, depth=d0-0.31)
                yy += (wl+0.25)*sc2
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
    if not (T_MSG <= t < T_TURN+0.7):
        return
    f = F['lora']
    lh = LH22
    lift = sig(rmp(t, T_MSG, T_MSG+0.35))
    back = sig(rmp(t, T_TURN, T_TURN+0.6))
    dev = np.array(LAPTOP[0.0])
    home = np.array([XW+0.3, msg_y(), 22.0])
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
    y0 = msg_y()+W1/2-wr/2                 # where "river" sat in the first line
    z0 = 22.0+LH22*0.5-0.3*LH22+LH22*0.28
    h = campath.river_word_h(t)
    s = sig(rmp(t, T_TURN, T_TURN+0.8))
    lh = h/LAW
    sy = sig(rmp(t, T_TURN+0.4, T_TURN+2.4))          # it drifts toward the frame centre only once it is above the roof
    o = np.array([XW+0.3, y0*(1-sy), h+(z0-22.0)*(1-s)])
    cv.text('river', f, o, U, V, lh, P['cream'], valign='center', depth=float(np.linalg.norm(o-cam.pos))-0.5, measure='river')
    w = f.width('river', lh)
    a = cam.px(o-np.array([0, w/2+lh*0.5, lh])); c = cam.px(o+np.array([0, w/2+lh*0.5, lh]))
    return (min(a[0], c[0]), min(a[1], c[1]), max(a[0], c[0]), max(a[1], c[1]))


# ================================================================== the office (C10 end - C12)
def board_stage(t):
    """the board in time (revision 6, R6-14): line 31's motif drawn first (1:42.50-1:43.40), the stacks drawn
    round it from "a new architecture" (1:43.95-1:44.80), every fan glinting on "around attention" (1:44.79)"""
    return dict(trans=True, next=True, callout=rmp(t, 105.2, 105.9),
                motif=rmp(t, 102.50, 103.40),
                diagram=rmp(t, 103.95, 104.80),
                cup1=rmp(t, 99.13, 99.6),
                glint=(1.0 if 104.79 <= t < 106.2 else 0.0),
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
    tint = Wd.window_tint(t) if 60.9 <= t < 67.5 else (old_town_tint(t) if 79.0 <= t < 85.2 else None)
    if not tight:
        Wd.draw_city(cv, cam, maxd=9000 if z < 2000 else 14000, windows=True, warm=warm_state(t), skip=skip,
                     haze_D=6000 if z < 2000 else 15000, tint=tint)
        Wd.draw_station(cv, cam, t)
        if 60.5 <= t < 70.0:
            Wd.draw_grid(cv, cam, t, pulses=(Wd.T_ELECTRON <= t < Wd.T_TOKEN+0.3))
        elif 80.0 <= t < 85.2 and z < 2600:
            Wd.draw_grid(cv, cam, 999.0, pulses=False)        # the old town's electric street lights (line 25)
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
        word_pockets(cv, cam, t)
    dens, back = words_state(t)
    if dens > 0 and not tight:
        region = (lambda x, y: not (1500 < x < 1800 and abs(y) < 200)) if t > 139 else None
        tw = T_POWER_END-0.5*(t-T_POWER_END) if back else t          # the rewind plays at half speed
        Wd.draw_rising_words(cv, cam, density=dens, maxd=5000, t=tw, back=back, region=region, clear=hero_box(cam, t))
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
        tr = T_POWER_END+0.5*(t-T_POWER_END) if bk else t            # the rewind plays the rain at half speed
        front = film_edge(t) if T_SEED600 <= t < SWELL2[0] else None
        Wd.draw_rain(cv, cam, sel, t=tr, maxd=7000, age=age, every=every, brk=brk, stats=stats, avoid=avoid,
                     bright=bright, back=bk, keep=keep, spacing=(22.0 if z > 150 else 16.0), front=front)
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
        Wd.deck_pocket(cv, cam, x, y, 38.0+30*Wd.hsh(i, j, 234), strength=k*(1.2+1.6*ph))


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
