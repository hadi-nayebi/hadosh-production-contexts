"""One board per script line (v8, 40 lines; a line whose picture changes a lot gets a/b).
Each board's camera is the plan's camera at the board's time (campath.cam_at) unless a
key frame's own numbers are used. Times are the plan's provisional v8 times (§4)."""
import math
import numpy as np
import world as Wd
from world import P
import sets as St
import campath
from boardkit import F
from scenes import *          # noqa: F401,F403
import make_boards as MB
from make_boards import B, answer_text, skylight_beads, DORMER_ROOMS, warm_point
import sys
sys.path.insert(0, '/home/claude/q4/wt/studio/scripts/plan_checks')
import c1_c2 as P12          # noqa: E402

U, V = [0, 1, 0], [0, 0, 1]


# ------------------------------------------------------------ Act 1
def hero_line(cv, cam, t, one_line=True, measure='hero line'):
    h = P12.h(t)
    lh = h/48.9
    o = np.array([Wd.XW, 0.0, h])
    if one_line:
        cv.text('hamburger near me?', F['lora'], o, U, V, lh, P['cream'], valign='center', measure=measure)
    else:
        cv.text('hamburger', F['lora'], o+np.array([0, 0, lh/2]), U, V, lh, P['cream'], valign='center', measure=measure)
        cv.text('near me?', F['lora'], o-np.array([0, 0, lh/2]), U, V, lh, P['cream'], valign='center')


def d_L01_simple(cv, cam, b):
    t = b['t']
    Wd.sky(cv, cam)
    St.opening_block(cv, cam, rooms=('woman', 'young_man', 'family'))
    h = P12.h(t); lh = h/48.9
    o = np.array([Wd.XW+0.3, 0.0, h])
    w1 = F['lora'].width('hamburger ', lh); w2 = F['lora'].width('near me?', lh)
    # the re-flow (0:01.8-0:02.6) at 0:02.45 is 90 % done: 'near me?' has nearly reached its place beside 'hamburger'
    u = sig((b['t']-1.8)/0.8)
    x_first = -(w1+w2)/2
    cv.text('hamburger', F['lora'], o+np.array([0, x_first, 0]), U, V, lh, P['cream'], align='left', valign='center', measure='hero line')
    x2_from, x2_to = -w2/2, x_first+w1
    cv.text('near me?', F['lora'], o+np.array([0, x2_from+(x2_to-x2_from)*u, -lh*(1-u)]), U, V, lh, P['cream'], align='left', valign='center')


def d_L02(cv, cam, b):
    t = b['t']
    scene_city(cv, cam, t, words=0.95, rain=False, word_maxd=5000)
    hero_line(cv, cam, t)


def d_L03a(cv, cam, b):
    t = b['t']
    Wd.sky(cv, cam)
    Wd.draw_deck(cv, cam, top=1400, cell=150.0)
    Wd.draw_rising_words(cv, cam, density=0.9, zmax=595, maxd=4000)
    # 'near', 'me', '?' are beads; 'hamburger' still one word hanging at the base
    lh = 600/48.9; dia = Wd.bead_d(600)
    toks = ['near', 'me', '?']
    wh = F['lora'].width('hamburger', lh)
    lens = [max(F['lora'].width(s, lh)+0.35*lh, dia) for s in toks]
    total = wh+0.3*dia+sum(lens)+0.6*dia
    y = -total/2
    cv.text('hamburger', F['lora'], np.array([Wd.XW, y, 600-dia/2-lh*0.28]), U, V, lh, P['cream'], align='left', measure='hamburger at the base')
    y += wh+0.3*dia
    for i, s in enumerate(toks):
        Wd.draw_capsule(cv, cam, np.array([Wd.XW, y+lens[i]/2, 600-dia/2]), U, V, s, F['lora'], lh, dia)
        y += lens[i]+0.3*dia


def d_L04(cv, cam, b):
    t = b['t']
    Wd.sky(cv, cam)
    Wd.ground(cv, cam)
    Wd.draw_city(cv, cam, maxd=6000, windows=False)
    MB.city_lights(cv, cam)
    Wd.draw_far_decks(cv, cam)
    Wd.draw_deck(cv, cam, top=1400)


