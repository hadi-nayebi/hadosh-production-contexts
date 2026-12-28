"""Set pieces drawn close up (revision 5): her block and its top-floor flats,
people (rigid-part puppets in silhouette), the 2017 office, the paper, the board."""
import math
import numpy as np
from world import P, hsh, haze, XW, OFFICE, BLOCK, draw_bead
from gpdraw import mix_hex

ARC = '#B9772A'        # the attention arcs on the board (rev 4, R4-18: 3.21:1 on #F2F0EA)
# animatic v5: honey for words written on the board, deep enough for 4.5:1 on the whiteboard at every size (honey_deep
# measured 4.38-4.7:1 round the glyphs; this is honey_deep 60 % with the ink, luminance 0.078: about 6:1)
TXT_HONEY = '#6A481B'
EAST = np.array([1.0, 0, 0]); NORTH = np.array([0, 1.0, 0]); UP = np.array([0, 0, 1.0])


def rect_x(cv, x, y0, y1, z0, z1, fill, line=None, w=2, depth=None, layer=5, alpha=1.0):
    """a rectangle on a plane of constant x (seen from the east)"""
    cv.poly([(x, y0, z0), (x, y1, z0), (x, y1, z1), (x, y0, z1)], fill=fill, line=line, w=w, depth=depth, layer=layer, alpha=alpha)


def person(cv, x, y, z, scale=1.0, shirt=P['sage_cloth'], facing='east', pose='type', depth=None, layer=5, hair=P['hair']):
    """a seated rigid-part puppet seen from the east: head, torso, upper/lower arms.
    (x, y, z) = seat centre; heights in metres."""
    s = scale
    dz = z
    # torso (trapezoid), head (circle), arms
    torso = [(x, y-0.21*s, dz), (x, y+0.21*s, dz), (x, y+0.17*s, dz+0.58*s), (x, y-0.17*s, dz+0.58*s)]
    cv.poly(torso, fill=shirt, line=P['outline'], w=2, depth=depth, layer=layer)
    hc = (x, y, dz+0.78*s)
    head = [(x, hc[1]+0.11*s*math.cos(a), hc[2]+0.13*s*math.sin(a)) for a in np.linspace(0, 2*math.pi, 18)]
    cv.poly(head, fill=P['skin'], line=P['outline'], w=2, depth=(depth or 0)-0.001, layer=layer)
    hairp = [(x+0.001, hc[1]+0.115*s*math.cos(a), hc[2]+0.135*s*math.sin(a)) for a in np.linspace(-0.2, math.pi+0.2, 12)]
    hairp += [(x+0.001, hc[1]-0.10*s, hc[2]+0.02*s), (x+0.001, hc[1]+0.10*s, hc[2]+0.02*s)]
    cv.poly(hairp, fill=hair, depth=(depth or 0)-0.002, layer=layer)
    if pose in ('type', 'look', 'nod'):
        for sg in (-1, 1):
            arm = [(x, y+sg*0.19*s, dz+0.52*s), (x, y+sg*0.24*s, dz+0.22*s), (x, y+sg*0.08*s, dz+0.12*s)]
            cv.line(arm, shirt, w=9, depth=(depth or 0)-0.003, layer=layer)
    elif pose == 'phone':
        cv.line([(x, y+0.19*s, dz+0.52*s), (x, y+0.26*s, dz+0.3*s), (x, y+0.12*s, dz+0.72*s)], shirt, w=9, depth=(depth or 0)-0.003, layer=layer)
        cv.poly([(x+0.01, y+0.08*s, dz+0.66*s), (x+0.01, y+0.15*s, dz+0.66*s), (x+0.01, y+0.15*s, dz+0.82*s), (x+0.01, y+0.08*s, dz+0.82*s)],
                fill='#30343A', depth=(depth or 0)-0.004, layer=layer)
    elif pose == 'card':
        cv.line([(x, y+0.19*s, dz+0.52*s), (x, y+0.3*s, dz+0.5*s), (x, y+0.36*s, dz+0.7*s)], shirt, w=9, depth=(depth or 0)-0.003, layer=layer)
        cv.poly([(x+0.01, y+0.3*s, dz+0.66*s), (x+0.01, y+0.5*s, dz+0.66*s), (x+0.01, y+0.5*s, dz+0.8*s), (x+0.01, y+0.3*s, dz+0.8*s)],
                fill='#EDE4D0', line=P['outline'], w=1.5, depth=(depth or 0)-0.004, layer=layer)
    elif pose == 'talk':
        cv.line([(x, y+0.19*s, dz+0.52*s), (x, y+0.3*s, dz+0.36*s), (x, y+0.4*s, dz+0.45*s)], shirt, w=9, depth=(depth or 0)-0.003, layer=layer)
    elif pose == 'pass':
        cv.line([(x, y+0.19*s, dz+0.52*s), (x, y+0.36*s, dz+0.45*s), (x, y+0.52*s, dz+0.42*s)], shirt, w=9, depth=(depth or 0)-0.003, layer=layer)
        cv.poly([(x+0.01, y+0.46*s, dz+0.4*s), (x+0.01, y+0.66*s, dz+0.4*s), (x+0.01, y+0.62*s, dz+0.46*s), (x+0.01, y+0.5*s, dz+0.46*s)],
                fill='#E8E1D4', line=P['outline'], w=1.5, depth=(depth or 0)-0.004, layer=layer)


