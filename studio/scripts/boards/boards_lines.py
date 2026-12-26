"""One board per script line (v8, 40 lines; a line whose picture changes a lot gets a/b).
Each board's camera is the plan's camera at the board's time (campath.cam_at). Times are
the recorded v8 take's, on the film clock (shot plan revision 4, §4 and A0)."""
import math
import numpy as np
import world as Wd
from world import P
import sets as St
import campath
from boardkit import F
from scenes import *          # noqa: F401,F403
import make_boards as MB
from make_boards import B, answer_text, skylight_shaft, DORMER_ROOMS, warm_point, room_y, rows_at, WIN2017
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
    u = sig((b['t']-1.8)/0.8)            # the re-flow, 0:01.8-0:02.6
    x_first = -(w1+w2)/2
    cv.text('hamburger', F['lora'], o+np.array([0, x_first, 0]), U, V, lh, P['cream'], align='left', valign='center', measure='hero line')
    x2_from, x2_to = -w2/2, x_first+w1
    cv.text('near me?', F['lora'], o+np.array([0, x2_from+(x2_to-x2_from)*u, -lh*(1-u)]), U, V, lh, P['cream'], align='left', valign='center')


def d_L02(cv, cam, b):
    t = b['t']
    scene_city(cv, cam, t, words=0.95, rain=False, word_maxd=5000)
    MB.word_pockets(cv, cam, maxd=3000, skip=MB.under_hero)
    hero_line(cv, cam, t)


def d_L03a(cv, cam, b):
    t = b['t']
    Wd.sky(cv, cam)
    Wd.draw_deck(cv, cam, top=1400, cell=120.0)
    MB.word_pockets(cv, cam, skip=MB.under_hero)
    Wd.draw_rising_words(cv, cam, density=0.9, zmax=592, zmin=480, maxd=4000, maxpx=40)
    # on "word" (0:07.28) the line rests against the base: 'near', 'me', '?' become beads,
    # 'hamburger' still one word hanging from the shaded underside until "piece" (0:08.07)
    lh = 600/48.9; dia = Wd.glyph_bead_d(600)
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
    MB.wide_wall(cv, cam)


def d_L05a(cv, cam, b):
    t = b['t']
    Wd.sky(cv, cam)
    Wd.ground(cv, cam)
    Wd.draw_city(cv, cam, maxd=6000, windows=False)
    MB.city_lights(cv, cam)
    Wd.draw_deck(cv, cam, top=deck_top(t))
    cv.notes.append(f'deck top {deck_top(t):.1f} m: the 2024 film (core 2.8 px, glow to 12 px)')


def sheets(cv, cam, n=520):
    """line 6: words rising out of the waterfront towns turn into small sheets of paper-light and
    gather into a soft band just in front of the cliff's foot (600-675 m), still forming"""
    for k in range(n):
        y = -4500+4950*Wd.hsh(k, 201)
        u = Wd.hsh(k, 202)
        if u < 0.72:          # gathered in the forming band
            z = 600+75*Wd.hsh(k, 203)**0.8
            x = Wd.FACE+12+10*Wd.hsh(k, 204)
        else:                 # still arriving from below, converging on the band
            v = (u-0.72)/0.28
            z = 600-260*v
            x = Wd.FACE+12+90*v*Wd.hsh(k, 204)
        s_ = 7+5*Wd.hsh(k, 205)
        p = np.array([x, y, z])
        d = float(np.linalg.norm(p-cam.pos))
        tilt = 0.25*(Wd.hsh(k, 206)-0.5)
        cv.poly([p+np.array([0, -s_/2, -s_*(0.35+tilt)]), p+np.array([0, s_/2, -s_*(0.35-tilt)]),
                 p+np.array([0, s_/2, s_*(0.35+tilt)]), p+np.array([0, -s_/2, s_*(0.35-tilt)])],
                fill=P['cream'], alpha=0.85, depth=d, layer=5)


def d_L06(cv, cam, b):
    d_L04(cv, cam, b)
    sheets(cv, cam)
    Wd.draw_rising_words(cv, cam, density=0.6, zmax=590, maxd=6000, region=lambda x, y: x > 1200)


def d_L07(cv, cam, b):
    d_L04(cv, cam, b)
    ribbon(cv, cam, rows=1.0, marks=0)
    a, c, e = column_px(cam)
    cv.notes.append(f'column {a:.0f} to {c:.0f} px, deck end {e:.0f} px (gap {e-c:.0f} px)')


