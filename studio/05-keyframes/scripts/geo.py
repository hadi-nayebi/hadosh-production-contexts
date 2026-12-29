"""Quadrillion key frames: the one geography every key frame sits in (metres; x east, y north, z up).

Origin: the river mouth on the coast line. The sea is east of the quay (x > 40). Decisions and reasons are in
keyframes.md section 1. The numbers here are the single source for every set script.
"""
import math

# ---- the token deck (one company's month)
BASE = 300.0          # deck base (was 600 m): city, base and the whole wall fit one readable frame
THICK = 800.0         # today's thickness; top 1,100 m
TOP = BASE + THICK
ROW = THICK / 10.67   # the public-text strip: 75 m, one row of ten and two thirds
FILM2024 = THICK / 330.0   # May 2024: 2.4 m
FACE_X = 60.0         # the deck's east cliff face stands 20 m off the quay edge, over the water
BREAK = (-1330.0, -250.0, 0.0)     # v1 single break (unused); round 2 uses BREAKS below

# ---- coast and bay
QUAY_X = 40.0


def shore_y(x):
    """south shore of the northern bay (the deck stops at its water)"""
    if x > QUAY_X:
        return 8000.0
    return 8000.0 + (-x + QUAY_X) * math.tan(math.radians(22)) + 900 * math.sin(x / 5200.0)


NORTH_SHORE = 34000.0


def is_sea(x, y):
    if x > QUAY_X + (0 if y > -20000 else (y + 20000) * 0.25):
        return True
    if y > shore_y(x) and y < NORTH_SHORE + 3000 * math.sin(x / 9000.0):
        return True
    return False


def deck_west(y):
    """the deck's land edge (x) at y: about 2.8 km inland, wavering (round 2, G13)"""
    return -2800.0 + 280 * math.sin(y / 1700.0) + 160 * math.sin(y / 600.0 + 1.0)


def deck_south(x):
    return -2600.0 + 220 * math.sin(x / 900.0) + 90 * math.sin(x / 350.0 + 2.0)


DECK_NORTH = 40000.0   # the face runs on north past the bay along the coast: no end from the sea (G13)

# breaks in the deck (G15): centre x, y, radii (m); lobed walls come from the edge profile
BREAKS = [(-1500.0, -420.0, 230.0, 170.0), (-820.0, 620.0, 190.0, 150.0), (-2150.0, 380.0, 260.0, 200.0)]


def break_margin(x, y):
    m = 1e9
    for (bx, by, rx, ry) in BREAKS:
        a = math.atan2((y - by) / ry, (x - bx) / rx)
        wob = 1 + 0.10 * math.sin(3 * a + bx) + 0.06 * math.sin(5 * a + by)
        r = math.hypot((x - bx) / rx, (y - by) / ry)
        m = min(m, (r - wob) * min(rx, ry))
    return m


def deck_margin(x, y):
    """metres inside the deck's footprint on its land sides and round its breaks (negative outside); the east face is separate"""
    return min(x - deck_west(y), y - deck_south(x), DECK_NORTH - y, break_margin(x, y))


# Revision 8.4 (keyframes.md R3-C1): Acts 1-3 show ONE hero cloud (hero3.py); the spreading deck is Act 4 only.
# r3run sets CLOUD = 'hero' for Acts 1-3 before the world is built; the strip and the column of rows then span the
# hero cloud's east face (measured from its baked mesh, bake/hero_cloud.npz) instead of the 40 km bank.
CLOUD = 'deck'
STRIP_Y = (-2450.0, 9000.0)     # the public-text strip along the face's foot (y range)
COL_Y = (-380.0, 1600.0)        # the column of ten and two-thirds rows (y range)
YF6 = 640.0                     # KF06: the strip's fill front


def set_hero():
    global CLOUD, STRIP_Y, COL_Y, YF6, FACE_X
    CLOUD = 'hero'
    FACE_X = -640.0             # the hero's east face line (R3-C3): its eastmost lobes reach -646 to -650 over z 300-1100
    STRIP_Y = (100.0, 760.0)     # R3-C4: between the face's two buttresses (y 100 and 760), at the foot
    COL_Y = (100.0, 760.0)      # R3-C4: between the buttresses, the rows' ends inside them
    YF6 = 540.0


def deck_inside(x, y):
    if CLOUD == 'hero':
        import hero3
        return hero3.inside(x, y)
    if x > FACE_X + 1:
        return False
    return deck_margin(x, y) > 0


# ---- the river: straight through the new town, an easy S through the mid city and the old town
def river_y(x):
    if x > -600:
        return 0.0
    t = min(1.0, (-600 - x) / 400.0)
    w = t * t * (3 - 2 * t)
    return w * 55.0 * math.sin((x + 600) / 480.0)