def d_L05a(cv, cam, b):
    t = b['t']
    Wd.sky(cv, cam)
    Wd.ground(cv, cam)
    Wd.draw_city(cv, cam, maxd=6000, windows=False)
    MB.city_lights(cv, cam)
    Wd.draw_far_decks(cv, cam)
    Wd.draw_deck(cv, cam, top=deck_top(t))
    cv.notes.append(f'deck top {deck_top(t):.1f} m')


def sheets(cv, cam, n=420, settle=0.0):
    """small sheets of paper-light gathering into a soft band in front of the cliff foot"""
    for k in range(n):
        y = -3000+3450*Wd.hsh(k, 201)
        z = 600+70*Wd.hsh(k, 202)*(1-0.6*settle)+(1-settle)*160*Wd.hsh(k, 203)**2
        x = Wd.FACE+15+40*Wd.hsh(k, 204)
        s = 10+8*Wd.hsh(k, 205)
        p = np.array([x, y, z])
        d = float(np.linalg.norm(p-cam.pos))
        cv.poly([p+np.array([0, -s/2, -s*0.35]), p+np.array([0, s/2, -s*0.3]), p+np.array([0, s/2, s*0.35]), p+np.array([0, -s/2, s*0.3])],
                fill=P['cream'], alpha=0.9, depth=d, layer=5)


def d_L06(cv, cam, b):
    t = b['t']
    d_L04(cv, cam, b)
    sheets(cv, cam)
    Wd.draw_rising_words(cv, cam, density=0.6, zmax=590, maxd=6000, region=lambda x, y: x > 1200)


def d_L07(cv, cam, b):
    d_L04(cv, cam, b)
    MB.ribbon(cv, cam, rows=1.0)


def d_L08(cv, cam, b):
    d_L04(cv, cam, b)
    MB.ribbon(cv, cam, rows=1.0)
    # the tidemark drawing left to right at the ribbon's top (0.8 s; about two-thirds across here)
    y_end = cam.pos[1]-1100*math.tan(math.radians(36.9))+0.66*2*1100*math.tan(math.radians(36.9))
    cv.line([(Wd.FACE+2, y, 675.5) for y in np.linspace(-2000, min(y_end, 450), 60)], '#FFF8E6', w=4, depth=700, layer=5)


def d_L09(cv, cam, b):
    d_L04(cv, cam, b)
    MB.ribbon(cv, cam, rows=1.32)
    cv.line([(Wd.FACE+2, y, 675.5) for y in np.linspace(-2000, 450, 60)], '#FFF8E6', w=4, depth=700, layer=5)


def d_L10a(cv, cam, b):
    d_L04(cv, cam, b)
    rows = 10.67*sig((b['t']-29.5)/6.4)
    MB.ribbon(cv, cam, rows=rows)
    cv.notes.append(f'fill front {rows:.2f} rows')


def d_L11(cv, cam, b):
    d_L04(cv, cam, b)
    MB.ribbon(cv, cam, rows=10.67)


def d_L12(cv, cam, b):
    t = b['t']
    scene_city(cv, cam, t, words=0.25, rain_override=((lambda bl: bl.kind == 'new' and bl.i != -2), t-40.5, 1), word_maxd=3000)


# ------------------------------------------------------------ Act 2: dormer rooms
def search_bar(cv, cam, yc, zc):
    """the cream search bar lifting into room 1's opening (its query is texture)"""
    x = Wd.DORMER_X+0.12
    w, h = 2.0, 0.42
    pts = []
    for a in np.linspace(-math.pi/2, math.pi/2, 10):
        pts.append((x, yc+w/2-h/2+h/2*math.cos(a), zc+h/2*math.sin(a)))
    for a in np.linspace(math.pi/2, 3*math.pi/2, 10):
        pts.append((x, yc-w/2+h/2+h/2*math.cos(a), zc+h/2*math.sin(a)))
    d = float(np.linalg.norm(np.array([x, yc, zc])-cam.pos))-0.6
    cv.poly(pts, fill=P['cream'], depth=d, layer=5)
    ring = [(x+0.01, yc-w/2+0.3+0.09*math.cos(a), zc+0.02+0.09*math.sin(a)) for a in np.linspace(0, 2*math.pi, 16)]
    cv.line(ring, P['ink'], w=3, depth=d-0.01, closed=True)
    cv.line([(x+0.01, yc-w/2+0.36, zc-0.05), (x+0.01, yc-w/2+0.43, zc-0.13)], P['ink'], w=3, depth=d-0.01)
    for k in range(3):
        y0 = yc-w/2+0.6+k*0.32
        cv.line([(x+0.01, y0, zc), (x+0.01, y0+0.24, zc)], '#B9AE98', w=3, depth=d-0.01)