def tidemark(cv, cam, frac, z=675.5):
    """the fine cream tidemark drawing left to right along the face (0.8 s on "a tenth")"""
    yl = cam.pos[1]-(cam.pos[0]-Wd.FACE)*math.tan(math.radians(36.87))
    yr = cam.pos[1]+(cam.pos[0]-Wd.FACE)*math.tan(math.radians(36.87))
    y_end = min(yl+frac*(yr-yl), 450.0)
    cv.line([(Wd.FACE+2, y, z) for y in np.linspace(-6000, y_end, 80)], '#FFF8E6', w=6, depth=700, layer=5)


def d_L08(cv, cam, b):
    d_L04(cv, cam, b)
    ribbon(cv, cam, rows=1.0, marks=0)
    frac = sig((b['t']-25.2)/0.8)
    tidemark(cv, cam, frac)
    a, c, e = column_px(cam)
    cv.notes.append(f'tidemark {frac*100:.0f} % across; column {a:.0f} to {c:.0f} px, deck end {e:.0f} px')


def d_L09(cv, cam, b):
    d_L04(cv, cam, b)
    # the first copy rises from the first tidemark into row 2 (its text shows once it has settled)
    r = 1.35
    ribbon(cv, cam, rows=r)
    cv.notes.append(f'fill front {r:.2f} rows: the first copy rising from the first tidemark (from "again", 0:28.11)')


def d_L10a(cv, cam, b):
    d_L04(cv, cam, b)
    r = rows_at(b['t'])
    ribbon(cv, cam, rows=r)
    cv.notes.append(f'fill front {r:.2f} rows')


def d_L11(cv, cam, b):
    d_L04(cv, cam, b)
    ribbon(cv, cam, rows=10.67)


def d_L12(cv, cam, b):
    t = b['t']
    st = {}
    scene_city(cv, cam, t, words=0.25, rain_override=(MB.first_rain, t-39.87, 1), word_maxd=3000, stats=st)


# ------------------------------------------------------------ Act 2: dormer rooms (3.5 m pitch)
def search_bar(cv, cam, yc, zc):
    """the cream search bar lifting out of room 1's opening (its query is texture)"""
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
    # the search bar lifts 0:43.2, out of the frame over the street by 0:43.8
    z = 18.6+(21.4-18.6)*sig((b['t']-43.2)/0.6)
    dormer_board(cv, cam, b, extra=lambda cv, cam: search_bar(cv, cam, room_y(0)+0.3, z))


def d_L15(cv, cam, b):
    y2 = room_y(1)
    def ex(cv, cam):
        answer_text(cv, cam, ['Running late.'], y2, 18.1, measure='Running late.')
        skylight_shaft(cv, cam, y2, settle=((1.05, -0.62),))
        skylight_shaft(cv, cam, room_y(2))       # room 3's answer on its way down (left the base at 0:47.0)
    dormer_board(cv, cam, b, warm=(0, 1), extra=ex)


def big_page(cv, cam, yc, z):
    """room 3's long page lifting out of the window as a cream sheet (texture)"""
    x = Wd.DORMER_X+0.15
    d = float(np.linalg.norm(np.array([x, yc, z])-cam.pos))-0.6
    cv.poly([(x, yc-0.45, z-0.6), (x, yc+0.45, z-0.6), (x, yc+0.45, z+0.6), (x, yc-0.45, z+0.6)], fill=P['cream'], depth=d)
    for k in range(9):
        zz = z+0.48-k*0.12
        cv.line([(x+0.01, yc-0.36, zz), (x+0.01, yc+0.36-0.2*Wd.hsh(k, 7), zz)], '#B9AE98', w=2, depth=d-0.01)


def d_L16(cv, cam, b):
    y3 = room_y(2)
    def ex(cv, cam):
        answer_text(cv, cam, ['12-month lease', "60 days' notice"], y3, 18.35, lh=18.0/48.9, measure='summary')
        skylight_shaft(cv, cam, y3, settle=((1.05, -0.62),))
    dormer_board(cv, cam, b, warm=(0, 1, 2), extra=ex)


