"""Set pieces drawn close up: the opening block and its rooms, the dormer row,
people (rigid-part puppets in silhouette), the 2017 office, the paper, the board."""
import math
import numpy as np
from world import P, hsh, haze, XW, DORMER_X, OFFICE, draw_bead
from gpdraw import mix_hex

ARC = '#B9772A'        # the attention arcs on the board (rev 4, R4-18: 3.21:1 on #F2F0EA)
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
    if pose == 'type':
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


# ------------------------------------------------------------------ the opening block, 6th floor
HERO = dict(y=0.0, floor=19.8, sill=20.5, head=23.1, w=2.8)


def window_room(cv, cam, yc, floor, sill, head, wdt, who='woman', depth_room=4.5, lamp=True, plant=True,
                screen_glow=True, warm=False, layer=5):
    """an open double casement on the opening block's east face and the room behind it"""
    x = XW
    y0, y1 = yc-wdt/2, yc+wdt/2
    xb = x-depth_room
    d0 = float(np.linalg.norm(np.array([x, yc, (sill+head)/2])-cam.pos))
    wall = mix_hex('#8C7B6B', P['lampglow'], 0.25 if not warm else 0.45)
    # back wall and side walls seen through the opening (drawn first: farthest)
    rect_x(cv, xb, y0-1.5, y1+1.5, floor, floor+3.0, wall, depth=d0+depth_room, layer=layer)
    cv.poly([(xb, y0-1.5, floor), (x, y0-1.5, floor), (x, y1+1.5, floor), (xb, y1+1.5, floor)], fill='#5E4E44', depth=d0+depth_room-0.5, layer=layer)
    # a picture on the back wall, a shelf
    rect_x(cv, xb+0.01, yc-1.6, yc-0.9, floor+1.5, floor+2.1, '#7E8C86', line=P['outline'], w=2, depth=d0+depth_room-0.6, layer=layer)
    who_x = x-1.6
    if who == 'woman':
        # desk with laptop, she sits behind it facing the window, slightly right
        person(cv, who_x-0.5, yc+0.35, floor+0.45, scale=1.0, shirt=P['sage_cloth'], pose='type', depth=d0+2.0, layer=layer)
    elif who == 'young_man':
        person(cv, who_x-0.5, yc+0.2, floor+0.45, scale=1.0, shirt=P['blue_cloth'], pose='talk', depth=d0+2.0, layer=layer)
    elif who == 'family':
        person(cv, who_x-0.7, yc-0.55, floor+0.45, scale=1.0, shirt=P['warm_cloth'], pose='pass', depth=d0+2.1, layer=layer)
        person(cv, who_x-0.9, yc+0.65, floor+0.45, scale=0.85, shirt=P['sage_cloth'], pose='type', depth=d0+2.2, layer=layer, hair='#6A4B3A')
    # desk / table
    deskz = floor+0.75
    cv.poly([(who_x, yc-1.0, deskz), (who_x, yc+1.2, deskz), (who_x, yc+1.2, deskz-0.06), (who_x, yc-1.0, deskz-0.06)], fill=P['desk'], line=P['outline'], w=2, depth=d0+1.6, layer=layer)
    cv.poly([(who_x, yc-0.95, deskz-0.06), (who_x, yc-0.9, deskz-0.06), (who_x, yc-0.9, floor), (who_x, yc-0.95, floor)], fill=P['desk'], depth=d0+1.61, layer=layer)
    cv.poly([(who_x, yc+1.1, deskz-0.06), (who_x, yc+1.15, deskz-0.06), (who_x, yc+1.15, floor), (who_x, yc+1.1, floor)], fill=P['desk'], depth=d0+1.61, layer=layer)
    if who in ('woman', 'young_man'):
        # laptop angled toward the window: the lit screen (texture)
        sc = [(who_x+0.05, yc+0.05, deskz), (who_x+0.05, yc+0.62, deskz), (who_x+0.02, yc+0.6, deskz+0.34), (who_x+0.02, yc+0.07, deskz+0.34)]
        cv.poly(sc, fill='#3A3A40', line=P['outline'], w=2, depth=d0+1.5, layer=layer)
        if screen_glow:
            sc2 = [(who_x+0.06, yc+0.09, deskz+0.03), (who_x+0.06, yc+0.58, deskz+0.03), (who_x+0.03, yc+0.56, deskz+0.31), (who_x+0.03, yc+0.11, deskz+0.31)]
            cv.poly(sc2, fill=P['screen'], depth=d0+1.49, layer=layer)
            for k in range(5):   # texture lines (not readable)
                zz = deskz+0.25-k*0.045
                cv.line([(who_x+0.065, yc+0.14, zz), (who_x+0.065, yc+0.14+0.3*(0.6+0.4*hsh(k, 3)), zz)], '#6E7C88', w=1.5, depth=d0+1.48, layer=layer)
    if who == 'family':
        for k, yy in enumerate((yc-0.4, yc+0.2, yc+0.7)):
            cv.poly([(who_x+0.01, yy, deskz+0.005), (who_x+0.01, yy+0.28, deskz+0.005), (who_x+0.01, yy+0.24, deskz+0.06), (who_x+0.01, yy+0.04, deskz+0.06)],
                    fill='#E2DACB', line=P['outline'], w=1.5, depth=d0+1.45, layer=layer)
        cv.poly([(who_x+0.01, yc+0.95, deskz+0.005), (who_x+0.01, yc+1.08, deskz+0.005), (who_x+0.01, yc+1.08, deskz+0.015), (who_x+0.01, yc+0.95, deskz+0.015)],
                fill='#2E2E34', depth=d0+1.44, layer=layer)
    if lamp:
        # brass lamp to her left (frame left = south)
        lx, ly = who_x+0.1, yc-0.75
        cv.line([(lx, ly, deskz), (lx, ly, deskz+0.45), (lx, ly+0.18, deskz+0.6)], P['lamp'], w=5, depth=d0+1.4, layer=layer)
        shade_ = [(lx, ly+0.08, deskz+0.62), (lx, ly+0.32, deskz+0.62), (lx, ly+0.26, deskz+0.5), (lx, ly+0.14, deskz+0.5)]
        cv.poly(shade_, fill=P['lamp'], line=P['outline'], w=2, depth=d0+1.39, layer=layer)
        glow = [(lx+0.02, ly+0.2+0.5*math.cos(a), deskz+0.2+0.3*math.sin(a)) for a in np.linspace(0, 2*math.pi, 20)]
        cv.poly(glow, fill=P['lampglow'], alpha=0.25, depth=d0+1.6, layer=layer)
    # the wall around the opening hides the room outside it
    wc = P['stone']
    for (a, b_, c0, c1) in ((y0-1.6, y0, floor-0.4, floor+3.4), (y1, y1+1.6, floor-0.4, floor+3.4),
                            (y0, y1, floor-0.4, sill), (y0, y1, head, floor+3.4)):
        rect_x(cv, x, a, b_, c0, c1, wc, depth=d0+0.16, layer=layer)
    cv.line([(x+0.02, y0-1.6, floor), (x+0.02, y1+1.6, floor)], mix_hex(wc, '#000000', 0.12), w=2, depth=d0+0.155, layer=layer)
    # the opening: reveal, open casement leaves folded flat against the outer wall
    rv = 0.3
    cv.poly([(x, y0, sill), (x-rv, y0, sill), (x-rv, y0, head), (x, y0, head)], fill=mix_hex(P['stone'], '#000000', 0.15), depth=d0+0.15, layer=layer)
    cv.poly([(x, y1, sill), (x-rv, y1, sill), (x-rv, y1, head), (x, y1, head)], fill=mix_hex(P['stone'], '#000000', 0.15), depth=d0+0.15, layer=layer)
    cv.poly([(x, y0, sill), (x, y1, sill), (x-rv, y1, sill), (x-rv, y0, sill)], fill=mix_hex(P['stone'], '#FFFFFF', 0.1), depth=d0+0.14, layer=layer)
    if plant:
        px_, py_ = x-0.12, y0+0.45
        cv.poly([(px_, py_-0.1, sill), (px_, py_+0.1, sill), (px_, py_+0.08, sill+0.16), (px_, py_-0.08, sill+0.16)], fill='#8A5E45', line=P['outline'], w=1.5, depth=d0+0.1, layer=layer)
        leaf = [(px_, py_+0.22*math.cos(a)*(0.6+0.4*abs(math.sin(3*a))), sill+0.32+0.2*math.sin(a)*(0.6+0.4*abs(math.sin(3*a)))) for a in np.linspace(0, 2*math.pi, 30)]
        cv.poly(leaf, fill=P['plant'], line=P['outline'], w=1.5, depth=d0+0.09, layer=layer)
    for (ya, yb) in ((y0-wdt/2, y0), (y1, y1+wdt/2)):
        leafp = [(x+0.06, ya, sill+0.02), (x+0.06, yb, sill+0.02), (x+0.06, yb, head-0.02), (x+0.06, ya, head-0.02)]
        cv.poly(leafp, fill='#6F6A63', line=P['outline'], w=2.5, depth=d0-0.2, layer=layer)
        cv.poly([(x+0.07, ya+0.12, sill+0.14), (x+0.07, yb-0.12, sill+0.14), (x+0.07, yb-0.12, head-0.14), (x+0.07, ya+0.12, head-0.14)],
                fill=mix_hex(P['sky_low'], '#000000', 0.25), depth=d0-0.21, layer=layer)
    return d0