def dormer_board(cv, cam, b, warm=(), extra=None):
    Wd.sky(cv, cam)
    rooms = {k: dict(v) for k, v in DORMER_ROOMS.items()}
    for k in warm:
        rooms[k]['warm'] = True
    St.dormer_row(cv, cam, campath.ROOM1, rooms)
    if extra:
        extra(cv, cam)


def rings(cv, cam, p, r0=0.25, n=3, col=None):
    p = np.asarray(p, float)
    d = float(np.linalg.norm(p-cam.pos))-0.6
    for k in range(n):
        r = r0*(1+0.6*k)
        pts = [p+np.array([0, r*math.cos(a), r*math.sin(a)]) for a in np.linspace(0.3, math.pi-0.3, 14)]
        cv.line(pts, col or P['cream'], w=4-0.8*k, depth=d-0.01*k)


def d_L14a(cv, cam, b):
    y1 = campath.ROOM1
    dormer_board(cv, cam, b, extra=lambda cv, cam: search_bar(cv, cam, y1, 18.6))


def d_L15(cv, cam, b):
    y2 = campath.ROOM1+4
    def ex(cv, cam):
        answer_text(cv, cam, ['Running late.'], y2, 18.1, measure='Running late.')
        Wd.draw_bead(cv, cam, (Wd.DORMER_X+0.1, y2+1.05, 17.5), Wd.bead_d(18))
        skylight_beads(cv, cam, y2)
    dormer_board(cv, cam, b, warm=(0, 1), extra=ex)


def d_L16(cv, cam, b):
    y3 = campath.ROOM1+8
    def ex(cv, cam):
        answer_text(cv, cam, ['12-month lease', "60 days' notice"], y3, 18.1, measure='summary')
        skylight_beads(cv, cam, y3)
    dormer_board(cv, cam, b, warm=(0, 1, 2), extra=ex)


def d_L17a(cv, cam, b):
    y4 = campath.ROOM1+12
    def ex(cv, cam):
        answer_text(cv, cam, ['Llego el martes.'], y4, 18.1, font=F['hand'], lh=18.1/48.9*1.1, measure='Spanish (handwriting)')
    dormer_board(cv, cam, b, warm=(0, 1, 2), extra=ex)


def d_L17b(cv, cam, b):
    y4 = campath.ROOM1+12
    def ex(cv, cam):
        answer_text(cv, cam, ['I arrive', 'on Tuesday.'], y4, 18.1, measure='English')
        skylight_beads(cv, cam, y4)
    dormer_board(cv, cam, b, warm=(0, 1, 2, 3), extra=ex)


def d_L18(cv, cam, b):
    y4 = campath.ROOM1+12
    def ex(cv, cam):
        answer_text(cv, cam, ['I arrive', 'on Tuesday.'], y4, 18.1)
        rings(cv, cam, (Wd.DORMER_X+1.5, y4-3.0, 20.5))
    dormer_board(cv, cam, b, warm=(0, 1, 2, 3), extra=ex)


def ring_words(cv, cam, density=0.6, maxd=3000):
    """speech as soft sound-rings rising over streets (no words)"""
    for (x, y, i, j) in Wd.LANES:
        if Wd.hsh(i, j, 60) > density:
            continue
        for k in range(2):
            u = Wd.hsh(i, j, 71+k)
            z = 8*math.exp(math.log(300/8)*u)
            p = np.array([x, y, z])
            d = float(np.linalg.norm(p-cam.pos))
            if d > maxd:
                continue
            r = z/48.9*1.2
            rings(cv, cam, p, r0=r, n=2)


def d_L19(cv, cam, b):
    t = b['t']
    scene_city(cv, cam, t, words=0.0, word_maxd=0)
    ring_words(cv, cam, density=0.6, maxd=1500)


def d_L20(cv, cam, b):
    scene_city(cv, cam, b['t'], words=0.6, word_maxd=5000)


def d_L22a(cv, cam, b):
    scene_city(cv, cam, b['t'], words=0.25, grid=True, pulses=True, word_maxd=3000)


def d_L23(cv, cam, b):
    hz = 6000 if cam.pos[2] < 1800 else 30000
    scene_city(cv, cam, b['t'], words=0.15, word_maxd=4000, rain_maxd=4000, maxd=12000, windows=False, lights=True, haze_D=hz)
    if cam.pos[2] > 1800:
        region_decks(cv, cam)