def d_L17a(cv, cam, b):
    y4 = room_y(3)
    def ex(cv, cam):
        answer_text(cv, cam, ['Llego el martes.'], y4, 18.1, font=F['hand'], lh=18.1/48.9*1.1, measure='Spanish (handwriting, recognition text)')
    dormer_board(cv, cam, b, warm=(0, 1, 2), extra=ex)


def d_L17b(cv, cam, b):
    y4 = room_y(3)
    def ex(cv, cam):
        answer_text(cv, cam, ['I arrive', 'on Tuesday.'], y4, 18.35, lh=18.0/48.9, measure='English')
        skylight_shaft(cv, cam, y4, settle=((-1.05, -0.62),))
    dormer_board(cv, cam, b, warm=(0, 1, 2, 3), extra=ex)


def d_L18(cv, cam, b):
    """line 18 shows what two rooms can (R4-8): room 4's English is read; in room 3 a new input
    lifts (texture) and the jobs begin again: new skylight threads at the frame's top edge"""
    y3, y4 = room_y(2), room_y(3)
    def ex(cv, cam):
        answer_text(cv, cam, ['I arrive', 'on Tuesday.'], y4, 18.1, measure='English')
        big_page(cv, cam, y3+0.2, 19.6)
        for yk in (y3, y4):
            skylight_shaft(cv, cam, yk, beads=(23.6,))
        # new threads onto the row's roof beside the dormers (the jobs begin again)
        for dy in (-1.75, 1.75+3.5):
            Wd.thread(cv, cam, Wd.DORMER_X-4.0, y3+dy, 600.0, 21.0, nseg=10)
    dormer_board(cv, cam, b, warm=(0, 1, 2, 3), extra=ex)


def ring_words(cv, cam, density=0.6, maxd=3000):
    """speech as soft sound-rings rising over streets (no words)"""
    for (x, y, i, j) in Wd.LANES:
        if Wd.hsh(i, j, 60) > density or x < 600:
            continue
        for k in range(2):
            u = Wd.hsh(i, j, 71+k)
            z = 8*math.exp(math.log(300/8)*u)
            p = np.array([x, y, z])
            d = float(np.linalg.norm(p-cam.pos))
            if d > maxd:
                continue
            dv = p-cam.pos
            if dv[2] > 0 and cam.pos[2] < 600:
                hit = cam.pos+dv*(600-cam.pos[2])/dv[2]
                if not Wd.under_deck(hit[0], hit[1]):
                    continue          # never floating against open sky past the deck's end
            r = z/48.9*2.2
            rings(cv, cam, p, r0=r, n=3)


def d_L19(cv, cam, b):
    t = b['t']
    st = {}
    scene_city(cv, cam, t, words=0.0, word_maxd=0, stats=st)
    ring_words(cv, cam, density=0.85, maxd=2500)


def d_L20(cv, cam, b):
    st = {}
    scene_city(cv, cam, b['t'], words=0.6, word_maxd=5000, stats=st)


def d_L22a(cv, cam, b):
    st = {}
    scene_city(cv, cam, b['t'], words=0.25, grid=True, pulses=True, word_maxd=3000, stats=st,
               rain_avoid=MB.station_box(cam), spacing=24.0)


def d_L23(cv, cam, b):
    hz = 6000 if cam.pos[2] < 1800 else 30000
    st = {}
    scene_city(cv, cam, b['t'], words=0.15, word_maxd=4000, rain_maxd=4000, maxd=12000, windows=False, lights=True, haze_D=hz, stats=st)
    if cam.pos[2] > 1800:
        region_decks(cv, cam)


def d_L25a(cv, cam, b):
    # on "multiplied" (1:15.85) the clusters multiply across the land (one growth to 1:18.35); decks faded
    e = sig((b['t']-75.85)/2.5)
    planet(cv, cam, electric=e, decks=0.0, honey=0.0)
    cv.notes.append(f'electric growth {e:.2f}')


def d_L25c(cv, cam, b):
    t = b['t']
    Wd.sky(cv, cam)
    Wd.ground(cv, cam, haze_D=12000)
    Wd.draw_city(cv, cam, maxd=9000, windows=False, haze_D=12000)
    MB.city_lights(cv, cam)
    Wd.draw_deck(cv, cam, top=deck_top(t), brk=Wd.break_at(t))
    Wd.draw_far_decks(cv, cam, top=deck_top(t))
    cv.notes.append(f'deck top {deck_top(t):.0f} m (thinning 1:22.3-1:23.1, line 5 reversed)')


