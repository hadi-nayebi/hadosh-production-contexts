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
BREAK = (-1330.0, -250.0, 0.0)     # no break: the climb of line 23 rises past the cliff face instead (keyframes.md 1)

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


def deck_margin(x, y):
    """metres inside the deck's footprint on its land and bay sides (negative outside); the east face is separate"""
    west = -9000 + 2500 * math.sin(y / 3100.0) + 1400 * math.sin(y / 1300.0 + 1.0)
    south = -15000 + 2200 * math.sin(x / 2100.0) + 900 * math.sin(x / 800.0 + 2.0)
    north = shore_y(x) - 400 - 300 * (1 + math.sin(x / 1500.0))
    return min(x - west, y - south, north - y)


def deck_inside(x, y):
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
HER_X = -150.0                      # her window's centre
HER_FACE_Y = bank_line(HER_X, 1)    # 55.0: her block's south face, over the river
HER_FLOOR = 19.75                   # top floor level
HER_SILL = HER_FLOOR + 0.85         # 20.6
HER_HEAD = HER_FLOOR + 3.05         # 22.8
HER_WIN_C = (HER_SILL + HER_HEAD) / 2
ROOMS = {'R1': -150.0, 'R2': -154.5, 'R3': -159.0, 'R4': -163.5, 'R0': -145.5}   # window centres (x)
BLOCK = (-176.0, -121.0, HER_FACE_Y, HER_FACE_Y + 18.0, 24.4)                # her block x0, x1, y0, y1, parapet

OFFICE_X = -1350.0                  # the 2017 building's centre (x)
OFFICE_FACE_Y = bank_line(OFFICE_X, 1) + 2.0   # its south face on the riverside lane (lane widened 2 m)
OFF_FLOOR = 7.0                     # the office floor (second floor)
OFFICE = dict(x0=-1363.0, x1=-1337.0, y0=OFFICE_FACE_Y, y1=OFFICE_FACE_Y + 16.0, h=14.2)
# office room in local coordinates: ox = x - (OFFICE_X - 8), oy = y - OFFICE_FACE_Y, oz = z - OFF_FLOOR
ROOM_O = (OFFICE_X - 8.0, OFFICE_FACE_Y, OFF_FLOOR)   # its south-west inner corner
ROOM_W, ROOM_D, ROOM_H = 9.0, 6.4, 3.2
OFF_WIN = [(2.3, 3.5), (5.9, 7.1)]   # the two south windows (ox ranges); sill 0.9, head 2.4

PLANT = dict(x0=-420.0, x1=-290.0, y0=-835.0, y1=-777.0, h=34.0,
             stacks=[(-445.0, -797.0), (-445.0, -817.0)], stack_h=140.0)
SUBSTATION = (-265.0, -745.0)
# the station stands on the coast south of the harbour (cooling water), under the deck's edge; its lines end at
# substations on the city's south edge; inside the city the current runs underground and on the street lamps
PYLONS = [
    [(-270.0, -740.0), (-400.0, -560.0), (-500.0, -380.0), (-575.0, -165.0)],
    [(-430.0, -770.0), (-720.0, -650.0), (-960.0, -420.0), (-1120.0, -130.0)],
    [(-280.0, -760.0), (-240.0, -600.0), (-210.0, -440.0)],
]
SUBSTATIONS = [(-560.0, -150.0), (-1130.0, -115.0), (-205.0, -425.0)]
HEADLAND = (470.0, -1780.0, 280.0, 170.0, 30.0)   # a rocky point south of the harbour: centre, radii, height
HEAD_LIGHT = (690.0, -1760.0)
MEADOWS = (-1620.0, -1060.0)        # south bank park (x range), open ground under the break
HARBOUR = (-330.0, 40.0, -470.0, -58.0)
LIGHTHOUSE = (430.0, -300.0)
BRIDGES = [-410.0, -840.0, -1720.0]
LANDMARKS = [(-430.0, 280.0, 88.0), (-290.0, -260.0, 72.0), (-575.0, 175.0, 62.0), (-95.0, 330.0, 54.0)]