def d_L25a(cv, cam, b):
    planet(cv, cam, electric=0.55, decks=0.0, honey=0.0)


def d_L25c(cv, cam, b):
    t = b['t']
    Wd.sky(cv, cam)
    Wd.ground(cv, cam, haze_D=12000)
    Wd.draw_city(cv, cam, maxd=9000, windows=False, haze_D=12000)
    MB.city_lights(cv, cam)
    Wd.draw_deck(cv, cam, top=deck_top(t))
    cv.notes.append(f'deck top {deck_top(t):.0f} m')


# ------------------------------------------------------------ Act 3
THREAD_A = np.array([-106.0, -20.0, 602.4])      # the film's last light, 100 m south of C10's track
THREAD_B = np.array([-700.0, 80.0, 8.55])        # the south east window


def thread(cv, cam, upto=1.0):
    pts = [THREAD_A+(THREAD_B-THREAD_A)*u for u in np.linspace(0, upto, 40)]
    cv.line(pts, P['honey'], w=5, depth=1.0)
    cv.line(pts, P['warm_white'], w=2, depth=0.9)


def old_town_scene(cv, cam, t, words=0.0, region=None, window_warm=0.8):
    Wd.sky(cv, cam)
    Wd.ground(cv, cam)
    Wd.draw_city(cv, cam, maxd=8000, windows=True, skip=lambda bl: bl.i == -3)
    St.office_exterior(cv, cam, windows_warm=window_warm)
    Wd.draw_station(cv, cam)
    if words:
        Wd.draw_rising_words(cv, cam, density=words, maxd=3000, region=region)


def d_L26(cv, cam, b):
    old_town_scene(cv, cam, b['t'])
    thread(cv, cam)


def d_L27(cv, cam, b):
    old_town_scene(cv, cam, b['t'])
    thread(cv, cam)


def d_L27b(cv, cam, b):
    Wd.sky(cv, cam)
    St.window_2017_close(cv, cam)
    thread(cv, cam)


def d_L28(cv, cam, b):
    MB.d_K10(cv, cam, b)


BOARD_BASE = dict(trans=True, next=True, diagram=True, callout=True)


def office_board(stage):
    def d(cv, cam, b):
        Wd.sky(cv, cam)
        St.office_interior(cv, cam, board=St.board_drawings(stage), paper=True)
    return d


def converge_words(cv, cam, t, n=160):
    """line 33: the old town's text leans in over the roofs toward one point above the 2017 building"""
    tgt = np.array([-700.0, 80.0, 600.0])
    for k in range(n):
        x0 = -1150+800*Wd.hsh(k, 301)
        y0 = -600+1300*Wd.hsh(k, 302)
        u = Wd.hsh(k, 303)
        src = np.array([x0, y0, 14.0])
        # a curved path: up first, then leaning in
        p = src+(tgt-src)*u**1.4+np.array([0, 0, 120*math.sin(math.pi*u)])
        lh = max(p[2], 10)/48.9
        d = float(np.linalg.norm(p-cam.pos))
        cc = cam.to_cam(p)
        if cc[2] < 1:
            continue
        cv.line([p-cam.right*lh*2.7, p+cam.right*lh*2.7], P['cream'], w=max(2.0, min(lh*cam.fpx/cc[2]*0.7, 12)), depth=d)


def seed_cloud(cv, cam, x_east=-560.0, thick=60.0, x_west=-860.0):
    Wd.draw_deck(cv, cam, top=600+thick, x=(x_west, x_east), y=(-120.0, 280.0), holes=(), cell=60.0)


def d_L33b(cv, cam, b):
    t = b['t']
    old_town_scene(cv, cam, t)
    converge_words(cv, cam, t)
    seed_cloud(cv, cam, thick=40.0, x_west=-790, x_east=-610)


def d_L34(cv, cam, b):
    t = b['t']
    old_town_scene(cv, cam, t)
    seed_cloud(cv, cam, thick=90.0, x_west=-900, x_east=-150)