# ------------------------------------------------------------ Act 3
THREAD_A = np.array([-106.0, -20.0, 602.4])      # the film's last light, 100 m south of C10's track
THREAD_B = np.array([-700.0, 80.0, 8.55])        # the south east window


def thread17(cv, cam, upto=1.0):
    pts = [THREAD_A+(THREAD_B-THREAD_A)*u for u in np.linspace(0, upto, 40)]
    cv.line(pts, P['honey'], w=5, depth=1.0)
    cv.line(pts, P['warm_white'], w=2, depth=0.9)


def old_town_scene(cv, cam, t, words=0.0, region=None, window_warm=0.8, station=True):
    Wd.sky(cv, cam)
    Wd.ground(cv, cam)
    Wd.draw_city(cv, cam, maxd=8000, windows=True, skip=lambda bl: bl.i == -3)
    St.office_exterior(cv, cam, windows_warm=window_warm)
    if station:
        Wd.draw_station(cv, cam)
    if words:
        Wd.draw_rising_words(cv, cam, density=words, maxd=3000, region=region)


def d_L26(cv, cam, b):
    old_town_scene(cv, cam, b['t'])
    thread17(cv, cam)


def d_L27(cv, cam, b):
    old_town_scene(cv, cam, b['t'])
    thread17(cv, cam)


def d_L27b(cv, cam, b):
    Wd.sky(cv, cam)
    St.window_2017_close(cv, cam)
    thread17(cv, cam)


def d_L28(cv, cam, b):
    MB.d_K10(cv, cam, b)


BOARD_BASE = dict(trans=True, next=True, diagram=True, callout=True)


def office_board(stage):
    def d(cv, cam, b):
        Wd.sky(cv, cam)
        St.office_interior(cv, cam, board=St.board_drawings(stage), paper=True)
    return d


# line 33: the old town's text pours in through the two open east windows into the drawing
DRAW_TGT = [(-708.29, 79.0+a, 7.0+u) for (a, u) in ((2.3, 0.75), (2.75, 0.95), (2.25, 1.2), (2.8, 1.4), (2.3, 1.45), (2.7, 0.7))]   # the two stacks: the model
WINS = [(-700.3, 80.0, 8.55), (-700.3, 83.0, 8.55)]


def streak(cv, cam, p, dvec, lh=0.09, L=0.45, col=None, mind=0.8):
    """one line of text in the stream, as a cream bar with a texture rule (unreadable)"""
    p = np.asarray(p, float); dv = np.asarray(dvec, float); dv = dv/np.linalg.norm(dv)
    cc = cam.to_cam(p)
    if cc[2] <= mind:
        return
    a, b_ = p-dv*L/2, p+dv*L/2
    w = min(max(lh*cam.fpx/cc[2], 2.0), 22.0)
    d = float(np.linalg.norm(cc))
    cv.line([a, b_], col or P['cream'], w=w, depth=d, layer=5)
    if w > 8:
        cv.line([a+dv*L*0.1, b_-dv*L*0.25], '#B9AE98', w=max(2.0, w*0.18), depth=d-1e-4, layer=5)


def bez(p0, p1, p2, n=40):
    return [p0*(1-u)**2+2*p1*(1-u)*u+p2*u*u for u in np.linspace(0, 1, n)]


def stream_paths(outside):
    """line 33's stream: source = the old town's windows across the lane (east, behind the camera),
    path = over the 60 m lane and in through the two open east windows, destination = the model
    drawn on the board. They converge because the destination is one model."""
    paths = []
    k = 0
    for wi, (wx, wy, wz) in enumerate(WINS):
        for j in range(5):
            tg = np.array(DRAW_TGT[(wi*5+j) % len(DRAW_TGT)])
            win = np.array([wx+0.1, wy-0.32+0.16*j, wz-0.25+0.12*((j*3) % 5)])
            inside = bez(win, (win+tg)/2+np.array([0, 0, -0.45]), tg, 24)
            if outside:
                src = np.array([-628.0-14*Wd.hsh(k, 503), wy-30+60*Wd.hsh(k, 504), 7.0+7*Wd.hsh(k, 505)])
                lane = bez(src, (src+win)/2+np.array([0, 0, 7.0]), win+np.array([0.3, 0, 0]), 30)
                paths.append(lane+inside)
            else:
                paths.append(inside)
            k += 1
    return paths


