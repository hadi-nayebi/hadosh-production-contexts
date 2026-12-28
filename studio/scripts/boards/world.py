"""The one world of the film, built from the shot plan (revision 6, §2.1, §3, §5.1).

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
    deck_base='#82550F', deck_base_hz='#6E5560', deck_pocket='#B8802C', deck_cliffband='#9A661C',
    deck_line='#99681F',
    skin='#C09478', hair='#3B302C', sage_cloth='#86957A', blue_cloth='#56698A', warm_cloth='#9A6B55',
    desk='#6E5A4A', lamp='#B38A4A', lampglow='#D8B47A', plant='#5E7354', screen='#8A9AA8',
)

FACE, BASE, TOP = 1850.0, 600.0, 1400.0
# revision 5 (R5-1): Google's deck has no visible end: its east edge is the cliff along the
# coast past both frame edges, its west edge 25 km inland, its north and south edges beyond the haze
DECK_X = (-25000.0, FACE)
DECK_Y = (-60000.0, 60000.0)
BREAK_X, BREAK_Y = (-200.0, 800.0), (-500.0, 500.0)
FAR_DECKS = []                  # revision 5: there are no other decks
XW = 1650.7                     # the opening block's east face (hero window plane; revision 5)
ROOM1_Y = 0.0                   # revision 5 (R5-10): rooms 1-4 are her block's top-floor flats on a 4.5 m pitch
ROOM_PITCH = 4.5
BLOCK = dict(y0=-9.0, y1=18.0, x0=1630.7, roof=25.5, floor=20.0, sill=20.7, head=23.3, w=2.8, win_z=22.0)
CITY_NORTH = 1e9               # revision 5: the city continues north along the bay (no edge at y +0.45 km)
OFFICE = dict(xo=-700.0, xi=-700.3, xw=-708.3, ys=79.0, yn=84.0, floor=7.0, desk=7.75)
STATION = (-500.0, -1100.0)     # revision 6 (R6-8): the old town's south edge; 220 m stacks
STACK_H = 220.0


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
    zones = [(1590, 1700, -40, 60),            # opening block and its street
             (-715, -640, 62, 101),            # the 2017 building and the open lane in front of its east face
             (-585, -415, -1160, -1040),       # power station (revision 6)
             (1700, 1850, -9000, 9000)]        # quay apron
    for (a, b, c, d) in zones:
        if x1 > a and x0 < b and y1 > c and y0 < d:
            return True
    if x1 > BREAK_X[0] and x0 < BREAK_X[1] and y1 > BREAK_Y[0] and y0 < BREAK_Y[1]:
        return True
    if y1 > 450 and x1 > shore_x(y1)-40:     # the bay's shore (revision 5: the city continues north)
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
    # revision 6 (R6-11): a lit hill village under the nearest gap in the deck over the hill crest
    for k in range(34):
        x = -4600.0+380*(hsh(k, 21)-0.5)
        y = 1500.0+300*(hsh(k, 22)-0.5)
        B.append(Building(x-12, x+12, y-9, y+9, 7+5*hsh(k, 23), 'village', P['plaster'][k % 3], P['plaster_roof'], 700+k, k))
    # the three hero buildings as boxes for distant views (i < 0; close views draw them in sets.py)
    B.append(Building(BLOCK['x0'], XW, BLOCK['y0'], BLOCK['y1'], BLOCK['roof'], 'new', P['stone'], P['stone_roof'], -1, 0))  # her block (6 storeys)
    B.append(Building(-712.0, -700.0, 70.0, 93.0, 11.5, 'old', P['brick'], P['brick_roof'], -3, 0))     # the 2017 building
    return B


def _shore_x7(y):
    if y <= 450:
        return FACE
    if y <= 2600:
        return FACE-(y-450)/2150*950
    if y <= 6000:
        return 900-(y-2600)*0.62
    x6 = 900-3400*0.62
    if y <= 30000:
        return x6-(y-6000)/math.tan(math.radians(25))
    return x6-24000/math.tan(math.radians(25))+min(y-30000, 30000)*0.25


def _coast_wiggle(y):
    """revision 8 (R8-13): a natural coastline away from the city: headlands and coves at 1.5-25 km scales; along the bay's
    south shore (which runs mostly east-west) the bumps are stronger, so they stand out across the line"""
    b = 1.0 if y < 6000.0 else 1.0+1.8*_smooth_s((y-6000.0)/4000.0)
    return (2600*math.sin(y/23000.0+0.7)+1400*b*math.sin(y/5100.0+2.1)+900*b*math.sin(y/2300.0+0.4)
            + 420*b*math.sin(y/1100.0+1.3)+160*math.sin(y/640.0+2.9))


def _smooth_s(u):
    u = min(max(u, 0.0), 1.0)
    return u*u*u*(10-15*u+6*u*u)


def shore_x(y):
    """the coastline's x at latitude y: the straight quay south of the river mouth, bending north-west into the bay north
    of it (§3; revision 7 R7-9: the bay's south shore 25 deg north of west for 24 km); revision 8 (R8-13): away from the
    city (north of 6 km, south of 12 km) the line is natural, with headlands and coves, and the bend at 6 km is rounded"""
    x = _shore_x7(y)
    if 4000.0 < y < 8000.0:                      # round the corner at 6 km (a blend of the two runs over 4 km)
        u = _smooth_s((y-4000.0)/4000.0)
        a = 900-(y-2600)*0.62
        b = (900-3400*0.62)-(y-6000)/math.tan(math.radians(25))
        x = a+(b-a)*u
    r = _smooth_s((y-6000.0)/6000.0) if y > 6000.0 else (_smooth_s((-2500.0-y)/9000.0) if y < -2500.0 else 0.0)
    return x+r*_coast_wiggle(y)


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
              outline_d=2500, win_ppm=3.5, haze_D=6000, tint=None):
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
                tc = tint(b) if tint else None
                if ppm >= win_ppm:
                    draw_windows(cv, b, Pp, k, n, d, ppm, warm(b) if warm else False, lit_frac, haze_D, tc)
                elif tc is not None and ppm > 0.5:
                    # far blocks: their lit windows as a few points in the block's colour of light
                    m = Pp.mean(axis=0)
                    for q in range(3):
                        if hsh(b.i, b.j, 170+q) < 0.6:
                            pp = Pp[0]+(Pp[1]-Pp[0])*(0.2+0.6*hsh(b.i, b.j, 173+q))+(Pp[3]-Pp[0])*(0.25+0.5*hsh(b.i, b.j, 176+q))
                            cv.dot(pp+np.array(n)*0.3, haze(tc, d, haze_D), 2.6, depth=d-0.3, layer=5)


def draw_windows(cv, b, Pp, k, n, d, ppm, warmed, lit_frac, haze_D, tc=None):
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
            if lit and tc is not None:
                col = tc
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
    # revision 8 (R8-19, V4-27): one smooth gradient from the top of the canvas to the horizon (thin steps, no bands),
    # warming into the afterglow at the horizon
    span = max(yh-Y0, 50)
    stops = [(0.0, P['sky_top']), (0.45, P['sky_mid']), (0.8, P['sky_low']), (1.0, P['sky_low'])]
    g = max(0.04*cam.fpx, 30) if afterglow else 0.0
    if afterglow:
        stops = [(0.0, P['sky_top']), (0.45, P['sky_mid']), (0.8, P['sky_low']), (1.0-2.2*g/span, P['sky_low']),
                 (1.0-g/span, mix_hex(P['afterglow'], P['sky_low'], 0.5)), (1.0, P['afterglow'])]
        stops = [(min(max(a, 0.0), 1.0), c) for a, c in stops]

    def scol(f):
        for (a, ca), (b, cb) in zip(stops[:-1], stops[1:]):
            if f <= b:
                return mix_hex(ca, cb, 0.0 if b <= a else (f-a)/(b-a))
        return stops[-1][1]
    N = 40
    for i in range(N):
        a, b = Y0+span*i/N, Y0+span*(i+1)/N
        if b < Y0:
            continue
        cv.spoly([(X0, a-0.6), (X1, a-0.6), (X1, b+0.6), (X0, b+0.6)], fill=scol((i+0.5)/N), layer=0, depth=1e12-i*0.01)
    if afterglow:
        cv.spoly([(X0, yh-3), (X1, yh-3), (X1, yh+2), (X0, yh+2)], fill=P['afterglow'], layer=0, depth=1e12-5)
    # below the horizon: far land as a base tone (the world draws over it)
    cv.spoly([(X0, yh), (X1, yh), (X1, Y1), (X0, Y1)], fill=P['land_far'], layer=0, depth=1e12-6)
    return yh


def ground(cv, cam, extent=12000, sea=True, hills=True, river=True, meadows=True, haze_D=6000, cell=None, land_col=None):
    """land, sea, river, meadows and the western hills, tiled for haze."""
    cx, cy = cam.pos[0], cam.pos[1]
    # land tiles (coarse) for a haze gradient
    step = cell or max(300.0, min(1000.0, cam.pos[2]*1.0))
    xs = np.arange(-8000, 1850, step)
    for x in xs:
        x1 = min(x+step, 1850)
        for y in np.arange(-10000, 10000, step):
            y1 = y+step
            # clip to the coastline (revision 8: natural south of 2.5 km too)
            sx = min(shore_x(y), shore_x(y1), 1850.0)
            if x > sx:
                continue
            xe = min(x1, sx)
            if xe <= x:
                continue
            d = math.hypot((x+xe)/2-cx, (y+y1)/2-cy)
            if d > extent:
                continue
            cv.poly([(x, y, 0), (xe, y, 0), (xe, y1, 0), (x, y1, 0)], fill=(land_col or haze(P['land'], d, haze_D)), depth=1e9+d, layer=1)
    if sea:
        # sea east of the coast and the bay
        ys = np.linspace(450, 9000, 30)
        shore = [(shore_x(y), y, 0) for y in ys]
        poly = [(1850, -12000, 0), (14000, -12000, 0), (14000, 12000, 0), (shore_x(9000)-6000, 12000, 0)] + shore[::-1]
        poly = [(14000, -12000, 0), (14000, 12000, 0), (-6000, 12000, 0)] + \
               [(min(shore_x(y), 1850.0), y, 0) for y in np.linspace(9000, -12000, 110)]
        cv.poly(poly, fill=P['sea'], depth=1e9+30000, layer=1)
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
    for (x, hmax, col, D) in ((-3600, 165, P['hills'], 1e9-4), (-6500, 150, P['hills_far'], 1e9-3.5)):   # crests <= 170 m (§5.1 #3)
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


def _gaps():
    """revision 6 (R6-11): three soft-edged gaps in the deck over the uninhabited hill crest
    (x -4 to -7 km, 1-2 km across); a lit hill village under the nearest"""
    out = []
    for (cx, cy, rx, ry, k) in ((-4600.0, 1500.0, 700.0, 520.0, 0), (-5600.0, -2600.0, 900.0, 640.0, 1), (-6500.0, 3900.0, 560.0, 800.0, 2)):
        pts = [(cx+rx*math.cos(a)*(1+0.12*math.sin(3*a+k)), cy+ry*math.sin(a)*(1+0.1*math.cos(2*a+k))) for a in np.linspace(0, 2*math.pi, 40)[:-1]]
        out.append(SPoly(pts))
    return out


GAPS = _gaps()
from shapely.ops import unary_union as _uu   # noqa: E402
GAPS_U = _uu(GAPS)


def _gaps_top():
    """revision 8.1 (R81-4, V5-04, story lines 23-24): the hill gaps as the region view draws them from above the deck
    (above_deck only; 1:10.4-1:16): each the gap stretched 1.5-1.6 x east-west (along the line of sight) and 1.35 x
    north-south, with two smaller lobes on its flanks, so seen from 3-12 km at 20-30 deg down it is a broad irregular
    opening (about 1 : 1 on screen), not a thin lens (the round gaps foreshortened to 3 : 1 lenses read as boats or
    canoes; stretched 2.5 x they read as long slashes);
    its east end stays where the gap's was. The under-deck shots keep GAPS"""
    out = []
    for gi, g in enumerate(GAPS):
        b = g.bounds
        cx, cy = g.centroid.x, g.centroid.y
        rx, ry = (b[2]-b[0])/2, (b[3]-b[1])/2
        sx = (1.5, 1.6, 1.5)[gi]
        rx2 = rx*sx
        ry = ry*1.35
        cx2 = cx-(rx2-rx)*0.8
        main = SPoly([(cx2+rx2*math.cos(a)*(1+0.10*math.sin(3*a+gi)+0.06*math.sin(5*a+2*gi)),
                       cy+ry*math.sin(a)*(1+0.12*math.cos(2*a+gi)+0.05*math.sin(4*a))) for a in np.linspace(0, 2*math.pi, 64)[:-1]])
        lobes = []
        for k, (fx, fy, fr) in enumerate(((-0.45, 0.75, 0.55), (0.25, -0.8, 0.45))):
            lx, ly, lr = cx2+fx*rx2, cy+fy*ry, fr*ry
            lobes.append(SPoly([(lx+lr*1.6*math.cos(a)*(1+0.1*math.sin(3*a+k)), ly+lr*math.sin(a)) for a in np.linspace(0, 2*math.pi, 32)[:-1]]))
        out.append(_uu([main]+lobes).buffer(120, 8).buffer(-120, 8).simplify(15))
    return out


GAPS_TOP = _gaps_top()
GAPS_TOP_U = _uu(GAPS_TOP)
VILLAGE = (-4600.0, 1500.0)
T_BREAK_OPEN, T_BREAK_CLOSE = 47.0, 83.1


def break_at(t):
    """the break opens at 0:47.0 (camera level at the dormers) and closes as the deck
    thins in Act 3 (to 1:23.1); Act 4's deck has none"""
    return BREAK_POLY if T_BREAK_OPEN <= t < T_BREAK_CLOSE else None


def in_break(x, y, brk):
    return (brk is not None and brk.contains(SPoint(x, y))) or (x < -3500 and GAPS_U.contains(SPoint(x, y)))


def under_deck(x, y, brk=None):
    return DECK_X[0] <= x <= DECK_X[1] and DECK_Y[0] <= y <= DECK_Y[1] and not in_break(x, y, brk)


def underside_col(d, dim=0.0, cliff=False, glow=0.0):
    c = P['deck_cliffband'] if cliff else P['deck_base']
    if glow:
        c = mix_hex(c, P['deck_pocket'], glow)
    c = haze(c, d, 14000.0, to=P['deck_base_hz'])
    return mix_hex(c, P['haze'], dim) if dim else c


# revision 8.1 (R81-1, V5-01): the lobes' lit bellies at half their revision 6 strength (0.32 -> 0.16), everywhere, so
# the underside's brightest texture behind cream text stays under the 4.5:1 limit by itself; the relief (the creases)
# is unchanged. This, the text's light cream (timeline.CREAM_LIGHT) and the soft closing rain replace revision 8's clear
# zone, which held the lobes flat and dark in an ellipse round each text (read as a disc, a spotlight or a banner)
BELLY_A = 0.16


def lod_cells(cam, x0, x1, y0, y1, z, cell, k=0.12, maxd=60000.0, root=8000.0):
    """quadtree cells on the plane z: a cell is split while it is larger than
    max(cell, k x its distance) (revision 5: the deck has no end, so the tiling grows
    with distance). Cells behind the camera or wholly off the frame are dropped."""
    out = []
    W2, H2 = 1250.0, 760.0

    def visible(xa, xb, ya, yb):
        pts = np.array([[xa, ya, z], [xb, ya, z], [xb, yb, z], [xa, yb, z]])
        c = cam.to_cam(pts)
        if np.all(c[:, 2] <= 0):
            return False
        if np.any(c[:, 2] <= 1.0):
            return True
        sx = c[:, 0]/c[:, 2]*cam.fpx; sy = c[:, 1]/c[:, 2]*cam.fpx
        return not (np.all(sx < -W2) or np.all(sx > W2) or np.all(sy < -H2) or np.all(sy > H2))

    def rec(xa, xb, ya, yb):
        cx, cy = (xa+xb)/2, (ya+yb)/2
        size = max(xb-xa, yb-ya)
        # distance from the camera to the nearest point of the cell
        nx = min(max(cam.pos[0], xa), xb); ny = min(max(cam.pos[1], ya), yb)
        dn = math.sqrt((nx-cam.pos[0])**2+(ny-cam.pos[1])**2+(z-cam.pos[2])**2)
        if dn > maxd or not visible(xa, xb, ya, yb):
            return
        if size > max(cell, k*dn)*1.01:
            hx, hy = (xb-xa)/2, (yb-ya)/2
            for (a, b) in ((xa, ya), (xa+hx, ya), (xa, ya+hy), (xa+hx, ya+hy)):
                rec(a, a+hx, b, b+hy)
            return
        out.append((xa, xb, ya, yb, math.sqrt((cx-cam.pos[0])**2+(cy-cam.pos[1])**2+(z-cam.pos[2])**2)))
    for xa in np.arange(x0, x1, root):
        for ya in np.arange(y0, y1, root):
            rec(xa, min(xa+root, x1), ya, min(ya+root, y1))
    return out


def _cell_polys(xa, xb, ya, yb, brk):
    polys = [[(xa, ya), (xb, ya), (xb, yb), (xa, yb)]]
    holes = brk
    if xa < -3500:
        holes = GAPS_U if brk is None else brk.union(GAPS_U)
    if holes is not None:
        bx = SBox(xa, ya, xb, yb)
        if holes.intersects(bx):
            g = bx.difference(holes)
            if g.is_empty:
                return []
            gs = list(g.geoms) if hasattr(g, 'geoms') else [g]
            polys = [list(gg.exterior.coords)[:-1] for gg in gs if gg.area > 1.0]
    return polys


def underside(cv, cam, brk=None, base=BASE, cell=150.0, maxd=60000.0, avoid=None, wisps=True, cleared=None,
              x=DECK_X, y=DECK_Y):
    """the shaded underside seen from below (revision 5, R5-25 / F35): soft hanging lobes of
    deep honey (luminance 0.13 or less; lobes are darker creases, never lighter than the base),
    glow pockets only where tokens enter or leave (drawn by the flows), vapour wisps under the
    base nearby, hazing toward a dark muted lavender with distance. It lies on layer 1, under
    everything that stands below the base (hills, buildings, flows always occlude it)."""
    if cam.pos[2] >= base:
        return
    for (xa, xb, ya, yb, d) in lod_cells(cam, x[0], x[1], y[0], y[1], base, cell, k=0.10, maxd=maxd):
        if cleared and cleared((xa+xb)/2, (ya+yb)/2):
            continue
        polys = _cell_polys(xa, xb, ya, yb, brk)
        if not polys:
            continue
        cliffw = 0.0
        if xb > x[1]-260:
            cliffw = min(max(((xa+xb)/2-(x[1]-260))/260, 0), 1)
        col = underside_col(d, glow=0.35*cliffw*cliffw)
        for pg in polys:
            cv.poly([(a, b, base) for (a, b) in pg], fill=col, depth=2e9+d, layer=1)
        # hanging lobes: one or two rounded darker creases per cell (fixed hash), nearer cells only
        size = xb-xa
        if d < 9000 and len(polys) == 1 and len(polys[0]) == 4:
            ix, iy = int(math.floor(xa/size)), int(math.floor(ya/size))
            for k in range(2):
                if hsh(ix, iy, 140+k) < 0.25:
                    continue
                ox = xa+size*(0.2+0.6*hsh(ix, iy, 142+k)); oy = ya+size*(0.2+0.6*hsh(ix, iy, 144+k))
                rr = size*(0.22+0.2*hsh(ix, iy, 146+k))
                dk = mix_hex(col, '#3E2808', 0.30)
                # the lobe's shadowed rim: a crescent on its sunward (west) side
                cres = [(ox+rr*math.cos(q)*(1+0.12*math.sin(3*q+k)), oy+rr*0.85*math.sin(q), base-0.4)
                        for q in np.linspace(0.55*math.pi, 1.45*math.pi, 12)]
                cres += [(ox-rr*0.55*math.cos(q-math.pi), oy+rr*0.6*math.sin(q), base-0.4)
                         for q in np.linspace(1.4*math.pi, 0.6*math.pi, 10)]
                cv.poly(cres, fill=dk, alpha=0.7, depth=2e9+d-1, layer=1)
                # revision 6 (R6-22): each lobe's lit belly, a soft lighter pocket beside its crease
                belly = [(ox+rr*0.55*math.cos(q)+rr*0.25, oy+rr*0.5*math.sin(q), base-0.5) for q in np.linspace(0, 2*math.pi, 12)]
                cv.poly(belly, fill=mix_hex(col, P['deck_pocket'], 0.45), alpha=BELLY_A, depth=2e9+d-1.5, layer=1)
        if wisps and d < 3500 and hsh(int(xa), int(ya), 150) > 0.55 and len(polys) == 1:
            wz = base-12-25*hsh(int(xa), int(ya), 151)
            wy = (ya+yb)/2; wx = xa+size*hsh(int(xa), int(ya), 152)
            L = size*0.8
            pts = [(wx+L*(s-0.5), wy+0.15*L*math.sin(4*s+xa), wz+3*math.sin(6*s)) for s in np.linspace(0, 1, 10)]
            cv.line(pts, mix_hex(col, P['deck_base_hz'], 0.35), w=3.0, alpha=0.35, depth=2e9+d-2, layer=1, soft=0.5)


FACE_STOPS = [(0.0, '#E2AC5E'), (0.18, '#E3B36C'), (0.45, '#DDB48A'), (0.75, '#D3B7A8'), (1.0, '#CDBBC0')]


def face_col(f):
    """the cliff face is one material: a smooth honey glow from the base fading into the dusk light
    toward the billowed top (no flat bands)"""
    for (a, ca), (b, cb) in zip(FACE_STOPS[:-1], FACE_STOPS[1:]):
        if f <= b:
            return mix_hex(ca, cb, (f-a)/(b-a))
    return FACE_STOPS[-1][1]


def cliff_face(cv, cam, top, base=BASE, haze_D=9000, glint=None, ylim=None):
    """the deck's east face (the cliff) along the whole coast, seen from the sea: one smooth honey
    gradient in 16 strips, the top edge marked by billows against the sky. top < base + 3 m: the
    2024 film, the brightest line in the frame (2.8 px core, glow to 12 px), with an optional glint
    (y of its head) running along it."""
    if cam.pos[0] <= FACE+1:
        return
    D = cam.pos[0]-FACE
    half = D*18.0/cam.focal*1.25+300
    ya, yb = (cam.pos[1]-half, cam.pos[1]+half) if ylim is None else ylim
    n = max(24, int((yb-ya)/25))
    ys = np.linspace(ya, yb, n)
    thick = top-base
    d = math.hypot(D, (base+top)/2-cam.pos[2])

    def C(c):
        return haze(c, d, haze_D)
    if thick < 3:
        pa, pb = (FACE, ya, base+1.2), (FACE, yb, base+1.2)
        cv.line([pa, pb], C(P['honey']), w=12.0, alpha=0.35, depth=d+300, layer=5)
        cv.line([pa, pb], C(P['honey']), w=6.0, alpha=0.7, depth=d+299.9, layer=5)
        cv.line([pa, pb], P['warm_white'], w=2.8, depth=d+299.8, layer=5)
        if glint is not None:
            for k, (L, a, w, sf) in enumerate(((300, 0.7, 30, 0.45), (140, 0.9, 16, 0.2), (50, 1.0, 8, 0.0))):
                cv.line([(FACE+1, glint-L, base+1.2), (FACE+1, glint, base+1.2)], P['warm_white'], w=w, alpha=a,
                        depth=d+299-k*0.01, layer=5, soft=sf)
        return
    amp = min(34.0, thick*0.12)        # revision 8 (R8-5): crowns within 47 px of the mean top on "tenth"
    tops = np.array([top+billow(yy, amp) for yy in ys])
    S_ = 16
    for i in range(S_):
        f0, f1 = i/S_, (i+1)/S_
        lo = base+thick*f0
        hi = base+thick*f1
        zl = np.minimum(lo, tops); zh = np.minimum(hi if i < S_-1 else 1e9, tops)
        pts = [(FACE, yy, z) for yy, z in zip(ys, zl)]+[(FACE, yy, z) for yy, z in zip(ys[::-1], zh[::-1])]
        cv.poly(pts, fill=C(face_col((f0+f1)/2)), depth=d+300-i*0.01, layer=5)
    # revision 6 (R6-1, R6-22): cumulus columns up the face, lit and shaded in turn (luminance varies
    # 6 % or more at 40-120 px), each topped by a rounded head, so a camera sliding past registers
    gc = 64.0
    for ic in range(int(math.floor(ya/gc)), int(math.ceil(yb/gc))+1):
        hv = hsh(ic, 3, 181)
        if thick < 60:
            break
        y0c = ic*gc+gc*0.3*(hsh(ic, 4, 182)-0.5)
        wc = gc*(0.55+0.35*hsh(ic, 5, 183))
        tz = top+billow(y0c, amp)
        zt = base+(tz-base)*(0.55+0.4*hsh(ic, 6, 184))
        lite = hv > 0.5
        colc = C(mix_hex(face_col(0.4), '#F6E9DA' if lite else '#9A6C46', 0.35 if lite else 0.22))
        al = 0.24 if lite else 0.2
        lean = gc*0.35*(hsh(ic, 7, 185)-0.5)
        col_pts = [(FACE+0.4, y0c-wc*0.62, base+4)]+[(FACE+0.4, y0c+lean+wc/2*math.cos(q)*(1+0.15*math.sin(5*q+ic)), zt+wc*0.5*math.sin(q))
                                                    for q in np.linspace(math.pi, 0, 11)]+[(FACE+0.4, y0c+wc*0.62, base+4)]
        cv.poly(col_pts, fill=colc, alpha=al, depth=d+299.8-0.001*(ic % 7), layer=5)
    # the face reads as cloud: soft cumulus bulges across it (lighter domes with a shadowed crease
    # under each, fixed hash), denser toward the top
    gy = 170.0
    for iy in range(int(math.floor(ya/gy)), int(math.ceil(yb/gy))+1):
        for iz in range(int(thick//120)+1):
            hv = hsh(iy, iz, 165)
            if hv < 0.35:
                continue
            yy = iy*gy+gy*0.6*(hsh(iy, iz, 166)-0.5)
            zc = base+60+iz*120+40*hsh(iy, iz, 167)
            tz = top+billow(yy, amp)
            if zc > tz-60:
                continue
            f = (zc-base)/max(thick, 1)
            r = 55+55*hsh(iy, iz, 168)
            lite = C(mix_hex(face_col(f), '#F4E8DC', 0.28))
            dark = C(mix_hex(face_col(f), '#8C6648', 0.16))
            dome = [(FACE+0.6, yy+r*1.25*math.cos(q), zc+r*0.75*math.sin(q)) for q in np.linspace(0.0, math.pi, 12)]
            crease = [(FACE+0.6, yy+r*1.25*math.cos(q), zc+r*0.2*math.sin(q)) for q in np.linspace(math.pi, 2*math.pi, 10)]
            cv.poly(dome, fill=lite, alpha=0.42, depth=d+299.75, layer=5)
            cv.line(crease, dark, w=4.0, alpha=0.55, depth=d+299.74, layer=5)
    # soft rounded lumps just under the top edge (cumulus), lit on top
    kt = min(max((thick-3.0)/57.0, 0.0), 1.0)     # animatic v5: the lumps shrink and fade with a thin face (G9 0:13.7)
    for j, yy in enumerate(ys[::3]):
        if hsh(int(yy//60), 3, 160) < 0.5 or kt <= 0:
            continue
        tz = top+billow(yy, amp)
        r = (30+30*hsh(int(yy//60), 4, 161))*(0.3+0.7*kt)
        lump = [(FACE+0.5, yy+r*1.6*math.cos(q), tz-r*1.1+r*0.7*math.sin(q)) for q in np.linspace(0, math.pi, 10)]
        cv.poly(lump, fill=C('#D9C3B8'), alpha=0.5*kt, depth=d+299.7, layer=5)
    cv.line([(FACE, yy, z) for yy, z in zip(ys, tops)], C('#E9DDD6'), w=2.5, depth=d+299.6, layer=5)
    # revision 8 (R8-19, V4-16): the base is cloud, never a ruler line: lobes hanging 15-40 m under it every 60-150 m,
    # with a few wisps
    # animatic v5 (G9 0:13.7): the lobes hang in proportion to the deck's thickness below 40 m (they vanished in one
    # drawing when the sinking face reached 3 m, where the face stops being drawn); a 2.4 m film carries none
    kl = min(max((thick-3.0)/37.0, 0.0), 1.0)
    yy = math.floor(ya/105.0)*105.0 if kl > 0 else yb
    k = 0
    while yy < yb:
        ix = int(round(yy/105.0))
        w_ = 60.0+90.0*hsh(ix, 7, 191)
        dz = (15.0+25.0*hsh(ix, 8, 192))*(0.4+0.6*kl)
        yc = yy+30.0*(hsh(ix, 9, 193)-0.5)
        lobe = [(FACE+0.3, yc+w_/2*math.cos(q), base+2.0-dz*math.sin(q)) for q in np.linspace(0, math.pi, 12)]
        cv.poly(lobe, fill=C(mix_hex(face_col(0.0), P['deck_cliffband'], 0.45)), alpha=0.92*kl, depth=d+300.2, layer=5)
        if hsh(ix, 10, 194) > 0.7:
            wz = base-dz-6.0-8.0*hsh(ix, 11, 195)
            cv.line([(FACE+0.3, yc-w_*0.6+w_*1.2*s_, wz+3*math.sin(5*s_+ix)) for s_ in np.linspace(0, 1, 8)],
                    C(face_col(0.05)), w=3.0, alpha=0.35*kl, depth=d+300.3, layer=5, soft=0.5)
        yy += 105.0
    cv.line([(FACE, ya, base), (FACE, yb, base)], C('#EDC27C'), w=2.0, alpha=0.35, depth=d+299.6, layer=5)


def deck_top_surface(cv, cam, top, brk=None, cell=300.0, maxd=60000.0, haze_D=30000, x=DECK_X, y=DECK_Y, cleared=None, alpha=1.0, fill=True):
    """the deck top seen from above: soft dusk-lit cumulus with honey showing through. Drawn after
    everything under the deck (it hides it), so its depths are pushed to the front of layer 5."""
    if cam.pos[2] <= top or alpha <= 0.01:
        return
    # revision 6 (R6-4): one drawing model at every thickness: the thinner the deck, the more its top is
    # the bright honey film (2.4 m: the brightest field in frame), never absent
    film = 1.0-min(max((top-BASE-2.4)/260.0, 0.0), 1.0)
    base_col = mix_hex(mix_hex(P['deck_lit'], P['deck_glow'], 0.35), '#F4C477', 0.9*film)
    for (xa, xb, ya, yb, d) in lod_cells(cam, x[0], x[1], y[0], y[1], top, cell, k=0.12, maxd=maxd):
        if cleared and cleared((xa+xb)/2, (ya+yb)/2):
            continue
        polys = _cell_polys(xa, xb, ya, yb, brk)
        col = haze(base_col, d, haze_D*(1+1.5*film))
        if fill:
            for pg in polys:
                cv.poly([(a, b, top) for (a, b) in pg], fill=col, alpha=alpha, depth=-1e6+d, layer=5)
            # revision 8.1 (R81-4, V5-04): the thin deck has no hill gaps (a 2.4 m film carries no 1-2 km holes; they read as
            # dark puddles on the 2024 film): the film closes over them, and they open only as the deck thickens past
            # about 60-320 m in the swell (one ease), never in one drawing
            gk = 1.0-min(max((top-BASE-60.0)/260.0, 0.0), 1.0)
            if gk > 0.005 and xa < -3500 and GAPS_U.intersects(SBox(xa, ya, xb, yb)):
                bx = SBox(xa, ya, xb, yb)
                for gg in GAPS:
                    hole = gg.intersection(bx)
                    for hp in getattr(hole, 'geoms', [hole]):
                        if hp.is_empty or not hasattr(hp, 'exterior'):
                            continue
                        cv.poly([(a, b, top) for (a, b) in list(hp.exterior.coords)[:-1]], fill=col, alpha=alpha*gk, depth=-1e6+d-0.5, layer=5)
        size = xb-xa
        if not polys:
            continue
        if d < 9000 and len(polys) == 1 and len(polys[0]) == 4:
            ix, iy = int(math.floor(xa/size)), int(math.floor(ya/size))
            for k in range(2):
                if hsh(ix, iy, 30+k) < 0.45:
                    continue
                ox = xa+size*(0.15+0.7*hsh(ix, iy, 32+k)); oy = ya+size*(0.15+0.7*hsh(ix, iy, 34+k))
                rr = size*(0.18+0.22*hsh(ix, iy, 36+k))
                lump = [(ox+rr*math.cos(a)*(1+0.2*math.sin(3*a+k)), oy+rr*0.8*math.sin(a)*(1+0.15*math.cos(2*a+ix)), top+2)
                        for a in np.linspace(0, 2*math.pi, 14)]
                cv.poly(lump, fill=haze(mix_hex('#E6D6CC', '#FFE6B4', film), d, haze_D), alpha=0.3*alpha, depth=-1e6-50+d*1e-4, layer=5)


SLOPE = math.radians(35.0)          # revision 7 (R7-6): the break's walls slope outward 35 deg from vertical
_BCEN = np.array([(BREAK_X[0]+BREAK_X[1])/2, (BREAK_Y[0]+BREAK_Y[1])/2])


def _out_dir(p):
    """outward direction of the break's outline at p (radial from a rounded square: perpendicular on the sides)"""
    v = np.array(p)-_BCEN
    hx, hy = (BREAK_X[1]-BREAK_X[0])/2-300.0, (BREAK_Y[1]-BREAK_Y[0])/2-300.0
    q = np.array([np.sign(v[0])*max(abs(v[0])-hx, 0.0), np.sign(v[1])*max(abs(v[1])-hy, 0.0)])
    if np.linalg.norm(q) < 1e-6:
        q = np.array([np.sign(v[0]), 0.0]) if abs(v[0])/max(hx, 1) > abs(v[1])/max(hy, 1) else np.array([0.0, np.sign(v[1])])
    return q/np.linalg.norm(q)


def break_top_poly(top, base=BASE):
    """the break's outline at the deck's top: the base outline pushed out by (top - base) tan 35 deg"""
    w = max(top-base, 0.0)*math.tan(SLOPE)
    return SPoly([tuple(np.array(p)+_out_dir(p)*w) for p in BREAK_PTS]).buffer(0)


def _split_holes(pg, depth=0):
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
            out += _split_holes(g, depth+1)
    return out


def _soft_walls(cv, cam, pts, thick, wout, base, top, alpha, f_low=0.0):
    """revision 8 (R8-8): the forming valley's walls as three translucent bands, each one screen-space surface with one
    fill id (no seams between strips or segments, so never a mesh), shaded cloud darkening upward from warm feet.
    revision 8.1 (R81-2): drawn only from f_low (valley_low) up, with a feathered lower edge"""
    from shapely.geometry import Polygon
    from shapely.ops import unary_union
    fe = min(0.12, 1.0-f_low)
    bands = [(f_low+fe, 1.0)] if f_low <= 0.0 else [(f_low+fe, 1.0), (f_low+fe*0.5, f_low+fe), (f_low, f_low+fe*0.5)]
    for bi, (f0, f1) in enumerate(bands):
        quads = []
        for i in range(len(pts)-1):
            a, b = np.array(pts[i]), np.array(pts[i+1])
            na, nb = _out_dir(a), _out_dir(b)
            P3 = [np.r_[a+na*wout*f0, base+thick*f0], np.r_[b+nb*wout*f0, base+thick*f0],
                  np.r_[b+nb*wout*f1, base+thick*f1], np.r_[a+na*wout*f1, base+thick*f1]]
            q = [cam.px(p_) for p_ in P3]
            if min(c[2] for c in q) <= 1.0:
                continue
            pg = Polygon([(float(c[0]), float(c[1])) for c in q]).buffer(0.6)
            if pg.area > 0:
                quads.append(pg)
        if not quads:
            continue
        u = unary_union(quads).intersection(SBox(-400, -400, 2320, 1480))
        col = mix_hex(face_col(0.3+0.7*(f0+f1)/2), '#7A5A3C', 0.2+0.3*(f0+f1)/2)
        d = float(np.linalg.norm(np.array([300.0, 0.0, (base+top)/2])-cam.pos))
        fid = cv.fid; cv.fid += 1
        ba = alpha*(1.0, 0.55, 0.25)[bi]
        for pg in getattr(u, 'geoms', [u]):
            if pg.is_empty or not hasattr(pg, 'exterior'):
                continue
            for piece in _split_holes(pg):
                cv.spoly(list(piece.exterior.coords)[:-1], fill=col, alpha=ba, layer=5, depth=d+300-bi*0.01, fid=fid)


def valley_low(cam, pts, thick, wout, base=BASE):
    """revision 8.1 (R81-2, V5-02): the lowest fraction of the forming valley's wall height whose ring, seen from the
    camera, is wider than the frame (it contains both of the frame's bottom corners, or passes behind the camera), so
    the valley's visible lower edge always crosses the frame from side to side and is never a closed ring (a porthole or
    a crater). None while even the rim is narrower than the frame (1:21.0-1:21.45). Found by bisection; the camera only
    descends here, so it falls continuously: 0.94 at 1:21.5, 0.56 at 1:21.8, 0.30 at 1:22.2, 0 from 1:22.6"""
    from shapely.geometry import Polygon

    def wide(fz):
        q = []
        for a in pts[:-1]:
            a = np.array(a)
            c = cam.px(np.r_[a+_out_dir(a)*wout*fz, base+thick*fz])
            if c[2] <= 1.0:
                return True
            q.append((float(c[0]), float(c[1])))
        pg = Polygon(q).buffer(0)
        return pg.contains(SPoint(-40.0, 1120.0)) and pg.contains(SPoint(1960.0, 1120.0))
    if not wide(1.0):
        return None
    if wide(0.0):
        return 0.0
    lo, hi = 0.0, 1.0
    for _ in range(18):
        m = 0.5*(lo+hi)
        if wide(m):
            hi = m
        else:
            lo = m
    return hi


def valley_puffs(cv, cam, pts, thick, wout, base, top, alpha, f_low=0.0):
    """revision 8.1 (R81-2, V5-02, story line 25): the valley's walls are cloud condensing in place: soft puffs on a
    fixed grid over the sloping walls (every ~110 m along the rim, five rows up the slope), each a rounded billow seen
    face-on with a lit cap, coloured by its height on the slope (honey-lit by the town at the feet, shaded in the middle,
    sky-lit near the top), each fading in on its own clock as the cover builds (alpha), so the walls form as a gathering of
    cloud with gaps between, never as a flat crust with a hole; the lowest row hangs over the foot (a soft lobed edge)"""
    if alpha <= 0.01 or cam.pos[2] <= base:
        return
    u = cam.right
    v = np.cross(cam.fwd, u)
    v = -v if v[2] < 0 else v
    rows = ((0.02, '#E9B56A', 0.75), (0.2, '#C99A62', 0.7), (0.42, '#A9825E', 0.65), (0.64, '#B39376', 0.6), (0.86, '#D6BFA4', 0.6))
    for i in range(len(pts)-1):
        a, b = np.array(pts[i]), np.array(pts[i+1])
        na, nb = _out_dir(a), _out_dir(b)
        L = float(np.linalg.norm(b-a))
        n_in = -(na+nb)/np.linalg.norm(na+nb)
        normal = np.r_[n_in*math.cos(SLOPE), math.sin(SLOPE)]
        mid = np.r_[(a+b)/2-n_in*wout/2, (base+top)/2]
        if float(np.dot(cam.pos-mid, normal)) <= 0:          # (a wall facing away is not seen, as break_walls)
            continue
        nj = max(1, int(L//110))
        for j in range(nj):
            for ri, (fz0, col, a0) in enumerate(rows):
                h = hsh(int(a[0])+j, int(a[1])+ri, 701)
                s0 = (j+0.2+0.6*hsh(int(a[0]), j*7+ri, 702))/nj
                fz = min(0.98, fz0+0.14*hsh(int(a[1]), j*5+ri, 703))
                fl = min(max((fz-f_low)/0.4, 0.0), 1.0)           # (revision 8.1: none under the visible lower edge; fading in
                fl = fl*fl*(3-2*fl)                               # over 0.4 of the wall, 3-4 drawings, as the edge descends)
                if fl <= 0.0:
                    continue
                m2 = a+(b-a)*s0+(na+(nb-na)*s0)*wout*fz
                p = np.r_[m2, base+thick*fz]
                cc = cam.to_cam(p)
                if cc[2] < 50:
                    continue
                k = min(max((alpha*1.6-0.6*h)/0.4, 0.0), 1.0)
                k = k*k*(3-2*k)*fl
                if k <= 0.01:
                    continue
                d = float(np.linalg.norm(cc))
                r = (55.0+60.0*hsh(j, int(a[0])+ri, 704))*(0.7+0.3*k)
                blob = [p+u*r*1.25*math.cos(q)*(1+0.12*math.sin(3*q+j))+v*r*0.85*math.sin(q)*(1+0.1*math.cos(2*q+ri))
                        for q in np.linspace(0, 2*math.pi, 14)[:-1]]
                cv.poly(blob, fill=haze(col, d, 9000), alpha=a0*k, depth=d+299.0-ri*0.01, layer=5)
                cap = [p+v*r*0.25+u*r*0.8*math.cos(q)+v*r*0.45*math.sin(q) for q in np.linspace(0, math.pi, 9)]
                cv.poly(cap, fill=haze(mix_hex(col, '#FFF1D6', 0.45), d, 9000), alpha=0.45*a0*k, depth=d+298.9-ri*0.01, layer=5)


def break_walls(cv, cam, top, brk, base=BASE, alpha=1.0, valley=False, puff_k=1.0):
    """the break's soft, honey-lit walls, sloping outward 35 deg from vertical (revision 7, R7-6) under an irregular
    rim of cumulus heads, so from above it reads as a soft valley in the cloud, never a well"""
    if brk is None or top-base < 3:
        return
    pts = BREAK_PTS+[BREAK_PTS[0]]
    thick = top-base
    wout = thick*math.tan(SLOPE)
    # revision 8 (R8-13): seen from inside the break below its top, the walls are in shade, darkest at the foot round the
    # hole, and the rim's heads overhang inward, so the city reads lower than the cloud (through a hole), never a mound;
    # (R8-8) the valley that forms on "cognitive" is shaded cloud lit warm at its feet, drawn opaque (no mesh of seams)
    inside = cam.pos[2] < top and brk.contains(SPoint(cam.pos[0], cam.pos[1]))
    # animatic v5: the shade of the walls seen from inside blends out with the camera's height over the top +- 400 m
    # (the camera rises through the top at 1:10.05; a switch on `inside` turned every wall from shade to lit in one
    # drawing, a whole-frame change of 97 % of the pixels)
    ki = 0.0
    if brk.contains(SPoint(cam.pos[0], cam.pos[1])):
        ui = min(max((top+400.0-cam.pos[2])/800.0, 0.0), 1.0)      # (+- 400 m: G2 measured 64-75 % of pixels per step at +- 200 m)
        ki = ui*ui*(3-2*ui)
    wall_fid = [None]
    # revision 8.1 (R81-2, V5-02): the valley is always drawn as forming cloud (a veil and its puffs, valley_puffs), formed
    # or not, so nothing switches when it completes; read as a crater or a hole in a crust when it was one flat band
    soft = valley
    foot_k = 1.0
    if soft:
        # revision 8.1 (R81-2): the walls are drawn only from valley_low up (the cloud condenses from the deck top down,
        # its lower edge always wider than the frame); while even the rim is narrower than the frame, none
        f_low = valley_low(cam, pts, thick, wout, base)
        if f_low is None:
            return
        _soft_walls(cv, cam, pts, thick, wout, base, top, 0.45*alpha, f_low=f_low)
        valley_puffs(cv, cam, pts, thick, wout, base, top, alpha*puff_k, f_low=f_low)
        # (no foot lobes on the forming valley: above the foot they drew a closed honey arc round the floor, and from
        # inside it, with the walls faint, a lone honey ribbon across the city, 1:23.0-1:23.7)
        foot_k = 0.0
    for i in range(len(pts)-1):
        a, b = np.array(pts[i]), np.array(pts[i+1])
        na, nb = _out_dir(a), _out_dir(b)
        m = (a+b)/2
        n_in = -(na+nb)/np.linalg.norm(na+nb)
        normal = np.r_[n_in*math.cos(SLOPE), math.sin(SLOPE)]         # the wall faces into the hole and up
        mid = np.r_[m-n_in*wout/2, (base+top)/2]
        if float(np.dot(cam.pos-mid, normal)) <= 0:
            continue
        d = float(np.linalg.norm(mid-cam.pos))
        if cam.pos[2] > top:
            d = -2e6+d
        # from above the walls are the deck's own cloud: the deck top's colour, shading darker toward the foot, so the
        # break reads as a valley in the same material (never a honey bowl)
        above = cam.pos[2] > top
        ka = min(max((cam.pos[2]-top+200.0)/400.0, 0.0), 1.0)      # the colour blends with the camera's height (no switch)
        S_ = 18
        top_col = mix_hex(P['deck_lit'], P['deck_glow'], 0.35)
        for k in range(S_):
            f0, f1 = k/S_, (k+1)/S_
            pa0, pb0 = a+na*wout*f0, b+nb*wout*f0
            pa1, pb1 = a+na*wout*f1, b+nb*wout*f1
            fm = (f0+f1)/2
            fc = face_col(fm)
            if ka > 0:
                fc = mix_hex(fc, mix_hex(mix_hex(fc, top_col, 0.75), '#8A6440', 0.28*(1-fm)), ka)
            if ki > 0:
                fc = mix_hex(fc, '#5A4130', ki*(0.18+0.5*(1-fm)**1.5))
            if valley:
                fc = mix_hex(face_col(0.3+0.7*fm), '#7A5A3C', 0.2+0.3*fm)
            z0, z1 = base+thick*f0, base+thick*f1
            if soft:
                break
            ov = 0.5 if alpha >= 1.0 else 0.0           # (overlapping translucent strips would show their seams)
            cv.poly([(pa0[0], pa0[1], z0), (pb0[0], pb0[1], z0), (pb1[0], pb1[1], z1+ov), (pa1[0], pa1[1], z1+ov)],
                    fill=haze(fc, d, 9000), depth=d+300-k*0.01, layer=5, alpha=alpha)
        L = float(np.linalg.norm(b-a))
        tdir = (b-a)/max(L, 1e-6)
        # cumulus domes lit on the slope, and an irregular rim of heads along the top edge
        nj = max(1, int(L//40)) if not valley else 0      # (revision 8.1: no pale domes on the valley's walls: "petals")
        for j in range(2*nj):
            if hsh(int(a[0]), j, 191) < 0.25:
                continue
            s0 = ((j % nj)+0.5)/nj
            fz = 0.15+0.35*(j//nj)+0.2*hsh(int(a[1]), j, 192)
            m2 = a+(b-a)*s0+(na+(nb-na)*s0)*wout*fz
            zc = base+thick*fz
            r = min(45.0, thick*0.12)*(0.7+0.6*hsh(j, int(a[0]), 193))
            dome = [(m2[0]+tdir[0]*r*1.3*math.cos(q), m2[1]+tdir[1]*r*1.3*math.cos(q), zc+r*0.8*math.sin(q)) for q in np.linspace(0, math.pi, 10)]
            cv.poly(dome, fill=haze('#F2E2CF', d, 9000), alpha=0.22*alpha**3, depth=d+299.7, layer=5)
        for j in range(max(1, int(L//55))):
            s0 = (j+0.5)/max(1, int(L//55))
            m2 = a+(b-a)*s0+(na+(nb-na)*s0)*wout*(0.97+0.08*hsh(int(a[0]), j, 196))
            r = min(70.0, thick*0.09)*(0.6+0.8*hsh(int(a[1]), j, 197))
            if ki > 0:
                m2 = m2-(na+(nb-na)*s0)*r*0.9*ki        # the rim's heads overhang the hole
            head = [(m2[0]+tdir[0]*r*1.5*math.cos(q), m2[1]+tdir[1]*r*1.5*math.cos(q), top-r*0.2+r*0.9*math.sin(q)) for q in np.linspace(0, math.pi, 11)]
            hc = mix_hex('#F2E2CF', P['deck_glow'], 0.3)
            if ki > 0:
                hc = mix_hex(hc, '#7A5A40', 0.35*ki)
            if valley:
                hc = mix_hex(hc, '#9A7A58', 0.25)
            cv.poly(head, fill=haze(hc, d, 9000), alpha=0.85*alpha**3, depth=d+299.4, layer=5)
        # the wall's foot is cloud too: soft lobes hang below the base line (never a clean arc)
        for j in range(max(1, int(L//35))):
            m2 = a+(b-a)*((j+0.5)/max(1, int(L//35)))
            r = 14.0+12.0*hsh(int(m2[0]), j, 194)
            lobe = [(m2[0]+tdir[0]*r*1.4*math.cos(q), m2[1]+tdir[1]*r*1.4*math.cos(q), base-r*0.8*math.sin(q)) for q in np.linspace(0, math.pi, 9)]
            lc = mix_hex(face_col(0.02), '#4E3828', 0.6*ki) if not valley else mix_hex(P['deck_glow'], P['honey'], 0.4)
            cv.poly(lobe, fill=haze(lc, d, 9000), alpha=(0.9 if not valley else 0.45)*alpha**3*foot_k, depth=d+300.2, layer=5)


def draw_deck(cv, cam, top=TOP, brk=None, base=BASE, cell=150.0, maxd=60000.0, avoid=None, cleared=None, glint=None, top_fill=True,
              face_ylim=None, valley=False):
    """this coast's deck: underside (from below), cliff face (from the sea), top (from above), break walls"""
    underside(cv, cam, brk=brk, base=base, cell=cell, maxd=maxd, avoid=avoid, cleared=cleared)
    gap_veils(cv, cam, base=base)
    if face_ylim is None or face_ylim[1]-face_ylim[0] > 2.0:
        cliff_face(cv, cam, top, base=base, glint=glint, ylim=face_ylim)
    if top_fill:
        deck_top_surface(cv, cam, top, brk=(break_top_poly(top, base) if brk is not None else None), cleared=cleared)
    break_walls(cv, cam, top, brk, base=base, valley=valley)


def draw_far_decks(cv, cam, top=TOP, dim=0.45):
    """revision 5: there are no other decks"""
    return


def village_lights(cv, cam):
    """the lit hill village under the nearest gap (revision 6): its window lights as warm points"""
    for k in range(34):
        x = VILLAGE[0]+380*(hsh(k, 21)-0.5); y = VILLAGE[1]+300*(hsh(k, 22)-0.5)
        p = np.array([x, y, 6.0])
        cc = cam.to_cam(p)
        if cc[2] < 50:
            continue
        dd = float(np.linalg.norm(cc))
        dd = -1e6-90+dd*1e-6 if cam.pos[2] > 1400 else dd-1
        cv.dot(p, mix_hex(P['win_lit'], P['warm_white'], 0.5), 9.0, depth=dd, layer=5, alpha=0.25)
        cv.dot(p, mix_hex(P['win_lit'], P['warm_white'], 0.6), 3.6, depth=dd-1e-7, layer=5)


def gap_rims(cv, cam, top, fade=None):
    """from above, the gaps are soft openings in the cloud (revision 8.1, R81-4, V5-04; was revision 8's lit rim line and
    three dark inset wall bands, read as boats, canoes or drilled pits): the edge is a ring of small cumulus heads, lit
    on top, leaning over the opening (overlapping, irregular, never a line); under them the wall falls away in soft shade
    (feathered strokes inside the edge, darkest at the heads' feet, none with an edge of its own); the floor is lit land
    (timeline.gap_floors). fade(x) for the tide"""
    if cam.pos[2] <= top:
        return
    for gi, g in enumerate(GAPS_TOP):
        c = g.centroid
        fa = 1.0 if fade is None else fade(c.x)
        if fa <= 0.02:
            continue
        cc = cam.to_cam(np.array([c.x, c.y, top]))
        if cc[2] < 100:
            continue
        d = float(np.linalg.norm(cc))
        ppm = cam.fpx/cc[2]
        lit = haze('#EED5A6', d, 30000)
        tone = haze('#C8A574', d, 30000)
        shade = haze('#8E6E50', d, 30000)
        # the wall: feathered shade inside the edge (three soft strokes, widest faintest), on the cloud's own colour
        for k, (wm, a) in enumerate(((200.0, 0.06), (100.0, 0.07))):          # (session 2: fainter; they drew terraces)
            gi_ = g.buffer(-wm*0.55)
            if gi_.is_empty or not hasattr(gi_, 'exterior'):
                continue
            cv.line([(px_, py_, top-60.0*(k+1)) for (px_, py_) in list(gi_.exterior.coords)], shade, w=max(2.0, min(80.0, wm*ppm)),
                    alpha=a*fa, depth=-1e6-58+d*1e-4+k*1e-6, layer=5)
        # the heads: along the edge every 90-150 m, radius 45-110 m, centred 0-40 m inside the edge (leaning over it)
        ring = g.exterior
        L = ring.length
        sd = 0.0
        k = 0
        while sd < L:
            p0 = ring.interpolate(sd); p1 = ring.interpolate(min(sd+5.0, L))
            tx, ty = p1.x-p0.x, p1.y-p0.y
            n = math.hypot(tx, ty) or 1.0
            nx, ny = ty/n, -tx/n                              # outward normal of a counter-clockwise ring
            if not g.contains(SPoint(p0.x-nx*10, p0.y-ny*10)):
                nx, ny = -nx, -ny
            r = 120.0+140.0*hsh(gi, k, 640)
            off = 30.0+60.0*hsh(gi, k, 641)
            hx, hy = p0.x-nx*off, p0.y-ny*off
            blob = [(hx+r*math.cos(q)*(1+0.15*math.sin(3*q+k)), hy+r*0.85*math.sin(q)*(1+0.12*math.cos(2*q+gi)), top+8.0+10*hsh(gi, k, 642))
                    for q in np.linspace(0, 2*math.pi, 14)[:-1]]
            # its shaded underside first (offset toward the opening), then its lit top
            und = [(x_-nx*0.35*r, y_-ny*0.35*r, z_-4) for (x_, y_, z_) in blob]
            # (revision 8.1, session 2: fainter, so the heads read as the cloud's own edge, never a pale gunwale round a
            # dark hull)
            cv.poly(und, fill=shade, alpha=0.16*fa, depth=-1e6-61+d*1e-4-k*1e-7, layer=5)
            cv.poly(blob, fill=tone, alpha=0.16*fa, depth=-1e6-62+d*1e-4-k*1e-7, layer=5)
            top_ = [(hx+(x_-hx)*0.55+nx*0.15*r, hy+(y_-hy)*0.55+ny*0.15*r, z_+2) for (x_, y_, z_) in blob]
            cv.poly(top_, fill=lit, alpha=0.12*fa, depth=-1e6-63+d*1e-4-k*1e-7, layer=5)
            sd += 160.0+100.0*hsh(gi, k, 643)
            k += 1


def gap_veils(cv, cam, base=BASE):
    """revision 6: seen from below, the hill-crest gaps are soft breaks: their edges veiled in haze (a
    hard-edged lens of sky would read as an object)"""
    if cam.pos[2] >= base:
        return
    for g in GAPS:
        c = g.centroid
        d = math.hypot(c.x-cam.pos[0], c.y-cam.pos[1])
        # looking up through a 1-2 km gap from several km away, the line of sight meets the gap's far wall
        # (cloud), never the sky: the gap reads as a slightly lighter patch of underside
        pts = [(px_, py_, base-0.6) for (px_, py_) in list(g.exterior.coords)[:-1]]
        cv.poly(pts, fill=haze(mix_hex(P['deck_base'], P['deck_cliffband'], 0.6), d, 14000.0, to=P['deck_base_hz']), alpha=1.0, depth=2e9+d-5, layer=1)


def deck_pocket(cv, cam, x, y, r, strength=1.0, base=BASE):
    """a soft brighter pocket in the shaded underside where tokens enter or leave"""
    if cam.pos[2] >= base:
        return
    d = float(np.linalg.norm(np.array([x, y, base])-cam.pos))
    ell = [(x+r*math.cos(q), y+r*math.sin(q), base-0.3) for q in np.linspace(0, 2*math.pi, 16)]
    cv.poly(ell, fill=underside_col(d, glow=1.0), alpha=0.14*strength, depth=2e9+d-3, layer=1)



# ------------------------------------------------------------------ tokens
BEAD_CAP_H = 117.0           # rev 4 (R4-11): a rain bead follows the word law only below 117 m


def bead_d(z):
    """a rain bead (no glyph): 1.15 x height / 48.9 below 117 m, capped at 2.75 m above it"""
    return 1.15*min(z, BEAD_CAP_H)/48.9


def glyph_bead_d(z):
    """a token that carries a glyph keeps the size of the word it came from (revision 5: word law / 45)"""
    return 1.15*z/45.0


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


def draw_bead(cv, cam, p, dia, smear=0.0, glyph=None, font=None, layer=5, depth=None, alpha=1.0, fade=False, defocus=0.0):
    """a honey bead (warm-white centre) facing the camera. fade=True applies the size fade. defocus 0-1 (revision 8.2,
    R82-4): out of focus, the bead is what a blurred point is, a soft honey disc up to twice its width with no bright
    centre, its light spread over the disc"""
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
    if defocus > 0.0:
        u = cam.right
        v = np.cross(cam.fwd, u)
        v = -v if v[2] < 0 else v
        r = dia/2*(1.0+defocus)
        for (rf, af) in ((1.0, 0.18), (0.8, 0.3)):          # (its light over four times the area: dim)
            a_ = alpha*(1.0-defocus+defocus*af)
            pts = [p+u*r*rf*math.cos(a)+v*r*rf*math.sin(a) for a in np.linspace(0, 2*math.pi, 16, endpoint=False)]
            cv.poly(pts, fill=P['honey'], depth=depth+(1e-4 if rf == 1.0 else 0.0), layer=layer, alpha=a_)
        if defocus < 1.0 and pxs > 8:
            rr = dia/2*0.45
            pts2 = [p+u*rr*math.cos(a)+v*rr*math.sin(a) for a in np.linspace(0, 2*math.pi, 14)]
            cv.poly(pts2, fill=P['warm_white'], alpha=0.9*alpha*(1.0-defocus), depth=depth-1e-4, layer=layer)
        return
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


def draw_capsule(cv, cam, p, u, v, glyph, font, line_h, dia, layer=5, depth=None, measure=None, grow=0.35, vs=1.0, L=None,
                 alpha=1.0, ink=1.0):
    """a token capsule: honey, length = glyph width + 0.35 line height, ink glyph inside. grow: the
    margin as it forms (a capsule cracked from a word starts at its glyph width); vs: the share of its
    height still below the base as it sinks into it (its top stays on the base line)"""
    p, u, v = np.asarray(p, float), np.asarray(u, float), np.asarray(v, float)
    gw = font.width(glyph, line_h)
    if L is None:
        L = max(gw+grow*line_h, 0.85*gw)
    v_full = v
    v = v*vs
    r = dia/2
    half = max(L/2-r, 0)
    pts = []
    for a in np.linspace(-math.pi/2, math.pi/2, 10):
        pts.append(p+u*(half+r*math.cos(a))+v*r*math.sin(a))
    for a in np.linspace(math.pi/2, 3*math.pi/2, 10):
        pts.append(p+u*(-half+r*math.cos(a))+v*r*math.sin(a))
    if depth is None:
        depth = float(np.linalg.norm(cam.to_cam(p)))
    cv.poly(pts, fill=P['honey'], depth=depth, layer=layer, alpha=alpha)
    cw = max(half*0.9, r*0.4)
    pts2 = []
    for a in np.linspace(-math.pi/2, math.pi/2, 8):
        pts2.append(p+u*(cw+r*0.62*math.cos(a))+v*r*0.62*math.sin(a))
    for a in np.linspace(math.pi/2, 3*math.pi/2, 8):
        pts2.append(p+u*(-cw+r*0.62*math.cos(a))+v*r*0.62*math.sin(a))
    cv.poly(pts2, fill=P['warm_white'], depth=depth-1e-3, layer=layer, alpha=alpha)
    # revision 8 (R8-15): the glyph fits inside its own capsule (scaled to the capsule's inside while the gaps open) and
    # fades as the capsule flattens, never vanishing in one drawing
    ia = ink*alpha*min(1.0, max(0.0, (vs-0.3)/0.35))
    if ia > 0.02:
        gs = min(1.0, max(L-0.45*dia, 0.3*gw)/max(gw, 1e-9))
        lh_g = line_h*vs*gs
        cv.text(glyph, font, p-v_full*lh_g*0.28, u, v_full, lh_g, P['ink'], layer=layer, depth=depth-2e-3,
                measure=measure if ia > 0.98 else None, alpha=ia)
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


def shaft_beads(cv, cam, x, y, zr, phase, ztop=BASE, layer=5, age=99.0, every=1, fade=True, dia=None, alpha=1.0, back=False, cut=None,
                defocus=0.0):
    """a shaft's beads sliding down its thread: released 6 per second (every=2 halves it),
    each falling in the fixed 1.2 s; age = seconds since the shaft's first release"""
    f, vc = fall_profile(zr)
    for k in range(0, 8, every):
        tau = ((-phase if back else phase)+k/6.0) % (8/6.0)
        if tau < 0.0 or tau > 1.2 or tau > age:
            continue
        z, v = f(tau)
        z = z-(BASE-ztop)*(1-(z-zr)/(BASE-zr)) if ztop != BASE else z
        if z < zr or (cut is not None and cut[0] <= z <= cut[1]):
            continue
        dd = dia if dia else bead_d(z)
        sway = 0.3*math.sin(tau*3+x*0.01)
        draw_bead(cv, cam, (x+sway, y, z), dd, smear=v/240.0, layer=layer, fade=fade, alpha=alpha, defocus=defocus)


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


def thread_reads(cam, x, y, h, ztop=BASE, brk=None, front=None):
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
    if cam.pos[2] >= BASE and ztop == BASE:
        # seen from above the deck: only where the line of sight to the roof passes through the break,
        # or (Act 4's spreading film, revision 6) passes east of the film's front, under which it hangs
        dvec = np.array([x, y, h])-cam.pos
        hit = cam.pos+dvec*(BASE-cam.pos[2])/dvec[2]
        if front is not None:
            return hit[0] > front
        return brk is not None and in_break(hit[0], hit[1], brk)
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
    if cam.pos[2] >= BASE:
        return False
    if dvec[2] <= 0:
        # revision 6: the camera is under the deck looking down; the thread runs on above the frame's top
        # edge to the underside overhead (rain_shafts are only under the deck), so it reads as rain
        return under_deck(x, y, brk)
    hit = cam.pos+dvec*(BASE-cam.pos[2])/dvec[2]
    if math.hypot(hit[0]-cam.pos[0], hit[1]-cam.pos[1]) > 8000.0:
        # animatic v5 (G9: the rain vanished for two drawings at 1:06.9 as the frame's top edge tilted through the
        # horizontal and the sight line's hit on the base ran off past the deck's edge): a sight line that meets the
        # base only far off (within a degree or two of level) counts as the dvec <= 0 case above
        return under_deck(x, y, brk)
    return under_deck(hit[0], hit[1], brk)




def draw_rain(cv, cam, select, t=0.0, maxd=7000, age=99.0, every=1, region=None, brk=None,
              near_min=20.0, spacing=16.0, curtain=True, pockets=True, ztop=BASE, avoid=None, stats=None,
              bright=1.0, back=False, keep=None, order=None, front=None, thin=1.0, dof=(1.0, 1.0)):
    """rev 4 rain (R4-11): every active shaft is a faint thread from the deck base to its roof
    with its beads sliding down it; threads stand >= `spacing` px apart at the base line on
    screen (nearest kept first); beyond 2.5 km the rain is a soft striated curtain card."""
    dfc = min(max((1.0-dof[1])/0.75, 0.0), 1.0)      # revision 8.2 (R82-4): the beads' defocus from the lens's pull to "river"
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
        if not thread_reads(cam, x, y, h, ztop, brk, front):
            continue
        segs = [(h, ztop)]
        if avoid is not None:
            # no thread behind must-read text: the thread is cut where its screen path crosses the
            # box, and drawn above and below it (a whole-thread skip leaves a rain-free column)
            zs = np.linspace(h, ztop, 64)
            ins = []
            # revision 7 (R7-17): the clear zone is the word's box plus one em; a thread that crosses it is culled whole
            for z_ in zs:
                q = cam.px(np.array([x, y, z_]))
                ins.append(bool(q[2] > cam.near and avoid[0] < q[0] < avoid[2] and avoid[1] < q[1] < avoid[3]))
            if any(ins):
                continue
            if False:
                k0 = ins.index(True); k1 = len(ins)-1-ins[::-1].index(True)
                segs = []
                if k0 > 0:
                    segs.append((h, zs[k0-1]))
                if k1 < len(zs)-1:
                    segs.append((zs[k1+1], ztop))
                if not segs:
                    continue
        key = st if st is not None else sb
        kp = sb if sb is not None else key
        zlow = h
        if isinstance(keep, dict):
            # revision 7 (R7-14): the rain pulls back upward: each thread's lower end lifts off its roof and runs up its
            # thread to the base in 2.4 s (eased in), threads starting from the frame's near (bottom) edge and sides
            # inward over 1:23.61-1:24.1
            # revision 8 (R8-16): the threads in frame fall as one smooth curve over 1.25 s (100 / 78 / 50 / 22 / 8 / 0 % at
            # 1:23.61 / .90 / 1:24.20 / .50 / .70 / .86), near threads (the frame's bottom edge and sides) first; each tip
            # climbs its thread to the base over 0.6 s
            e = max(abs(kp[0])/960.0, -kp[1]/540.0, 0.0)
            r = 0.4*min(max(1.0-e, 0.0), 1.0)+0.6*hsh(int(x), int(y), 91)
            tg = float(np.interp(1.0-r, [0.0, 0.08, 0.22, 0.50, 0.78, 1.0], [84.86, 84.70, 84.50, 84.20, 83.90, 83.61]))
            tg = tg+(keep['t0']-83.61)
            u = min(max((keep['now']-(tg-0.3))/0.6, 0.0), 1.0)          # (the climb centred on its scheduled time)
            zlow = h+(ztop-h)*u*u
            if u >= 0.999:
                continue
        elif keep is not None and not keep(kp[0]+960, 540-kp[1], x, y):
            continue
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
        # revision 8.1 (R81-1): the closing shot thins the whole rain by a fixed hash per thread, each thread fading over
        # its own 15 % of the range (so no thread pops and the kept ones never move)
        vis = 1.0
        if thin < 0.999:
            vis = min(max((thin-hsh(int(x), int(y), 97))/0.15+1.0, 0.0), 1.0) if thin > 0 else 0.0
            if vis <= 0.0:
                continue
        n0_ = len(cv.items)
        # the thin thread stays whole behind the text (cutting it leaves a hole that reads as a
        # label shape); only its beads, the busy marks, leave the clearing
        thread(cv, cam, x, y, ztop, zlow, alpha=dof[0]*bright*(0.3 if dh < 600 else 0.3-0.23*min(1, (dh-600)/1400)))
        cut = None if len(segs) == 1 and segs[0] == (h, ztop) else (
            (segs[0][1] if segs[0][0] == h else h), (segs[-1][0] if segs[-1][1] == ztop else ztop))
        far_k = 1.0-0.8*min(1.0, max(dh-600.0, 0.0)/1400.0)
        if zlow > h+0.01:
            cut = (h-1.0, zlow+3.0)
            # the retreating tip carries its last bead, drawn 1.5 x brighter: the brightest moving point of its thread
            draw_bead(cv, cam, (x, y, zlow), bead_d(zlow)*1.5, layer=5, fade=False, alpha=dof[1]*min(1.0, 1.5*far_k), defocus=dfc)   # (8.1: out of focus too)
        if back and isinstance(keep, dict):
            # (revision 7: the beads reverse without a jump: at the turn their phase equals the forward phase)
            phs = t-ph-2.0*keep['t0']
        else:
            phs = ph+t
        shaft_beads(cv, cam, x, y, h, phs, ztop=ztop, age=age, every=every, alpha=dof[1]*min(1.0, bright*1.2)*far_k, back=back, cut=cut,
                    defocus=dfc)
        if vis < 0.999:
            for it in cv.items[n0_:]:
                it['alpha'] *= vis
        if pockets and dh < 1800 and ztop == BASE:
            deck_pocket(cv, cam, x, y, 22.0, 0.7)
        n += 1
    if stats is not None:
        stats['threads'] = n
    # the far rain: a soft, vertically striated curtain card under the base
    # revision 8.1 (R81-4, V5-22): only seen from under the base (from above the deck it showed through the translucent
    # region glow as straight full-height lines over the map)
    if cam.pos[2] >= ztop:
        far = {}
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
            cv.line([(p[0], p[1], h), (p[0], p[1], ztop)], col, w=2.0, alpha=bright*(0.04+0.03*hsh(kx, ky, 90+k)), depth=d-0.1*k, layer=5)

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


WORDS8 = ['rain?', 'hola', 'translate this', '2 cups', 'bus times', 'merci', 'is it open?', '\u5b9a\u98df', 'ok!', 'danke',
          'how far?', 'thanks!', 'recipe', 'on my way']
_WF = {}


def _word_fonts():
    if not _WF:
        from boardkit import F
        from shaped import ShapedFont
        _WF['lora'] = F['lora']
        _WF['zh'] = ShapedFont('/usr/share/fonts/truetype/wqy/wqy-zenhei.ttc')
    return _WF


def word_block(cv, cam, p, dv, xh, w_px, depth, alpha, seed, col, nmin=2, nmax=4):
    """revision 8 (R8-9): a word-shaped cream block at 8-20 px em: 2-4 words, each a rounded x-height band with two or
    three ascender and descender bumps, word gaps between; never a flat dash with upright ticks"""
    up = np.array([0.0, 0.0, 1.0])
    if abs(float(np.dot(dv, up))) > 0.9:
        dv = cam.right
    nrm = np.cross(cam.fwd, dv)
    nrm = nrm/max(np.linalg.norm(nrm), 1e-9)
    if float(np.dot(nrm, up)) < 0:
        nrm = -nrm
    nw = nmin+int((nmax-nmin+1)*hsh(seed, 7, 301)) if nmax > nmin else nmin
    nw = min(nw, nmax)
    # animatic v5: at film size the v5 cut's blocks (1.6-4.2 x-heights long, with an ascender and a descender often
    # opposite each other) read as small crosses or aeroplanes; the words are longer, and their bumps are letters'
    # stems: mostly ascenders, set at least 1.1 x-heights apart along the word, so no stem ever crosses the band
    lens = [2.4+2.8*hsh(seed, k, 302) for k in range(nw)]
    total = sum(lens)*xh+0.9*xh*(nw-1)
    s0 = -total/2
    r = xh/2
    for k, L in enumerate(lens):
        c0 = p+dv*(s0+r); c1 = p+dv*(s0+L*xh-r)
        pts = [c1+dv*r*math.cos(q)+nrm*r*math.sin(q) for q in np.linspace(-math.pi/2, math.pi/2, 6)]
        pts += [c0+dv*r*math.cos(q)+nrm*r*math.sin(q) for q in np.linspace(math.pi/2, 1.5*math.pi, 6)]
        cv.poly(pts, fill=col, alpha=alpha, depth=depth, layer=5)
        slots = int((L-0.8)/1.1)+1                    # stem positions 1.1 x-heights apart, inside the band
        for j in range(slots):
            hj = hsh(seed, k*7+j, 304)
            if hj > 0.55:                              # about half the slots carry a stem
                continue
            q = p+dv*(s0+xh*(0.45+1.1*j))
            sgn = 1.0 if hsh(seed, k*7+j, 307) < 0.75 else -1.0      # three ascenders to one descender
            bw, bh = 0.22*xh, (0.6 if sgn > 0 else 0.45)*xh
            b0 = q+nrm*sgn*r*0.6
            b1 = b0+nrm*sgn*(r*0.4+bh)
            cv.poly([b0-dv*bw/2, b0+dv*bw/2, b1+dv*bw/2, b1-dv*bw/2], fill=col, alpha=alpha, depth=depth-1e-4, layer=5)
        s0 += L*xh+0.9*xh


def _ss01(x):
    x = min(max(x, 0.0), 1.0)
    return x*x*(3-2*x)


def word_texture(cv, cam, p, lh, px, depth, alpha=0.95, seed=0, col=None, dv=None, real=True):
    """a rising word drawn by its em on screen (revision 8, R8-9; §2.1 Word): em 20 px or more: a real short word in cream
    Lora SemiBold, readable; 8-20 px: a word-shaped cream block; under 8 px: a soft cream mote fading into the glow.
    Animatic v5 (G9: a word switched from block to word, or from mote to block, in one drawing): the classes cross-fade
    over em 18-23 px and 7-9 px, so a growing word turns from a block into its letters over about 0.3 s"""
    col = col or P['cream']
    em_px = px/1.28
    dv = cam.right if dv is None else dv
    if em_px > 110.0:                       # a word brushing past the lens is out of focus: not drawn
        return
    alpha = alpha*min(1.0, (110.0-em_px)/35.0)
    ww = _ss01((em_px-18.0)/5.0) if real else 0.0       # the real word's share
    wb = _ss01((em_px-7.0)/2.0)                         # the block's share of what is not the word
    if ww > 0.005:
        wd = WORDS8[int(hsh(seed, 9, 306)*len(WORDS8)) % len(WORDS8)]
        a = alpha*ww
        if any(ord(ch) > 0x2000 for ch in wd):
            _word_fonts()['zh'].draw(cv, wd, p, cam.right, np.array([0.0, 0.0, 1.0]), lh/1.28, col, depth=depth, alpha=a, align='center')
        else:
            cv.text(wd, _word_fonts()['lora'], p, cam.right, np.array([0.0, 0.0, 1.0]), lh, col, valign='center', depth=depth, alpha=a)
    rest = 1.0-ww
    if rest < 0.005:
        return
    if wb > 0.005:
        word_block(cv, cam, p, dv, lh*0.36, px, depth, alpha*rest*wb, seed, col)
    if wb < 0.995:
        m = max(1.6, em_px*0.55)
        cv.dot(p, col, m*1.8, depth=depth+1e-3, layer=5, alpha=0.12*alpha*rest*(1-wb))
        cv.dot(p, col, m, depth=depth, layer=5, alpha=0.5*alpha*rest*(1-wb))


def draw_rising_words(cv, cam, density=0.5, zmax=590, maxd=6000, t=0.0, zmin=8.0, region=None, maxpx=58, back=False,
                      alpha=1.0, law=45.0, clear=None, speed=1.0):
    """rising words over streets: size = height / 45, drawn by their em on screen (revision 8, word_texture).
    Animatic v5 (G9: words vanished in one drawing): a word fades in over its first 0.32 s of rise and is absorbed into
    the underside over its last 0.4 s (it used to vanish at 590 m and reappear at 8 m), and the culls (its size on
    screen, the far distance, the text's clear zone) are soft edges instead of switches"""
    U_IN, U_OUT = 0.12, 0.15                 # of the cycle (2.7 s at speed 1): 0.32 s in, 0.41 s out
    for (x, y, i, j) in LANES:
        if hsh(i, j, 60) > density:
            continue
        if region and not region(x, y):
            continue
        for k in range(3):
            # exponential rise: heights spread evenly in log space (time reversed in the rewind)
            u = (hsh(i, j, 61+k)+(-t if back else t)*0.37*speed) % 1.0
            z = zmin*math.exp(math.log(zmax/zmin)*u)
            p = np.array([x, y, z])
            d = float(np.linalg.norm(p-cam.pos))
            if d > maxd:
                continue
            lh = z/law
            cc = cam.to_cam(p)
            if cc[2] < 1:
                continue
            px = lh*cam.fpx/cc[2]
            if px > maxpx or px < 1.2:  # near words are drawn as words by the board itself
                continue
            a = _ss01(u/U_IN)*_ss01((1.0-u)/U_OUT)*_ss01((maxpx-px)/(0.3*maxpx))*_ss01((maxd-d)/(0.15*maxd))
            if clear is not None:
                sx, sy = cc[0]/cc[2]*cam.fpx+960, 540-cc[1]/cc[2]*cam.fpx
                hw = lh*3.4*cam.fpx/cc[2]
                out = max(clear[0]-hw-sx, sx-clear[2]-hw, clear[1]-px-sy, sy-clear[3]-px)
                if out <= 0:
                    continue
                a *= _ss01(out/max(2.0*px, 40.0))
            if a < 0.01:
                continue
            word_texture(cv, cam, p, lh, px, d, alpha=0.95*alpha*a, seed=i*31+j*7+k)


# ------------------------------------------------------------------ electricity (revision 5, R5-13)
T_ELECTRON, T_QUAY_LIT = 61.64, 64.30      # pulses leave the plant on "the electron stream"; the quay lit last (revision 6)
T_TOKEN, T_TOKEN_END = 64.60, 66.40        # on "the token stream" (64.51) the rain warms the same blocks in the same order
T_DIM = (60.9, 61.5)                       # the stage turns down: rain to 25 %, windows to 20 %
PULSE_V = 450.0                            # pulses run the corridors at 450 m/s
SUBSTATIONS = [(-650.0, -150.0), (1050.0, -260.0), (1650.0, -700.0)]   # old town, new town, quay


def pylon_corridors():
    """3 corridors meeting only at the plant: north-west to the river and the old town, north-east to
    the new town, east to the quay"""
    sx, sy = STATION
    return [((sx-30, sy+32), (-580.0, -640.0), SUBSTATIONS[0]),                     # north to the old town
            ((sx+40, sy+30), (-150.0, -620.0), (420.0, -560.0), SUBSTATIONS[1]),    # north-east along the meadows' south edge
            ((sx+68, sy-5), (560.0, -1060.0), SUBSTATIONS[2])]                     # east to the quay


def arrival(x, y):
    """when the current reaches a point: outward from the plant, the quay last (by 1:04.1)"""
    d = math.hypot(x-STATION[0], y-STATION[1])
    return T_ELECTRON+(T_QUAY_LIT-T_ELECTRON)*min(d/2250.0, 1.0)


def token_arrival(x, y):
    """the token rain warms the same blocks in the same order (1:04.67-1:06.4)"""
    return T_TOKEN+(arrival(x, y)-T_ELECTRON)*(T_TOKEN_END-T_TOKEN)/(T_QUAY_LIT-T_ELECTRON)


def window_tint(t):
    """lit-window colour per building over line 22: pale blue-white as the current arrives, honey as the
    rain warms them"""
    dimc = mix_hex(P['win_lit'], P['win_dark'], 0.8*min(max((t-T_DIM[0])/(T_DIM[1]-T_DIM[0]), 0.0), 1.0))

    def f(b):
        c = b.c
        ta = arrival(c[0], c[1])
        if t < ta:
            return dimc if t >= T_DIM[0] else None
        col = mix_hex(P['win_lit'], P['electric'], 0.25+0.45*math.exp(-(t-ta)/0.7))
        tw = token_arrival(c[0], c[1])
        if t >= tw:
            col = mix_hex(col, P['win_warm'], min(1.0, (t-tw)/0.5))
        return col
    return f


def _feeders():
    """feeders along main streets from each substation (street centrelines: x = 40 + 80 n, y = 80 n)"""
    F = []
    # old town (south bank) and across to the north bank
    for y in (-160.0, -320.0):
        F.append([(x, y) for x in np.arange(-1200.0, -280.0, 40.0)])
    F.append([(-640.0, y) for y in np.arange(-480.0, 600.0, 40.0)])
    F.append([(-960.0, y) for y in np.arange(-480.0, 600.0, 40.0)])
    for y in (160.0, 400.0):
        F.append([(x, y) for x in np.arange(-1200.0, -280.0, 40.0)])
    # new town
    for y in (-240.0, 160.0, 400.0):
        F.append([(x, y) for x in np.arange(840.0, 1640.0, 40.0)])
    F.append([(1040.0, y) for y in np.arange(-480.0, 640.0, 40.0)])
    # quay district
    F.append([(1600.0, y) for y in np.arange(-1200.0, -80.0, 40.0)])
    F.append([(x, -640.0) for x in np.arange(440.0, 1640.0, 40.0)])
    F.append([(x, -960.0) for x in np.arange(440.0, 1640.0, 40.0)])
    out = []
    for pts in F:
        cur = []
        for (x, y) in pts:
            wet = abs(y-river_y(x)) < river_w(x)/2+8
            mead = BREAK_X[0] <= x <= BREAK_X[1] and BREAK_Y[0] <= y <= BREAK_Y[1]
            if wet or mead:
                if len(cur) > 1:
                    out.append(cur)
                cur = []
            else:
                cur.append((x, y))
        if len(cur) > 1:
            out.append(cur)
    return out


FEEDERS = _feeders()


def draw_grid(cv, cam, t=0.0, pulses=False, maxd=12000, lamps=True):
    """the grid: pylons and wires on 3 corridors, substations, feeders along main streets with street
    lights; pale blue pulses travel at constant speed while the narration speaks of energy"""
    col_w = '#4A4650'
    for path in pylon_corridors():
        pts = []
        for a, b in zip(path[:-1], path[1:]):
            L = math.hypot(b[0]-a[0], b[1]-a[1]); n = max(1, int(L//240))
            pts += [(a[0]+(b[0]-a[0])*k/n, a[1]+(b[1]-a[1])*k/n) for k in range(n)]
        pts.append(path[-1])
        tops = []
        for (x, y) in pts:
            d = float(np.linalg.norm(np.array([x, y, 20])-cam.pos))
            if d < maxd:
                cv.line([(x, y, 0), (x, y, 38)], haze(col_w, d), w=2.2, depth=d, layer=5)
                cv.line([(x-5, y-5, 32), (x+5, y+5, 32)], haze(col_w, d), w=2.0, depth=d, layer=5)
            tops.append(np.array([x, y, 32.0]))
        # the wires: glow lines at least 3 px
        cum = [0.0]
        for k in range(len(tops)-1):
            cum.append(cum[-1]+float(np.linalg.norm(tops[k+1][:2]-tops[k][:2])))
        for k in range(len(tops)-1):
            pa, pb = tops[k], tops[k+1]
            mid = (pa+pb)/2-np.array([0, 0, 4])
            d = float(np.linalg.norm(mid-cam.pos))
            ta = arrival(*mid[:2])
            lit = t >= ta
            cv.line([pa, mid, pb], haze('#B8C8DA' if lit else '#8E9AAA', d, 9000), w=3.0, depth=d-1, layer=5)
        if pulses:
            # pulses: constant speed (450 m/s, revision 6), one every 0.45 s, from the plant outward
            V = PULSE_V
            for m in range(16):
                s_ = (t-T_ELECTRON)*V-m*V*0.45
                if s_ < 0 or s_ > cum[-1]:
                    continue
                k = int(np.searchsorted(cum, s_)-1); k = min(max(k, 0), len(tops)-2)
                u = (s_-cum[k])/max(cum[k+1]-cum[k], 1)
                q = tops[k]+(tops[k+1]-tops[k])*u-np.array([0, 0, 4*(1-(2*u-1)**2)])
                e = tops[k]+(tops[k+1]-tops[k])*max(u-0.25, 0)
                d = float(np.linalg.norm(q-cam.pos))
                cv.line([e, q], P['electric'], w=5.0, depth=d-2, layer=5, soft=0.4)
                cv.dot(q, P['warm_white'], 6.0, depth=d-2.1, layer=5)
        # substation
        b = path[-1]
        d = float(np.linalg.norm(np.array([b[0], b[1], 5])-cam.pos))
        cv.poly([(b[0]-25, b[1]-20, 0), (b[0]+25, b[1]-20, 0), (b[0]+25, b[1]-20, 9), (b[0]-25, b[1]-20, 9)],
                fill=haze('#6D6870', d), depth=d, layer=5)
    for pts in FEEDERS:
        P3 = [(x, y, 8.0) for (x, y) in pts]
        dmid = float(np.linalg.norm(np.array(P3[len(P3)//2])-cam.pos))
        if dmid > maxd:
            continue
        lit_k = [t >= arrival(x, y) for (x, y) in pts]
        # wire colour per lit run
        runs, cur, st = [], [], None
        for p, l in zip(P3, lit_k):
            if st is None or l == st:
                cur.append(p)
            else:
                runs.append((st, cur+[p])); cur = [p]
            st = l
        runs.append((st, cur))
        for l, rp in runs:
            if len(rp) > 1:
                cv.line(rp, haze('#BFD0E2' if l else '#6E7480', dmid, 9000), w=3.0, depth=dmid, layer=5)
        if pulses and T_ELECTRON <= t:
            for k in range(0, len(pts)-1, 6):
                ta = arrival(*pts[k])
                if ta <= t <= ta+0.5:
                    p = np.array(P3[k]); q = np.array(P3[min(k+2, len(P3)-1)])
                    d = float(np.linalg.norm(p-cam.pos))
                    cv.line([p, q], P['electric'], w=4.5, depth=d-1, layer=5, soft=0.4)
        if lamps:
            for k in range(0, len(pts), 2):
                x, y = pts[k]
                p = np.array([x+7, y, 6.0])
                d = float(np.linalg.norm(p-cam.pos))
                if d > 6000:
                    continue
                on = t >= arrival(x, y)
                cv.dot(p, haze(mix_hex(P['lampglow'], P['electric'], 0.5) if on else '#6A6460', d, 9000), 3.0 if on else 2.0,
                       depth=d-0.5, layer=5)


def near_plume(x, y, clear=150.0):
    """revision 7 (R7-4): no thread lands within 150 m of the plume (tokens go to rooms where work is done)"""
    sx, sy = STATION
    s = ((sx-x)+(sy-y))/math.sqrt(2)                      # along the wind (south-west)
    s = min(max(s, 0.0), 700.0)
    px, py = sx-s/math.sqrt(2), sy-s/math.sqrt(2)
    return math.hypot(x-px, y-py) < clear+48.0


def draw_station(cv, cam, t=0.0, plume=None):
    """the power station (revision 7): a brick turbine hall 130 x 60 m, four 220 m stacks; lit (tall
    windows) and smoking (a low plume bending south-west, its top under 270 m, gone within 700 m) only in line 22
    (1:00.9-1:07.6); elsewhere an unlit far silhouette"""
    sx, sy = STATION
    lit = 60.9 <= t < 67.8
    if plume is None:
        plume = lit
    if not lit:
        # far level of detail: hall and stacks as one dark silhouette
        cc = cam.to_cam(np.array([sx, sy, 100.0]))
        if cc[2] < 10:
            return
        d = float(np.linalg.norm(cc))
        col = haze('#5A4C4A', d, 9000)
        cv.poly([(sx+65, sy-30, 0), (sx+65, sy+30, 0), (sx+65, sy+30, 34), (sx+65, sy-30, 34)], fill=col, depth=d, layer=5)
        for xx in (sx-48, sx-16, sx+16, sx+48):
            c = np.array([xx, sy, 34.0])
            cv.poly([c-cam.right*4.5, c+cam.right*4.5, c+cam.right*3.5+np.array([0, 0, STACK_H-34]), c-cam.right*3.5+np.array([0, 0, STACK_H-34])],
                    fill=col, depth=d-0.5, layer=5)
        return
    hall = Building(sx-65, sx+65, sy-30, sy+30, 34.0, 'plant', P['brick_dark'], '#5E4A44', -9, 0)
    d = float(np.linalg.norm(hall.c-cam.pos))
    for (Pp, k, n) in box_faces(hall, cam):
        col = hall.roof if k == 'r' else shade(hall.col, k)
        cv.poly(Pp, fill=haze(col, d), line=haze(P['outline'], d), w=2, depth=d+(0.5 if k != 'r' else 0), layer=5)
        if k in 'ens' and d < 6000:
            if k == 'e':
                for m in range(9):
                    yy = sy-26+m*6
                    cv.poly([(sx+65.3, yy, 8), (sx+65.3, yy+3, 8), (sx+65.3, yy+3, 28), (sx+65.3, yy, 28)], fill=haze(P['win_lit'], d), depth=d-1, layer=5)
            else:
                yv = sy+30.3 if k == 'n' else sy-30.3
                for m in range(18):
                    xx = sx-60+m*7
                    cv.poly([(xx, yv, 8), (xx+3.5, yv, 8), (xx+3.5, yv, 28), (xx, yv, 28)], fill=haze(P['win_lit'], d), depth=d-1, layer=5)
    for k, xx in enumerate((sx-48, sx-16, sx+16, sx+48)):
        c = np.array([xx, sy, 34.0])
        r = cam.right*4.5
        dd = float(np.linalg.norm(c+np.array([0, 0, 70])-cam.pos))
        st = [c-r, c+r, c+cam.right*3.5+np.array([0, 0, STACK_H-34]), c-cam.right*3.5+np.array([0, 0, STACK_H-34])]
        cv.poly(st, fill=haze('#7A6A66', dd), line=haze(P['outline'], dd), w=2, depth=dd-k*0.01-2, layer=5)
    if plume:
        # revision 7 (R7-4, r7_c7_c9 part 1): the plume stays low and away from the deck: it leaves the stacks bending
        # south-west with the wind (away from the camera), its top under 270 m, thinning out within 700 m downwind,
        # so from C7's 330 m it lies below eye level, seen against the land and the afterglow band, never the underside
        wd = np.array([-1.0, -1.0])/math.sqrt(2)
        for k in range(30):
            s = 700.0*k/29
            for j, xx in enumerate((sx-48, sx-16, sx+16, sx+48)):
                if k > 6 and j % 2:
                    continue
                zc = STACK_H+20.0*(1-math.exp(-s/200.0))
                r = 10.0+0.03*s
                pc = np.array([xx+wd[0]*s, sy+wd[1]*s, zc])
                dd = float(np.linalg.norm(pc-cam.pos))
                puff = [pc+cam.right*r*1.3*math.cos(q)*(1+0.15*math.sin(3*q+k))+np.array([0, 0, r*0.6*math.sin(q)]) for q in np.linspace(0, 2*math.pi, 14)]
                cv.poly(puff, fill=haze('#DCD6D8', dd), alpha=0.2*(1-s/700.0)**1.3+0.015, depth=dd+5-k*0.001, layer=5)