def d_L35(cv, cam, b):
    t = b['t']
    # the 2024 film spreading east from the old town (front x by 2:05.1 at the coast)
    front = -700+(Wd.FACE+700)*sig((t-121.3)/3.8)
    scene_city(cv, cam, t, words=0.2, deck=False, rain=False, word_maxd=2500)
    Wd.draw_deck(cv, cam, top=602.4, x=(-3000.0, front))
    st = rain_state(t)
    Wd.draw_rain(cv, cam, st[0], t=t, maxd=5000, every=st[2], region=lambda x, y: x < front)
    warm_point(cv, cam, (-700.0, 80.0, 8.5))


def d_L37(cv, cam, b):
    t = b['t']
    scene_city(cv, cam, t, words=0.2, rain_maxd=4000, word_maxd=2500, city_skip=lambda bl: bl.i == -1)
    St.opening_block(cv, cam, rooms=('woman', 'young_man', 'family'))
    warm_point(cv, cam, (-700.0, 80.0, 8.5))


def d_L38(cv, cam, b):
    t = b['t']
    Wd.sky(cv, cam)
    St.opening_block(cv, cam, rooms=('woman', 'young_man', 'family'), warm=True)


def d_L39(cv, cam, b):
    d_L38(cv, cam, b)
    lh = 22.0/48.9
    o = np.array([Wd.XW+0.6, 0.0, 22.62])
    cv.text('Meet me by the river', F['lora'], o, U, V, lh, P['cream'], measure='Meet me by the river')
    cv.text('at six.', F['lora'], o-np.array([0, 0, lh]), U, V, lh, P['cream'])


def d_L40a(cv, cam, b):
    t = b['t']
    Wd.sky(cv, cam)
    Wd.ground(cv, cam)
    St.opening_block(cv, cam, rooms=('woman', 'young_man', 'family'), warm=True)
    h = campath.river_word_h(t)
    cv.text('river', F['lora'], np.array([Wd.XW+2.0, 0.0, h]), U, V, h/48.9, P['cream'], valign='center', measure='river')


