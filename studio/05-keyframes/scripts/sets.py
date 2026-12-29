"""Quadrillion key frames: the local sets (her floor's rooms, the 2017 office, the deck's strip and rows, rain,
rising words and pages, the seed cloud, the plant's plume) and the text placeholders at their real em."""
import math
import numpy as np
import bpy
from mathutils import Vector
import kfw as K
import geo as G
import people as Pp
from kfw import lin, mix, Geo, h01
from world import C

ROOMS_Y0 = G.HER_FACE_Y + 0.3     # inner face of her block's south wall
ROOM_D = 5.2
PCARD = {}


def room_box(g, x0, x1, y0, y1, z0, z1, wall, floor, ceil):
    """inside faces of a room (seen from within or through a window)"""
    g.face([(x0, y1, z0), (x1, y1, z0), (x1, y1, z1), (x0, y1, z1)][::-1], wall)             # back wall, faces -y
    g.face([(x0, y0, z0), (x0, y1, z0), (x0, y1, z1), (x0, y0, z1)][::-1], mix(wall, floor, 0.15))   # west wall faces +x
    g.face([(x1, y1, z0), (x1, y0, z0), (x1, y0, z1), (x1, y1, z1)][::-1], mix(wall, ceil, 0.1))    # east wall faces -x
    g.face([(x0, y0, z0), (x1, y0, z0), (x1, y1, z0), (x0, y1, z0)], floor)                   # floor faces +z
    g.face([(x0, y1, z1), (x1, y1, z1), (x1, y0, z1), (x0, y0, z1)], ceil)                    # ceiling faces -z


def desk(g, x0, x1, y0, y1, top, col):
    g.box(x0, x1, y0, y1, top - 0.04, top, col, sides='nsewtb')
    for (x, y) in ((x0 + 0.05, y0 + 0.05), (x1 - 0.05, y0 + 0.05), (x0 + 0.05, y1 - 0.05), (x1 - 0.05, y1 - 0.05)):
        g.rod((x, y, 0 + top - top), (x, y, top - 0.04), 0.025, 0.025, mix(col, lin('#202020'), 0.3), n=4)


def laptop(g, x, y, z, yaw, screen_lit=True, w=0.34):
    """base on the desk at (x,y,z); the screen faces the user (yaw = direction from laptop to user)"""
    c, s = math.cos(yaw), math.sin(yaw)
    ax = (-s, c, 0); ay = (c, s, 0)
    g.obox((x, y, z + 0.01), ax, ay, (0, 0, 1), w / 2, 0.12, 0.01, lin('#8A8A90'))
    hinge = (x - c * 0.12, y - s * 0.12, z + 0.02)
    up = (-c * 0.25, -s * 0.25, 0.97)
    n = np.cross(ax, up); n = n / np.linalg.norm(n)
    cen = (hinge[0] + up[0] * 0.11, hinge[1] + up[1] * 0.11, hinge[2] + up[2] * 0.11)
    g.obox(cen, ax, up, tuple(n), w / 2, 0.11, 0.006, lin('#9A9AA2'))
    if screen_lit:
        sc = (cen[0] + c * 0.008, cen[1] + s * 0.008, cen[2])
        g.obox(sc, ax, up, tuple(n), w / 2 - 0.015, 0.095, 0.002, lin('#D8E0EA'), lit=False)


def chair(g, x, y, z, yaw, col):
    c, s = math.cos(yaw), math.sin(yaw)
    g.obox((x, y, z + 0.45), (c, s, 0), (-s, c, 0), (0, 0, 1), 0.22, 0.22, 0.03, col)
    g.obox((x - c * 0.22, y - s * 0.22, z + 0.75), (c, s, 0), (-s, c, 0), (0, 0, 1), 0.03, 0.22, 0.28, col)


def plant(g, x, y, z, r=0.22):
    g.rod((x, y, z), (x, y, z + 0.22), 0.11, 0.13, lin('#8A5A44'), n=8)
    g.sphere((x, y, z + 0.22 + r * 0.8), r, lin('#4E6A48'), nu=8, nv=5)


def shelf(g, x0, x1, y, z0, z1, seed, facing=-1):
    """bookshelf against a wall at y; books as coloured slabs"""
    d = 0.32 * facing
    g.box(min(x0, x1), max(x0, x1), min(y, y + d), max(y, y + d), z0, z1, lin('#5A4436'), sides='nsewt')
    rows = int((z1 - z0) / 0.36)
    for r in range(rows):
        zb = z0 + 0.04 + r * 0.36
        x = x0
        k = 0
        while x < x1 - 0.06:
            w = 0.03 + 0.04 * h01(seed, r, k)
            hh = 0.2 + 0.1 * h01(seed, r, k, 2)
            col = [lin('#8A4A3E'), lin('#4E5E7A'), lin('#C8B890'), lin('#5E7A5A'), lin('#9A7A4A')][int(h01(seed, r, k, 3) * 5)]
            g.box(x, x + w, min(y + d * 0.1, y + d * 0.95), max(y + d * 0.1, y + d * 0.95), zb, zb + hh, col)
            x += w + 0.005; k += 1


def lamp(g, x, y, z, h=0.45):
    g.rod((x, y, z), (x, y, z + h), 0.012, 0.012, lin('#6A5A4A'), n=4)
    g.rod((x, y, z + h - 0.02), (x, y, z + h + 0.14), 0.14, 0.06, lin('#F6DCA6'), n=10)