def opening_block(cv, cam, rooms=('woman',), warm=False, yrange=(-24.0, 42.0), h=26.4):
    """the block's east face with the 6th-floor rooms (hero window at y 0; flats at y -6 and +6)"""
    fl, sl, hd, w = HERO['floor'], HERO['sill'], HERO['head'], HERO['w']
    openings = [(-1.4, 1.4, sl, hd)]
    extra = []
    if 'young_man' in rooms:
        openings.append((-7.4, -4.6, sl, hd)); extra.append((-6.0, 'young_man'))
    if 'family' in rooms:
        openings.append((4.6, 7.4, sl, hd)); extra.append((6.0, 'family'))
    d = float(np.linalg.norm(np.array([XW, 0, 12])-cam.pos))
    facade(cv, cam, XW, yrange[0], yrange[1], h, P['stone'], skip=[(a-0.4, b+0.4, c-0.3, dd+0.3) for (a, b, c, dd) in openings]+[(-4.4, 4.4, sl-0.3, hd+0.3)] if True else [],
           depth=d+20, seed=11)
    # roof edge, cornice
    cv.line([(XW+0.3, yrange[0], h), (XW+0.3, yrange[1], h)], P['outline'], w=4, depth=d+19, layer=5)
    for (yc, who) in [(0.0, 'woman' if 'woman' in rooms else 'empty')]+extra:
        window_room(cv, cam, yc, fl, sl, hd, w, who=who, warm=warm)