LINES = [
    B('L01', '1', 2.45, '"Did you know?" The line re-flows to one row as it rises', d_L01_simple, moves=['up'],
      foot='C1: crane up with the hero line; the second line slides up beside the first (0:01.8-0:02.6)'),
    B('L02', '2', 5.0, 'Words rise from every window into one deck', d_L02, moves=['up', 'tilt_up'], near=0.5,
      foot='C1: rising (190 m at 0:05.0); words from every window from the sea to the hills'),
    B('L03a', '3', 7.6, '"A token is a word": the short words become beads', d_L03a, moves=['up'], near=1.0,
      foot='C1: the line at rest against the base (0:07.3), 12.3 m tall'),
    B('L03b', '3', 8.4, '"...or a piece of one": hamburger cracks into ham, bur, ger', MB.d_K2, moves=['up'], near=1.0,
      foot='= K02. Beads hang 1.2 s from the base, touching it, then sink in'),
    B('L04', '4', 12.3, 'Google alone: one deck along this coast, and it ends', d_L04, moves=['pull', 'up', 'yaw_south'], near=1.0,
      foot='C2: rising pull-back east over the sea; the deck end enters at the right'),
    B('L05a', '5', 14.3, 'May 2024: a bright film 2.4 m thick (1/330)', d_L05a, near=1.0, moves=['right'],
      foot='C3: held wide; shrink 0:13.1-0:14.3, done before "grew"'),
    B('L05b', '5', 15.5, 'Grew 300 times: the film swells back to the wall', MB.d_K3, near=1.0, moves=['right'],
      foot='= K03. One eased swell, 0:14.4-0:16.9, no overshoot'),
    B('L06', '6', 19.0, '"To understand the scale": writing gathers at the cliff foot', d_L06, near=1.0, moves=['push', 'down', 'yaw_north'],
      foot='C3: descending push-in to 600 m out, 650 m up; yaw back to due west'),
    B('L07', '7', 22.0, "People's text: the ribbon, one row, feathered top", d_L07, near=1.0, moves=['right'],
      foot='C3: at 600 m, ink 130 px; recognition text, the 8 m/s drift brings the next sentence in'),
    B('L08', '8', 26.5, 'About a tenth: the tidemark draws at one tenth of the wall', d_L08, near=1.0, moves=['right'],
      foot='C3: pulled back to the wide (1,100 m); tidemark draws left to right over 0.8 s'),
    B('L09', '9', 28.8, '"Let me say that again": a copy of the row starts to rise', d_L09, near=1.0, moves=['right'],
      foot='C3: held wide'),
    B('L10a', '10', 32.0, 'Copy after copy climbs the face (one continuous fill front)', d_L10a, near=1.0, moves=['right'],
      foot='C3: held wide; staggered launches, the fill front is one eased curve (6.4 s)'),
    B('L10b', '10', 35.6, 'More than ten: 10 rows + 2/3; other decks past the end', MB.d_K4, near=1.0, moves=['right'],
      foot='= K04'),
    B('L11', '11', 37.8, 'The same words, passing again and again', d_L11, near=1.0, moves=['push', 'down'],
      foot='C4 leg 1: descending push-in; rows pass over the top of the frame (under 300 px/s until 0:37.6)'),
    B('L12', '12', 40.7, 'And here is what it does: the cloud rains', d_L12, near=1.0, moves=['down', 'tilt_down'],
      foot='C4 leg 2 begins; first beads leave the base at 0:40.5 over the new town'),
    B('L13', '13', 41.8, 'Every token goes to work: first landings, rooms warm', MB.d_K5, moves=['down', 'tilt_down'],
      foot='= K05'),
    B('L14a', '14', 43.3, 'A search lifts out of room 1 as a search bar', d_L14a, moves=['right'],
      foot='C5: truck north 13.5 m out, 50 mm; the bar rises over the street, out of frame by 0:43.6'),
    B('L14b', '14', 45.8, 'The written answer forms in the window opening', MB.d_K6, moves=['right'], foot='= K06'),
    B('L15', '15', 47.9, 'A voice becomes text: "Running late."', d_L15, moves=['right'],
      foot='C5: room 2; rings left at 0:45.6-0:46.2, beads in at 0:47.4; read 0:47.7-0:48.9'),
    B('L16', '16', 49.6, 'A long document, a summary', d_L16, moves=['right'],
      foot='C5: room 3; the page lifted at 0:47.0; summary read 0:49.1-0:50.6'),
    B('L17a', '17', 51.2, 'Words written in one language...', d_L17a, moves=['right'],
      foot='C5: room 4; the postcard line in handwriting, read 0:50.6-0:51.8'),
    B('L17b', '17', 54.3, '...read in another: "I arrive / on Tuesday."', d_L17b, moves=['right', 'up'],
      foot='C5 into C6: read 0:53.9-0:55.1, 1.0 s after the line (round trip, §7)'),
    B('L18', '18', 54.6, 'And it all adds up (the camera starts to lift)', d_L18, moves=['up'],
      foot='C6 begins: under 1.5 m/s while room 4 is read; the frame still holds only two rooms'),
    B('L19', '19', 57.0, 'Millions of hours of speech become text', d_L19, moves=['up', 'pull', 'tilt_down'],
      foot='C6: exponential rise (0.46/s), drifting east over the quay'),
    B('L20', '20', 60.0, 'Billions of searches answered: every roof in view', d_L20, moves=['up', 'pull'],
      foot='C6 (the plan curve: about 190 m here; K07 draws its own 230 m)'),
    B('L21', '21', 62.0, 'One stream does all of this', d_L20, moves=['up'], foot='C6 ends at 250 m; the deck base and every shaft from it'),
    B('L22a', '22', 64.5, 'The electron stream: pulses leave the station', d_L22a, moves=['push', 'down'],
      foot='C7: glide west and settle; pulses on the 3 corridors, then the feeders'),
    B('L22b', '22', 66.0, '...the token stream: both flows reach the same buildings', MB.d_K8, moves=['push'], foot='= K08'),
    B('L23a', '23', 71.0, 'Humanity at this scale: rising through the break', d_L23, moves=['up'], near=1.0,
      foot='C8: rise through the natural break over the river meadows (0.35/s)'),
    B('L23b', '23', 73.5, 'Above the deck: decks over every inhabited place', d_L23, moves=['up', 'tilt_down'], near=1.0,
      foot='C8: above the deck top; the rise is governed by the deck top in view'),
    B('L24', '24', 75.2, 'Think about it (the hush)', d_L23, moves=['up'], near=1.0, foot='C8: 5-8 km up; music and beds drop out'),
    B('L25a', '25', 78.5, 'The industrial revolution: the electric web grows', d_L25a, moves=['up', 'back'], near=50.0,
      foot='C9: rising past 20 km, drifting east; decks faded (the past had no tokens)'),
    B('L25b', '25', 81.5, 'A cognitive revolution: honey cores inside the lights', MB.d_K9, moves=['back', 'down'], near=50.0, foot='= K09'),
    B('L25c', '25', 84.8, '"...cognitive power": time starts to run back below', d_L25c, moves=['down', 'tilt_down'], near=5.0,
      foot='C10: the deck over this coast thins (1:24.4-1:25.2) below the descending camera'),
    B('L26', '26', 86.9, 'What set this in motion? The thread down to one window', d_L26, moves=['down', 'push'], near=0.5,
      foot='C10: straight 45° descent due west; the thread converges on the window from the frame left'),
    B('L27a', '27', 88.4, 'The trail leads back: the 2017 building fills the frame', d_L27, moves=['push', 'down'], near=0.1,
      foot='C10: 135 mm; the building, then its two lit casements'),
    B('L27b', '27', 90.6, '...to a paper: the south window fills the frame', d_L27b, moves=['push'], near=0.02,
      foot='C10: crossing the outer face at about 1:31.7, the inner face at 1:32.0'),
    B('L28', '28', 92.5, 'Attention Is All You Need', d_L28, near=0.004, foot='C10 ends at 1:32.9; title read 1:32.5-1:34.0'),
    B('L29a', '29', 95.0, 'Rising from the page, turning up to the room', office_board(BOARD_BASE), moves=['up', 'tilt_up', 'pull'], near=0.02,
      foot='C11: rise 1:33.9-1:36.9 with the 135 -> 65 mm zoom; tilt -45° -> -4°'),
    B('L29b', '29', 98.4, 'The long hope: understand and translate', office_board(BOARD_BASE), moves=['push'], near=0.05,
      foot='C11: glide west to 5.5 m; the English is read 1:37.8-1:39.6'),
    B('L30', '30', 102.0, 'Predict the next word: "cup"', office_board(dict(BOARD_BASE, cup1=True)), moves=['right'], near=0.05,
      foot='C11: drift north along the board'),
    B('L31', '31', 106.0, 'A new architecture around attention', office_board(dict(BOARD_BASE, cup1=True, glint=4)), moves=['right'], near=0.05,
      foot='C11: drift peaks (267 px/s) in this line, which has no text'),
    B('L32', '32', 110.5, 'Which earlier words mattered', MB.d_K11, moves=['right'], near=0.05, foot='= K11'),
    B('L33a', '33', 113.0, 'The Transformer was born: the drawing comes alive', office_board(dict(BOARD_BASE, cup1=True, arcs=True, cup2=True, alive=True)),
      moves=['pull'], near=0.05, foot='C11 ends; C12 backs out east through the north east window'),
    B('L33b', '33', 116.5, '...learning from vast collections of text', d_L33b, moves=['up', 'pull'], near=0.2,
      foot='C12: rising over the old town; its words lean in to one point; the seed cloud forms'),
    B('L34', '34', 119.5, 'Today, it is the T in ChatGPT', d_L34, moves=['up', 'pull'], near=0.5,
      foot='C12: the new cloud spreads east toward the far towers (the T itself is not drawn, §7)'),
    B('L35', '35', 124.0, 'One ability grew into another: the film spreads', d_L35, moves=['back'], near=1.0,
      foot='C13: backward downstream at 450 m, facing west; sparse showers'),
    B('L36', '36', 127.5, 'Agentic systems doing jobs: the deck swells', MB.d_K12, moves=['back'], near=1.0, foot='= K12'),
    B('L37', '37', 132.5, 'From 2017 to today: the river laid out ahead', d_L37, moves=['down', 'tilt_up'], near=0.5,
      foot='C14: exponential descent toward the opening block'),
    B('L38', '38', 137.0, 'How to use it, and how to live through it', d_L38, moves=['push'], near=0.2,
      foot='C14: 17 m from the face, level with the 6th floor, slow drift'),
    B('L39', '39', 140.2, 'We begin with a simple question', d_L39, moves=['push'], near=0.2,
      foot='C14: push 17 -> 8 m (2:18.4-2:20.6); the message read 2:19.4-2:21.5'),
    B('L40a', '40', 142.6, '"river" lifts out of the line', d_L40a, moves=['up'], near=0.2,
      foot='C15: crane up with the word, east of it at 8/22 of its height'),
    B('L40b', '40', 144.0, 'Turn a word into numbers and keep its meaning?', MB.d_K13, moves=['up'], near=0.5, foot='= K13'),
]
for b in LINES:
    b['file'] = b['id']+'.png'
