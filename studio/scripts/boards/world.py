"""The one world of the film, built from the shot plan (rev 4, §2.1, §3, §5.1).

Units: metres. x east from the mid-city bridge, y north from the river's line
(the river's centre wanders a little south of y = 0), z up from sea level.
Everything here is deterministic: positions come from the plan's numbers, and
where the plan leaves a layout free (the city's blocks) a fixed hash decides,
so every board draws the same city.
"""
import math
import numpy as np
from shapely.geometry import Polygon as SPoly, Point as SPoint, box as SBox
from gpdraw import mix_hex

# ------------------------------------------------------------------ palette
# Stage: muted dusk (saturation ~0.4 of source, §2.2). Characters: their grammar colours.
P = dict(
    sky_top='#6F6B92', sky_mid='#958FB3', sky_low='#B5AAC0', afterglow='#DDB49A', haze='#A79FB5',
    sea='#4A4F64', sea_hi='#5D6178', river='#565C76', river_hi='#6A6B8B',
    land='#5B5758', land_far='#77707F', meadow='#5F6A5E', park='#5A6457', street='#4E4B4E',
    hills='#655E74', hills_far='#857D96',
    stone='#9C958D', stone_roof='#7E7974', stone_lit='#ADA59B',
    plaster=('#A89C84', '#A08A66', '#8C9581'), plaster_roof='#7C746A',
    brick='#7E5749', brick_roof='#6A5550', brick_dark='#6B4A3F',
    win_dark='#5E5960', win_lit='#B39D77', win_warm='#C49558',
    outline='#3F3A3D',
    cream='#F3E6C8', honey='#E8A94A', honey_deep='#8A5A14', warm_white='#FFF4E0', ink='#3A2E26',
    electric='#CFE0F2',
    deck_lit='#C8B8BF', deck_mid='#CFA978', deck_glow='#E2AC5E',
    # rev 4 (R4-10): the deck's underside is shaded deep honey, relative luminance <= 0.13
    # (#8A5A14 = 0.128); brighter honey only in soft pockets where tokens enter or leave
    # and along the cliff face, never behind must-read text
    deck_base='#8A5A14', deck_base_hz='#6E5560', deck_pocket='#B8802C', deck_cliffband='#9A661C',
    deck_line='#99681F',
    skin='#C09478', hair='#3B302C', sage_cloth='#86957A', blue_cloth='#56698A', warm_cloth='#9A6B55',
    desk='#6E5A4A', lamp='#B38A4A', lampglow='#D8B47A', plant='#5E7354', screen='#8A9AA8',
)

FACE, BASE, TOP = 1850.0, 600.0, 1400.0
DECK_X = (-3000.0, FACE)
DECK_Y = (-9000.0, 450.0)
BREAK_X, BREAK_Y = (-200.0, 800.0), (-500.0, 500.0)
FAR_DECKS = [(-1000.0, 650.0, 2500.0, 3500.0), (-1000.0, -450.0, 3750.0, 4700.0)]   # nearest corner (-1000, 2500); footprints NE of it (§2.1)
XW = 1651.0                     # the opening block's east face (hero window plane)
DORMER_X = 1720.0               # the dormer row's east face
ROOM1_Y = 221.8                 # dormer room 1's centre (rev 4: where C3-C4's drift lands, 0.5 m south of the frame centre)
ROOM_PITCH = 3.5               # rev 4 (R4-16): dormer rooms on a 3.5 m pitch, openings 2.4 m
CITY_NORTH = 450.0             # rev 4 (R4-3): the deck's north end is also the city's north edge
OFFICE = dict(xo=-700.0, xi=-700.3, xw=-708.3, ys=79.0, yn=84.0, floor=7.0, desk=7.75)
STATION = (-1600.0, 60.0)


def hsh(i, j, k=0):
    v = math.sin(i*12.9898+j*78.233+k*37.719)*43758.5453
    return v-math.floor(v)


def river_y(x):
    return -60.0+25.0*math.sin((x+1600.0)/700.0)


def river_w(x):
    if x > 1650:
        return 110.0+(x-1650)/200*50
    return 60.0+50.0*(x+1600)/3250


def haze(col, d, D=7000.0, to=None):
    return mix_hex(col, to or P['haze'], 1-math.exp(-max(d, 0)/D))


# ------------------------------------------------------------------ city layout
class Building:
    __slots__ = ('x0', 'x1', 'y0', 'y1', 'h', 'kind', 'col', 'roof', 'i', 'j')

    def __init__(self, x0, x1, y0, y1, h, kind, col, roof, i, j):
        self.x0, self.x1, self.y0, self.y1, self.h = x0, x1, y0, y1, h
        self.kind, self.col, self.roof, self.i, self.j = kind, col, roof, i, j

    @property
    def c(self):
        return np.array([(self.x0+self.x1)/2, (self.y0+self.y1)/2, self.h/2])


def _reserved(x0, x1, y0, y1):
    zones = [(1590, 1700, -40, 70),            # opening block and its street
             (1660, 1850, 150, 330),           # dormer row and quay
             (-715, -640, 62, 101),            # the 2017 building and the open lane in front of its east face
             (-1700, -1500, -40, 160),         # power station
             (1700, 1850, -9000, 9000)]        # quay apron
    for (a, b, c, d) in zones:
        if x1 > a and x0 < b and y1 > c and y0 < d:
            return True
    if x1 > BREAK_X[0] and x0 < BREAK_X[1] and y1 > BREAK_Y[0] and y0 < BREAK_Y[1]:
        return True
    if y1 > CITY_NORTH:                      # rev 4: north of the deck's end lies the bay's open shore
        return True
    for x in (x0, x1, (x0+x1)/2):
        yr, w = river_y(x), river_w(x)
        if y1 > yr-w/2-22 and y0 < yr+w/2+22:
            return True
    return False