def street_below(cv, cam, x0=XW, x1=XW+30, y0=-60, y1=80):
    d = float(np.linalg.norm(np.array([(x0+x1)/2, 0, 0])-cam.pos))
    cv.poly([(x0, y0, 0.02), (x1, y0, 0.02), (x1, y1, 0.02), (x0, y1, 0.02)], fill=P['street'], depth=d+30, layer=4)
    for y in np.arange(y0, y1, 22):
        cv.line([(x0+4, y, 0), (x0+4, y, 5)], '#4A4548', w=2, depth=d+29, layer=4)
        cv.poly([(x0+4, y-0.4+0.4*math.cos(a), 5+0.4*math.sin(a)) for a in np.linspace(0, 2*math.pi, 10)], fill=P['lampglow'], depth=d+28.9, layer=4)


# ------------------------------------------------------------------ dormer row
def dormer_row(cv, cam, room1_y, rooms, layer=5):
    """four dormer rooms facing east at x = 1720, openings 2.4 m wide centred at 18 m (16.9-19.1)
    on a 3.5 m pitch (rev 4, R4-16). The row is 4 storeys: eaves at 16.4 m, roof slope rising
    west to a 22.5 m ridge, room floors at 16.4 m. rooms: dict k -> spec (who, pose, device, warm)."""
    x = DORMER_X
    ys0, ys1 = room1_y-6.0, room1_y+16.5
    eave, ridge, floor = 16.4, 22.5, 16.4
    D = lambda *a: float(np.linalg.norm(np.array(a, float)-cam.pos))
    # facade below the roof (farther than everything in the dormers)
    facade(cv, cam, x, ys0, ys1, eave, mix_hex(P['stone'], P['plaster'][0], 0.5), depth=D(x, room1_y+6, 8)+30, seed=4)
    # roof slope
    cv.poly([(x+0.6, ys0, eave), (x+0.6, ys1, eave), (x-5.0, ys1, ridge), (x-5.0, ys0, ridge)], fill='#6E6670',
            line=P['outline'], w=2.5, depth=D(x, room1_y+6, 19)+20, layer=layer)
    for k in range(4):
        yc = room1_y+3.5*k
        y0, y1 = yc-1.2, yc+1.2
        z0, z1 = 16.9, 19.1
        spec = rooms.get(k, {})
        d0 = D(x, yc, 18)
        # skylight on the roof slope behind the dormer
        cv.poly([(x-2.2, yc-0.5, 19.9), (x-2.2, yc+0.5, 19.9), (x-3.0, yc+0.5, 20.8), (x-3.0, yc-0.5, 20.8)],
                fill='#8A8FA6', line=P['outline'], w=2, depth=d0+10, layer=layer)
        # the room behind the opening
        wall = mix_hex('#8C7B6B', P['lampglow'], 0.4 if spec.get('warm') else 0.2)
        rect_x(cv, x-2.2, y0-0.3, y1+0.3, floor, floor+3.4, wall, depth=d0+3.5, layer=layer)
        cv.poly([(x-2.2, y0-0.3, floor), (x, y0-0.3, floor), (x, y1+0.3, floor), (x-2.2, y1+0.3, floor)], fill='#5E4E44', depth=d0+3.4, layer=layer)
        if spec.get('warm'):
            glow = [(x-2.1, yc+1.0*math.cos(a), 18.4+0.8*math.sin(a)) for a in np.linspace(0, 2*math.pi, 20)]
            cv.poly(glow, fill=P['honey'], alpha=0.18, depth=d0+3.3, layer=layer)
        if spec.get('who'):
            person(cv, x-1.9, yc+spec.get('dy', 0.3), floor+0.5, scale=1.0, shirt=spec.get('shirt', P['blue_cloth']),
                   pose=spec.get('pose', 'type'), depth=d0+1.9, layer=layer, hair=spec.get('hair', P['hair']))
        deskz = floor+0.75
        cv.poly([(x-1.3, y0+0.1, deskz), (x-1.3, y1-0.1, deskz), (x-1.3, y1-0.1, deskz-0.05), (x-1.3, y0+0.1, deskz-0.05)],
                fill=P['desk'], line=P['outline'], w=1.5, depth=d0+1.3, layer=layer)
        dev = spec.get('device')
        if dev == 'monitor':
            cv.poly([(x-1.25, yc-0.75, deskz+0.12), (x-1.25, yc+0.05, deskz+0.12), (x-1.27, yc+0.05, deskz+0.62), (x-1.27, yc-0.75, deskz+0.62)],
                    fill=P['screen'], line=P['outline'], w=2.5, depth=d0+1.25, layer=layer)
        elif dev == 'big_monitor':
            # the long page on a big monitor (texture); a dim screen, so cream text can read in front of it
            cv.poly([(x-1.25, yc-0.95, deskz+0.1), (x-1.25, yc+0.15, deskz+0.1), (x-1.27, yc+0.15, deskz+0.8), (x-1.27, yc-0.95, deskz+0.8)],
                    fill='#5E646C', line=P['outline'], w=2.5, depth=d0+1.25, layer=layer)
            for i in range(10):
                zz = deskz+0.74-i*0.06
                cv.line([(x-1.245, yc-0.88, zz), (x-1.245, yc+0.08-0.25*hsh(i, 9), zz)], '#7E848A', w=1.5, depth=d0+1.24, layer=layer)
        elif dev == 'tablet':
            cv.poly([(x-1.25, yc+0.25, deskz+0.03), (x-1.25, yc+0.65, deskz+0.03), (x-1.27, yc+0.62, deskz+0.3), (x-1.27, yc+0.28, deskz+0.3)],
                    fill=P['screen'], line=P['outline'], w=2, depth=d0+1.25, layer=layer)
        # the dormer cheek on the camera's side (a triangle from the front edge back to the roof)
        side = y0-0.35 if cam.pos[1] < y0-0.35 else (y1+0.35 if cam.pos[1] > y1+0.35 else None)
        if side is not None:
            xm = x+0.6-(z1+0.3-eave)/(6.1/5.6)
            cv.poly([(x, side, eave), (x, side, z1+0.3), (xm, side, z1+0.3)], fill=mix_hex(P['stone'], '#000000', 0.15),
                    line=P['outline'], w=2, depth=d0+0.5, layer=layer)
            # the roof slope beside the cheek hides the room behind it
            sg = -1 if side < yc else 1
            xr = xm-1.2
            zr = eave+(x+0.6-xr)*6.1/5.6
            cv.poly([(x+0.6, side, eave), (x+0.6, side+sg*0.65, eave), (xr, side+sg*0.65, zr), (xr, side, zr)],
                    fill='#6E6670', depth=d0+0.55, layer=layer)
        # dormer front: a gabled face with the opening cut out (outer + hole share one fill id)
        fid = cv.fid; cv.fid += 1
        front = [(x, y0-0.35, eave), (x, y1+0.35, eave), (x, y1+0.35, z1+0.3), (x, yc, z1+1.2), (x, y0-0.35, z1+0.3)]
        hole = [(x, y0, z0), (x, y1, z0), (x, y1, z1), (x, y0, z1)]
        cv.poly(front, fill=mix_hex(P['stone'], '#000000', 0.05), depth=d0-0.05, layer=layer, fid=fid)
        cv.poly(hole, fill=mix_hex(P['stone'], '#000000', 0.05), depth=d0-0.05, layer=layer, fid=fid)
        cv.line(front, P['outline'], w=2.5, depth=d0-0.06, layer=layer, closed=True)
        cv.line(hole, P['outline'], w=3, depth=d0-0.06, layer=layer, closed=True)
        cv.poly([(x+0.02, y0, z0), (x+0.02, y1, z0), (x+0.02, y1, z0+0.08), (x+0.02, y0, z0+0.08)],
                fill=mix_hex(P['stone'], '#FFFFFF', 0.1), depth=d0-0.07, layer=layer)