def stream_in(cv, cam, outside=False, thin=1.0, per=7):
    for i, path in enumerate(stream_paths(outside)):
        pts = np.array(path)
        d = float(np.linalg.norm(pts[len(pts)//2]-cam.pos))
        cv.line(pts, P['cream'], w=4.0, alpha=0.55, depth=d+0.01, layer=5, soft=0.3)
        n = max(1, int(per*thin))
        for k in range(n):
            u = ((k+0.5)/n+0.37*Wd.hsh(i, k, 507)/n) % 1.0
            m = u*(len(pts)-1); a = int(min(m, len(pts)-2)); f = m-a
            p = pts[a]*(1-f)+pts[a+1]*f
            streak(cv, cam, p, pts[a+1]-pts[a], lh=0.09, L=0.4)


def d_L33a(cv, cam, b):
    stage = dict(BOARD_BASE, cup1=True, arcs=True, cup2=True, alive=True)
    Wd.sky(cv, cam)
    St.office_interior(cv, cam, board=St.board_drawings(stage), paper=True)
    stream_in(cv, cam)


def d_L33b(cv, cam, b):
    """just outside the north east window, looking back in: the text still streams in past the
    camera, through the opening, into the glowing drawing"""
    stage = dict(BOARD_BASE, cup1=True, arcs=True, cup2=True, alive=True)
    Wd.sky(cv, cam)
    St.window_2017_close(cv, cam, yc=83.0, stage=stage)
    stream_in(cv, cam, outside=True)


def d_L34(cv, cam, b):
    t = b['t']
    old_town_scene(cv, cam, t, station=False)
    stream_in(cv, cam, outside=True, thin=0.75, per=10)
    z, r = seed_state(t)
    honey_rising(cv, cam, n=60, ztop=z, t=t)
    draw_seed(cv, cam, t)
    cv.notes.append(f'seed cloud: centre {z:.1f} m up (0.42 x {campath.window_distance(t):.1f} m above the window), radius {r:.1f} m')


def seed_body(cv, cam, t):
    """the newborn cloud lengthening east as it rises: a chain of smaller lumps east of the
    main cloud (kept west of the camera until it reaches the deck's height: see notes)"""
    z, r = seed_state(t)
    front = min(seed_front(t), cam.pos[0]-500.0) if z < 600 else seed_front(t)
    x = SEED_X+0.8*r
    k = 0
    while x < front and k < 12:
        rr = r*(0.8-0.5*(x-SEED_X)/max(front-SEED_X, 1))
        c = np.array([x, SEED_Y+0.2*r*math.sin(k), z+0.05*r])
        d = float(np.linalg.norm(c-cam.pos))
        pts = [c+cam.right*rr*math.cos(q)+np.array([0, 0, 0.5*rr*math.sin(q)*(1+0.15*abs(math.sin(4*q+k)))]) for q in np.linspace(0, math.pi, 24)]
        pts += [c-cam.right*rr, c+cam.right*rr]
        cv.poly(pts, fill=P['deck_glow'], alpha=0.9, depth=d+1, layer=5)
        x += rr*1.2
        k += 1
    return z, r, front


def d_L35(cv, cam, b):
    t = b['t']
    old_town_scene(cv, cam, t, station=True)
    Wd.draw_rising_words(cv, cam, density=0.2, maxd=2500)
    z, r, front = seed_body(cv, cam, t)
    draw_seed(cv, cam, t)
    # on "one ability" (2:02.3) the first bead drops from the cloud onto the 2017 roof (1.2 s)
    Wd.thread(cv, cam, SEED_X, SEED_Y, z-0.05*r, 11.5, nseg=10)
    u = (t-122.3)/1.2
    if 0 <= u <= 1:
        zb = (z-0.05*r)+(11.5-(z-0.05*r))*u*u*(3-2*u)
        Wd.draw_bead(cv, cam, (SEED_X, SEED_Y, zb), Wd.bead_d(zb))
    warm_point(cv, cam, WIN2017, px=14)
    cv.notes.append(f'seed cloud centre {z:.0f} m, radius {r:.0f} m, east front x {front:.0f} m')


def d_L37(cv, cam, b):
    t = b['t']
    st = {}
    scene_city(cv, cam, t, words=0.2, rain_maxd=4000, word_maxd=2500, city_skip=lambda bl: bl.i == -1, stats=st)
    St.opening_block(cv, cam, rooms=('woman', 'young_man', 'family'))
    warm_point(cv, cam, WIN2017)


def d_L38(cv, cam, b):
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
    h = campath.river_word_h(t)
    o = np.array([Wd.XW+2.0, 0.0, h]); lh = h/48.9; w = F['lora'].width('river', lh)
    a = cam.px(o-np.array([0, w/2+lh*0.5, lh])); c = cam.px(o+np.array([0, w/2+lh*0.5, lh]))
    box = (min(a[0], c[0]), min(a[1], c[1]), max(a[0], c[0]), max(a[1], c[1]))
    st = {}
    scene_city(cv, cam, t, words=0.15, rain_maxd=4000, word_maxd=2500, city_skip=lambda bl: bl.i == -1, rain_avoid=box, stats=st,
               word_region=lambda x, y: not (1500 < x < 1800 and abs(y) < 200))
    St.opening_block(cv, cam, rooms=('woman', 'young_man', 'family'), warm=True)
    MB.river_word(cv, cam, t)


LINES = [
    B('L01', '1', 2.45, '"Did you know?" The line re-flows to one row as it rises', d_L01_simple, moves=['up'],
      foot='C1: crane up with the hero line; the second line slides up beside the first (0:01.8-0:02.6)'),
    B('L02', '2', 5.0, 'Words rise from every window into one deck', d_L02, moves=['up', 'tilt_up'], near=0.5,
      foot='C1: rising (190 m at 0:05.0); words from every window to the hills; the deck ends where the towns end'),
    B('L03a', '3', 7.6, '"A token is a word": the short words become beads', d_L03a, moves=['up'], near=1.0,
      foot='C1: the line at rest against the base on "word" (0:07.3), 12.3 m tall'),
    B('L03b', '3', 8.4, '"...or a piece of one": hamburger cracks into ham, bur, ger', MB.d_K2, moves=['up'], near=1.0,
      foot='= K02. Cracked on "piece" (0:08.07); the beads hang 1.2 s from the base, touching it, then sink in'),
    B('L04', '4', 12.3, 'Google alone: one deck along this coast, and it ends', d_L04, moves=['pull', 'up', 'yaw_south'], near=1.0,
      foot='C2: rising pull-back east over the sea; the deck end enters at the right from 0:11.73'),
    B('L05a', '5', 14.18, 'May 2024: a bright film 2.4 m thick (1/330)', d_L05a, near=1.0, moves=['right'],
      foot='C3: held wide; shrink 0:12.95-0:14.15, done before "grew" (0:14.21)'),
    B('L05b', '5', 15.5, 'Grew 300 times: the film swells back to the wall', MB.d_K3, near=1.0, moves=['right'],
      foot='= K03. One eased swell, 0:14.21-0:16.71, no overshoot'),
    B('L06', '6', 18.6, '"To understand the scale": writing gathers at the cliff foot', d_L06, near=1.0, moves=['push', 'down', 'yaw_north'],
      foot='C3: descending push-in to 600 m out, 650 m up (0:16.8-0:20.0); yaw back to due west'),
    B('L07', '7', 21.5, "People's text: the ribbon, one sentence column, feathered top", d_L07, near=1.0, moves=['right'],
      foot='C3: at 600 m, ink 130 px; recognition text; the rest of the band is blank paper-light'),
    B('L08', '8', 25.73, 'About a tenth: the tidemark draws at one tenth of the wall', d_L08, near=1.0, moves=['right'],
      foot='C3: back at the wide (1,100 m); the tidemark draws left to right over 0:25.2-0:26.0'),
    B('L09', '9', 28.35, '"Let me say that again": a copy of the row starts to rise', d_L09, near=1.0, moves=['right'],
      foot='C3: held wide; the copy rises from the first tidemark on "again" (0:28.11)'),
    B('L10a', '10', 31.7, 'Copy after copy climbs the face (one continuous fill front)', d_L10a, near=1.0, moves=['right'],
      foot='C3: held wide; staggered launches, the fill front is one eased curve (0:28.2-0:35.2)'),
    B('L10b', '10', 35.0, 'More than ten: 10 rows + 2/3; other decks past the end', MB.d_K4, near=1.0, moves=['right'],
      foot='= K04'),
    B('L11', '11', 36.8, 'The same words, passing again and again', d_L11, near=1.0, moves=['push', 'down'],
      foot='C4 leg 1: descending push-in at the axial cap; the column moves under 300 px/s until 0:36.17'),
    B('L12', '12', 40.2, 'And here is what it does: the cloud rains', d_L12, near=1.0, moves=['down', 'tilt_down'],
      foot='C4 leg 2; the first beads left the base at 0:39.87, sliding down their threads over the new town'),
    B('L13', '13', 41.3, 'Every token goes to work: first landings, rooms warm', MB.d_K5, moves=['down', 'tilt_down'],
      foot='= K05'),
    B('L14a', '14', 43.35, 'A search lifts out of room 1 as a search bar', d_L14a, moves=['right'],
      foot='C5: truck north 13.5 m out, 50 mm; the bar rises over the street, out of frame by 0:43.8'),
    B('L14b', '14', 45.8, 'The written answer forms in the window opening', MB.d_K6, moves=['right'], foot='= K06'),
    B('L15', '15', 47.5, 'A voice becomes text: "Running late."', d_L15, moves=['right'],
      foot='C5: room 2; rings out by 0:45.5, beads in at 0:46.7; read 0:47.0-0:48.2'),
    B('L16', '16', 49.2, 'A long document, a summary', d_L16, moves=['right'],
      foot='C5: room 3; the page left by 0:47.0; summary read 0:48.5-0:50.0'),
    B('L17a', '17', 50.6, 'Words written in one language...', d_L17a, moves=['right'],
      foot='C5: room 4; the postcard line in handwriting, recognition text, in frame 0:50.0-0:51.2'),
    B('L17b', '17', 52.75, '...read in another: "I arrive / on Tuesday."', d_L17b, moves=['right', 'up'],
      foot='C5 into C6: the English read 0:52.7-0:53.9, 0.86 s after the line (round trip, §7)'),
    B('L18', '18', 53.25, 'And it all adds up: the jobs begin again', d_L18, moves=['up'],
      foot='C6 begins: under 1.5 m/s while room 4 is read; two rooms in frame (R4-8)'),
    B('L19', '19', 55.0, 'Millions of hours of speech become text', d_L19, moves=['up', 'tilt_down'],
      foot='C6: governed rise (19-49 m through this line); sound-rings over every street'),
    B('L20', '20', 57.6, 'Billions of searches answered: every roof in view', d_L20, moves=['up', 'pull'],
      foot='C6: 74-216 m through this line, retreating east over the quay'),
    B('L21', '21', 60.1, 'One stream does all of this', d_L20, moves=['up'], foot='C6 ends (244-255 m); every thread hangs from the one underside'),
    B('L22a', '22', 62.8, 'The electron stream: pulses leave the station', d_L22a, moves=['push', 'down'],
      foot='C7: glide west and settle; pulses on the 3 corridors, then the feeders, to the quay by 1:04.1'),
    B('L22b', '22', 64.1, '...the token stream: both flows reach the same buildings', MB.d_K8, moves=['push'], foot='= K08'),
    B('L23a', '23', 69.0, 'Humanity at this scale: rising through the break', d_L23, moves=['up'], near=1.0,
      foot='C8: rise through the rounded natural break over the river meadows (0.35/s, 1:07.6-1:10.05)'),
    B('L23b', '23', 71.5, 'Above the deck: decks over every inhabited place', d_L23, moves=['up', 'tilt_down'], near=1.0,
      foot='C8: above the deck top; the rise is governed by the nearest surface in view'),
    B('L24', '24', 73.3, 'Think about it (the hush)', d_L23, moves=['up'], near=1.0, foot='C8 into C9: 5-11 km up; music and beds drop out'),
    B('L25a', '25', 76.5, 'The industrial revolution: the lights multiply', d_L25a, moves=['up', 'back'], near=50.0,
      foot='C9: rising past 20 km, drifting east; decks faded (the past had no tokens)'),
    B('L25b', '25', 79.6, 'A cognitive revolution: honey cores inside the lights', MB.d_K9, moves=['back', 'down'], near=50.0, foot='= K09'),
    B('L25c', '25', 82.7, '"...cognitive power": time starts to run back below', d_L25c, moves=['down', 'tilt_down'], near=5.0,
      foot='C10: the deck over this coast thins (1:22.3-1:23.1) below the descending camera'),
    B('L26', '26', 85.1, 'What set this in motion? The thread down to one window', d_L26, moves=['down', 'push'], near=0.5,
      foot='C10: straight 45° descent due west; the thread converges on the window from the frame left'),
    B('L27a', '27', 87.0, 'The trail leads back: the 2017 building fills the frame', d_L27, moves=['push', 'down'], near=0.1,
      foot='C10: 135 mm; the second floor and its two lit casements (frame about 7.3 m wide)'),
    B('L27b', '27', 88.6, '...to a paper: the south window fills the frame', d_L27b, moves=['push'], near=0.02,
      foot='C10: the window fills the frame from 1:28.48; outer face crossed 1:29.56, inner face 1:29.84'),
    B('L28', '28', 90.4, 'Attention Is All You Need', d_L28, near=0.004, foot='C10 ends at 1:30.75; the title is 70 px from 1:30.33, read to 1:31.83'),
    B('L29a', '29', 95.0, 'Rising from the page, turning up to the room', office_board(BOARD_BASE), moves=['up', 'tilt_up', 'pull'], near=0.02,
      foot='C11: rise 1:31.7-1:34.7 with the 135 -> 65 mm zoom; tilt -45° -> -4° (1:31.7-1:36.4)'),
    B('L29b', '29', 96.6, 'The long hope: understand and translate', office_board(BOARD_BASE), moves=['push'], near=0.05,
      foot='C11: glide west to 5.5 m (1:34.2-1:36.8); the English is read 1:35.7-1:37.5'),
    B('L30', '30', 99.8, 'Predict the next word: "cup"', office_board(dict(BOARD_BASE, cup1=True)), moves=['right'], near=0.05,
      foot='C11: drift north along the board (<= 189 px/s while a sentence is read)'),
    B('L31', '31', 105.2, 'A new architecture around attention', office_board(dict(BOARD_BASE, cup1=True, glint=2)), moves=['right'], near=0.05,
      foot='C11: the drift peaks (253 px/s at 1:43.45) in this line, which has no text; fans glint from 1:44.79'),
    B('L32', '32', 110.4, 'Which earlier words mattered', MB.d_K11, moves=['right'], near=0.05, foot='= K11'),
    B('L33a', '33', 113.4, 'The Transformer was born; the old town\'s text pours in', d_L33a,
      moves=['pull'], near=0.05, foot='C12: backing east toward the north east window; the text streams in through both windows, past the camera'),
    B('L33b', '33', 116.0, '...learning from vast collections of text (from just outside)', d_L33b, moves=['pull'], near=0.02,
      foot='C12: just out through the north east window (reveal 1:54.5-1:55.5), looking back in'),
    B('L34', '34', 118.8, 'Today, it is the T in ChatGPT: light rises off the roof', d_L34, moves=['pull'], near=0.2,
      foot='C12: pulling back from the window (keeps it in frame); the seed cloud gathers at the frame top (the T is not drawn, §7)'),
    B('L35', '35', 123.0, 'One ability grew into another: the first drop', d_L35, moves=['back', 'up'], near=1.0,
      foot='C13: the pull-back east and up; the window low in frame, the newborn cloud high (0.42 x distance)'),
    B('L36', '36', 126.1, 'Agentic systems doing jobs: the deck swells', MB.d_K12, moves=['back'], near=1.0, foot='= K12'),
    B('L37', '37', 130.5, 'From 2017 to today: the river laid out ahead', d_L37, moves=['down'], near=0.5,
      foot='C14: exponential descent toward the opening block (2:06.5-2:14.3)'),
    B('L38', '38', 135.2, 'How to use it, and how to live through it', d_L38, moves=['push'], near=0.2,
      foot='C14: 17 m from the face, level with the 6th floor, slow drift (seated figures about 99 px)'),
    B('L39', '39', 137.9, 'We begin with a simple question', d_L39, moves=['push'], near=0.2,
      foot='C14: push 17 -> 8 m (2:16.5-2:18.7); the message read 2:17.56-2:19.66'),
    B('L40a', '40', 140.3, '"river" lifts out of the line', d_L40a, moves=['up'], near=0.2,
      foot='C15: crane up with the word from "turn" (2:19.66), east of it at 8/22 of its height, pitch 0°'),
    B('L40b', '40', 141.7, 'Turn a word into numbers and keep its meaning?', MB.d_K13, moves=['up'], near=0.5, foot='= K13'),
]
