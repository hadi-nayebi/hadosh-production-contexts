"""Round 3 key cameras (05-keyframes): one row per key frame, pure Python (no Blender), read by frames.py and path3.py.

Each key: id, film time (s, film clock = v8 WAV + 1.600 s), line, camera position (m), bearing (deg, 0 north, 90 east),
pitch (deg), lens (mm on a 36 mm-wide sensor). Round-3 staging decisions R3-S1..S9 (keyframes.md section R3) are noted
on the rows they changed.
"""
import math

FACE = 55.0           # her block's south face (y)
HER_FLOOR = 19.75     # her floor (room A, room B); the family floor is one storey below
FAM_FLOOR = 16.70
OFFICE_FACE = -8.0    # the 2017 building's south face (y); its office floor z 7.0; east window centre x -1351.5


def room_cam(xc, d, off, z, floor, aim_depth=1.6, aim_h=1.05):
    """camera d m off her facade, off deg east of the window normal (looking north-west); returns pos, bearing, pitch
    toward a point aim_depth m inside the opening at aim_h over the floor"""
    a = math.radians(off)
    p = (xc + d * math.sin(a), FACE - d * math.cos(a), z)
    t = (xc, FACE + aim_depth, floor + aim_h)
    return p + bp(p, t)


def bp(p, t):
    dx, dy, dz = t[0] - p[0], t[1] - p[1], t[2] - p[2]
    b = math.degrees(math.atan2(dx, dy)) % 360
    pt = math.degrees(math.atan2(dz, math.hypot(dx, dy)))
    return (b, pt)


def K(id, t, line, pos, bearing, pitch, lens, note=''):
    return dict(id=id, t=t, line=line, pos=tuple(float(v) for v in pos), bearing=float(bearing), pitch=float(pitch),
                lens=float(lens), note=note)


def R(id, t, line, xc, d, off, z, floor, lens, note='', **kw):
    c = room_cam(xc, d, off, z, floor, **kw)
    return K(id, t, line, c[:3], c[3], c[4], lens, note)


KEYS = [
    # ---- Act 1
    R(1, 0.8, '1', 0.0, 12.5, 36, 22.6, HER_FLOOR, 70, 'S1: her window from 12.5 m on 70 mm (was 4.7 m, 35 mm); the key at 0.8 s (pre-roll)'),
    K(2, 5.6, '2', (45.0, 14.0, 32.0), 312, -1, 26, 'S1: turned 312 (was 298), 26 mm, and 1.0 s later (every month)'),
    K(3, 8.3, '3', (205.0, -55.0, 238.0), 306, 12, 35),
    K(4, 11.6, '4', (1100.0, -2300.0, 90.0), 318, 12, 24),
    K(5, 13.9, '5', (1500.0, -3300.0, 75.0), 314, 7, 50),
    K(6, 21.0, '6-7', (1500.0, -200.0, 90.0), 298, 9, 35, 'S8: 298 (was 296 in the first R3 pass): the 7.1 s turn from KF05 peaked at 8.0 deg/s under the strict measure'),
    K(7, 25.9, '8', (2300.0, -2300.0, 560.0), 312, 4, 24),
    K(8, 33.0, '9-10', (2700.0, -1400.0, 700.0), 307.3, 0, 40),
    K(9, 37.4, '11', (300.0, -700.0, 520.0), 330, 8, 28),
    K(10, 40.7, '12-13', (40.0, 20.0, 38.0), 318, -5, 32),
    # ---- Act 2: two rooms, two people each, from 13 m on 70 mm (S2)
    R(11, 44.7, '14', 0.0, 13.0, 30, 22.4, HER_FLOOR, 70, 'S2: room A: her answer, her flatmate at the window'),
    R(12, 46.0, '15', -0.6, 13.0, 28, 22.2, HER_FLOOR, 70, 'S2: room A, drifted 0.6 m west onto the flatmate on the phone'),
    R(13, 48.9, '16', -4.5, 12.5, 30, 21.6, HER_FLOOR, 70, 'S2: room B (one move of 4.5 m over 3.0 s): the lease'),
    R(14, 50.8, '17', -5.2, 12.0, 28, 21.8, HER_FLOOR, 70, 'S2: room B: his grandfather holds the postcard to the light'),
    K(15, 55.8, '18-19', (32.0, -12.0, 44.0), 312, -4, 30),
    K(16, 59.2, '20-21', (150.0, -100.0, 120.0), 305, -6, 24),
    K(17, 64.0, '22', (520.0, -1150.0, 30.0), 312, 4, 28),
    K(18, 70.0, '23', (1100.0, -2100.0, 330.0), 322, 0, 26),
    K(19, 73.4, '23-24', (3200.0, -5200.0, 2600.0), 326, -18, 24, 'S3: lower climb (2.6 km)'),
    K(20, 76.4, '25 (industrial)', (9000.0, -22000.0, 8000.0), 326, -20, 20, 'S3: the apex at 8 km (was 25 km)'),
    K(21, 80.2, '25 (cognitive)', (900.0, -2200.0, 1100.0), 316, -18, 24, 'S3: the dive under way: 1.1 km over the coast'),
    # ---- Act 3
    K(22, 85.0, '26', (-1318.0, -40.0, 16.0), 300, 8, 30, 'S3: on the riverside lane, the thread coming down into the 2017 house'),
    K(23, 87.8, '27', (-1344.1, -14.7, 8.0), 312, 2, 35, 'S4: 10 m off its lit east window, over the lane'),
    K(24, 90.0, '28', (-1349.0, -11.2, 8.8), 322, -3, 35, 'S4: 4 m outside the open east window: the title lifts off his page into the opening'),
    K(25, 95.2, '29', (-1351.6, -6.0, 8.55), 300, -1, 30),
    K(26, 100.0, '30', (-1354.4, -7.1, 8.55), 296.8, -2.9, 35),
    K(27, 104.4, '31', (-1354.0, -7.1, 8.6), 290.7, -2.7, 30),
    K(28, 109.0, '32', (-1353.1, -6.8, 8.55), 298.7, -1.3, 45),
    K(29, 114.0, '33', (-1350.4, -4.6, 8.7), 278, -1.2, 24),
    K(30, 118.4, '34', (-1316.0, -13.0, 5.0), 284, 15, 18),
    # ---- Act 4
    K(31, 122.6, '35', (-760.0, -170.0, 110.0), 300, 8, 24),
    K(32, 126.9, '36', (70.0, -540.0, 44.0), 318, -7, 24),
    K(33, 131.0, '37', (75.0, -60.0, 34.0), 316, -2, 32, 'S5: south-east of her block, up the river'),
    R(34, 135.4, '38', 0.0, 13.0, 30, 19.3, FAM_FLOOR, 70, 'S6: the family one floor below her (70 mm, 13 m)'),
    R(35, 137.6, '39', 0.0, 12.5, 28, 22.1, HER_FLOOR, 70, aim_h=1.5, note='S6: crane up one storey to her'),
    K(36, 141.6, '40', (14.0, 5.0, 4.0), 336, 3, 28, 'S7: low over the water 50 m off her block (was 106 m on the far quay)'),
]
BY_ID = {k['id']: k for k in KEYS}


def tstr(t):
    return '%d:%04.1f' % (int(t // 60), t % 60)