# ------------------------------------------------------------------ 2017 office
O = OFFICE


def office_exterior(cv, cam, windows_warm=0.0, h=11.5, layer=5):
    """the three-storey brick office: east face at x -700 (y 74-89 here), two second-floor
    casement windows with leaves opened flat against the brick"""
    x = O['xo']
    y0, y1 = 70.0, 93.0
    d = float(np.linalg.norm(np.array([x, 81, 6])-cam.pos))
    facade(cv, cam, x, y0, y1, h, P['brick'], floors_h=3.5, skip=[(79.0, 85.0, 7.6, 9.6)], depth=d+3, seed=21, lit_frac=0.3)
    cv.line([(x+0.2, y0, h), (x+0.2, y1, h)], P['outline'], w=3, depth=d+2.9, layer=layer)
    if d < 40:
        # brick courses, close up (every 0.3 m, a quiet darker line)
        for zc in np.arange(0.3, h, 0.3):
            cv.line([(x+0.02, y0, zc), (x+0.02, y1, zc)], mix_hex(P['brick'], '#000000', 0.12), w=1.5, depth=d+2.95, layer=layer)
    for yc in (80.0, 83.0):
        y_a, y_b = yc-0.5, yc+0.5
        dw = float(np.linalg.norm(np.array([x, yc, 8.55])-cam.pos))
        glow = mix_hex(P['win_lit'], P['honey'], windows_warm)
        rect_x(cv, x-0.3, y_a, y_b, 7.9, 9.2, glow, depth=dw+0.3, layer=layer)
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
        # low shelf of dictionaries against the south wall, 0.5-1.5 m east of the board
        sx0, sx1 = xw+0.5, xw+1.5
        cv.poly([(sx0, ys+0.3, fl), (sx1, ys+0.3, fl), (sx1, ys+0.3, fl+0.9), (sx0, ys+0.3, fl+0.9)], fill='#5E4A3C', line=P['outline'], w=2, depth=D((sx0+sx1)/2, ys+0.3, fl+0.5)+0.5, layer=layer)
        for k in range(14):
            xx = sx0+0.05+k*0.068
            colb = ('#7A4A3A', '#5D6B55', '#8A7046', '#4F5A6E')[k % 4]
            hb = 0.24+0.04*hsh(k, 2)
            for shelf_z in (fl+0.06, fl+0.48):
                cv.poly([(xx, ys+0.31, shelf_z), (xx+0.055, ys+0.31, shelf_z), (xx+0.055, ys+0.31, shelf_z+hb), (xx, ys+0.31, shelf_z+hb)],
                        fill=colb, depth=D((sx0+sx1)/2, ys+0.3, fl+0.5), layer=layer)
    # east wall with the two windows (seen from inside when looking east: not in these boards)
    # desk by the east windows
    dz = O['desk']
    dx0, dx1 = xi-1.0, xi-0.05
    cv.poly([(dx0, ys+0.2, dz), (dx1, ys+0.2, dz), (dx1, ys+4.3, dz), (dx0, ys+4.3, dz)], fill=P['desk'], line=P['outline'], w=2, depth=D(xi-0.5, ys+2, dz)+0.3, layer=layer)
    cv.poly([(dx0, ys+0.2, dz), (dx0, ys+4.3, dz), (dx0, ys+4.3, dz-0.05), (dx0, ys+0.2, dz-0.05)], fill=mix_hex(P['desk'], '#000000', 0.2), depth=D(xi-0.5, ys+2, dz)+0.29, layer=layer)
    if paper:
        page(cv, cam)
    if lamp:
        lx, ly = -700.9, 80.4
        dl = D(lx, ly, dz+0.3)
        cv.line([(lx, ly, dz), (lx, ly, dz+0.4), (lx-0.1, ly-0.05, dz+0.5)], P['lamp'], w=6, depth=dl, layer=layer)
        cv.poly([(lx-0.05, ly-0.12, dz+0.52), (lx-0.05, ly+0.02, dz+0.52), (lx-0.15, ly+0.0, dz+0.42), (lx-0.15, ly-0.1, dz+0.42)], fill=P['lamp'], line=P['outline'], w=2, depth=dl-0.01, layer=layer)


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
    cv.poly(pool, fill='#F6E8C8', alpha=0.45, depth=d+0.04, layer=5)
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