def river_w(x):
    """half width of the water"""
    if x > -700:
        return 40.0
    if x < -1000:
        return 30.0
    t = (x + 1000) / 300.0
    return 30.0 + 10.0 * t


EMBANK = 15.0      # quay road + promenade between the water and the building line


def bank_line(x, side):
    """y of the building line on the north (side=+1) or south (side=-1) bank"""
    return river_y(x) + side * (river_w(x) + EMBANK)


# ---- districts (x ranges)
NEW_TOWN = (-650.0, 20.0)
MID_CITY = (-1050.0, -650.0)
OLD_TOWN = (-2400.0, -1050.0)

# ---- hero places
HER_X = 0.0                         # her window's centre (round 2, G12: her block at the river mouth)
HER_FACE_Y = bank_line(HER_X, 1)    # 55.0: her block's south face, over the river
HER_FLOOR = 19.75                   # top floor level
HER_SILL = HER_FLOOR + 0.85         # 20.6
HER_HEAD = HER_FLOOR + 3.05         # 22.8
HER_WIN_C = (HER_SILL + HER_HEAD) / 2
ROOMS = {'R1': 0.0, 'R2': -4.5, 'R3': -9.0, 'R4': -13.5, 'R0': 4.5}   # window centres (x)
BLOCK = (-26.0, 29.0, HER_FACE_Y, HER_FACE_Y + 18.0, 24.4)                # her block x0, x1, y0, y1, parapet

OFFICE_X = -1350.0                  # the 2017 building's centre (x)
OFFICE_FACE_Y = bank_line(OFFICE_X, 1) + 2.0   # its south face on the riverside lane (lane widened 2 m)
OFF_FLOOR = 7.0                     # the office floor (second floor)
OFFICE = dict(x0=-1363.0, x1=-1337.0, y0=OFFICE_FACE_Y, y1=OFFICE_FACE_Y + 16.0, h=14.2)
# office room in local coordinates: ox = x - (OFFICE_X - 8), oy = y - OFFICE_FACE_Y, oz = z - OFF_FLOOR
ROOM_O = (OFFICE_X - 8.0, OFFICE_FACE_Y, OFF_FLOOR)   # its south-west inner corner
ROOM_W, ROOM_D, ROOM_H = 9.0, 6.4, 3.2
OFF_WIN = [(2.3, 3.5), (5.9, 7.1)]   # the two south windows (ox ranges); sill 0.9, head 2.4

PLANT = dict(x0=-120.0, x1=10.0, y0=-835.0, y1=-777.0, h=34.0,
             stacks=[(-145.0, -797.0), (-145.0, -817.0)], stack_h=140.0)
SUBSTATION = (-45.0, -745.0)
# round 2: the station stands on the coast itself, south of the harbour (cooling water straight from the sea), so the thesis
# frame can hold it large beside the cloud's face; two lines run inland to substations on the city's south edge, and the
# feeder (G16) runs up the coast road to the port office
PYLONS = [
    [(-60.0, -760.0), (-300.0, -620.0), (-500.0, -380.0), (-575.0, -165.0)],
    [(-160.0, -790.0), (-720.0, -650.0), (-960.0, -420.0), (-1120.0, -130.0)],
]
SUBSTATIONS = [(-560.0, -150.0), (-1130.0, -115.0)]
HEADLAND = (470.0, -1780.0, 280.0, 170.0, 30.0)   # a rocky point south of the harbour: centre, radii, height
HEAD_LIGHT = (690.0, -1760.0)
MEADOWS = (-1620.0, -1060.0)        # south bank park (x range), open ground under the break
HARBOUR = (-330.0, 40.0, -470.0, -58.0)
LIGHTHOUSE = (430.0, -300.0)
BRIDGES = [-410.0, -840.0, -1720.0]
LANDMARKS = [(-430.0, 280.0, 88.0), (-575.0, 175.0, 62.0), (-95.0, 330.0, 54.0)]
# G18 skyline: the new town's towers (x, y, h, half-width), the harbour tower at the face's foot
TOWERS = [(5.0, 360.0, 125.0, 15.0), (-250.0, 250.0, 104.0, 13.0), (-320.0, 190.0, 82.0, 15.0), (-190.0, 300.0, 72.0, 12.0),
          (-380.0, -240.0, 92.0, 14.0), (-470.0, -300.0, 66.0, 12.0)]
DOME = (-860.0, 200.0)              # mid-city market hall dome
SPIRE = (-1640.0, 150.0)            # old-town church
TOWN_HALL = (-1230.0, -125.0)       # old-town hall with its clock tower (south bank)
PORT_OFFICE = (-40.0, -10.0, -470.0, -436.0, 20.0)   # x0, x1, y0, y1, h: fed by current and rain (lines 22, 36)
FEEDER = [(-40.0, -748.0), (-32.0, -660.0), (-26.0, -572.0), (-24.0, -482.0)]   # G16: station -> port office, up the coast road