# ------------------------------------------------------------------ her floor: rooms R0-R4
def build_rooms():
    g = Geo()
    z0 = G.HER_FLOOR; z1 = z0 + 3.15
    y0 = ROOMS_Y0; y1 = y0 + ROOM_D
    walls = {'R0': lin('#5E5048'), 'R1': lin('#6A5446'), 'R2': lin('#66523F'), 'R3': lin('#5C5048'), 'R4': lin('#645040')}
    for k, xc in G.ROOMS.items():
        x0, x1 = xc - 2.2, xc + 2.2
        room_box(g, x0, x1, y0, y1, z0, z1, walls[k], lin('#4A3A30'), lin('#56483E'))
        # a picture on the back wall, a doorway with warmer light beyond
        g.face([(x0 + 0.5, y1 - 0.01, z0 + 1.3), (x0 + 1.3, y1 - 0.01, z0 + 1.3), (x0 + 1.3, y1 - 0.01, z0 + 1.9), (x0 + 0.5, y1 - 0.01, z0 + 1.9)][::-1], lin('#5A6A7A'), lit=False)
        g.face([(x1 - 1.3, y1 - 0.01, z0), (x1 - 0.4, y1 - 0.01, z0), (x1 - 0.4, y1 - 0.01, z0 + 2.1), (x1 - 1.3, y1 - 0.01, z0 + 2.1)][::-1], lin('#B8905E'), lit=False)
        # ceiling lamp pool on the floor
        g.face([(xc - 0.9, y0 + 1.8, z0 + 0.005), (xc + 0.9, y0 + 1.8, z0 + 0.005), (xc + 0.9, y0 + 3.4, z0 + 0.005), (xc - 0.9, y0 + 3.4, z0 + 0.005)], lin('#6E5442'), lit=False)
        g.rod((xc, y0 + 2.6, z1), (xc, y0 + 2.6, z1 - 0.5), 0.01, 0.01, lin('#3A3030'), n=4)
        g.rod((xc, y0 + 2.6, z1 - 0.5), (xc, y0 + 2.6, z1 - 0.7), 0.06, 0.22, lin('#F4D8A4'), n=10)
    # R1, hers: desk at the window, laptop facing her, a plant on the sill, shelves on the east wall
    xc = G.ROOMS['R1']
    desk(g, xc - 0.75, xc + 0.55, y0 + 0.15, y0 + 0.85, z0 + 0.74, lin('#7A5A44'))
    plant(g, xc + 0.85, y0 + 0.12, z0 + 0.85, 0.2)
    lamp(g, xc + 0.42, y0 + 0.6, z0 + 0.74)
    shelf(g, xc + 1.0, xc + 2.15, y0 + 2.4, z0, z0 + 2.0, 11, facing=1)
    g.box(xc - 0.4, xc + 0.3, y0 + 0.55, y0 + 0.62, z0 + 0.74, z0 + 0.85, lin('#C8A87A'))  # a mug and a book
    # R2: kitchen counter on the back wall
    xc = G.ROOMS['R2']
    g.box(xc - 2.15, xc + 0.4, y1 - 0.65, y1, z0, z0 + 0.92, lin('#8A8478'), cols={'t': lin('#B8B0A4')})
    g.box(xc - 2.15, xc + 0.4, y1 - 0.4, y1, z0 + 1.5, z0 + 2.2, lin('#7A7468'))
    # R3: desk with a laptop and a monitor, a pin board
    xc = G.ROOMS['R3']
    desk(g, xc - 0.8, xc + 0.6, y0 + 0.15, y0 + 0.85, z0 + 0.74, lin('#6E5A4A'))
    lamp(g, xc - 0.65, y0 + 0.4, z0 + 0.74)
    shelf(g, xc - 2.15, xc - 1.2, y1 - 0.02, z0, z0 + 2.2, 13, facing=-1)
    # R4: armchair, side table, bookshelf, framed photos
    xc = G.ROOMS['R4']
    shelf(g, xc - 2.15, xc - 0.2, y1 - 0.02, z0, z0 + 2.2, 17, facing=-1)
    g.box(xc + 0.6, xc + 1.0, y0 + 0.6, y0 + 1.0, z0, z0 + 0.55, lin('#6A5040'))
    lamp(g, xc + 0.8, y0 + 0.8, z0 + 0.55, 0.5)
    # R0: a lit window only (the young man's flat): sofa and TV glow
    xc = G.ROOMS['R0']
    g.box(xc - 1.4, xc + 1.0, y1 - 1.0, y1 - 0.2, z0, z0 + 0.8, lin('#5E6A7A'))
    K.to_mesh('rooms', g, haze=False)

    # --- the people in the opening (lines 1-17) and at the end (lines 38-40), as two sets
    a = Geo()
    xc = G.ROOMS['R1']
    Pp.figure(a, 'her', (xc - 0.1, y0 + 1.35, z0), -math.pi / 2, 'seated', 'typing', head_tilt=-0.15, skin_lit=0.25)
    chair(a, xc - 0.1, y0 + 1.45, z0, -math.pi / 2, lin('#5A4A40'))
    laptop(a, xc - 0.1, y0 + 0.5, z0 + 0.74, math.pi / 2)
    xc = G.ROOMS['R2']
    # round 2: she stands at the railing, turned to look out along the river (profile to the camera)
    Pp.figure(a, 'phone', (xc - 0.1, y0 + 0.55, z0), -2.25, 'standing', 'phone_ear_st', head_turn=0.15)
    xc = G.ROOMS['R3']
    Pp.figure(a, 'lease', (xc - 0.1, y0 + 1.4, z0), -math.pi / 2, 'seated', 'laptop', head_tilt=-0.2)
    chair(a, xc - 0.1, y0 + 1.5, z0, -math.pi / 2, lin('#4A4A50'))
    laptop(a, xc - 0.1, y0 + 0.5, z0 + 0.74, math.pi / 2, w=0.38)
    xc = G.ROOMS['R4']
    g2 = a
    # armchair facing south-east toward the window light
    yaw4 = -0.95
    g2.obox((xc - 0.2, y0 + 1.5, z0 + 0.22), (math.cos(yaw4), math.sin(yaw4), 0), (-math.sin(yaw4), math.cos(yaw4), 0), (0, 0, 1), 0.42, 0.45, 0.22, lin('#7A4A44'))
    g2.obox((xc - 0.2 - math.cos(yaw4) * 0.38, y0 + 1.5 - math.sin(yaw4) * 0.38, z0 + 0.6), (math.cos(yaw4), math.sin(yaw4), 0), (-math.sin(yaw4), math.cos(yaw4), 0), (0, 0, 1), 0.08, 0.45, 0.45, lin('#7A4A44'))
    # round 2: he holds the postcard up into the window light to read it
    Pp.figure(a, 'older', (xc - 0.2, y0 + 1.5, z0 - 0.02), yaw4, 'seated', 'card_up', head_tilt=0.12, head_turn=0.05)
    hp = Pp.hand_pos('older', (xc - 0.2, y0 + 1.5, z0 - 0.02), yaw4, 'r', 'seated', 'card_up')
    cc = (hp[0] + 0.05 * math.cos(yaw4), hp[1] + 0.05 * math.sin(yaw4), hp[2] + 0.06)
    a.obox(cc, (math.cos(yaw4 + 1.57), math.sin(yaw4 + 1.57), 0), (0, 0, 1),
           (math.cos(yaw4), math.sin(yaw4), 0), 0.10, 0.07, 0.003, lin('#F0E6D0'), lit=False)
    PCARD['c'] = cc
    xc = G.ROOMS['R0']
    Pp.figure(a, 'son', (xc - 0.2, y0 + 3.6, z0 + 0.1), -math.pi / 2, 'seated', 'rest', scale=1.1)
    K.to_mesh('people_open', a, haze=False)

    e = Geo()
    xc = G.ROOMS['R1']
    chair(e, xc - 0.1, y0 + 1.45, z0, -math.pi / 2, lin('#5A4A40'))
    Pp.figure(e, 'her', (xc - 0.1, y0 + 1.35, z0), -math.pi / 2, 'seated', 'phone_hold', head_tilt=-0.35, skin_lit=0.2)
    hp = Pp.hand_pos('her', (xc - 0.1, y0 + 1.35, z0), -math.pi / 2, 'r', 'seated', 'phone_hold')
    e.obox((hp[0], hp[1] - 0.02, hp[2] + 0.04), (1, 0, 0), (0, -0.5, 0.86), (0, 0.86, 0.5), 0.038, 0.075, 0.005, lin('#D8E0EA'), lit=False)
    laptop(e, xc - 0.3, y0 + 0.5, z0 + 0.74, math.pi / 2, screen_lit=False)
    # family dinner in R2: table along the window; father and son face the window, the mother passes the dish
    xc = G.ROOMS['R2']
    zt = z0 + 0.74
    desk(e, xc - 1.0, xc + 0.9, y0 + 1.0, y0 + 1.8, zt, lin('#7A5A44'))
    for k, (px, py) in enumerate(((xc - 0.6, y0 + 1.55), (xc + 0.35, y0 + 1.55), (xc + 0.6, y0 + 1.25))):
        e.rod((px, py, zt), (px, py, zt + 0.01), 0.13, 0.13, lin('#E8E2D8'), n=12, lit=False)
    e.rod((xc - 0.05, y0 + 1.4, zt), (xc - 0.05, y0 + 1.4, zt + 0.14), 0.05, 0.05, lin('#B8B0A0'), n=8)  # jug
    Pp.figure(e, 'mother', (xc - 1.4, y0 + 1.4, z0), 0.0, 'seated', 'dish', head_turn=0.3)
    hp = Pp.hand_pos('mother', (xc - 1.4, y0 + 1.4, z0), 0.0, 'r', 'seated', 'dish')
    e.rod((hp[0] + 0.05, hp[1] + 0.03, hp[2] - 0.02), (hp[0] + 0.05, hp[1] + 0.03, hp[2] + 0.06), 0.16, 0.13, lin('#D8C8A8'), n=12)
    Pp.figure(e, 'father', (xc - 0.4, y0 + 2.25, z0), -math.pi / 2, 'seated', 'dish', head_turn=-0.6)
    Pp.figure(e, 'son', (xc + 0.5, y0 + 2.25, z0), -math.pi / 2, 'seated', 'phone_hold', head_tilt=-0.4)
    hp = Pp.hand_pos('son', (xc + 0.5, y0 + 2.25, z0), -math.pi / 2, 'r', 'seated', 'phone_hold')
    e.obox((hp[0], hp[1] - 0.02, hp[2] + 0.04), (1, 0, 0), (0, -0.5, 0.86), (0, 0.86, 0.5), 0.038, 0.075, 0.005, lin('#D8E0EA'), lit=False)
    for (px, py, yw) in ((xc - 1.4, y0 + 1.5, 0.0), (xc - 0.4, y0 + 2.35, -math.pi / 2), (xc + 0.5, y0 + 2.35, -math.pi / 2)):
        chair(e, px, py, z0, yw, lin('#5A4A40'))
    # R3 and R4 at the end: lit, someone reading; the TV flat
    Pp.figure(e, 'older', (G.ROOMS['R4'] - 0.2, y0 + 1.5, z0 - 0.02), -0.95, 'seated', 'phone_hold', head_tilt=-0.3)
    Pp.figure(e, 'lease', (G.ROOMS['R3'] + 0.6, y0 + 2.4, z0), -2.2, 'standing', 'arms_crossed')
    K.to_mesh('people_end', e, haze=False)