# ------------------------------------------------------------------ board drawings (§5.1 #15)
def board_drawings(stage):
    """returns a board(cv, cam, x) callback. stage: dict of what is drawn yet."""
    from boardkit import F

    def B(cv, cam, x):
        ys, fl = O['ys'], O['floor']
        u = np.array([0, 1.0, 0]); v = np.array([0, 0, 1.0])
        D = lambda a, up: float(np.linalg.norm(np.array([x, ys+a, fl+up])-cam.pos))
        ink = P['ink']
        L = 0.127            # marker line height 12.7 cm (80 px at 5.5 m and 65 mm, §5.1 #15)
        # ghosting of older erased writing
        for k in range(9):
            a0 = 0.3+0.5*k
            up = 0.65+0.12*(k % 7)
            cv.line([(x, ys+a0, fl+up), (x, ys+a0+0.35+0.2*hsh(k, 1), fl+up+0.04*hsh(k, 2))], '#E3E1DC', w=7, depth=D(a0, up)+0.002)
        def T(s, a, up, col=ink, lh=L, measure=None):
            cv.text(s, F['hand'], np.array([x, ys+a, fl+up]), u, v, lh, col, align='left', depth=D(a+0.7, up)-0.001, measure=measure)
        if stage.get('trans'):
            T('The cat sat on the mat.', 0.30, 1.43, measure='board English')
            T('Die Katze saß auf der Matte.', 0.45, 1.16)
            T('Le chat était assis sur le tapis.', 0.45, 0.89)
            cv.line([(x, ys+0.38, fl+1.40), (x, ys+0.40, fl+1.30), (x, ys+0.47, fl+1.30)], ink, w=4, depth=D(0.4, 1.3))
            cv.line([(x, ys+0.34, fl+1.40), (x, ys+0.36, fl+1.03), (x, ys+0.45, fl+1.03)], ink, w=4, depth=D(0.4, 1.1))
        if stage.get('next'):
            T('She poured coffee into her', 0.45, 0.63)
            blank0 = 0.45+F['hand'].width('She poured coffee into her ', L)
            cv.line([(x, ys+blank0, fl+0.62), (x, ys+blank0+0.22, fl+0.62)], ink, w=4, depth=D(1.8, 0.62))
            if stage.get('cup1'):
                T('cup', blank0+0.01, 0.635, col=P['honey_deep'])
        if stage.get('diagram'):
            for si, a0 in enumerate((2.15, 2.60)):
                for k in range(6):
                    z0 = 0.66+k*0.155
                    col = ARC if (stage.get('glint') is not None and k <= stage['glint'] and si == 1) or stage.get('alive') else ink
                    cv.poly([(x, ys+a0, fl+z0), (x, ys+a0+0.30, fl+z0), (x, ys+a0+0.30, fl+z0+0.13), (x, ys+a0, fl+z0+0.13)],
                            line=ink, w=4, fill=('#F3CF8E' if stage.get('alive') else None), depth=D(a0, z0))
                    # attention arc fan inside each layer
                    for j in range(3):
                        cx_ = a0+0.08+j*0.07
                        arc = [(x, ys+cx_+0.05*math.cos(t), fl+z0+0.03+0.07*math.sin(t)) for t in np.linspace(0, math.pi, 8)]
                        cv.line(arc, col, w=3, depth=D(cx_, z0)-0.0005)
            for k in range(6):
                z0 = 0.66+k*0.155+0.065
                cv.line([(x, ys+2.45, fl+z0), (x, ys+2.60, fl+z0)], ink, w=3, depth=D(2.5, z0))
            # dashed link from the first stack into the second (at the top layers)
            for k in range(6):
                a = 2.45+k*0.025
                cv.line([(x, ys+a, fl+1.45), (x, ys+a+0.012, fl+1.45)], ink, w=3, depth=D(2.5, 1.45))
        if stage.get('callout'):
            # elliptical callout 3.00-4.80 along, 1.00-1.70 up, led from one layer of the right stack (~1.3 m)
            ca, cu = 3.90, 1.35
            ell = [(x, ys+ca+0.9*math.cos(t), fl+cu+0.35*math.sin(t)) for t in np.linspace(0, 2*math.pi, 48)]
            cv.line(ell, ink, w=5, closed=True, depth=D(ca, cu))
            cv.line([(x, ys+2.90, fl+1.30), (x, ys+3.02, fl+1.30)], ink, w=4, depth=D(2.95, 1.3))
            T('She poured coffee into her', 3.15, 1.21)
            b0 = 3.15+F['hand'].width('She poured coffee into her ', L)
            cv.line([(x, ys+b0, fl+1.20), (x, ys+b0+0.2, fl+1.20)], ink, w=4, depth=D(4.5, 1.2))
            if stage.get('arcs'):
                words = ['She', 'poured', 'coffee', 'into', 'her']
                wts = {'She': 6, 'poured': 15, 'coffee': 17, 'into': 6, 'her': 10}   # px; the thinnest 6 px (rev 4, R4-18)
                a = 3.15
                tgt = b0+0.10
                for wd in words:
                    wl = F['hand'].width(wd, L)
                    c0 = a+wl/2
                    arc = [(x, ys+c0+(tgt-c0)*s, fl+1.36+0.24*math.sin(math.pi*s)*(0.5+0.5*abs(tgt-c0)/1.4)) for s in np.linspace(0, 1, 16)]
                    cv.line(arc, ARC, w=wts[wd], depth=D(c0, 1.4)-0.002)
                    a += wl+F['hand'].width(' ', L)
            if stage.get('cup2'):
                T('cup', b0+0.01, 1.215, col=P['honey_deep'])
            if stage.get('alive'):
                # 'born': the whole drawing fills with honey light from the bottom layer up
                cv.poly([(x, ys+ca+0.9*math.cos(t), fl+cu+0.35*math.sin(t)) for t in np.linspace(0, 2*math.pi, 48)],
                        fill='#F3CF8E', alpha=0.55, depth=D(ca, cu)+0.0005)
    return B


def window_2017_close(cv, cam, warm=0.5, yc=80.0, stage=None):
    """an east window from just outside (the south one at y 80, the north one at y 83): the
    office seen through the open casement"""
    x = O['xo']
    y_a, y_b, z_a, z_b = yc-0.5, yc+0.5, 7.9, 9.2
    office_interior(cv, cam, board=board_drawings(stage or dict(trans=True, next=True, diagram=True, callout=True)), paper=True)
    d0 = float(np.linalg.norm(np.array([x, yc, 8.55])-cam.pos))
    tint = [(x-0.31, y_a, z_a), (x-0.31, y_b, z_a), (x-0.31, y_b, z_b), (x-0.31, y_a, z_b)]
    cv.poly(tint, fill=P['honey'], alpha=0.12+0.15*warm, depth=d0+0.25, layer=5)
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