def build_city():
    B = []
    # old town (brick), mid city (plaster), new town (pale stone)
    for i, x in enumerate(np.arange(-1240.0, 1700.0, 80.0)):
        for j, y in enumerate(np.arange(-1520.0, 1520.0, 80.0)):
            step = 80.0
            x0, x1, y0, y1 = x+9, x+step-9, y+9, y+step-9
            if (x0+x1)/2 < -300:
                # old town: finer grain, 2 x 2 brick buildings per block, narrow lanes
                for a in range(2):
                    for c in range(2):
                        bx0, bx1 = x0+a*31+(1.5 if a else 0), x0+a*31+31-(1.5 if not a else 0)
                        by0, by1 = y0+c*31+(1.5 if c else 0), y0+c*31+31-(1.5 if not c else 0)
                        if _reserved(bx0, bx1, by0, by1):
                            continue
                        hv2 = hsh(i*2+a, j*2+c, 7)
                        B.append(Building(bx0, bx1, by0, by1, 10.0+4.0*hv2, 'old', P['brick'], P['brick_roof'], 1000+i*2+a, j*2+c))
                continue
            if _reserved(x0, x1, y0, y1):
                continue
            cx = (x0+x1)/2
            hv = hsh(i, j)
            if cx < -300:
                kind, h = 'old', 10.0+4.0*hv
                col, roof = P['brick'], P['brick_roof']
            elif cx < 600:
                kind, h = 'mid', 15.0+9.0*hv
                col, roof = P['plaster'][int(hsh(i, j, 2)*3)], P['plaster_roof']
            else:
                kind, h = 'new', 22.0+6.0*hv      # roofs about 25 m, as the plan's camera checks assume
                col, roof = P['stone'], P['stone_roof']
            # big blocks split in two along y for a readable grain
            if hsh(i, j, 5) > 0.45:
                ym = (y0+y1)/2
                B.append(Building(x0, x1, y0, ym-4, h, kind, col, roof, i, 2*j))
                B.append(Building(x0, x1, ym+4, y1, h*(0.85+0.3*hsh(i, j, 6)), kind, col, roof, i, 2*j+1))
            else:
                B.append(Building(x0, x1, y0, y1, h, kind, col, roof, i, 2*j))
    # the coast's other towns (south along the coast, under the deck) and the bay towns (north-west)
    for j, y in enumerate(np.arange(-9000.0, -1600.0, 140.0)):
        for i, x in enumerate(np.arange(700.0, 1700.0, 140.0)):
            if hsh(i, j, 9) < 0.35:
                continue
            h = 8+14*hsh(i, j, 3)
            B.append(Building(x+15, x+115, y+15, y+115, h, 'town', P['plaster'][int(hsh(i, j, 4)*3)], P['plaster_roof'], 100+i, j))
    for k in range(260):
        a = hsh(k, 7)
        # along the bay shore, 2.6-6.5 km north
        yb = 2550+2100*a
        xs = shore_x(yb)
        x = xs-150-1000*hsh(k, 8)
        y = yb+200*(hsh(k, 11)-0.5)
        h = 8+12*hsh(k, 12)
        B.append(Building(x-50, x+50, y-50, y+50, h, 'bay', P['plaster'][k % 3], P['plaster_roof'], 300+k, k))
    # the three hero buildings as boxes for distant views (i < 0; close views draw them in sets.py)
    B.append(Building(1631.0, XW, -24.0, 42.0, 26.4, 'new', P['stone'], P['stone_roof'], -1, 0))          # opening block
    B.append(Building(1700.0, DORMER_X, ROOM1_Y-6, ROOM1_Y+16.5, 21.0, 'new', P['stone'], '#6E6670', -2, 0))  # dormer row
    B.append(Building(-712.0, -700.0, 70.0, 93.0, 11.5, 'old', P['brick'], P['brick_roof'], -3, 0))     # the 2017 building
    return B


def shore_x(y):
    """the coastline's x at latitude y (straight at the quay south of the river mouth,
    bending north-west into the bay north of it, §3)"""
    if y <= 450:
        return FACE
    if y <= 2600:
        return FACE-(y-450)/2150*950
    if y <= 6000:
        return 900-(y-2600)*0.62
    return 900-3400*0.62+min(y-6000, 30000)*0.25


CITY = build_city()


# ------------------------------------------------------------------ drawing helpers
def facing(cam, n, p):
    return np.dot(cam.pos-p, n) > 0


def box_faces(b, cam):
    """visible faces of a building box as (polygon, kind, normal)"""
    x0, x1, y0, y1, h = b.x0, b.x1, b.y0, b.y1, b.h
    F = []
    cand = [
        ([(x1, y0, 0), (x1, y1, 0), (x1, y1, h), (x1, y0, h)], 'e', (1, 0, 0)),
        ([(x0, y1, 0), (x0, y0, 0), (x0, y0, h), (x0, y1, h)], 'w', (-1, 0, 0)),
        ([(x1, y1, 0), (x0, y1, 0), (x0, y1, h), (x1, y1, h)], 'n', (0, 1, 0)),
        ([(x0, y0, 0), (x1, y0, 0), (x1, y0, h), (x0, y0, h)], 's', (0, -1, 0)),
        ([(x0, y0, h), (x1, y0, h), (x1, y1, h), (x0, y1, h)], 'r', (0, 0, 1)),
    ]
    for poly, k, n in cand:
        Pp = np.array(poly, float)
        if facing(cam, np.array(n, float), Pp.mean(axis=0)):
            F.append((Pp, k, n))
    return F


def shade(col, k):
    """east faces are in shade at dusk (sun in the west); others a touch lighter or darker"""
    return {'e': col, 'n': mix_hex(col, '#000000', 0.08), 's': mix_hex(col, '#FFFFFF', 0.05),
            'w': mix_hex(col, P['afterglow'], 0.25), 'r': None}[k]


def draw_city(cv, cam, maxd=9000, windows=True, warm=None, lit_frac=0.45, skip=None,
              outline_d=2500, win_ppm=3.5, haze_D=6000):
    """the city blocks. warm(b) -> True if a building's top rooms are warmed by tokens."""
    for b in CITY:
        c = b.c
        d = float(np.linalg.norm(c-cam.pos))
        if d > maxd:
            continue
        if skip and skip(b):
            continue
        cc = cam.to_cam(c)
        if cc[2] < -60:
            continue
        faces = box_faces(b, cam)
        if not faces:
            continue
        for (Pp, k, n) in faces:
            col = b.roof if k == 'r' else shade(b.col, k)
            col = haze(col, d, haze_D)
            ln = haze(P['outline'], d, haze_D) if d < outline_d else None
            cv.poly(Pp, fill=col, line=ln, w=1.6 if d > 600 else 2.2, depth=d+(0 if k == 'r' else 0.5), layer=5)
            if windows and k != 'r':
                ppm = cam.fpx/max(cam.to_cam(Pp.mean(axis=0))[2], 1)
                if ppm >= win_ppm:
                    draw_windows(cv, b, Pp, k, n, d, ppm, warm(b) if warm else False, lit_frac, haze_D)