def facade(cv, cam, x, y0, y1, h, col, floors_h=3.3, wins=(), skip=(), win_w=1.6, win_h=1.9, pitch=3.2, layer=5,
           depth=None, lit_frac=0.45, seed=0, string_courses=True):
    """a building's east face at x with a window grid; skip = list of (y0, y1, z0, z1) openings drawn elsewhere"""
    d = float(np.linalg.norm(np.array([x, (y0+y1)/2, h/2])-cam.pos)) if depth is None else depth
    rect_x(cv, x, y0, y1, 0, h, col, line=P['outline'], w=2.5, depth=d, layer=layer)
    if string_courses:
        for f in range(1, int(h // floors_h)+1):
            z = f*floors_h
            cv.line([(x+0.02, y0, z), (x+0.02, y1, z)], mix_hex(col, '#000000', 0.12), w=2, depth=d-0.01, layer=layer)
    nf = int(h // floors_h)
    cols = int((y1-y0)//pitch)
    for f in range(nf):
        z0 = f*floors_h+0.9
        for c in range(cols):
            yy = y0+(y1-y0-cols*pitch)/2+c*pitch+(pitch-win_w)/2
            if any(yy+win_w > a and yy < b and z0+win_h > c0 and z0 < c1 for (a, b, c0, c1) in skip):
                continue
            lit = hsh(seed+c//2, f//2+seed, 3) < lit_frac
            colw = P['win_lit'] if lit else P['win_dark']
            rect_x(cv, x+0.03, yy, yy+win_w, z0, z0+win_h, colw, line=mix_hex(col, '#000000', 0.25), w=2, depth=d-0.02, layer=layer)


# ------------------------------------------------------------------ her block (revision 5, R5-10)
BL = BLOCK
SHADE_STONE = '#625C56'     # the block's east face in dusk shade (luminance 0.11: cream on it about 5:1)
ROOMS_Y = {'young_man': -4.5, 'her': 0.0, 'room2': 4.5, 'room3': 9.0, 'room4': 13.5}
ROOM_WALL = '#4E4038'       # the back wall behind each window's text zone (luminance 0.06, under 0.12)


def window_room(cv, cam, yc, who='woman', warm=0.0, pose=None, smile=False, layer=5, extra=None):
    """an open 2.8 m double casement on the top floor of her block (sill 20.7, head 23.3) and the flat
    behind it. The leaves open inward and stand against the jambs. who: woman (her), young_man,
    phone (room 2), family (room 2 in line 38), lease (room 3), oldman (room 4), empty."""
    x = XW
    fl, sill, head, wdt = BL['floor'], BL['sill'], BL['head'], BL['w']
    y0, y1 = yc-wdt/2, yc+wdt/2
    xb = x-4.5
    d0 = float(np.linalg.norm(np.array([x, yc, (sill+head)/2])-cam.pos))
    if d0 > 400:
        return d0
    wall = mix_hex(ROOM_WALL, P['honey'], 0.22*warm)
    rect_x(cv, xb, y0-1.5, y1+1.5, fl, fl+4.0, wall, depth=d0+4.5, layer=layer)
    cv.poly([(xb, y0-1.5, fl), (x, y0-1.5, fl), (x, y1+1.5, fl), (xb, y1+1.5, fl)], fill='#3E332D', depth=d0+4.4, layer=layer)
    rect_x(cv, xb+0.01, yc-1.5, yc-0.9, fl+1.6, fl+2.2, '#5C625E', line=P['outline'], w=2, depth=d0+4.3, layer=layer)
    who_x = x-1.6
    deskz = fl+0.75
    if who == 'woman':
        person(cv, who_x-0.5, yc+0.35, fl+0.45, shirt=P['sage_cloth'], pose=pose or 'type', depth=d0+2.0, layer=layer)
    elif who == 'young_man':
        person(cv, who_x-0.5, yc+0.2, fl+0.45, shirt=P['blue_cloth'], pose=pose or 'talk', depth=d0+2.0, layer=layer)
    elif who == 'phone':
        person(cv, who_x-0.5, yc+0.1, fl+0.45, shirt='#9B6E62', pose=pose or 'phone', depth=d0+2.0, layer=layer, hair='#2A2220')
    elif who == 'lease':
        person(cv, who_x-0.6, yc+0.6, fl+0.45, shirt='#7D8A70', pose=pose or 'type', depth=d0+2.0, layer=layer)
    elif who == 'oldman':
        person(cv, who_x-0.5, yc-0.2, fl+0.45, shirt='#8A7F72', pose=pose or 'card', depth=d0+2.0, layer=layer, hair='#B7B0A8')
    elif who == 'family':
        # revision 6 (R6-17): the woman of line 15 (left), her husband, their son (right); pose = (hers, his)
        mom, son = pose if isinstance(pose, tuple) else ('type', 'type')
        person(cv, who_x-0.7, yc-0.8, fl+0.45, scale=1.32, shirt='#9B6E62', pose=mom, depth=d0+2.2, layer=layer, hair='#2A2220')
        person(cv, who_x-0.5, yc+0.12, fl+0.45, scale=1.38, shirt=P['warm_cloth'], pose='type', depth=d0+2.1, layer=layer)
        person(cv, who_x-0.7, yc+0.98, fl+0.45, scale=1.1, shirt=P['sage_cloth'], pose=son, depth=d0+2.25, layer=layer, hair='#6A4B3A')
    # desk / table
    cv.poly([(who_x, yc-1.1, deskz), (who_x, yc+1.2, deskz), (who_x, yc+1.2, deskz-0.06), (who_x, yc-1.1, deskz-0.06)],
            fill=P['desk'], line=P['outline'], w=2, depth=d0+1.6, layer=layer)
    for ly in (yc-1.05, yc+1.12):
        cv.poly([(who_x, ly, deskz-0.06), (who_x, ly+0.05, deskz-0.06), (who_x, ly+0.05, fl), (who_x, ly, fl)], fill=P['desk'], depth=d0+1.61, layer=layer)
    if who in ('woman', 'young_man'):
        sc = [(who_x+0.05, yc+0.05, deskz), (who_x+0.05, yc+0.62, deskz), (who_x+0.02, yc+0.6, deskz+0.34), (who_x+0.02, yc+0.07, deskz+0.34)]
        cv.poly(sc, fill='#3A3A40', line=P['outline'], w=2, depth=d0+1.5, layer=layer)
        sc2 = [(who_x+0.06, yc+0.09, deskz+0.03), (who_x+0.06, yc+0.58, deskz+0.03), (who_x+0.03, yc+0.56, deskz+0.31), (who_x+0.03, yc+0.11, deskz+0.31)]
        cv.poly(sc2, fill=P['screen'], depth=d0+1.49, layer=layer)
        for k in range(5):
            zz = deskz+0.25-k*0.045
            cv.line([(who_x+0.065, yc+0.14, zz), (who_x+0.065, yc+0.14+0.3*(0.6+0.4*hsh(k, 3)), zz)], '#6E7C88', w=1.5, depth=d0+1.48, layer=layer)
    if who == 'lease':
        cv.poly([(who_x+0.04, yc-0.9, deskz+0.08), (who_x+0.04, yc+0.3, deskz+0.08), (who_x+0.02, yc+0.3, deskz+0.85), (who_x+0.02, yc-0.9, deskz+0.85)],
                fill='#4A4F55', line=P['outline'], w=2.5, depth=d0+1.5, layer=layer)
        for i in range(11):
            zz = deskz+0.78-i*0.06
            cv.line([(who_x+0.05, yc-0.82, zz), (who_x+0.05, yc+0.22-0.25*hsh(i, 9), zz)], '#6A7076', w=1.5, depth=d0+1.49, layer=layer)
    if who == 'oldman':
        cv.poly([(who_x+0.04, yc+0.35, deskz+0.03), (who_x+0.04, yc+0.75, deskz+0.03), (who_x+0.02, yc+0.72, deskz+0.3), (who_x+0.02, yc+0.38, deskz+0.3)],
                fill=P['screen'], line=P['outline'], w=2, depth=d0+1.5, layer=layer)
    if who == 'family':
        for k, yy in enumerate((yc-0.6, yc+0.05, yc+0.7)):
            cv.poly([(who_x+0.01, yy, deskz+0.005), (who_x+0.01, yy+0.28, deskz+0.005), (who_x+0.01, yy+0.24, deskz+0.06), (who_x+0.01, yy+0.04, deskz+0.06)],
                    fill='#E2DACB', line=P['outline'], w=1.5, depth=d0+1.45, layer=layer)
        cv.poly([(who_x+0.01, yc+1.0, deskz+0.005), (who_x+0.01, yc+1.13, deskz+0.005), (who_x+0.01, yc+1.13, deskz+0.015), (who_x+0.01, yc+1.0, deskz+0.015)],
                fill='#2E2E34', depth=d0+1.44, layer=layer)
    if who == 'woman':
        lx, ly = who_x+0.1, yc-0.8
        cv.line([(lx, ly, deskz), (lx, ly, deskz+0.45), (lx, ly+0.18, deskz+0.6)], P['lamp'], w=5, depth=d0+1.4, layer=layer)
        cv.poly([(lx, ly+0.08, deskz+0.62), (lx, ly+0.32, deskz+0.62), (lx, ly+0.26, deskz+0.5), (lx, ly+0.14, deskz+0.5)],
                fill=P['lamp'], line=P['outline'], w=2, depth=d0+1.39, layer=layer)
        cv.poly([(lx+0.02, ly+0.2+0.45*math.cos(a), deskz+0.15+0.25*math.sin(a)) for a in np.linspace(0, 2*math.pi, 20)],
                fill=P['lampglow'], alpha=0.14, depth=d0+1.6, layer=layer)
    if extra:
        extra(cv, cam, d0)
    # the wall round the opening, the reveal, the leaves opened inward against the jambs
    wc = SHADE_STONE
    for (a, b_, c0, c1) in ((y0-1.7, y0, fl-0.4, fl+4.2), (y1, y1+1.7, fl-0.4, fl+4.2), (y0, y1, fl-0.4, sill), (y0, y1, head, fl+4.2)):
        rect_x(cv, x, a, b_, c0, c1, wc, depth=d0+0.16, layer=layer)
    rv = 0.35
    rvc = mix_hex(SHADE_STONE, '#000000', 0.18)
    for yy in (y0, y1):
        cv.poly([(x, yy, sill), (x-rv, yy, sill), (x-rv, yy, head), (x, yy, head)], fill=rvc, depth=d0+0.15, layer=layer)
    cv.poly([(x, y0, sill), (x, y1, sill), (x-rv, y1, sill), (x-rv, y0, sill)], fill=mix_hex(SHADE_STONE, '#FFFFFF', 0.12), depth=d0+0.14, layer=layer)
    for (yy, sg) in ((y0, 1), (y1, -1)):
        leaf = [(x-rv, yy, sill+0.03), (x-rv-1.35, yy+sg*0.25, sill+0.03), (x-rv-1.35, yy+sg*0.25, head-0.03), (x-rv, yy, head-0.03)]
        cv.poly(leaf, fill='#5D5852', line=P['outline'], w=2, depth=d0+0.6, layer=layer)
    if who == 'woman':
        px_, py_ = x-0.15, y0+0.4
        cv.poly([(px_, py_-0.1, sill), (px_, py_+0.1, sill), (px_, py_+0.08, sill+0.16), (px_, py_-0.08, sill+0.16)], fill='#8A5E45', line=P['outline'], w=1.5, depth=d0+0.1, layer=layer)
        leafp = [(px_, py_+0.22*math.cos(a)*(0.6+0.4*abs(math.sin(3*a))), sill+0.32+0.2*math.sin(a)*(0.6+0.4*abs(math.sin(3*a)))) for a in np.linspace(0, 2*math.pi, 30)]
        cv.poly(leafp, fill=P['plant'], line=P['outline'], w=1.5, depth=d0+0.09, layer=layer)
    return d0


TOP_ROOMS = [(-4.5, 'young_man'), (0.0, 'woman'), (4.5, 'phone'), (9.0, 'lease'), (13.5, 'oldman')]


def opening_block(cv, cam, rooms=None, warm=None, poses=None, extras=None, layer=5):
    """her block (revision 5): 6 storeys of pale stone in dusk shade, east face at x 1650.7 from y -9 to
    +18, roof (with a skylight over each top-floor flat) at 25.5 m. The top-floor windows are 2.8 m double
    casements centred at 22 m on a 4.5 m pitch: the young man (y -4.5), her (0), rooms 2-4 (4.5, 9, 13.5);
    lower floors have 1.6 m windows on the same pitch. rooms: {y: who}; warm: {y: 0-1}."""
    rooms = dict(TOP_ROOMS) if rooms is None else rooms
    warm = warm or {}; poses = poses or {}; extras = extras or {}
    x, y0, y1, H = XW, BL['y0'], BL['y1'], BL['roof']
    d = float(np.linalg.norm(np.array([x, 4.5, 12])-cam.pos))
    # side faces and roof (as far as the camera sees them)
    xb = BL['x0']
    if cam.pos[1] < y0:
        cv.poly([(xb, y0, 0), (x, y0, 0), (x, y0, H), (xb, y0, H)], fill=mix_hex(P['stone'], '#FFFFFF', 0.05), line=P['outline'], w=2, depth=d+25, layer=layer)
    if cam.pos[1] > y1:
        cv.poly([(x, y1, 0), (xb, y1, 0), (xb, y1, H), (x, y1, H)], fill=mix_hex(P['stone'], '#000000', 0.1), line=P['outline'], w=2, depth=d+25, layer=layer)
    if cam.pos[2] > H:
        cv.poly([(xb, y0, H), (x, y0, H), (x, y1, H), (xb, y1, H)], fill=P['stone_roof'], line=P['outline'], w=2, depth=d+24, layer=layer)
        for (yc, _) in TOP_ROOMS:
            sxk = x-2.5
            cv.poly([(sxk-0.6, yc-0.55, H+0.3), (sxk+0.6, yc-0.55, H+0.3), (sxk+0.6, yc+0.55, H+0.3), (sxk-0.6, yc+0.55, H+0.3)],
                    fill='#8A8FA6', line=P['outline'], w=1.5, depth=d+23.9, layer=layer)
    rect_x(cv, x, y0, y1, 0, H, SHADE_STONE, line=P['outline'], w=2.5, depth=d+20, layer=layer)
    if d < 90:
        # revision 6 (R6-22): the stone carries its relief (courses, staggered joints, weathered patches;
        # luminance varying 6 % or more at 40-120 px), so the truck along the facade registers everywhere
        zc_ = math.floor(max(cam.pos[2]-9.0, 0.0)/0.6)*0.6
        for zz in np.arange(zc_, min(H, cam.pos[2]+9.0), 0.6):
            cv.line([(x+0.015, y0, zz), (x+0.015, y1, zz)], mix_hex(SHADE_STONE, '#000000', 0.16), w=1.6, depth=d+19.95, layer=layer)
            off = 0.5 if int(round(zz/0.6)) % 2 else 0.0
            for yy in np.arange(y0+off, y1, 1.0):
                cv.line([(x+0.015, yy, zz), (x+0.015, yy, zz+0.6)], mix_hex(SHADE_STONE, '#000000', 0.12), w=1.4, depth=d+19.95, layer=layer)
        for k in range(60):
            yy = y0+(y1-y0)*hsh(k, 61); zz = H*hsh(k, 62)
            if abs(zz-cam.pos[2]) > 9:
                continue
            r_ = 0.5+0.9*hsh(k, 63)
            # revision 8 (R8-19, V4-23): the weathered patches stay on the stone, never over the parapet or a block's edge
            yy = min(max(yy, y0+r_*1.4+0.1), y1-r_*1.4-0.1); zz = min(max(zz, r_*0.8+0.1), H-r_*0.8-0.15)
            patch = [(x+0.012, yy+r_*1.4*math.cos(q), zz+r_*0.8*math.sin(q)) for q in np.linspace(0, 2*math.pi, 12)]
            cv.poly(patch, fill=mix_hex(SHADE_STONE, '#FFFFFF' if hsh(k, 64) > 0.5 else '#000000', 0.045), alpha=0.6, depth=d+19.97, layer=layer)
    for z in (4.0, 8.0, 12.0, 16.0, 20.0):
        cv.line([(x+0.02, y0, z-0.15), (x+0.02, y1, z-0.15)], mix_hex(SHADE_STONE, '#000000', 0.15), w=2, depth=d+19.9, layer=layer)
    cv.line([(x+0.25, y0, H), (x+0.25, y1, H)], mix_hex(SHADE_STONE, P['outline'], 0.45), w=3, depth=d+19, layer=layer)   # a soft parapet (R8-18)
    for f, z0 in enumerate((0.9, 4.9, 8.9, 12.9, 16.9)):
        for k, (yc, _) in enumerate(TOP_ROOMS):
            lit = hsh(k+3, f, 3) < 0.5 and yc != 0.0       # revision 8 (R8-18): her column stays dark below her window
            col = P['win_lit'] if lit else P['win_dark']
            if lit and f == 4 and warm.get('lower'):
                col = mix_hex(col, P['win_warm'], warm['lower'])
            rect_x(cv, x+0.03, yc-0.8, yc+0.8, z0, z0+2.0, col, line=mix_hex(SHADE_STONE, '#000000', 0.3), w=2, depth=d+19.8, layer=layer)
    if d < 600:
        for (yc, who) in TOP_ROOMS:
            w = rooms.get(yc, who)
            window_room(cv, cam, yc, who=w, warm=warm.get(yc, 0.0), pose=poses.get(yc), extra=extras.get(yc), layer=layer)
    else:
        for (yc, _) in TOP_ROOMS:
            rect_x(cv, x+0.03, yc-1.4, yc+1.4, BL['sill'], BL['head'], mix_hex(P['win_lit'], P['win_warm'], warm.get(yc, 0.0)), depth=d+19.7, layer=layer)


def street_below(cv, cam, x0=XW, x1=XW+30, y0=-60, y1=80):
    d = float(np.linalg.norm(np.array([(x0+x1)/2, 0, 0])-cam.pos))
    cv.poly([(x0, y0, 0.02), (x1, y0, 0.02), (x1, y1, 0.02), (x0, y1, 0.02)], fill=P['street'], depth=d+30, layer=4)
    for y in np.arange(y0, y1, 22):
        cv.line([(x0+4, y, 0), (x0+4, y, 5)], '#4A4548', w=2, depth=d+29, layer=4)
        cv.poly([(x0+4, y-0.4+0.4*math.cos(a), 5+0.4*math.sin(a)) for a in np.linspace(0, 2*math.pi, 10)], fill=P['lampglow'], depth=d+28.9, layer=4)


# ------------------------------------------------------------------ 2017 office
O = OFFICE
# revision 6 (R6-15): the old town's text leaves 36 lit windows, 18 each side of the lane (two floors of nine
# on each neighbour), as (y, z of the window's centre)
NEIGHBOUR_WINDOWS = tuple((55.9+1.6*k, zc) for zc in (5.2, 8.6) for k in range(9)) + \
    tuple((94.3+1.6*k, zc) for zc in (5.2, 8.6) for k in range(9))


def office_exterior(cv, cam, windows_warm=0.0, h=11.5, layer=5, board=None):
    """the three-storey brick office: east face at x -700 (y 74-89 here), two second-floor
    casement windows with leaves opened flat against the brick"""
    x = O['xo']
    y0, y1 = 70.0, 93.0
    d = float(np.linalg.norm(np.array([x, 81, 6])-cam.pos))
    # revision 5 (R5-20): the neighbours either side on the lane's west side, lit windows on the same floor
    for (na, nb, hh, colb, sd) in ((55.0, 69.6, 12.4, mix_hex(P['brick'], '#FFFFFF', 0.06), 31), (93.4, 108.0, 11.8, mix_hex(P['brick'], '#000000', 0.06), 37)):
        dn = float(np.linalg.norm(np.array([x, (na+nb)/2, 6])-cam.pos))
        if dn > 3000:
            continue
        rect_x(cv, x+0.4, na, nb, 0, hh, colb, line=P['outline'], w=2, depth=dn+3.2, layer=layer)
        cv.line([(x+0.6, na, hh), (x+0.6, nb, hh)], P['outline'], w=3, depth=dn+3.1, layer=layer)
        for wy in np.arange(na+1.5, nb-1.0, 3.6):
            rect_x(cv, x+0.45, wy, wy+1.1, 0.9, 2.5, P['win_dark'] if hsh(int(wy), 1, sd) > 0.4 else P['win_lit'], depth=dn+3.0, layer=layer)
        for (wy, zc) in NEIGHBOUR_WINDOWS:
            if na < wy < nb:
                rect_x(cv, x+0.45, wy-0.55, wy+0.55, zc-0.7, zc+0.7, mix_hex(P['win_lit'], P['win_warm'], 0.4), depth=dn+3.0, layer=layer)
    facade(cv, cam, x, y0, y1, h, P['brick'], floors_h=3.5, skip=[(79.0, 85.0, 7.6, 9.6)], depth=d+3, seed=21, lit_frac=0.3)
    # revision 8 (R8-10, R8-15): the brick round the two openings inside the facade's skipped panel, and the room drawn
    # through each opening at every distance (the lamp's pool, the desk, the paper, the dictionaries, the board), never a
    # flat fill, so the room grows in the opening as the camera comes in and stays the room as it backs out
    for (a_, b_, c0, c1) in ((79.0, 79.5, 7.6, 9.6), (80.5, 82.5, 7.6, 9.6), (83.5, 85.0, 7.6, 9.6),
                             (79.5, 80.5, 7.6, 7.9), (79.5, 80.5, 9.2, 9.6), (82.5, 83.5, 7.6, 7.9), (82.5, 83.5, 9.2, 9.6)):
        rect_x(cv, x, a_, b_, c0, c1, P['brick'], depth=d+2.99, layer=layer)
    from shapely.geometry import Polygon as _SP
    from shapely.ops import unary_union as _UU
    ops = []
    for yc in (80.0, 83.0):
        q = cam.px(np.array([(x-0.3, yc-0.5, 7.9), (x-0.3, yc+0.5, 7.9), (x-0.3, yc+0.5, 9.2), (x-0.3, yc-0.5, 9.2)]))
        if np.all(q[2] > 0.05):
            pg = _SP(list(zip(q[0], q[1])))
            if pg.area > 6.0:
                ops.append(pg)
    if ops:
        reg = _UU(ops)
        n0 = len(cv.items)
        nm = len(cv.measures)
        office_interior(cv, cam, board=board, paper=True)
        del cv.measures[nm:]                 # (the room's texts seen small through the window are not being read)
        cv.clip_since(n0, reg, depth_add=0.0)
        dwin = float(np.linalg.norm(np.array([x-0.3, 81.5, 8.55])-cam.pos))
        for it in cv.items[n0:]:             # the room sits just behind the opening, in its own order
            it['depth'] = dwin+0.3+it['depth']*1e-4
    cv.line([(x+0.2, y0, h), (x+0.2, y1, h)], P['outline'], w=3, depth=d+2.9, layer=layer)
    if d < 40:
        # brick courses, close up (every 0.3 m, a quiet darker line)
        for zc in np.arange(0.3, h, 0.3):
            cv.line([(x+0.02, y0, zc), (x+0.02, y1, zc)], mix_hex(P['brick'], '#000000', 0.12), w=1.5, depth=d+2.95, layer=layer)
    for yc in (80.0, 83.0):
        y_a, y_b = yc-0.5, yc+0.5
        dw = float(np.linalg.norm(np.array([x, yc, 8.55])-cam.pos))
        if ops:              # the glass's honey tint, as window_2017_close draws it (no change at the hand-over)
            cv.poly([(x-0.31, y_a, 7.9), (x-0.31, y_b, 7.9), (x-0.31, y_b, 9.2), (x-0.31, y_a, 9.2)], fill=P['honey'],
                    alpha=0.12+0.15*windows_warm, depth=dw+0.25, layer=layer)
        if not ops:          # too small to show the room: the window's light
            rect_x(cv, x-0.3, y_a, y_b, 7.9, 9.2, mix_hex(P['win_lit'], P['honey'], windows_warm), depth=dw+0.3, layer=layer)
        # reveal
        cv.poly([(x, y_a, 7.9), (x-0.3, y_a, 7.9), (x-0.3, y_a, 9.2), (x, y_a, 9.2)], fill=P['brick_dark'], depth=dw+0.2, layer=layer)
        cv.poly([(x, y_b, 7.9), (x-0.3, y_b, 7.9), (x-0.3, y_b, 9.2), (x, y_b, 9.2)], fill=P['brick_dark'], depth=dw+0.2, layer=layer)
        cv.poly([(x, y_a, 7.9), (x, y_b, 7.9), (x-0.3, y_b, 7.9), (x-0.3, y_a, 7.9)], fill='#9A8A80', depth=dw+0.19, layer=layer)
        # casement leaves opened flat against the brick
        for (ya, yb) in ((y_a-0.5, y_a), (y_b, y_b+0.5)):
            cv.poly([(x+0.05, ya, 7.92), (x+0.05, yb, 7.92), (x+0.05, yb, 9.18), (x+0.05, ya, 9.18)], fill='#5A5450', line=P['outline'], w=2, depth=dw-0.1, layer=layer)


def office_interior(cv, cam, board=None, paper=True, lamp=True, shelf=True, layer=5):
    """inside the office: floor 7.0, walls, desk by the east windows, the board on the west wall"""
    xi, xw, ys, yn, fl = O['xi'], O['xw'], O['ys'], O['yn'], O['floor']
    ceil = fl+3.2
    c = cam.pos
    wallc = '#A59A8C'
    D = lambda *a: float(np.linalg.norm(np.array(a if len(a) == 3 else a[0], float)-c))
    # floor, ceiling, walls (painter: far first by explicit depths)
    cv.poly([(xw, ys, fl), (xi, ys, fl), (xi, yn, fl), (xw, yn, fl)], fill='#6B5B4E', depth=100, layer=layer)
    for yy in np.arange(ys+0.18, yn, 0.18):          # floorboards, running east-west
        cv.line([(xw, yy, fl+0.002), (xi, yy, fl+0.002)], '#5E5045', w=1.5, depth=99.95, layer=layer)
    cv.poly([(xw, ys, ceil), (xi, ys, ceil), (xi, yn, ceil), (xw, yn, ceil)], fill='#9A9084', depth=100, layer=layer)
    cv.poly([(xw, yn, fl), (xi, yn, fl), (xi, yn, ceil), (xw, yn, ceil)], fill=mix_hex(wallc, '#000000', 0.06), depth=99, layer=layer)
    cv.poly([(xw, ys, fl), (xi, ys, fl), (xi, ys, ceil), (xw, ys, ceil)], fill=mix_hex(wallc, '#000000', 0.03), depth=99, layer=layer)
    cv.poly([(xw, ys, fl), (xw, yn, fl), (xw, yn, ceil), (xw, ys, ceil)], fill=wallc, depth=98, layer=layer)
    # the whiteboard: 0.1-4.9 m from the south wall, 0.55-2.00 m up
    bx = xw+0.03
    cv.poly([(bx, ys+0.1, fl+0.55), (bx, ys+4.9, fl+0.55), (bx, ys+4.9, fl+2.0), (bx, ys+0.1, fl+2.0)], fill='#F2F0EA', line='#8E8C88', w=4, depth=97, layer=layer)
    cv.line([(bx+0.05, ys+0.15, fl+0.52), (bx+0.05, ys+4.85, fl+0.52)], '#8E8C88', w=5, depth=96.9, layer=layer)
    if board:
        board(cv, cam, bx+0.005)
    if shelf:
        # revision 6 (R6-13): open bilingual dictionaries round the paper on the desk, and a long reading table
        # (top 7.75 m) running west from the desk, 1.2-6.4 m west of the title (to 1.0 m from the board wall),
        # with dictionaries open and stacked along it (worn spines; texture)
        tz = O['desk']
        tx0, tx1 = -700.9-6.4, -700.9-1.0          # (the plan's 1.2 m; run on to the desk's end so no floor shows between)
        ty0, ty1 = 79.08, 81.3
        dt_ = D((tx0+tx1)/2, (ty0+ty1)/2, tz)
        cv.poly([(tx0, ty0, tz), (tx1, ty0, tz), (tx1, ty1, tz), (tx0, ty1, tz)], fill='#6A5444', line=P['outline'], w=2, depth=dt_+0.3, layer=layer)
        for k_ in range(int((tx1-tx0)/0.11)):                      # the table's grain (relief that registers the tilt)
            xx = tx0+0.05+k_*0.11
            cv.line([(xx, ty0+0.02, tz+0.001), (xx+0.02*math.sin(k_), ty1-0.02, tz+0.001)], mix_hex('#6A5444', '#3E2F25', 0.25+0.2*hsh(k_, 4)),
                    w=1.5, depth=dt_+0.29, layer=layer)
        cv.poly([(tx0, ty0, tz), (tx1, ty0, tz), (tx1, ty0, tz-0.05), (tx0, ty0, tz-0.05)], fill='#4E3E33', depth=dt_+0.31, layer=layer)
        hero_dictionary(cv, cam, layer)
        books = [(-701.62, 79.95, -0.05), (-701.55, 80.62, 0.12), (-700.82, 80.82, -0.1), (-700.98, 79.42, 0.10),
                 (-702.45, 79.75, 0.1), (-703.2, 80.45, -0.15), (-703.95, 79.7, 0.05), (-704.8, 80.35, 0.08),
                 (-705.6, 79.65, -0.06)]            # (nothing on the table's last 2.3 m: the board's lowest line stays clear)
        for (bx, by, ang) in books:
            # an open dictionary: two pages, ruled two-column text (texture), a dark spine
            cw, ch = (0.16, 0.24) if bx > -701.1 else (0.21, 0.30)
            for sgn in (-1, 1):
                pg = [(bx, by, tz+0.035), (bx, by+sgn*cw, tz+0.03), (bx-ch, by+sgn*cw, tz+0.03), (bx-ch, by, tz+0.035)]
                cv.poly(pg, fill='#EDE6D6', line='#9C9484', w=1.5, depth=D(bx, by, tz)-0.01, layer=layer)
                for r in range(9):
                    xx = bx-0.03-r*0.03
                    for col_ in (0, 1):
                        y0_ = by+sgn*(0.02+col_*0.095); y1_ = y0_+sgn*0.08*(0.7+0.3*hsh(r, col_, 9))
                        cv.line([(xx, y0_, tz+0.036), (xx, y1_, tz+0.036)], '#8E877A', w=1.2, depth=D(bx, by, tz)-0.012, layer=layer)
            cv.line([(bx, by, tz+0.04), (bx-ch, by, tz+0.04)], '#5A3A2E', w=3, depth=D(bx, by, tz)-0.013, layer=layer)
            for sgn in (-1, 1):                          # thumb-index tabs cut into each fore-edge (texture)
                for j in range(6):
                    xx = bx-0.03-j*(ch-0.06)/5
                    yy = by+sgn*(cw-0.004)
                    cv.line([(xx, yy, tz+0.037), (xx-0.018, yy, tz+0.037)], '#4A3A30', w=3, depth=D(bx, by, tz)-0.014, layer=layer)
        stacks = ((-701.78, 79.42), (-701.85, 80.30), (-702.2, 80.6), (-703.6, 79.55), (-704.4, 80.7), (-705.2, 79.45))
        for k, (sxk, syk) in enumerate(stacks):
            for j in range(2+k % 3):                     # stacks of closed dictionaries
                colb = ('#7A4A3A', '#5D6B55', '#8A7046', '#4F5A6E')[(k+j) % 4]
                zb = tz+j*0.055
                cv.poly([(sxk, syk-0.12, zb), (sxk-0.26, syk-0.12, zb), (sxk-0.26, syk+0.12, zb+0.05), (sxk, syk+0.12, zb+0.05)],
                        fill=colb, line=P['outline'], w=1.2, depth=D(sxk, syk, zb)-0.02-j*0.001, layer=layer)
    # east wall with the two windows (seen from inside when looking east: not in these boards)
    # desk by the east windows
    dz = O['desk']
    dx0, dx1 = xi-1.6, xi-0.05                     # revision 6: the desk runs 1.0 m west of the title, to the table
    cv.poly([(dx0, ys+0.2, dz), (dx1, ys+0.2, dz), (dx1, ys+4.3, dz), (dx0, ys+4.3, dz)], fill=P['desk'], line=P['outline'], w=2, depth=D(xi-0.5, ys+2, dz)+0.3, layer=layer)
    for k_ in range(40):                            # the desk's grain (luminance varying >= 6 % at 40-120 px, R6-22)
        yy = ys+0.25+k_*0.1
        cv.line([(dx0+0.02, yy, dz+0.0008), (dx1-0.02, yy+0.015*math.sin(k_*1.7), dz+0.0008)], mix_hex(P['desk'], '#3E2F25', 0.2+0.25*hsh(k_, 6)),
                w=1.5, depth=D(xi-0.5, ys+2, dz)+0.29, layer=layer)
    cv.poly([(dx0, ys+0.2, dz), (dx0, ys+4.3, dz), (dx0, ys+4.3, dz-0.05), (dx0, ys+0.2, dz-0.05)], fill=mix_hex(P['desk'], '#000000', 0.2), depth=D(xi-0.5, ys+2, dz)+0.29, layer=layer)
    if paper:
        page(cv, cam)
    if lamp:
        lx, ly = -700.9, 80.4
        dl = D(lx, ly, dz+0.3)
        cv.line([(lx, ly, dz), (lx, ly, dz+0.4), (lx-0.1, ly-0.05, dz+0.5)], P['lamp'], w=6, depth=dl, layer=layer)
        cv.poly([(lx-0.05, ly-0.12, dz+0.52), (lx-0.05, ly+0.02, dz+0.52), (lx-0.15, ly+0.0, dz+0.42), (lx-0.15, ly-0.1, dz+0.42)], fill=P['lamp'], line=P['outline'], w=2, depth=dl-0.01, layer=layer)


DICT_C = [('cab', 'такси'), ('cabbage', 'капуста'), ('cable', 'кабель'), ('cafe', 'кафе'), ('cage', 'клетка'), ('cake', 'торт'),
          ('calendar', 'календарь'), ('call', 'звонок'), ('calm', 'тихий'), ('camera', 'камера'), ('camp', 'лагерь'),
          ('canal', 'канал'), ('candle', 'свеча'), ('cap', 'кепка'), ('capital', 'столица'), ('captain', 'капитан'),
          ('car', 'машина'), ('card', 'открытка'), ('care', 'забота'), ('carpet', 'ковёр'), ('carrot', 'морковь'),
          ('carry', 'нести'), ('case', 'случай'), ('cash', 'наличные'), ('castle', 'замок'), ('cat', 'кошка'),
          ('catch', 'ловить'), ('cause', 'причина'), ('ceiling', 'потолок'), ('cell', 'клетка'), ('centre', 'центр'),
          ('century', 'век')]
_DF = {}


def _dfont(name):
    from shaped import ShapedFont
    if name not in _DF:
        _DF[name] = ShapedFont(name)
    return _DF[name]


def hero_dictionary(cv, cam, layer=5):
    """revision 7 (R7-3): the open English-Russian dictionary beside the paper, drawn so it reads as a dictionary at a
    glance: thumb-index tabs in its fore-edges (the C tab cut deepest), a running head "C", two columns of entries on
    each page, each a bold headword and its translation in Cyrillic, so two scripts alternate line by line (texture,
    nothing to be read; "cat" is among them, as on the board)"""
    tz = O['desk']
    bx, by = -700.965, 80.0             # the spine's east end; the book lies west of the title page
    ch, cw = 0.27, 0.185
    u = np.array([0, 1.0, 0]); v = np.array([-1.0, 0, 0])
    d0 = float(np.linalg.norm(np.array([bx-ch/2, by, tz])-cam.pos))
    for sgn in (-1, 1):
        pg = [(bx, by, tz+0.035), (bx, by+sgn*cw, tz+0.028), (bx-ch, by+sgn*cw, tz+0.028), (bx-ch, by, tz+0.035)]
        cv.poly(pg, fill='#EEE7D6', line='#9C9484', w=1.5, depth=d0+0.02, layer=layer)
        # the page block's edge and its thumb-index tabs (A-Z, a dark notch each, stepping down the fore-edge)
        cv.poly([(bx, by+sgn*cw, tz+0.028), (bx-ch, by+sgn*cw, tz+0.028), (bx-ch, by+sgn*(cw+0.006), tz+0.012), (bx, by+sgn*(cw+0.006), tz+0.012)],
                fill='#D8D0BE', depth=d0+0.019, layer=layer)
        for j in range(13):
            xx = bx-0.012-j*(ch-0.024)/12
            deep = 0.012 if j == 2 else 0.006
            cv.poly([(xx, by+sgn*(cw+0.006), tz+0.013), (xx-0.014, by+sgn*(cw+0.006), tz+0.013),
                     (xx-0.014, by+sgn*(cw-deep), tz+0.029), (xx, by+sgn*(cw-deep), tz+0.029)],
                    fill='#3E3028' if j == 2 else '#6A5A4A', depth=d0+0.018-j*1e-5, layer=layer)
    cv.line([(bx, by, tz+0.036), (bx-ch, by, tz+0.036)], '#5A3A2E', w=3, depth=d0+0.017, layer=layer)
    bold = _dfont('/usr/share/fonts/truetype/liberation/LiberationSerif-Bold.ttf')
    reg = _dfont('/usr/share/fonts/truetype/freefont/FreeSerif.ttf')
    em = 0.0085
    for side in (0, 1):
        y0 = by-cw+0.012 if side == 0 else by+0.014
        head = np.array([bx-0.020, y0+0.075, tz+0.0352])
        bold.draw(cv, 'C', head, u, v, 0.013, '#2A221C', depth=d0+0.01, layer=layer)
        for col in (0, 1):
            for r in range(8):
                k = side*16+col*8+r
                hw, tr = DICT_C[k]
                o = np.array([bx-0.040-r*0.027, y0+col*0.086, tz+0.0352])
                bold.draw(cv, hw, o, u, v, em, '#2A221C', depth=d0+0.009, layer=layer)
                reg.draw(cv, tr, o+v*(-0.0115), u, v, em*0.95, '#4A4038', depth=d0+0.009, layer=layer)


def page(cv, cam, title=True):
    """the title page on the desk (rev 4, R4-6): NIPS 2017 style, US Letter (215.9 x 279.4 mm),
    the title in 17.28 pt Times Bold (here Liberation Serif Bold, metric-compatible with Times),
    line spacing 7.0 mm, 67.4 mm wide; the authors and abstract are soft texture (f/11)"""
    from boardkit import F
    cx, cy, z = -700.9, 80.0, O['desk']+0.0015
    w, h = 0.2159, 0.2794
    # the title sits about 30 mm below the page's top edge; the page's top edge faces west
    u = np.array([0, 1.0, 0])            # page x (left to right as read) = north
    v = np.array([-1.0, 0, 0])           # page up = west
    pc = np.array([cx, cy, z])+(-v)*(h/2-0.032)
    corners = [pc-u*w/2-v*h/2, pc+u*w/2-v*h/2, pc+u*w/2+v*h/2, pc-u*w/2+v*h/2]
    d = float(np.linalg.norm(np.array([cx, cy, z])-cam.pos))
    cv.poly(corners, fill='#F1ECE0', line='#B9B2A4', w=2, depth=d+0.05, layer=5)
    pool = [np.array([cx, cy, z])+u*0.2*math.cos(a)+v*0.15*math.sin(a)+np.array([0, 0.03, 0.0005]) for a in np.linspace(0, 2*math.pi, 24)]
    cv.poly(pool, fill='#F6E8C8', alpha=0.22, depth=d+0.04, layer=5)
    edge = [pc-v*h/2+u*w/2*math.cos(a)+v*0.03*math.sin(a)+np.array([0, 0, 0.0006]) for a in np.linspace(0, math.pi, 16)]
    cv.poly(edge, fill=P['honey'], alpha=0.35, depth=d+0.035, layer=5)
    if title:
        f = F['times']
        T = 'Attention Is All You Need'
        lh = 0.0674/f.width(T, 1.0)          # width 67.4 mm
        cv.text(T, f, np.array([cx, cy, z+0.0003]), u, v, lh, '#1E1A18', depth=d+0.01, layer=5, measure='paper title')
        cv.notes.append(f'paper title: font line height {lh*1000:.2f} mm (spacing 7.0 mm in the NIPS style); width 67.4 mm')
        # authors (soft: 10-20 mm off the focus plane, f/11): grey texture blocks, blurred
        for k in range(3):
            off = -0.014-k*0.0055
            for j in range(4):
                p0 = np.array([cx, cy, z+0.0003])+v*off+u*(-0.08+j*0.043)
                cv.line([p0, p0+u*0.028], '#A9A49C', w=7, depth=d+0.02, layer=5, alpha=0.7)
        for k in range(12):
            off = -0.05-k*0.0055
            p0 = np.array([cx, cy, z+0.0003])+v*off+u*(-0.068)
            cv.line([p0, p0+u*(0.136-0.02*hsh(k, 5))], '#B3AEA6', w=7, depth=d+0.02, layer=5, alpha=0.6)


# ------------------------------------------------------------------ board drawings (§5.1 #15, revision 5)
EM_BOARD = 0.11                 # marker font size (em) on the board, metres (69 px at 5.5 m and 65 mm)
ARC_WORDS = ['She', 'poured', 'coffee', 'into', 'her']
ARC_W = {'She': 6, 'poured': 15, 'coffee': 17, 'into': 6, 'her': 10}     # px; the thinnest 6 px (R4-18)


ERASE = (101.25, 101.56, 102.85, 103.15)     # revision 8.1 (R81-6): the pad enters, touches, lifts, has left the frame


def eraser_path():
    """the eraser's one path on the board (y along the board from its south end, z up from the floor), as a function of
    arc length: in from under the south end, three passes (z 1.42, 1.05, 0.68) joined by half-turns at the ends, out
    down past the north end. Returns (path(s) -> (y, z), s where it touches, s where it lifts, total length)"""
    a0, a1 = 0.22, 2.16
    segs = []
    def add_line(p, q, n=24):
        segs.extend([(p[0]+(q[0]-p[0])*k/n, p[1]+(q[1]-p[1])*k/n) for k in range(n)])
    def add_turn(c, r, up_to_down, side, n=14):
        for k in range(n):
            q = math.pi/2-math.pi*k/n
            segs.append((c[0]+side*r*math.cos(q), c[1]+r*math.sin(q)))
    add_line((a0-0.35, -0.10), (a0, 1.42), 18)
    i_on = len(segs)
    add_line((a0, 1.42), (a1, 1.42)); add_turn((a1, 1.235), 0.185, True, 1)
    add_line((a1, 1.05), (a0, 1.05)); add_turn((a0, 0.865), 0.185, True, -1)
    add_line((a0, 0.68), (a1, 0.68))
    i_off = len(segs)
    add_line((a1, 0.68), (a1+0.45, -0.15), 18)
    segs.append((a1+0.45, -0.15))
    P_ = np.array(segs)
    sl = np.r_[0.0, np.cumsum(np.linalg.norm(np.diff(P_, axis=0), axis=1))]
    path = lambda s_: (float(np.interp(s_, sl, P_[:, 0])), float(np.interp(s_, sl, P_[:, 1])))
    return path, float(sl[i_on]), float(sl[i_off]), float(sl[-1])


def eraser_pass_ends():
    """revision 8.2 (R82-2): the arc length at which each of the three passes has fully crossed the board (pass 1 the
    English line, pass 2 the German and French, pass 3 the next-word sentence and its "cup")"""
    path, s_on, s_off, Ltot = eraser_path()
    a0, a1 = 0.22, 2.16
    L1 = a1-a0
    turn = math.pi*0.185*13/14
    return (s_on+L1, s_on+2*L1+turn, s_off)


def eraser_s(t, Ltot):
    """arc length along the path at time t: the approach eased in from rest, the wipe at a steady speed (about 5 m/s),
    the exit eased out to rest past the frame's edge; speed continuous at the touch and the lift (no stop)"""
    path, s_on, s_off, _ = eraser_path()
    t0, t1, t2, t3 = ERASE
    v = (s_off-s_on)/(t2-t1)
    if t <= t0:
        return 0.0
    if t < t1:
        return _ease_in((t-t0)/(t1-t0), s_on, v*(t1-t0))
    if t < t2:
        return s_on+v*(t-t1)
    if t < t3:
        return s_off+_ease_out((t-t2)/(t3-t2), Ltot-s_off, v*(t3-t2))
    return Ltot


def _ease_in(u, D, V):
    """from rest at u = 0 to distance D at u = 1 with slope V there: s = A u^2 + B u^3"""
    return (3*D-V)*u*u+(V-2*D)*u*u*u


def _ease_out(u, D, V):
    """from slope V at u = 0 to distance D at rest at u = 1: s = V u + A u^2 + B u^3"""
    return V*u+(3*D-2*V)*u*u+(V-2*D)*u*u*u


def board_drawings(stage):
    """returns a board(cv, cam, x) callback. stage: what is drawn yet, with timed values:
    trans, next (bool); cup1 0-1 (the bead settling into the blank and opening into "cup");
    diagram (bool); glint (how many layers have glinted, 0-12); callout (bool);
    arcs [5 values 0-1] (each arc drawn so far, She, poured, coffee, into, her);
    cup2 0-1; alive 0-1 (the drawing filling with honey light from the bottom layer up)."""
    from boardkit import F

    def B(cv, cam, x):
        ys, fl = O['ys'], O['floor']
        u = np.array([0, 1.0, 0]); v = np.array([0, 0, 1.0])
        D = lambda a, up: float(np.linalg.norm(np.array([x, ys+a, fl+up])-cam.pos))
        ink = P['ink']
        L = EM_BOARD*F['hand'].line_em
        # revision 7 (R7-20): ghosting of older erased writing over the whole board (6-10 % luminance at 40-120 px), so
        # the camera's drift registers on the board's surface
        for k in range(64):
            a0 = 0.15+4.5*hsh(k, 1)
            up = 0.60+1.35*hsh(k, 3)
            Lg = 0.18+0.45*hsh(k, 4)
            col = '#E9E7E1' if k % 3 else '#E5E2DB'
            pts = [(x, ys+a0+Lg*s_, fl+up+0.025*math.sin(6*s_+k)) for s_ in np.linspace(0, 1, 6)]
            cv.line(pts, col, w=10+18*hsh(k, 5), depth=D(a0, up)+0.002, alpha=0.7)

        # revision 8.1 (R81-6, V5-10): one eraser, one continuous path: it comes up into frame from under the board's south
        # end (1:41.25), wipes three passes 0.40 m tall in one zigzag, north, south and north again (1:41.56-1:42.85, from
        # "language." on, after the voice has said "a way into the patterns of language"; wiping under those words read as
        # erasing language itself), and leaves the frame down past the north end by 1:43.15. Its smear stays where it has
        # passed and lies over the writing (the writing shows through it at about 8 %: ghosting); nothing is erased that
        # the pad hasn't passed and nothing switches. (Revision 8's three strokes switched each sentence to ghosting when
        # its stroke ended, wherever the pad was, and the pad popped in and out at each stroke.)
        et = stage.get('erase_t', None)
        er_on = et is not None and et > ERASE[1]
        if et is not None and ERASE[0] <= et:
            _bl = 0.45+F['hand'].width('She poured coffee into her ', L)
            dmin = min(D(a_+0.7, up_) for (a_, up_) in ((0.30, 1.43), (0.45, 1.16), (0.45, 0.89), (0.45, 0.63), (_bl+0.71, 0.635),
                                                       (0.4, 1.3), (0.4, 1.1)))
            path, s_on, s_off, Ltot = eraser_path()
            sc = eraser_s(et, Ltot)
            pt = lambda s_: path(min(max(s_, 0.0), Ltot))
            if sc > s_on:
                # revision 8.2 (R82-2, V6-02): the smear in pieces of 0.12 m, each 0.40 m wide where it lies (one stroke's
                # width was set at one point of the board, so where the camera came nearer the north end the smear drew
                # narrower than the pad and "cup" showed through it again)
                se = min(sc, s_off)
                nseg = max(1, int(math.ceil((se-s_on)/0.12)))
                edges = np.linspace(s_on, se, nseg+1)
                for i_ in range(nseg):
                    sm = np.linspace(edges[i_], edges[i_+1], 6)
                    pts = [(x, ys+pt(q)[0], fl+pt(q)[1]) for q in sm]
                    qm = pt(0.5*(edges[i_]+edges[i_+1]))
                    pc = cam.to_cam(np.array([x, ys+qm[0], fl+qm[1]]))
                    if pc[2] <= 0.05:
                        continue
                    for j_, (wf, al) in enumerate(((1.08, 0.5), (1.0, 0.8), (0.9, 0.92))):
                        wpx = 0.40*wf*cam.fpx/pc[2]
                        cv.line(pts, '#EEECE6', w=wpx, alpha=al, depth=dmin-0.002-0.00001*j_)
            if sc < Ltot:                          # the felt pad, 0.12 x 0.40 m, wherever it is on its path
                # revision 8.2 (R82-3, V6-05): with its motion streak back to where it was one drawing (0.1 s) before, eight
                # (eight in the plan's wording) pad shapes at falling strength, so the drawings join into one continuous path (it moved over four pad
                # widths a drawing and strobed); sixteen shapes, so the streak has no steps
                sp = eraser_s(max(et-0.1, ERASE[0]), Ltot)
                for j_ in range(16, 0, -1):
                    q_ = sc+(sp-sc)*j_/16.0
                    py, pz = pt(q_)
                    cv.poly([(x, ys+py+dy, fl+pz+dz) for (dy, dz) in ((-0.06, -0.20), (0.06, -0.20), (0.06, 0.20), (-0.06, 0.20))],
                            fill='#4E5A6A', alpha=0.18*(1.0-j_/17.0), depth=dmin-0.0025+0.00001*j_)
                py, pz = pt(sc)
                cv.poly([(x, ys+py+dy, fl+pz+dz) for (dy, dz) in ((-0.06, -0.20), (0.06, -0.20), (0.06, 0.20), (-0.06, 0.20))],
                        fill='#4E5A6A', line=P['outline'], w=2, depth=dmin-0.003)

        # revision 8.2 (R82-2): a line the pad has fully passed is gone, not drawn under the smear, so nothing can return
        gone = [False, False, False]
        if et is not None and et > ERASE[0]:
            _sc = eraser_s(et, eraser_path()[3])
            gone = [_sc >= e_ for e_ in eraser_pass_ends()]

        def T(s, a, up, col=ink, measure=None, k=None):
            if k is not None and er_on:
                measure = None                     # being erased: no longer read
            if k is not None and gone[k]:
                return
            cv.text(s, F['hand'], np.array([x, ys+a, fl+up]), u, v, L, col, align='left', depth=D(a+0.7, up)-0.001, measure=measure)
        if stage.get('trans'):
            T('The cat sat on the mat.', 0.30, 1.43, measure='board: English (recognition)', k=0)
            T('Die Katze saß auf der Matte.', 0.45, 1.16, measure='board: German (recognition)', k=1)
            T('Le chat était assis sur le tapis.', 0.45, 0.89, measure='board: French (recognition)', k=1)
            if not (gone[0] and gone[1]):
                cv.line([(x, ys+0.36, fl+1.40), (x, ys+0.37, fl+1.24), (x, ys+0.44, fl+1.22)], ink, w=4, depth=D(0.4, 1.3))
                cv.line([(x, ys+0.33, fl+1.40), (x, ys+0.34, fl+0.97), (x, ys+0.44, fl+0.95)], ink, w=4, depth=D(0.4, 1.1))
        if stage.get('next') and not gone[2]:
            T('She poured coffee into her', 0.45, 0.63, measure='board: next-word sentence', k=2)
            blank0 = 0.45+F['hand'].width('She poured coffee into her ', L)
            cv.line([(x, ys+blank0, fl+0.62), (x, ys+blank0+0.24, fl+0.62)], ink, w=4, depth=D(1.8, 0.62))
            c1 = stage.get('cup1', 0.0)
            if 0 < c1 < 0.55:          # a single honey bead settling into the blank
                zb = 0.66+0.35*(1-c1/0.55)**2
                draw_bead(cv, cam, (x+0.01, ys+blank0+0.12, fl+zb), 0.06, depth=D(blank0, zb)-0.003)
            elif c1 >= 0.55:           # ... and opening into "cup" in deep honey
                a_ = min(1.0, (c1-0.55)/0.45)
                T('cup', blank0+0.01, 0.635, col=mix_hex(P['honey'], TXT_HONEY, a_), measure='board: "cup"' if a_ >= 0.999 else None, k=2)
        dg = stage.get('diagram', 1.0)
        if True:
            dg = 1.0 if dg is True else float(dg)
            alive = stage.get('alive', 0.0)
            glint = stage.get('glint', 0.0)
            motif = stage.get('motif', 1.0)
            # revision 6 (R6-14): a freshly erased patch (eraser smears round it), the attention motif drawn
            # first at its centre (a fan of arcs from five dots into one, honey #B9772A, 8 px), then the two
            # six-layer stacks drawn outward around it, each layer with its own small fan, then the dashed link
            if True:
                for k_ in range(7):
                    sm = [(x, ys+2.20+0.12*k_+0.05*math.sin(q+k_), fl+0.70+0.86*(q/math.pi)) for q in np.linspace(0, math.pi, 8)]
                    cv.line(sm, '#E8E6E0', w=16, alpha=0.6, depth=D(2.6, 1.1)+0.003)
            # revision 7 (R7-15): one look for attention: a row of five dots (words) with honey arcs rising from each of
            # the first four into the fifth, above the row: thick from two, medium from one, thin from one (8 and 6 px)
            mc, mz0 = 2.62, 0.92
            dots = [mc-0.12+0.06*j for j in range(5)]
            AW = (8, 6, 8, 7)
            for j, dx_ in enumerate(dots):
                a_ = min(max(motif*6-j*0.5, 0.0), 1.0)
                if a_ <= 0:
                    continue
                g_ = min(max(float(glint), 0.0), 1.0)     # animatic v5: the glint is a level (0-1), eased in and out
                big = j == 4
                cv.dot(np.array([x, ys+dx_, fl+mz0]), mix_hex(ARC, P['honey'], g_ if big else 0.0), (16.0 if big else 12.0)*(1.0+0.25*g_),
                       depth=D(dx_, mz0)-0.0006)
                if j == 4:
                    continue
                ss = np.linspace(0, a_, max(3, int(14*a_)+1))
                tgt = dots[4]
                hgt = 0.06+0.16*(tgt-dx_)/0.24
                arc = [(x, ys+dx_+(tgt-dx_)*s_, fl+mz0+0.02+hgt*math.sin(math.pi*s_)) for s_ in ss]
                cv.line(arc, mix_hex(ARC, P['honey'], 0.8*g_), w=AW[j]*(1.0+0.35*g_), depth=D(mc, 1.1)-0.0007)
            n_draw = dg*13.0                       # 12 layer-pairs bottom to top, then the dashed link
            for si, a0 in enumerate((2.20, 2.78)):
                for k in range(6):
                    f_ = min(max(n_draw-k*2-si*0.6, 0.0), 1.0)
                    if f_ <= 0:
                        continue
                    z0 = 0.62+k*0.155
                    lw = min(max((alive*6.0-k)/2.0, 0.0), 1.0)      # animatic v5: each layer lights over 0.33 s
                    lit = lw > 0.0
                    gl = min(max(float(glint), 0.0), 1.0)
                    col = mix_hex(ink, ARC, max(gl, lw))
                    box = [(x, ys+a0, fl+z0), (x, ys+a0+0.26, fl+z0), (x, ys+a0+0.26, fl+z0+0.13), (x, ys+a0, fl+z0+0.13), (x, ys+a0, fl+z0)]
                    m_ = max(2, int(len(box)*f_+0.999))
                    if lit:
                        cv.poly(box[:4], fill='#F3CF8E', depth=D(a0, z0)+0.0002, alpha=lw)
                    cv.line(box[:m_], ink, w=4, depth=D(a0, z0))
                    if f_ >= 0.99:
                        # each layer carries the same small row-and-arcs (revision 7, R7-15)
                        cl = mix_hex(col, P['honey'], 0.6*gl)
                        dts = [a0+0.035+0.0475*j for j in range(5)]
                        for j in range(5):
                            cv.dot(np.array([x, ys+dts[j], fl+z0+0.03]), cl, 4.0 if j < 4 else 5.5, depth=D(dts[j], z0)-0.0004)
                        for j in range(4):
                            arc = [(x, ys+dts[j]+(dts[4]-dts[j])*s_, fl+z0+0.035+(0.025+0.04*(dts[4]-dts[j])/0.19)*math.sin(math.pi*s_)) for s_ in np.linspace(0, 1, 8)]
                            cv.line(arc, cl, w=3.0+1.5*gl, depth=D(dts[j], z0)-0.0005)
            if n_draw >= 12.0:
                for k in range(6):
                    z0 = 0.62+k*0.155+0.065
                    cv.line([(x, ys+2.46, fl+z0), (x, ys+2.50, fl+z0)], ink, w=3, depth=D(2.48, z0))
                    cv.line([(x, ys+2.74, fl+z0), (x, ys+2.78, fl+z0)], ink, w=3, depth=D(2.76, z0))
                nl = int(min(n_draw-12.0, 1.0)*6)
                for k in range(nl):                                # the dashed link from the first stack into the second
                    a = 2.47+k*0.052
                    cv.line([(x, ys+a, fl+1.52), (x, ys+a+0.03, fl+1.52)], ink, w=3, depth=D(2.55, 1.52))
        co = stage.get('callout', 1.0)
        co = 1.0 if co is True else float(co)
        if co > 0:
            # revision 6: the callout is drawn out of one layer of the finished diagram (1:45.2-1:45.9), the
            # ellipse first, then its words in writing order
            ca, cu = 3.95, 1.35
            fe = min(co/0.4, 1.0)
            ell = [(x, ys+ca+0.95*math.cos(tq), fl+cu+0.35*math.sin(tq)) for tq in np.linspace(math.pi, math.pi+2*math.pi*fe, max(3, int(48*fe)+1))]
            if stage.get('alive', 0.0) > 0.5:
                cv.poly(ell, fill='#F3CF8E', alpha=0.55*min(1.0, (stage['alive']-0.5)*2), depth=D(ca, cu)+0.0005)
            cv.line(ell, ink, w=5, closed=fe >= 0.999, depth=D(ca, cu))
            if co >= 0.45:
                cv.line([(x, ys+3.04, fl+1.32), (x, ys+3.08, fl+1.33)], ink, w=4, depth=D(3.05, 1.3))
        if co >= 0.5:
            arcs = stage.get('arcs', [0.0]*5)
            a = 3.13
            b0 = 3.13+F['hand'].width('She poured coffee into her ', L)
            nw = (co-0.5)/0.5*6.0
            for i, wd in enumerate(ARC_WORDS):
                wl = F['hand'].width(wd, L)
                if nw > i:
                    T(wd, a, 1.225, col=mix_hex(ink, TXT_HONEY, min(1.0, arcs[i]/0.5)),
                      measure='board: callout sentence' if (i == 0 and co >= 0.999) else None)
                a += wl+F['hand'].width(' ', L)
            if nw > 5:
                cv.line([(x, ys+b0, fl+1.215), (x, ys+b0+0.22, fl+1.215)], ink, w=4, depth=D(4.5, 1.2))
            a = 3.13
            tgt = b0+0.11
            for i, wd in enumerate(ARC_WORDS):
                wl = F['hand'].width(wd, L)
                c0 = a+wl/2
                p = arcs[i]
                if p > 0:
                    ss = np.linspace(0, p, max(3, int(16*p)+1))
                    arc = [(x, ys+c0+(tgt-c0)*s, fl+1.36+0.24*math.sin(math.pi*s)*(0.5+0.5*abs(tgt-c0)/1.4)) for s in ss]
                    cv.line(arc, ARC, w=ARC_W[wd], depth=D(c0, 1.4)-0.002)
                a += wl+F['hand'].width(' ', L)
            c2 = stage.get('cup2', 0.0)
            if c2 > 0:
                T('cup', b0+0.01, 1.23, col=mix_hex(P['honey'], TXT_HONEY, min(1.0, c2)), measure='board: callout "cup"' if c2 >= 0.999 else None)
    return B


def window_2017_close(cv, cam, warm=0.5, yc=80.0, stage=None):
    """an east window from just outside (the south one at y 80, the north one at y 83): the
    office seen through the open casement"""
    x = O['xo']
    y_a, y_b, z_a, z_b = yc-0.5, yc+0.5, 7.9, 9.2
    office_interior(cv, cam, board=board_drawings(stage or dict(trans=True, next=True, diagram=True, callout=True)), paper=True)
    d0 = float(np.linalg.norm(np.array([x, yc, 8.55])-cam.pos))
    tint = [(x-0.31, y_a, z_a), (x-0.31, y_b, z_a), (x-0.31, y_b, z_b), (x-0.31, y_a, z_b)]
    # animatic v3: the honey tint on the glass grows in as the camera leaves the glass plane (over 0.6 m), so
    # stepping out of the office never lays a full-frame tint in one frame (it did at 1:53.65)
    k_out = min(max((cam.pos[0]-(x-0.31))/1.8, 0.0), 1.0)
    k_out = k_out*k_out*(3-2*k_out)
    cv.poly(tint, fill=P['honey'], alpha=(0.12+0.15*warm)*k_out, depth=d0+0.25, layer=5)
    # animatic v3: from the distance where the outdoor view hands over to this one (about 6.4 m, the descent at
    # 1:28.45) the window is still the exterior's lit glow, which clears to the room over the next 4 m (to 1:29.1), so the
    # hand-over is not a one-frame jump from glow to room
    veil = 0.0          # revision 8 (R8-10): the room is drawn through the opening at every distance; nothing cross-fades
    if veil > 0.0:
        rect_x(cv, x-0.3, y_a, y_b, z_a, z_b, mix_hex(P['win_lit'], P['honey'], warm), depth=d0+0.24, layer=5, alpha=veil)
    for (a, b_, c0, c1) in ((y_a-3, y_a, 6.0, 11.0), (y_b, y_b+3, 6.0, 11.0), (y_a, y_b, 6.0, z_a), (y_a, y_b, z_b, 11.0)):
        rect_x(cv, x, a, b_, c0, c1, P['brick'], depth=d0+0.2, layer=5)
    for k in range(int(5/0.075)):
        z = 6.0+k*0.075
        for (a, b_) in ((y_a-3, y_a), (y_b, y_b+3)) if z_a < z < z_b else ((y_a-3, y_b+3),):
            cv.line([(x+0.01, a, z), (x+0.01, b_, z)], P['brick_dark'], w=1.5, depth=d0+0.19)
    cv.poly([(x, y_a, z_a), (x-0.3, y_a, z_a), (x-0.3, y_a, z_b), (x, y_a, z_b)], fill=P['brick_dark'], depth=d0+0.15, layer=5)
    cv.poly([(x, y_b, z_a), (x-0.3, y_b, z_a), (x-0.3, y_b, z_b), (x, y_b, z_b)], fill=P['brick_dark'], depth=d0+0.15, layer=5)
    cv.poly([(x, y_a, z_a), (x, y_b, z_a), (x-0.3, y_b, z_a), (x-0.3, y_a, z_a)], fill='#9A8A80', depth=d0+0.14, layer=5)
    for (ya, yb) in ((y_a-0.5, y_a), (y_b, y_b+0.5)):
        cv.poly([(x+0.05, ya, z_a+0.02), (x+0.05, yb, z_a+0.02), (x+0.05, yb, z_b-0.02), (x+0.05, ya, z_b-0.02)], fill='#5A5450',
                line=P['outline'], w=3, depth=d0-0.1, layer=5)