# ------------------------------------------------------------------ the 2017 office
def oxyz(ox, oy, oz):
    return (G.ROOM_O[0] + ox, G.ROOM_O[1] + oy, G.ROOM_O[2] + oz)


def build_office():
    g = Geo()
    W, D, H = G.ROOM_W, G.ROOM_D, G.ROOM_H
    x0, y0, z0 = G.ROOM_O
    room_box(g, x0, x0 + W, y0 + 0.35, y0 + D, z0, z0 + H, lin('#B4A690'), lin('#6A4E3A'), lin('#C4B8A4'))
    # inner face of the south wall around the windows
    for (a, b) in [(0, 2.3), (3.5, 5.9), (7.1, W)]:
        g.face([(x0 + a, y0 + 0.35, z0), (x0 + b, y0 + 0.35, z0), (x0 + b, y0 + 0.35, z0 + H), (x0 + a, y0 + 0.35, z0 + H)], lin('#A89A84'))
    for (a, b) in G.OFF_WIN:
        g.face([(x0 + a, y0 + 0.35, z0), (x0 + b, y0 + 0.35, z0), (x0 + b, y0 + 0.35, z0 + 0.9), (x0 + a, y0 + 0.35, z0 + 0.9)], lin('#A89A84'))
        g.face([(x0 + a, y0 + 0.35, z0 + 2.4), (x0 + b, y0 + 0.35, z0 + 2.4), (x0 + b, y0 + 0.35, z0 + H), (x0 + a, y0 + 0.35, z0 + H)], lin('#A89A84'))
    # fluorescent strip lights
    for k in range(3):
        g.box(x0 + 1.5 + k * 2.8, x0 + 2.7 + k * 2.8, y0 + 2.6, y0 + 2.9, z0 + H - 0.06, z0 + H - 0.01, lin('#F4F0E4'), lit=False, sides='b')
    # the whiteboard on the west wall: board, frame, tray, markers, eraser, a printout under a magnet
    bx = x0 + 0.03
    by0, by1, bz0, bz1 = y0 + 1.1, y0 + 5.3, z0 + 0.85, z0 + 2.15
    g.box(bx - 0.03, bx + 0.02, by0 - 0.04, by1 + 0.04, bz0 - 0.04, bz1 + 0.04, lin('#9A9AA0'), sides='e')
    g.face([(bx + 0.025, by0, bz0), (bx + 0.025, by1, bz0), (bx + 0.025, by1, bz1), (bx + 0.025, by0, bz1)], lin('#F2F0EA'), lit=False)
    g.box(bx, bx + 0.09, by0, by1, bz0 - 0.06, bz0 - 0.03, lin('#8A8A92'))
    for k, col in enumerate(('#3A2E26', '#8A3A34', '#3A5A8A')):
        g.rod((bx + 0.05, by0 + 0.6 + k * 0.18, bz0 - 0.025), (bx + 0.05, by0 + 0.72 + k * 0.18, bz0 - 0.025), 0.012, 0.012, lin(col), n=6)
    g.box(bx + 0.02, bx + 0.07, by1 - 0.5, by1 - 0.35, bz0 - 0.03, bz0 + 0.02, lin('#3A3A40'))
    g.face([(bx + 0.03, by1 - 0.7, bz1 - 0.55), (bx + 0.03, by1 - 0.4, bz1 - 0.55), (bx + 0.03, by1 - 0.4, bz1 - 0.12), (bx + 0.03, by1 - 0.7, bz1 - 0.12)], lin('#E8E4DA'), lit=False)
    # ghosting of old erased work (soft grey smears)
    for k in range(5):
        yy = by0 + 0.3 + 0.75 * k; zz = bz0 + 0.2 + 0.18 * (k % 3)
        g.face([(bx + 0.027, yy, zz), (bx + 0.027, yy + 0.6, zz + 0.05), (bx + 0.027, yy + 0.6, zz + 0.09), (bx + 0.027, yy, zz + 0.04)], lin('#EFEDE7'), lit=False)   # ghosting at ~5 %
    # desk A by the east window, its lamp, a coffee mug with a ring, a pen; a printer on a cabinet
    desk(g, x0 + 4.7, x0 + 6.1, y0 + 0.75, y0 + 1.65, z0 + 0.75, lin('#7A5A44'))
    lamp(g, x0 + 4.85, y0 + 1.45, z0 + 0.75, 0.42)
    g.rod((x0 + 5.6, y0 + 1.45, z0 + 0.75), (x0 + 5.6, y0 + 1.45, z0 + 0.86), 0.04, 0.04, lin('#E8E2D6'), n=10)
    g.rod((x0 + 5.6, y0 + 1.45, z0 + 0.86), (x0 + 5.6, y0 + 1.45, z0 + 0.861), 0.034, 0.034, lin('#4A3226'), n=10, lit=False)
    g.box(x0 + 7.6, x0 + 8.9, y0 + 0.5, y0 + 1.1, z0, z0 + 0.7, lin('#6A6A70'))
    g.box(x0 + 7.75, x0 + 8.6, y0 + 0.55, y0 + 1.05, z0 + 0.7, z0 + 0.95, lin('#D8D6D0'))
    # the long reading table along the north wall with dictionaries open and stacked
    desk(g, x0 + 1.2, x0 + 6.4, y0 + 4.5, y0 + 5.4, z0 + 0.75, lin('#6E523E'))
    for k in range(9):
        bx_ = x0 + 1.4 + k * 0.55
        n = 1 + int(h01(k, 61) * 3)
        for j in range(n):
            col = [lin('#6A2E2A'), lin('#2E3E5A'), lin('#4A5A3A'), lin('#7A5A2A')][int(h01(k, j, 62) * 4)]
            g.box(bx_, bx_ + 0.28, y0 + 4.75, y0 + 5.15, z0 + 0.75 + j * 0.075, z0 + 0.82 + j * 0.075, col)
        if k % 3 == 1:   # an open dictionary
            g.box(bx_ - 0.05, bx_ + 0.42, y0 + 4.58, y0 + 4.86, z0 + 0.75, z0 + 0.79, lin('#EAE2CE'), lit=False)
    shelf(g, x0 + 6.6, x0 + 8.9, y0 + D - 0.02, z0, z0 + 2.2, 23, facing=-1)
    for k in range(2):
        bx_ = x0 + 3.95 + k * 0.62
        g.box(bx_, bx_ + 0.5, y0 + 4.55, y0 + 4.9, z0 + 0.75, z0 + 0.78, lin('#EFE8D6'), lit=False)
        g.box(bx_ + 0.245, bx_ + 0.255, y0 + 4.55, y0 + 4.9, z0 + 0.78, z0 + 0.785, lin('#8A7A6A'), lit=False)
        for j in range(6):
            for side in (0, 1):
                g.box(bx_ + 0.03 + side * 0.25, bx_ + 0.2 + side * 0.25, y0 + 4.84 - j * 0.045, y0 + 4.85 - j * 0.045, z0 + 0.781, z0 + 0.782, lin('#7A6E64'), lit=False)
    # round 2: the north wall's second board became a cork wall of the period's sticky notes and printouts
    g.face([(x0 + 1.3, y0 + D - 0.02, z0 + 1.2), (x0 + 3.0, y0 + D - 0.02, z0 + 1.2), (x0 + 3.0, y0 + D - 0.02, z0 + 2.1), (x0 + 1.3, y0 + D - 0.02, z0 + 2.1)][::-1], lin('#9A7A58'), lit=False)
    for k in range(16):
        nx_ = x0 + 1.4 + (k % 6) * 0.26 + 0.05 * h01(k, 71); nz_ = z0 + 1.3 + (k // 6) * 0.27 + 0.04 * h01(k, 72)
        col = [lin('#E8D870'), lin('#E8A0A8'), lin('#A8D8E0'), lin('#F0EEE6')][int(h01(k, 73) * 4)]
        w_ = 0.075 if col != lin('#F0EEE6') else 0.1
        g.face([(nx_, y0 + D - 0.03, nz_), (nx_ + w_, y0 + D - 0.03, nz_), (nx_ + w_, y0 + D - 0.03, nz_ + w_ * (1.0 if w_ < 0.09 else 1.4)), (nx_, y0 + D - 0.03, nz_ + w_ * (1.0 if w_ < 0.09 else 1.4))][::-1], col, lit=False)
    # jackets on chairs, chairs
    chair(g, x0 + 6.5, y0 + 1.2, z0, math.pi, lin('#3E3E46'))
    for k in range(3):
        chair(g, x0 + 2.0 + k * 1.6, y0 + 5.9, z0, -math.pi / 2, lin('#3E3E46'))
    K.to_mesh('office', g, haze=False)
    gl = Geo()
    for (a, b) in G.OFF_WIN:
        gl.face([(x0 + a - 0.3, y0 + 0.4, z0 + 0.85), (x0 + b + 0.3, y0 + 0.4, z0 + 0.85), (x0 + b + 0.3, y0 + 0.4, z0 + 2.45), (x0 + a - 0.3, y0 + 0.4, z0 + 2.45)], lin('#FFE6B4'), lit=False)
    K.to_mesh('office_glow', gl, haze=True)
    bpy.data.objects['office_glow'].hide_render = True

    # the team, in three stagings
    r = Geo()   # reading (lines 27-29): A reads the paper at his desk; C reads a dictionary; B at the board
    Pp.figure(r, 'A', oxyz(6.5, 1.2, 0), math.pi, 'seated', 'paper', head_tilt=-0.35)
    hl = Pp.hand_pos('A', oxyz(6.5, 1.2, 0), math.pi, 'l', 'seated', 'paper')
    hr = Pp.hand_pos('A', oxyz(6.5, 1.2, 0), math.pi, 'r', 'seated', 'paper')
    pc = ((hl[0] + hr[0]) / 2 - 0.03, (hl[1] + hr[1]) / 2, (hl[2] + hr[2]) / 2 + 0.06)
    # the paper held tilted up toward him (normal toward his face, up and east)
    r.obox(pc, (0, -1, 0), (-0.55, 0, 0.835), (0.835, 0, 0.55), 0.105, 0.1485, 0.001, lin('#F2ECDC'), lit=False)
    Pp.figure(r, 'Cc', oxyz(3.3, 5.75, 0), -math.pi / 2, 'seated', 'chin', head_tilt=-0.45)
    Pp.figure(r, 'B', oxyz(0.75, 3.6, 0), math.pi, 'standing', 'rest', head_turn=-0.3)
    K.to_mesh('team_read', r, haze=False)
    PAPER['pc'] = pc
    d = Geo()   # drawing (lines 30-32): B writes at the board; A stands and points; C turned toward the board
    Pp.figure(d, 'B', oxyz(0.62, 2.55, 0), math.pi * 0.92, 'standing', 'marker', head_turn=0.0)
    Pp.figure(d, 'A', oxyz(1.35, 4.35, 0), math.pi * 1.12, 'standing', 'point', head_turn=0.1)
    Pp.figure(d, 'Cc', oxyz(3.0, 4.0, 0), math.pi * 0.98, 'seated', 'laptop', head_tilt=0.0)
    laptop(d, *oxyz(2.55, 4.05, 0.75), 0.0)
    K.to_mesh('team_draw', d, haze=False)
    b = Geo()   # born (line 33): all three turned to the board, lit warm
    Pp.figure(b, 'B', oxyz(0.95, 2.4, 0), math.pi * 0.95, 'standing', 'rest', skin_lit=0.35)
    Pp.figure(b, 'A', oxyz(1.6, 3.9, 0), math.pi * 1.1, 'standing', 'arms_crossed', skin_lit=0.35)
    Pp.figure(b, 'Cc', oxyz(2.9, 3.2, 0), math.pi * 0.98, 'seated', 'rest', skin_lit=0.35)
    K.to_mesh('team_born', b, haze=False)


PAPER = {}


# ------------------------------------------------------------------ text helpers
TXT = []


def txt(name, body, em, pos, right, up=(0, 0, 1), font='lora', col='#FCF3E0', align='CENTER', valign='CENTER', lsp=1.0, must=False):
    # R3-T1: a must-read text's em is its TRUE em (sflib.em_factor): Blender's font size spans the font's head-table
    # yMax - yMin, so the Blender size is em x that span (Lora 1.433, Liberation Serif Bold 1.311); round 2 set the
    # Blender size to the em and so measured every must-read text 30 % too large (70 px "em" = 49 px true em)
    k = em_k(font) if must else 1.0
    ob = K.text_mesh(name, body, font=font, size=em * k, col=col, align=align, valign=valign, lsp=lsp)
    ob['em'] = em
    K.place(ob, pos, right, up)
    ob['must'] = must
    TXT.append(ob.name)
    return ob


_EMK = {}


def em_k(font):
    """(yMax - yMin) / unitsPerEm of the font: sflib.em_factor (04-style/scripts/sflib.py), on this kit's font table"""
    if font not in _EMK:
        from fontTools.ttLib import TTFont
        hd = TTFont(K.FONTS[font])['head']
        _EMK[font] = (hd.yMax - hd.yMin) / hd.unitsPerEm
    return _EMK[font]


def clear(prefix):
    for ob in list(bpy.data.objects):
        if ob.name.startswith(prefix):
            K.HAZE.pop(ob.name, None)
            bpy.data.objects.remove(ob)


# ------------------------------------------------------------------ the strip and its copies on the cliff face
SNIPPETS = [('Call me Ishmael.', 'times'), ('новости', 'sans'), ('2 cups flour', 'lora'), ('мир', 'serif'),
            ('x = 42;', 'mono'), ('λόγος', 'serif'), ('STORM HITS', 'sansb'), ('+1 same bug', 'sans'),
            ('¿Dónde?', 'serif'), ('The Nile flows north.', 'lora'), ('Dear Ana,', 'hand')]


def build_strip():
    """one row of public text along the cliff's foot, and its ten and two-thirds copies in one column"""
    em = 0.68 * G.ROW
    # base snippet meshes (shared)
    base = []
    for k, (s, f) in enumerate(SNIPPETS):
        ob = K.text_mesh('snip%02d' % k, s, font=f, size=em, col='#3A2E26', align='LEFT', valign='CENTER')
        bb = [v[0] for v in ob.bound_box]
        base.append((ob.data, max(bb) - min(bb)))
        bpy.data.objects.remove(ob)
    x0s = G.FACE_X + 9.0       # the strip lies on the face's flat foot (round 2: no longer 20 m proud of it)
    x1s = G.FACE_X + 17.0      # the column's rows lie flush on the flattened face behind them (G17)

    def row(name, z, ya, yb, seed_off=0, x=None):
        g = Geo()
        g.face([(x - 0.5, ya, z + 2.5), (x - 0.5, yb, z + 2.5), (x - 0.5, yb, z + G.ROW - 2.5), (x - 0.5, ya, z + G.ROW - 2.5)], C['strip'], lit=False)
        # a darker seam under each copy, so the rows read as stacked strips, not one slab
        g.face([(x - 0.4, ya, z), (x - 0.4, yb, z), (x - 0.4, yb, z + 2.5), (x - 0.4, ya, z + 2.5)], mix(C['strip'], C['face_foot'], 0.75), lit=False)
        # feathered top edge: a lighter, ragged band (the estimate)
        for k, yy in enumerate(np.arange(ya, yb, 40.0)):
            hh = 6 + 10 * h01(k, 3)
            g.face([(x - 0.6, yy, z + G.ROW), (x - 0.6, yy + 40, z + G.ROW), (x - 0.6, yy + 40, z + G.ROW + hh * 0.6), (x - 0.6, yy, z + G.ROW + hh)], mix(C['strip'], C['face_foot'], 0.4), lit=False)
        band = K.to_mesh(name + '_band', g)
        obs = [band]
        y = ya + 30.0
        k = seed_off
        while True:
            me, w = base[k % len(base)]
            if y + w > yb - 20:
                break
            ob = bpy.data.objects.new('%s_t%03d' % (name, k), me)
            bpy.context.scene.collection.objects.link(ob)
            K.place(ob, (x + 0.6, y, z + G.ROW * 0.5), (0, 1, 0), (0, 0, 1))
            ob['em'] = em
            obs.append(ob)
            y += w + 0.9 * em
            k += 1
        return obs
    STRIP['row0'] = row('strip', G.BASE + 2.0, G.STRIP_Y[0], G.STRIP_Y[1], x=x0s)
    # the column (G17): the strip and nine identical copies, then a two-thirds copy: 10.67 rows = the wall's 800 m
    ya, yb = G.COL_Y
    for r in range(1, 10):
        STRIP['row%d' % r] = row('rows%02d' % r, G.BASE + 2.0 + r * G.ROW, ya, yb, x=x1s)
    g = Geo()
    z = G.BASE + 2.0 + 10 * G.ROW
    x = x1s
    g.face([(x - 0.5, ya, z + 2.5), (x - 0.5, yb, z + 2.5), (x - 0.5, yb, z + G.ROW * 0.667), (x - 0.5, ya, z + G.ROW * 0.667)], mix(C['strip'], C['face_top'], 0.45), lit=False)
    g.face([(x - 0.4, ya, z), (x - 0.4, yb, z), (x - 0.4, yb, z + 2.5), (x - 0.4, ya, z + 2.5)], mix(C['strip'], C['face_foot'], 0.75), lit=False)
    # its partial copy: the first snippets only, a third shorter (cut off at the wall's top line)
    for k in range(int((yb - ya) / 26.0)):
        yy = ya + 18 + k * 26.0
        hh = G.ROW * (0.22 + 0.16 * h01(k, 31))
        g.face([(x + 0.4, yy, z + 9), (x + 0.4, yy + 16 * (0.6 + 0.4 * h01(k, 32)), z + 9), (x + 0.4, yy + 16 * (0.6 + 0.4 * h01(k, 32)), z + 9 + hh), (x + 0.4, yy, z + 9 + hh)], mix(C['strip'], lin('#3A2E26'), 0.55), lit=False)
    STRIP['row10'] = [K.to_mesh('rows10_band', g)]


STRIP = {}


def show_rows(n_full, strip_alpha=1.0):
    for k, obs in STRIP.items():
        r = int(k[3:])
        vis = (r == 0) or (r <= n_full)
        for ob in obs:
            ob.hide_render = not vis or (r == 0 and strip_alpha <= 0)


# ------------------------------------------------------------------ rain (per frame)
def rain(cam_pos, lens, roofs, k_beads=1, region=None, front=None, honey=1.0, skip_near_plant=150.0, wmin=1.1, reach=1000.0, bead_reach=380.0, keep=0.45, near_r=None, keep_far=0.05, far_px=1.3):
    """one faint honey thread from the deck's base to each roof, wide enough to show (>= wmin px), with beads"""
    clear('rain')
    g = Geo()
    cp = np.array(cam_pos)
    tcol = mix(mix(C['thread'], C['under_core'], 0.45), C['under_core'], 1 - honey)
    bcol = mix(C['bead'], C['honey'], 0.3)
    px_per_m = lambda d: 1920 * lens / (36.0 * max(d, 1.0))
    for n, (x, y, z, dist, area) in enumerate(roofs):
        if region and not region(x, y):
            continue
        # one shaft per large roof: the rain thins to a texture, it never curtains the frame
        far = near_r is not None and math.hypot(x - cp[0], y - cp[1]) > near_r
        kp = keep_far if far else (keep if area < 900 else min(1.0, keep * 1.6))
        if h01(int(x), int(y), 77) > kp and not (abs(x - G.HER_X) < 30 and abs(y - 64) < 12):
            continue
        if math.hypot(x - (G.PLANT['x0'] + G.PLANT['x1']) / 2, y - (G.PLANT['y0'] + G.PLANT['y1']) / 2) < skip_near_plant:
            continue
        if not G.deck_inside(x, y):
            continue
        # the thread is vertical: its nearest point to the lens sets how wide it draws
        zc = min(max(cp[2], z), G.BASE)
        d = np.linalg.norm(cp - np.array([x, y, zc]))
        if d > reach or d < 70:
            continue
        w = max(0.25, (far_px if far else wmin) / px_per_m(d))
        # billboard toward the camera
        dx, dy = cp[0] - x, cp[1] - y
        L = math.hypot(dx, dy) or 1
        rx, ry = -dy / L * w / 2, dx / L * w / 2
        g.face([(x - rx, y - ry, z + 0.3), (x + rx, y + ry, z + 0.3), (x + rx, y + ry, G.BASE + (12 if G.CLOUD == 'hero' else -6)), (x - rx, y - ry, G.BASE + (12 if G.CLOUD == 'hero' else -6))], tcol, lit=False)
        for b in range(k_beads if d < bead_reach else 0):
            bz = z + (G.BASE - z) * h01(n, b, 5)
            bw = max(0.5, 2.2 / px_per_m(d))
            g.face([(x - rx / w * bw, y - ry / w * bw, bz - bw), (x + rx / w * bw, y + ry / w * bw, bz - bw),
                    (x + rx / w * bw, y + ry / w * bw, bz + bw), (x - rx / w * bw, y - ry / w * bw, bz + bw)], bcol, lit=False)
    if g.cnt:
        K.to_mesh('rain', g, haze=True)


def roof_list(world_roofs, extra=()):
    return list(world_roofs) + list(extra)


# ------------------------------------------------------------------ rising words and pages (per frame)
WORDS = ['rain?', 'hola', 'translate this', '2 cups', 'bus times', 'merci', 'is it open?', 'ok!', 'how far?', 'danke',
         'fix my code', 'when?', 'ciao', 'sum this up', 'cheap flights', 'what is this rash?', 'gracias', 'nearest pharmacy']


def rising_words(cam_pos, sources, k_per=1, size_law=1 / 40.0, zmax=G.BASE - 20, prefix='w_', seed=0, col='#F3E6C8', minpx=0):
    """small cream words rising over open ground from the given window sources [(x,y,z,dx,dy)]"""
    clear(prefix)
    out = []
    for n, (x, y, z, ox, oy) in enumerate(sources):
        for k in range(k_per):
            t = h01(seed, n, k, 1)
            zz = z + (zmax - z) * t ** 1.6
            px, py = x + ox * min(1, (zz - z) / 12.0), y + oy * min(1, (zz - z) / 12.0)
            em = max(0.25, zz * size_law)
            word = WORDS[int(h01(seed, n, k, 2) * len(WORDS))]
            r, u = K.facing((px, py, zz), cam_pos)
            ob = txt('%s%03d_%d' % (prefix, n, k), word, em, (px, py, zz), r, u, col=col)
            out.append(ob)
    return out


# ------------------------------------------------------------------ seed cloud, plume, sound rings
CUMULUS_HOOK = None      # R3-C5: r3run sets this so every small cloud is drawn in the hero's design (r3frames.cumulus3)


def cumulus(name, c, w, h, seed, col_top='#E6D6D0', col_base='#7A6670', flat=True, n=26):
    if CUMULUS_HOOK is not None:
        return CUMULUS_HOOK(name, c, w, h, seed)
    g = Geo()
    cx, cy, cz = c
    for k in range(n):
        a = 2 * math.pi * h01(seed, k, 1); r = w * 0.42 * h01(seed, k, 2) ** 0.6
        rr = w * (0.16 + 0.14 * h01(seed, k, 3))
        zz = cz + rr * 0.55 + h * 0.6 * h01(seed, k, 4) * (1 - r / (w * 0.5))
        x = cx + r * math.cos(a); y = cy + r * math.sin(a) * 0.8
        t = (zz - cz) / max(h, 1)
        zz = max(zz, cz + rr)      # every head's bottom sits on the base: a flat-based cumulus
        g.ico((x, y, zz), rr, mix(lin(col_base), lin(col_top), min(1, 0.25 + t)), sub=2)
    return K.to_mesh(name, g)


def plume(name, stacks, top, drift=(-0.75, -0.55), length=650.0, col='#E8E0DA'):
    g = Geo()
    for si, (sx, sy) in enumerate(stacks):
        for k in range(16):
            t = k / 15.0
            x = sx + drift[0] * length * t ** 1.2
            y = sy + drift[1] * length * t ** 1.2
            z = top + 22 * math.sqrt(t) * 4 - 40 * t ** 2
            r = 6 + 34 * t ** 0.8
            g.sphere((x, y, z), r, mix(lin(col), lin('#9A8E96'), t * 0.6), nu=10, nv=6)
    return K.to_mesh(name, g)


def sound_rings(name, c, toward, n=3, r0=0.12, dr=0.12, col='#F3E6C8'):
    g = Geo()
    d = np.array(toward, float) - np.array(c, float); d /= np.linalg.norm(d)
    for k in range(n):
        cc = np.array(c) + d * (0.18 + 0.22 * k)
        r = r0 + dr * k
        u = np.cross(d, [0, 0, 1]); u /= np.linalg.norm(u); v = np.cross(u, d)
        pts = [cc + r * (math.cos(a) * u + math.sin(a) * v) for a in np.linspace(-1.0, 1.0, 9)]
        for p, q in zip(pts[:-1], pts[1:]):
            g.rod(p, q, 0.012, 0.012, lin(col), n=4, lit=False, caps=False)
    return K.to_mesh(name, g, haze=False)


def build_all():
    build_rooms(); build_office(); build_strip()