def draw_windows(cv, b, Pp, k, n, d, ppm, warmed, lit_frac, haze_D):
    h = b.h
    floors = int(h // 3.3)
    if k in 'ew':
        a0, a1 = (b.y0, b.y1) if k == 'e' else (b.y1, b.y0)
        x = b.x1+0.05 if k == 'e' else b.x0-0.05
        mk = lambda s, z: (x, s, z)
    else:
        a0, a1 = (b.x1, b.x0) if k == 'n' else (b.x0, b.x1)
        yv = b.y1+0.05 if k == 'n' else b.y0-0.05
        mk = lambda s, z: (s, yv, z)
    L = abs(a1-a0)
    cols = int(L // 3.2)
    if cols < 1 or floors < 1:
        return
    sgn = 1 if a1 > a0 else -1
    big = ppm > 25
    for f in range(1, floors):
        z0 = f*3.3+0.9
        for c in range(cols):
            # lit windows in clusters (2 x 3 groups), about 45 %
            cl = hsh(b.i*7+c//3, b.j*5+f//2, 3)
            lit = cl < lit_frac
            if not lit and not big:
                continue
            s0 = a0+sgn*(L-cols*3.2)/2+sgn*(c*3.2+0.8)
            s1 = s0+sgn*1.6
            col = P['win_lit'] if lit else P['win_dark']
            if lit and warmed and f >= floors-2:
                col = P['win_warm']
            col = haze(col, d, haze_D)
            cv.poly([mk(s0, z0), mk(s1, z0), mk(s1, z0+1.8), mk(s0, z0+1.8)], fill=col, depth=d-0.2, layer=5)


def sky(cv, cam, alt=None, afterglow=True, dip=None, top=None):
    """the dusk sky as screen bands, behind everything (layer 0). Horizon from the pitch
    (and the dip below level at altitude)."""
    if alt is None:
        alt = cam.pos[2]
    if dip is None:
        dip = math.degrees(math.acos(6371000/(6371000+max(alt, 0)))) if alt > 0 else 0
    yh = 540+math.tan(math.radians(cam.pitch+dip))*cam.fpx
    X0, X1, Y0, Y1 = -400, 2320, -400, 1480
    cols = [P['sky_top'], P['sky_mid'], P['sky_low']]
    # bands from the top of the canvas to the horizon
    span = max(yh-Y0, 50)
    ys = [Y0, Y0+span*0.45, Y0+span*0.8, yh]
    for i in range(3):
        a, b = ys[i], ys[i+1]
        if b < Y0:
            continue
        cv.spoly([(X0, a), (X1, a), (X1, b), (X0, b)], fill=cols[i], layer=0, depth=1e12-i)
    if afterglow:
        g = max(0.04*cam.fpx, 30)
        cv.spoly([(X0, yh-g), (X1, yh-g), (X1, yh+2), (X0, yh+2)], fill=P['afterglow'], layer=0, depth=1e12-5)
        cv.spoly([(X0, yh-2.2*g), (X1, yh-2.2*g), (X1, yh-g), (X0, yh-g)], fill=mix_hex(P['afterglow'], P['sky_low'], 0.5),
                 layer=0, depth=1e12-4)
    # below the horizon: far land as a base tone (the world draws over it)
    cv.spoly([(X0, yh), (X1, yh), (X1, Y1), (X0, Y1)], fill=P['land_far'], layer=0, depth=1e12-6)
    return yh


def ground(cv, cam, extent=12000, sea=True, hills=True, river=True, meadows=True, haze_D=6000, cell=None):
    """land, sea, river, meadows and the western hills, tiled for haze."""
    cx, cy = cam.pos[0], cam.pos[1]
    # land tiles (coarse) for a haze gradient
    step = cell or max(300.0, min(1000.0, cam.pos[2]*1.0))
    xs = np.arange(-8000, 1850, step)
    for x in xs:
        x1 = min(x+step, 1850)
        for y in np.arange(-10000, 10000, step):
            y1 = y+step
            # clip to the coastline north of the river mouth
            if y > 450 and x > shore_x(y):
                continue
            xe = min(x1, shore_x(y1) if y1 > 450 else 1850)
            if xe <= x:
                continue
            d = math.hypot((x+xe)/2-cx, (y+y1)/2-cy)
            if d > extent:
                continue
            cv.poly([(x, y, 0), (xe, y, 0), (xe, y1, 0), (x, y1, 0)], fill=haze(P['land'], d, haze_D), depth=1e9+d, layer=1)
    if sea:
        # sea east of the coast and the bay
        ys = np.linspace(450, 9000, 30)
        shore = [(shore_x(y), y, 0) for y in ys]
        poly = [(1850, -12000, 0), (14000, -12000, 0), (14000, 12000, 0), (shore_x(9000)-6000, 12000, 0)] + shore[::-1]
        poly = [(1850, -12000, 0), (14000, -12000, 0), (14000, 12000, 0), (-6000, 12000, 0)] + \
               [(shore_x(y), y, 0) for y in np.linspace(9000, 450, 40)] + [(1850, 450, 0)]
        cv.poly(poly, fill=P['sea'], depth=1e9+30000, layer=1)
    # north of the city's edge (y +0.45 km) the bay's open shore: open ground, no buildings
    shore = [(-3000.0, CITY_NORTH, 0.04)]+[(shore_x(yy)-40, yy, 0.04) for yy in np.linspace(CITY_NORTH, 2400, 12)]+[(-3000.0, 2400.0, 0.04)]
    cv.poly(shore, fill=haze('#646A63', math.hypot(cx-1000, cy-1200), haze_D), depth=1e9-0.5, layer=1)
    if meadows:
        cv.poly([(BREAK_X[0], BREAK_Y[0], 0.05), (BREAK_X[1], BREAK_Y[0], 0.05), (BREAK_X[1], BREAK_Y[1], 0.05),
                 (BREAK_X[0], BREAK_Y[1], 0.05)], fill=haze(P['meadow'], math.hypot(300-cx, cy), haze_D),
                depth=1e9-1, layer=1)
    if river:
        draw_river(cv, cam, haze_D)
    if hills:
        draw_hills(cv, cam, haze_D)


def draw_river(cv, cam, haze_D=6000):
    xs = np.linspace(-8000, 1850, 160)
    north = [(x, river_y(x)+river_w(x)/2, 0.1) for x in xs]
    south = [(x, river_y(x)-river_w(x)/2, 0.1) for x in xs[::-1]]
    d = float(np.linalg.norm(np.array([0, -60, 0])-cam.pos))
    cv.poly(north+south, fill=P['river'], depth=1e9-2, layer=1)
    # a soft sky reflection strip down the middle
    mid = [(x, river_y(x)+river_w(x)*0.12, 0.12) for x in xs]
    mid2 = [(x, river_y(x)-river_w(x)*0.08, 0.12) for x in xs[::-1]]
    cv.poly(mid+mid2, fill=P['river_hi'], depth=1e9-3, layer=1)


def draw_hills(cv, cam, haze_D=6000):
    """the western hills: near ridge (behind the station, crest <= 170 m) and a far ridge"""
    for (x, hmax, col, D) in ((-3600, 165, P['hills'], 1e9-4), (-6500, 420, P['hills_far'], 1e9-3.5)):
        ys = np.linspace(-12000, 12000, 120)
        top = [(x+300*math.sin(y/900), y, hmax*(0.75+0.25*math.sin(y/1300+1.3))) for y in ys]
        poly = [(x+400, ys[-1], 0), (x+400, ys[0], 0)] + top
        cv.poly(poly, fill=col, depth=D-(x/1000), layer=1)


# ------------------------------------------------------------------ the deck
def billow(s, amp, k=0):
    """deterministic cumulus top edge: rounded bumps 120-300 m wide (fixed hash)"""
    i = math.floor(s/210.0)
    best = 0.0
    for j in (i-1, i, i+1):
        c = j*210.0+60*(hsh(j, 17)-0.5)
        w = 110+90*hsh(j, 18)
        u = (s-c)/w
        if abs(u) < 1:
            best = max(best, (0.45+0.55*hsh(j, 19))*math.sqrt(1-u*u))
    return amp*best


def _break_outline():
    """rev 4 (R4-4): the natural break's rounded outline: the clear 1 km square over the
    river meadows, corners of 300 m radius, walls bulging only outward, by up to 80 m"""
    (x0, x1), (y0, y1) = BREAK_X, BREAK_Y
    R, B = 300.0, 80.0
    pts = []
    def side(a, b, n):
        for s in np.linspace(0, 1, 14)[1:-1]:
            p = np.array(a)+(np.array(b)-np.array(a))*s
            pts.append(tuple(p+np.array(n)*B*math.sin(math.pi*s)))
    def arc(cx, cy, a0):
        for a in np.linspace(a0, a0+math.pi/2, 9):
            pts.append((cx+R*math.cos(a), cy+R*math.sin(a)))
    arc(x1-R, y0+R, -math.pi/2); side((x1, y0+R), (x1, y1-R), (1, 0))
    arc(x1-R, y1-R, 0.0);        side((x1-R, y1), (x0+R, y1), (0, 1))
    arc(x0+R, y1-R, math.pi/2);  side((x0, y1-R), (x0, y0+R), (-1, 0))
    arc(x0+R, y0+R, math.pi);    side((x0+R, y0), (x1-R, y0), (0, -1))
    return pts


BREAK_PTS = _break_outline()
BREAK_POLY = SPoly(BREAK_PTS)
T_BREAK_OPEN, T_BREAK_CLOSE = 47.0, 83.1


def break_at(t):
    """the break opens at 0:47.0 (camera level at the dormers) and closes as the deck
    thins in Act 3 (to 1:23.1); Act 4's deck has none"""
    return BREAK_POLY if T_BREAK_OPEN <= t < T_BREAK_CLOSE else None


def in_break(x, y, brk):
    return brk is not None and brk.contains(SPoint(x, y))


def under_deck(x, y, brk=None):
    return DECK_X[0] <= x <= DECK_X[1] and DECK_Y[0] <= y <= DECK_Y[1] and not in_break(x, y, brk)


def underside_col(d, dim=0.0, cliff=False, glow=0.0):
    c = P['deck_cliffband'] if cliff else P['deck_base']
    if glow:
        c = mix_hex(c, P['deck_pocket'], glow)
    c = haze(c, d, 14000.0, to=P['deck_base_hz'])
    return mix_hex(c, P['haze'], dim) if dim else c


def draw_deck(cv, cam, top=TOP, x=DECK_X, y=DECK_Y, brk=None, base=BASE, dim=0.0,
              haze_D=9000, cleared=None, cell=250.0, cliff_band=True, maxd=30000):
    """one cloud deck: its shaded underside (from below), top (from above), the side faces
    that face the camera and, when open, the break's soft inner walls.
    dim: 0 = this coast's deck; >0 for the far decks (mixed toward the sky haze)."""
    thick = top-base
    cz = cam.pos[2]
    def C(col, d):
        c = haze(col, d, haze_D)
        return mix_hex(c, P['haze'], dim) if dim else c
    x0, x1 = x
    y0, y1 = y
    # ---- the shaded underside (seen from below)
    if cz < base:
        cs = cell
        for xx in np.arange(x0, x1, cs):
            for yy in np.arange(y0, y1, cs):
                xa, xb, ya, yb = xx, min(xx+cs, x1), yy, min(yy+cs, y1)
                cxy = np.array([(xa+xb)/2, (ya+yb)/2, base])
                d = float(np.linalg.norm(cxy-cam.pos))
                if d > maxd:
                    continue
                cc = cam.to_cam(cxy)
                if cc[2] < -cs:
                    continue
                polys = [[(xa, ya), (xb, ya), (xb, yb), (xa, yb)]]
                if brk is not None:
                    bx = SBox(xa, ya, xb, yb)
                    if brk.intersects(bx):
                        g = bx.difference(brk)
                        if g.is_empty:
                            continue
                        gs = list(g.geoms) if hasattr(g, 'geoms') else [g]
                        polys = [list(gg.exterior.coords)[:-1] for gg in gs if gg.area > 1.0]
                band = cliff_band and dim == 0 and xb > x1-260
                if not band:
                    col = underside_col(d, dim)
                    for pg in polys:
                        cv.poly([(a, b, base) for (a, b) in pg], fill=col, depth=d+5000, layer=5)
                else:
                    # brighter honey along the cliff face, fading inward over 250 m in 25 m strips
                    for xs_ in np.arange(xa, xb, 25.0):
                        xe_ = min(xs_+25.0, xb)
                        wcl = min(max(((xs_+xe_)/2-(x1-250))/250, 0), 1)
                        cv.poly([(xs_, ya, base), (xe_, ya, base), (xe_, yb, base), (xs_, yb, base)],
                                fill=underside_col(d, dim, glow=0.55*wcl*wcl), depth=d+5000, layer=5)
                # underside billows: a soft, slightly lighter arc per cell (texture of a cumulus base)
                if d < 6000 and hsh(int(xx/cs), int(yy/cs), 1) > 0.35 and not (brk is not None and brk.intersects(SBox(xa, ya, xb, yb))):
                    ox, oy = (xa+xb)/2+cs*0.2*(hsh(int(xx), int(yy), 2)-0.5), (ya+yb)/2
                    arc = [(ox+cs*0.35*math.cos(a), oy+cs*0.3*math.sin(a), base-0.5) for a in np.linspace(0.3, math.pi-0.3, 9)]
                    cv.line(arc, underside_col(d, dim, glow=0.25), w=2.2 if d < 2500 else 1.6, depth=d+4999, layer=5)
    # ---- top (seen from above)
    if cz > top and thick > 3:
        cs = max(cell, 400.0)
        for xx in np.arange(x0, x1, cs):
            for yy in np.arange(y0, y1, cs):
                xa, xb, ya, yb = xx, min(xx+cs, x1), yy, min(yy+cs, y1)
                polys = [[(xa, ya), (xb, ya), (xb, yb), (xa, yb)]]
                if brk is not None:
                    bx = SBox(xa, ya, xb, yb)
                    if brk.intersects(bx):
                        g = bx.difference(brk)
                        if g.is_empty:
                            continue
                        gs = list(g.geoms) if hasattr(g, 'geoms') else [g]
                        polys = [list(gg.exterior.coords)[:-1] for gg in gs if gg.area > 1.0]
                cxy = np.array([(xa+xb)/2, (ya+yb)/2, top])
                d = float(np.linalg.norm(cxy-cam.pos))
                for pg in polys:
                    cv.poly([(a, b, top) for (a, b) in pg], fill=C(P['deck_lit'], d), depth=d-5000, layer=5)
                # soft billows on the top: irregular lumps (fixed hash), lit on their west side
                if d < 15000 and len(polys) == 1 and len(polys[0]) == 4:
                    ix, iy = int(math.floor(xx/cs)), int(math.floor(yy/cs))
                    for k in range(2):
                        if hsh(ix, iy, 30+k) < 0.45:
                            continue
                        ox = xa+(xb-xa)*(0.15+0.7*hsh(ix, iy, 32+k)); oy = ya+(yb-ya)*(0.15+0.7*hsh(ix, iy, 34+k))
                        rr = cs*(0.18+0.22*hsh(ix, iy, 36+k))
                        lump = [(ox+rr*math.cos(a)*(1+0.2*math.sin(3*a+k)), oy+rr*0.8*math.sin(a)*(1+0.15*math.cos(2*a+ix)), top+2)
                                for a in np.linspace(0, 2*math.pi, 16)]
                        cv.poly(lump, fill=C(mix_hex(P['deck_lit'], '#E6DCE0', 0.5), d), alpha=0.7, depth=d-5001, layer=5)
    # ---- side faces
    faces = []
    def lin(a, b):
        return np.linspace(a, b, max(2, int(abs(b-a)//40)+1))
    if cam.pos[0] > x1:   # east face (the cliff)
        faces.append(('e', [(x1, s) for s in lin(y0, y1)]))
    if cam.pos[0] < x0:
        faces.append(('w', [(x0, s) for s in lin(y1, y0)]))
    if cam.pos[1] > y1:   # north end
        faces.append(('n', [(s, y1) for s in lin(x1, x0)]))
    if cam.pos[1] < y0:
        faces.append(('s', [(s, y0) for s in lin(x0, x1)]))
    if brk is not None and thick >= 3:
        # the break's soft inner walls, each visible from the hole side of its own plane
        pts = BREAK_PTS+[BREAK_PTS[0]]
        cen = np.array([(BREAK_X[0]+BREAK_X[1])/2, (BREAK_Y[0]+BREAK_Y[1])/2])
        for i in range(len(pts)-1):
            a, b = np.array(pts[i]), np.array(pts[i+1])
            m = (a+b)/2
            n_in = cen-m; n_in /= np.linalg.norm(n_in)
            if np.dot(cam.pos[:2]-m, n_in) > 0:
                faces.append(('b', [tuple(a), tuple(b)]))
    for (k, pts) in faces:
        for i in range(len(pts)-1):
            (xa, ya), (xb, yb) = pts[i], pts[i+1]
            if cleared and cleared(xa, ya):
                continue
            mid = np.array([(xa+xb)/2, (ya+yb)/2, (base+top)/2])
            d = float(np.linalg.norm(mid-cam.pos))
            if d > 40000:
                continue
            cc = cam.to_cam(mid)
            if cc[2] < -200:
                continue
            sa = ya if k in 'ew' else xa
            sb = yb if k in 'ew' else xb
            ta = top+billow(sa, min(90, thick*0.12))
            tb = top+billow(sb, min(90, thick*0.12))
            if thick < 3:
                # the 2024 film (R4-5): the brightest line in the frame, a 2.8 px core with a soft glow to 12 px
                pa, pb = (xa, ya, base+1.2), (xb, yb, base+1.2)
                cv.line([pa, pb], C(P['honey'], d), w=12.0, alpha=0.35, depth=d+300, layer=5)
                cv.line([pa, pb], C(P['honey'], d), w=6.0, alpha=0.7, depth=d+299.9, layer=5)
                cv.line([pa, pb], P['warm_white'], w=2.8, depth=d+299.8, layer=5)
                continue
            z1 = base+thick*0.22
            z2 = base+thick*0.62
            def zt(z):
                return min(z, ta), min(z, tb)
            # the honey glow shows through the dusk light on every face (never a grey slab)
            cv.poly([(xa, ya, base), (xb, yb, base), (xb, yb, zt(z1)[1]), (xa, ya, zt(z1)[0])], fill=C(P['deck_glow'], d), depth=d+300, layer=5)
            if top > z1:
                cv.poly([(xa, ya, zt(z1)[0]), (xb, yb, zt(z1)[1]), (xb, yb, zt(z2)[1]), (xa, ya, zt(z2)[0])], fill=C(P['deck_mid'], d), depth=d+299.9, layer=5)
            if top > z2:
                cv.poly([(xa, ya, z2), (xb, yb, z2), (xb, yb, tb), (xa, ya, ta)], fill=C(P['deck_lit'], d), depth=d+299.8, layer=5)
            cv.line([(xa, ya, ta), (xb, yb, tb)], C('#E9DDD6', d), w=2.5, depth=d+299.7, layer=5)
            cv.line([(xa, ya, base), (xb, yb, base)], C('#EDC27C', d), w=2.5, depth=d+299.7, layer=5)


def draw_far_decks(cv, cam, top=TOP, dim=0.45):
    for (a, b, c, d) in FAR_DECKS:
        draw_deck(cv, cam, top=top, x=(a, b), y=(c, d), dim=dim, cell=500.0)


def deck_pocket(cv, cam, x, y, r, strength=1.0, base=BASE):
    """a soft brighter pocket in the shaded underside where tokens enter or leave"""
    if cam.pos[2] >= base:
        return
    d = float(np.linalg.norm(np.array([x, y, base])-cam.pos))
    for k, (rr, a) in enumerate(((1.0, 0.14),)):
        ell = [(x+r*rr*math.cos(q), y+r*rr*math.sin(q), base-0.3) for q in np.linspace(0, 2*math.pi, 16)]
        cv.poly(ell, fill=underside_col(d, glow=1.0), alpha=a*strength, depth=d+4998.5-k*0.01, layer=5)


# ------------------------------------------------------------------ tokens
BEAD_CAP_H = 117.0           # rev 4 (R4-11): a rain bead follows the word law only below 117 m


def bead_d(z):
    """a rain bead (no glyph): 1.15 x height / 48.9 below 117 m, capped at 2.75 m above it"""
    return 1.15*min(z, BEAD_CAP_H)/48.9


def glyph_bead_d(z):
    """a token that carries a glyph keeps the size of the word it came from"""
    return 1.15*z/48.9


def bead_fade(px):
    """a free-falling rain bead larger than 16 px fades out by 24 px"""
    return float(min(max((24.0-px)/8.0, 0.0), 1.0))


def fall_profile(zr):
    """height and speed of a falling bead against time since release (1.2 s, §2.1)"""
    L = BASE-zr
    lo, hi = 50.0, 5000.0
    for _ in range(60):
        vc = (lo+hi)/2
        T = 80/vc+40/(vc+10)+(L-60)/vc
        if T > 1.2:
            lo = vc
        else:
            hi = vc
    t1, t3 = 80/vc, 40/(vc+10)
    t2 = (L-60)/vc

    def f(tau):
        if tau <= t1:
            a = vc/t1; return BASE-0.5*a*tau*tau, a*tau
        if tau <= t1+t2:
            return BASE-40-vc*(tau-t1), vc
        u = tau-t1-t2; a = (vc-10)/t3
        return BASE-40-vc*t2-(vc*u-0.5*a*u*u), vc-a*u
    return f, vc


def draw_bead(cv, cam, p, dia, smear=0.0, glyph=None, font=None, layer=5, depth=None, alpha=1.0, fade=False):
    """a honey bead (warm-white centre) facing the camera. fade=True applies the size fade."""
    p = np.asarray(p, float)
    cc = cam.to_cam(p)
    if cc[2] <= cam.near:
        return
    pxs = dia*cam.fpx/cc[2]
    if fade:
        alpha = alpha*bead_fade(pxs)
        if alpha <= 0.02:
            return
    if depth is None:
        depth = float(np.linalg.norm(cc))
    if pxs < 4.5 and not glyph:
        cv.dot(p, P['honey'], max(2.0, pxs), layer=layer, depth=depth, alpha=alpha)
        return
    u = cam.right
    v = np.cross(cam.fwd, u)
    v = -v if v[2] < 0 else v
    r = dia/2
    ln = max(dia, min(dia+smear, 1.8*dia))
    half = (ln-dia)/2
    pts = []
    for a in np.linspace(0, math.pi, 9):
        pts.append(p+u*r*math.cos(a)+v*(half+r*math.sin(a)))
    for a in np.linspace(math.pi, 2*math.pi, 9):
        pts.append(p+u*r*math.cos(a)+v*(-half+r*math.sin(a)))
    cv.poly(pts, fill=P['honey'], depth=depth, layer=layer, alpha=alpha)
    if pxs > 8:
        rr = r*0.45
        pts2 = [p+u*rr*math.cos(a)+v*(rr*math.sin(a)+half*0.3) for a in np.linspace(0, 2*math.pi, 14)]
        cv.poly(pts2, fill=P['warm_white'], alpha=0.9*alpha, depth=depth-1e-4, layer=layer)


def draw_capsule(cv, cam, p, u, v, glyph, font, line_h, dia, layer=5, depth=None, measure=None):
    """a token capsule: honey, length = glyph width + 0.35 line height, ink glyph inside"""
    p, u, v = np.asarray(p, float), np.asarray(u, float), np.asarray(v, float)
    gw = font.width(glyph, line_h)
    L = gw+0.35*line_h
    r = dia/2
    half = max(L/2-r, 0)
    pts = []
    for a in np.linspace(-math.pi/2, math.pi/2, 10):
        pts.append(p+u*(half+r*math.cos(a))+v*r*math.sin(a))
    for a in np.linspace(math.pi/2, 3*math.pi/2, 10):
        pts.append(p+u*(-half+r*math.cos(a))+v*r*math.sin(a))
    if depth is None:
        depth = float(np.linalg.norm(cam.to_cam(p)))
    cv.poly(pts, fill=P['honey'], depth=depth, layer=layer)
    cw = max(half*0.9, r*0.4)
    pts2 = []
    for a in np.linspace(-math.pi/2, math.pi/2, 8):
        pts2.append(p+u*(cw+r*0.62*math.cos(a))+v*r*0.62*math.sin(a))
    for a in np.linspace(math.pi/2, 3*math.pi/2, 8):
        pts2.append(p+u*(-cw+r*0.62*math.cos(a))+v*r*0.62*math.sin(a))
    cv.poly(pts2, fill=P['warm_white'], depth=depth-1e-3, layer=layer)
    cv.text(glyph, font, p-v*line_h*0.28, u, v, line_h, P['ink'], layer=layer, depth=depth-2e-3, measure=measure)
    return 2*half+dia


def thread(cv, cam, x, y, ztop, zr, layer=5, alpha=0.3, nseg=8, col=None, minpx=2.0, wscale=0.35):
    """one active shaft's thread (rev 4, R4-11): a faint honey line from the base to its roof,
    25-35 % of a bead's brightness, 0.35 of the bead's diameter wide and at least 2 px"""
    zs = np.linspace(ztop, zr, nseg+1)
    for k in range(nseg):
        za, zb = zs[k], zs[k+1]
        pm = np.array([x, y, (za+zb)/2])
        cc = cam.to_cam(pm)
        if cc[2] <= cam.near:
            continue
        w = max(minpx, wscale*bead_d((za+zb)/2)*cam.fpx/cc[2])
        cv.line([(x, y, za), (x, y, zb)], col or P['honey'], w=min(w, 9.0), alpha=alpha, depth=float(np.linalg.norm(cc))+0.5, layer=layer)


def shaft_beads(cv, cam, x, y, zr, phase, ztop=BASE, layer=5, age=99.0, every=1, fade=True, dia=None):
    """a shaft's beads sliding down its thread: released 6 per second (every=2 halves it),
    each falling in the fixed 1.2 s; age = seconds since the shaft's first release"""
    f, vc = fall_profile(zr)
    for k in range(0, 8, every):
        tau = (phase+k/6.0) % (8/6.0)
        if tau < 0.0 or tau > 1.2 or tau > age:
            continue
        z, v = f(tau)
        z = z-(BASE-ztop)*(1-(z-zr)/(BASE-zr)) if ztop != BASE else z
        if z < zr:
            continue
        dd = dia if dia else bead_d(z)
        sway = 0.3*math.sin(tau*3+x*0.01)
        draw_bead(cv, cam, (x+sway, y, z), dd, smear=v/240.0, layer=layer, fade=fade)


def rain_shafts(select, brk=None, region=None):
    """shaft positions on each selected roof's footprint, lined up with the city grid:
    one at the roof's centre, two along the long axis on a large roof"""
    out = []
    for b in CITY:
        if b.i < 0 and b.i != -1 or not select(b):
            continue
        c = b.c
        if region and not region(c[0], c[1]):
            continue
        if not under_deck(c[0], c[1], brk):
            continue
        dx, dy = b.x1-b.x0, b.y1-b.y0
        if dx*dy > 3000:
            if dy >= dx:
                pts = [(c[0], b.y0+dy*0.25), (c[0], b.y0+dy*0.75)]
            else:
                pts = [(b.x0+dx*0.25, c[1]), (b.x0+dx*0.75, c[1])]
        else:
            pts = [(c[0], c[1])]
        for s, (x, y) in enumerate(pts):
            out.append((x, y, b.h, hsh(b.i, b.j, 40+s)*1.2, b))
    return out


CURTAIN_D = 2500.0


def thread_reads(cam, x, y, h, ztop=BASE, brk=None):
    """a thread is drawn only where it reads as rain from the cloud: its top is either on the
    underside in frame or enters through the frame's top edge where the underside itself is
    behind it (never out of open sky past the deck's end); its landing on a roof is in frame
    (below the frame's lower edge only while the camera looks up under the deck)"""
    rb = cam.px(np.array([x, y, h]))
    if rb[2] <= cam.near or rb[1] < -10 or not (-20 <= rb[0] <= 1940):
        return False
    if rb[1] > 1080 and cam.pitch <= 5.0:
        # its landing is below the frame: only when the camera looks up under the deck (line 12)
        # does a thread read as going down to roofs out of frame; otherwise it would seem to
        # fall onto whatever lies behind it (open shore, river, street)
        return False
    rt = cam.px(np.array([x, y, ztop]))
    if rt[2] > cam.near and -20 <= rt[0] <= 1940 and rt[1] >= 0:
        return True
    if ztop != BASE:
        return True
    # the point where the thread leaves the frame through its top edge
    lo, hi = h, ztop
    for _ in range(30):
        m = (lo+hi)/2
        q = cam.px(np.array([x, y, m]))
        if q[2] > cam.near and q[1] >= 0:
            lo = m
        else:
            hi = m
    pc = np.array([x, y, lo])
    dvec = pc-cam.pos
    if dvec[2] <= 0 or cam.pos[2] >= BASE:
        return False
    hit = cam.pos+dvec*(BASE-cam.pos[2])/dvec[2]
    return under_deck(hit[0], hit[1], brk)




def draw_rain(cv, cam, select, t=0.0, maxd=7000, age=99.0, every=1, region=None, brk=None,
              near_min=150.0, spacing=16.0, curtain=True, pockets=True, ztop=BASE, avoid=None, stats=None):
    """rev 4 rain (R4-11): every active shaft is a faint thread from the deck base to its roof
    with its beads sliding down it; threads stand >= `spacing` px apart at the base line on
    screen (nearest kept first); beyond 2.5 km the rain is a soft striated curtain card."""
    cand, far = [], {}
    for (x, y, h, ph, b) in rain_shafts(select, brk, region):
        dh = math.hypot(x-cam.pos[0], y-cam.pos[1])
        if dh < near_min or dh > maxd:
            continue
        if dh > CURTAIN_D:
            if curtain:
                key = (int(x//220), int(y//220))
                far[key] = max(far.get(key, 0), h)
            continue
        cand.append((dh, x, y, h, ph))
    cand.sort()
    grid = {}
    W2, H2 = 1152+40, 720+40
    n = 0
    for (dh, x, y, h, ph) in cand:
        top3 = np.array([x, y, ztop]); bot3 = np.array([x, y, h])
        ct, cb = cam.to_cam(top3), cam.to_cam(bot3)
        if ct[2] <= cam.near and cb[2] <= cam.near:
            continue
        def scr(c):
            return (c[0]/c[2]*cam.fpx, c[1]/c[2]*cam.fpx) if c[2] > cam.near else None
        st, sb = scr(ct), scr(cb)
        # off frame entirely?
        pts = [p for p in (st, sb) if p is not None]
        if st and sb:
            if (st[0] < -W2 and sb[0] < -W2) or (st[0] > W2 and sb[0] > W2) or (st[1] > H2 and sb[1] > H2) or (st[1] < -H2 and sb[1] < -H2):
                continue
        if not thread_reads(cam, x, y, h, ztop, brk):
            continue
        if avoid is not None:
            # no thread behind must-read text: test the thread's screen path against the box
            hit_ = False
            for z_ in np.linspace(h, ztop, 24):
                q = cam.px(np.array([x, y, z_]))
                if q[2] > cam.near and avoid[0] <= q[0] <= avoid[2] and avoid[1] <= q[1] <= avoid[3]:
                    hit_ = True
                    break
            if hit_:
                continue
        key = st if st is not None else sb
        gx, gy = int(key[0]//spacing), int(key[1]//spacing)
        clash = False
        for i in (-1, 0, 1):
            for j in (-1, 0, 1):
                for q in grid.get((gx+i, gy+j), ()):
                    if (q[0]-key[0])**2+(q[1]-key[1])**2 < spacing*spacing:
                        clash = True
                        break
        if clash:
            continue
        grid.setdefault((gx, gy), []).append(key)
        thread(cv, cam, x, y, ztop, h, alpha=0.3 if dh < 1200 else 0.3-0.1*min(1, (dh-1200)/1300))
        shaft_beads(cv, cam, x, y, h, ph+t, ztop=ztop, age=age, every=every)
        if pockets and dh < 1800 and ztop == BASE:
            deck_pocket(cv, cam, x, y, 22.0, 0.7)
        n += 1
    if stats is not None:
        stats['threads'] = n
    # the far rain: a soft, vertically striated curtain card under the base
    for (kx, ky), h in far.items():
        c = np.array([(kx+0.5)*220, (ky+0.5)*220, (h+ztop)/2])
        cc = cam.to_cam(c)
        if cc[2] <= 1:
            continue
        d = float(np.linalg.norm(cc))
        r = cam.right*95
        col = haze(P['honey'], d, 9000)
        # soft vertical striations only (overlapping translucent cards read as boxes)
        for k, s in enumerate((-0.7, -0.25, 0.2, 0.65)):
            p = c+cam.right*95*s
            cv.line([(p[0], p[1], h), (p[0], p[1], ztop)], col, w=2.5, alpha=0.08+0.04*hsh(kx, ky, 90+k), depth=d-0.1*k, layer=5)

def street_lanes():
    """open-ground lanes for rising words: street centrelines between blocks"""
    L = []
    for i, x in enumerate(np.arange(-1240.0, 1700.0, 80.0)):
        for j, y in enumerate(np.arange(-1520.0, 1520.0, 160.0)):
            if _reserved(x-4, x+4, y-4, y+4):
                continue
            L.append((x, y+40*hsh(i, j, 50), i, j))
    return L


LANES = street_lanes()


def draw_rising_words(cv, cam, density=0.5, zmax=590, maxd=6000, t=0.0, zmin=8.0, region=None, maxpx=26):
    """far rising words: cream dashes over streets, size = height / 48.9 (texture)"""
    for (x, y, i, j) in LANES:
        if hsh(i, j, 60) > density:
            continue
        if region and not region(x, y):
            continue
        for k in range(3):
            # exponential rise: heights spread evenly in log space
            u = (hsh(i, j, 61+k)+t*0.37) % 1.0
            z = zmin*math.exp(math.log(zmax/zmin)*u)
            p = np.array([x, y, z])
            d = float(np.linalg.norm(p-cam.pos))
            if d > maxd:
                continue
            lh = z/48.9
            wlen = lh*5.5
            cc = cam.to_cam(p)
            if cc[2] < 1:
                continue
            px = lh*cam.fpx/cc[2]
            if px > maxpx:  # near words are drawn as words by the board itself
                continue
            # a rising word is drawn only where the shaded underside (or the city) is behind it,
            # never floating against open sky past the deck's end
            dv = p-cam.pos
            if dv[2] > 0 and cam.pos[2] < BASE:
                hit = cam.pos+dv*(BASE-cam.pos[2])/dv[2]
                if not under_deck(hit[0], hit[1]):
                    continue
            a = p-cam.right*wlen/2
            b = p+cam.right*wlen/2
            cv.line([a, b], P['cream'], w=max(2.0, min(px*0.7, 14)), depth=d, layer=5, alpha=0.95)


# ------------------------------------------------------------------ electricity
def pylon_corridors():
    sx, sy = STATION
    ends = [(-1180.0, 400.0), (-1220.0, -80.0), (-1180.0, -760.0)]   # substations at the city's west edge (city north edge y +0.45 km)
    return [((sx+40, sy), e) for e in ends]


def draw_grid(cv, cam, pulses=False, phase=0.0, lit=True, maxd=12000):
    """pylon corridors (3, converging on the station), substations, feeders along main streets"""
    col_w = '#4A4650'
    for (a, b) in pylon_corridors():
        L = math.hypot(b[0]-a[0], b[1]-a[1])
        n = max(2, int(L//260))
        tops = []
        for k in range(n+1):
            u = k/n
            x, y = a[0]+(b[0]-a[0])*u, a[1]+(b[1]-a[1])*u
            d = float(np.linalg.norm(np.array([x, y, 20])-cam.pos))
            if d < maxd:
                cv.line([(x, y, 0), (x, y, 38)], haze(col_w, d), w=2.0, depth=d, layer=5)
                cv.line([(x, y-6, 30), (x, y+6, 30)], haze(col_w, d), w=2.0, depth=d, layer=5)
            tops.append((x, y, 30))
        # wires as a glow line >= 3 px (stylised)
        for k in range(len(tops)-1):
            pa, pb = np.array(tops[k]), np.array(tops[k+1])
            mid = (pa+pb)/2-np.array([0, 0, 4])
            d = float(np.linalg.norm(mid-cam.pos))
            cv.line([pa, mid, pb], haze('#8E9AAA', d, 9000), w=3.0, depth=d-1, layer=5)
            if pulses:
                u = (phase*1.7+k*0.37) % 1.0
                q = pa+(pb-pa)*u-np.array([0, 0, 4*(1-(2*u-1)**2)])
                e = pa+(pb-pa)*min(u+0.18, 1.0)
                cv.line([q, e], P['electric'], w=4.0, depth=d-2, layer=5, soft=0.3)
        # substation
        d = float(np.linalg.norm(np.array([b[0], b[1], 5])-cam.pos))
        cv.poly([(b[0]-25, b[1]-20, 0), (b[0]+25, b[1]-20, 0), (b[0]+25, b[1]-20, 8), (b[0]-25, b[1]-20, 8)],
                fill=haze('#6D6870', d), depth=d, layer=5)
    # feeders along the main streets (every 4th street), from the city edge to the quay
    for y in (-1160.0, -520.0, 120.0, 380.0):
        if abs(y-river_y(0)) < 120:
            continue
        xs = [x for x in np.arange(-1240, 1700, 40) if not (BREAK_X[0] <= x <= BREAK_X[1] and BREAK_Y[0] <= y <= BREAK_Y[1])]
        runs, cur = [], []
        for x in xs:
            if cur and x-cur[-1][0] > 50:
                runs.append(cur); cur = []
            cur.append((x, y, 8))
        runs.append(cur)
        for pts in runs:
            if len(pts) > 1:
                dmid = float(np.linalg.norm(np.array(pts[len(pts)//2])-cam.pos))
                cv.line(pts, haze('#9DB0C4' if lit else '#6E7480', dmid, 9000), w=3.0, depth=dmid, layer=5)
        if pulses:
            for k in range(14):
                u = (phase*0.8+k/14) % 1.0
                x = -1240+u*2940
                if BREAK_X[0] <= x <= BREAK_X[1] and BREAK_Y[0] <= y <= BREAK_Y[1]:
                    continue
                p = np.array([x, y, 8])
                d = float(np.linalg.norm(p-cam.pos))
                cv.line([p, p+np.array([60, 0, 0])], P['electric'], w=4.0, depth=d-1, layer=5, soft=0.3)
    for x in (-1080.0, -440.0, 520.0, 1160.0):
        pts = [(x, y, 8) for y in np.arange(-1500, CITY_NORTH, 80) if not (abs(y-river_y(x)) < river_w(x)/2+10)
               and not (BREAK_X[0] <= x <= BREAK_X[1] and BREAK_Y[0] <= y <= BREAK_Y[1])]
        segs, cur = [], []
        for p in pts:
            if cur and abs(p[1]-cur[-1][1]) > 90:
                segs.append(cur); cur = []
            cur.append(p)
        segs.append(cur)
        for s in segs:
            if len(s) > 1:
                dmid = float(np.linalg.norm(np.array(s[len(s)//2])-cam.pos))
                cv.line(s, haze('#9DB0C4' if lit else '#6E7480', dmid, 9000), w=3.0, depth=dmid, layer=5)


def draw_station(cv, cam, plume=True):
    sx, sy = STATION
    d = float(np.linalg.norm(np.array([sx, sy, 60])-cam.pos))
    hall = [(sx+40, sy-40, 0), (sx+40, sy+40, 0), (sx+40, sy+40, 34), (sx+40, sy-40, 34)]
    cv.poly(hall, fill=haze(P['brick_dark'], d), line=haze(P['outline'], d), w=2, depth=d, layer=5)
    for k in range(6):   # tall lit windows
        yy = sy-34+k*13
        cv.poly([(sx+40.2, yy, 8), (sx+40.2, yy+5, 8), (sx+40.2, yy+5, 28), (sx+40.2, yy, 28)], fill=haze(P['win_lit'], d), depth=d-1, layer=5)
    for k in range(4):
        yy = sy-30+k*20
        st = [(sx+20, yy-5, 30), (sx+20, yy+5, 30), (sx+20, yy+4, 180), (sx+20, yy-4, 180)]
        cv.poly(st, fill=haze('#7A6A66', d), line=haze(P['outline'], d), w=2, depth=d+5, layer=5)
    if plume:
        pts = []
        for a in np.linspace(0, 2*math.pi, 22):
            pts.append((sx+20, sy+40+90*math.cos(a)+40, 205+30*math.sin(a)+10*math.cos(3*a)))
        cv.poly(pts, fill=haze('#C9C3C8', d), alpha=0.75, depth=d+10, layer=5)
