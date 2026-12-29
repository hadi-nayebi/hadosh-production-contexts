"""Round 3 sets in the bible's kit: her block (bgeo3, the bible's pale stone block with top-floor casements, three of them
open as French windows), the three rooms behind them, and the 2017 house with its open office window.

Positions (round-3 staging R3-S2/S6): room A (her flat: her and her flatmate) top floor, x 0; room B (the lease reader
and his grandfather) top floor, x -4.54; the family's room one floor below room A. Her block: x -25.23..29.77,
south face y 55, seven storeys of 3.29 m (her floor 19.74 m, the family's 16.45 m).
"""
import math
import numpy as np
import bpy
import r3lib as R
import bgeo3 as bgeo
import bpeople3 as bp2  # R3-P3
import blib
from blib import BP
import geo as G

FH = 3.29
X0 = -25.23
FACE = 55.0
BAY = (55.0 - 0.56) / 12
XA = X0 + 0.28 + BAY * 5.5          # 0.00
XB = X0 + 0.28 + BAY * 4.5          # -4.54
F_HER = 6 * FH                      # 19.74
F_FAM = 5 * FH                      # 16.45
IN_Y = FACE + 0.26                  # the inner face of the wall
OPEN = {}


def her_block(coll=None):
    mats = {}
    look = R.STATE['look']
    mode = 'toon' if R.STATE['shadows'] else 'paint'
    obs, H = bgeo.building(9001, X0, FACE, 55.0, 18.0, 7, 'stone', mode, mats, faces=('s', 'e', 'w'), fh=FH,
                           top_casement=True, skylights=True, look=look, coll=coll, lit_frac=0.40, wall_col='#D7CDB9',
                           open_set={('s', 6, 5), ('s', 6, 4), ('s', 5, 5)}, open_w=3.0, open_rec=OPEN)
    return obs


def lamp_pool_fn(LP, k, col='#F2B878', fall=0.55):
    def f(b):
        p = b.geo().outputs['Position']
        d = b.vmath('LENGTH', b.vmath('SUBTRACT', p, b.vec(tuple(LP))))
        return b.cscale(b.rgb(col), b.mul(k, b.clamp01(b.sub(1.0, b.mul(d, fall)))))
    return f


LOOK_ROOM = dict(key_dir=(-0.45, -0.55, 0.70), key='#FFE0B8', key_k=1.05, shadow='#6E5C74', fill='#8A92BC', fill_k=0.25,
                 occl='#4A3C52', occl_k=0.30, occl_dist=0.25, rim='#C8D2F4', rim_k=0.55, haze_D=1.0e6, haze_max=0.0,
                 term=(0.38, 0.56), brush_n=0.25, brush_t=0.08, haze='#000000', ao_samples=4)


def room(tag, xc, floor, wall='#8E6E62', lamp=(-1.15, 1.75), shelf=True, picture=True, plant=True, desk=True, lamp_k=0.62):
    """one room behind an open casement: walls with the lamp's pool, desk, shelf with books, picture, plant, desk lamp"""
    mode = 'paint'          # interiors: the lamp is the key, painted (no sun shadow indoors)
    rl = dict(LOOK_ROOM)
    # R3-T2: the room behind the opening's text is held dark (shot plan 2.3 rule 3: luminance 0.12 or less behind the
    # text zone): the wall's albedo at 0.58 of round 2's, so cream text reads at 4.5:1 or more against its ring and she,
    # lit a step brighter than the room (R3-P4), is the frame's focal figure; the lamp's pool still warms the wall
    wall = '#%02X%02X%02X' % tuple(int(int(wall[i:i + 2], 16) * 0.58) for i in (1, 3, 5))
    # no desk lamp (the family's room F): the pendant over the table is the pool's centre (room_F re-sets LP)
    LP = np.array((xc + lamp[0], IN_Y + lamp[1], floor + 1.20)) if lamp is not None else np.array((xc, IN_Y + 1.6, floor + 2.3))
    y0, y1 = IN_Y, IN_Y + 4.6
    x0, x1 = xc - 2.2, xc + 2.2
    acc = bgeo.Acc()
    acc.quad((x0, y1, floor), (x1, y1, floor), (x1, y1, floor + 3.1), (x0, y1, floor + 3.1))
    acc.quad((x0, y0, floor), (x1, y0, floor), (x1, y1, floor), (x0, y1, floor))
    acc.quad((x0, y0, floor), (x0, y1, floor), (x0, y1, floor + 3.1), (x0, y0, floor + 3.1))
    acc.quad((x1, y1, floor), (x1, y0, floor), (x1, y0, floor + 3.1), (x1, y1, floor + 3.1))
    acc.quad((x0, y0, floor + 3.1), (x0, y1, floor + 3.1), (x1, y1, floor + 3.1), (x1, y0, floor + 3.1))
    acc.build(tag + '_room', blib.painted(tag + '_room', 'plaster', dict(c=wall, bscale=2.0, dab=0.05), mode, rl, emit_add=lamp_pool_fn(LP, lamp_k)))
    f = bgeo.Acc()
    if desk:
        f.box((xc + 0.0, y0 + 0.75, floor + 0.72), (1.7, 0.75, 0.05))
        for dx in (-0.78, 0.78):
            f.box((xc + dx, y0 + 0.75, floor + 0.36), (0.05, 0.6, 0.72))
    if shelf:
        for z in (1.25, 1.75):
            f.box((xc + 1.4, y1 - 0.15, floor + z), (1.4, 0.28, 0.04))
    f.build(tag + '_furn', blib.painted(tag + '_furn', 'plain', dict(c='#7A5A44', bscale=5.0, dab=0.05), mode, rl, emit_add=lamp_pool_fn(LP, 0.5)))
    if shelf:
        bk = bgeo.Acc()
        bx = xc + 0.8
        for i in range(11):
            w_ = (0.06, 0.05, 0.08, 0.05, 0.07, 0.06, 0.05, 0.09, 0.06, 0.05, 0.07)[i]
            h_ = (0.30, 0.26, 0.32, 0.24, 0.29, 0.31, 0.25, 0.28, 0.33, 0.26, 0.30)[i]
            bk.box((bx + w_ / 2, y1 - 0.17, floor + 1.77 + h_ / 2), (w_ * 0.94, 0.22, h_))
            bx += w_
        bk.build(tag + '_books', blib.painted(tag + '_books', 'plain', dict(c='#8E5A4E', bscale=8.0, dab=0.18, aniso=(1, 1, 6)), mode, rl))
    if picture:
        pa = bgeo.Acc(); pa.box((xc - 1.2, y1 - 0.02, floor + 2.0), (0.9, 0.03, 0.65))
        pa.build(tag + '_picf', blib.painted(tag + '_picf', 'plain', dict(c='#3E3438'), mode, rl))
        pb = bgeo.Acc(); pb.box((xc - 1.2, y1 - 0.05, floor + 2.0), (0.76, 0.02, 0.51))
        pb.build(tag + '_pic', blib.painted(tag + '_pic', 'plain', dict(c='#7E98A6', bscale=3.0, dab=0.25), mode, rl))
    if plant:
        pl = bgeo.Acc(); bp2.ellipsoid(pl, (xc + 1.75, y1 - 0.9, floor + 0.62), 0.38, 0.38, 0.5, seg=14, rings=8)
        pl.build(tag + '_plant', blib.painted(tag + '_plant', 'plain', dict(c=BP['foliage'], bscale=6.0, dab=0.15, bump=0.6), mode, rl))
        pt = bgeo.Acc(); bp2.lathe(pt, (xc + 1.75, y1 - 0.9, floor), (xc + 1.75, y1 - 0.9, floor + 0.32), [(0, 0.2, 0.2), (1, 0.25, 0.25)], seg=16)
        pt.build(tag + '_pot', blib.painted(tag + '_pot', 'plain', dict(c='#B0684C'), mode, rl))
    if lamp is not None:
        lm = bgeo.Acc()
        bz = floor + 0.745
        bp2.lathe(lm, (LP[0] - 0.2, LP[1] + 0.05, bz), (LP[0] - 0.2, LP[1] + 0.05, bz + 0.035), [(0, 0.11, 0.11), (1, 0.10, 0.10)], seg=20)
        bp2.sweep(lm, (LP[0] - 0.2, LP[1] + 0.05, bz + 0.035), (LP[0] - 0.27, LP[1] + 0.11, bz + 0.38), (LP[0] - 0.03, LP[1] + 0.03, LP[2] + 0.17), [(0, 0.014), (1, 0.012)], n=14, seg=8)
        lm.build(tag + '_lampm', blib.painted(tag + '_lampm', 'plain', dict(c='#3E5A50', bscale=10.0, dab=0.04), mode, rl))
        sh = bgeo.Acc()
        bp2.lathe(sh, LP + np.array((0.02, 0.0, 0.17)), LP + np.array((-0.02, 0.0, -0.05)), [(0, 0.05, 0.05), (1, 0.16, 0.16)], seg=24, cap=False)
        sh.build(tag + '_shade', blib.mat_emit(tag + '_shade', '#F7D9A8'))
    return rl, LP


def chair(tag, x, y, floor, yaw=0.0, c='#6A4E3C'):
    a = bgeo.Acc()
    ca, sa = math.cos(math.radians(yaw)), math.sin(math.radians(yaw))
    R_ = np.array([[ca, -sa, 0], [sa, ca, 0], [0, 0, 1.0]])
    a.box((x, y, floor + 0.47), (0.5, 0.5, 0.06), R=R_)
    bk = R_ @ np.array([0, 0.25, 0])
    a.box((x + bk[0], y + bk[1], floor + 0.8), (0.5, 0.05, 0.6), R=R_)
    a.build(tag, blib.painted(tag, 'plain', dict(c=c), 'paint', LOOK_ROOM))


def figure(key, pose, expr, origin, yaw, rl, LP, tag=None, **kw):
    """a bible figure lit by the room's lamp (the room look), its face warmed by the lamp's pool. R3-P4 (Revision 8.4:
    she is the focal point of her frames): 'her' (and the mother, the same design) takes the screen's and lamp's light
    a step stronger than the room (key 1.40 against 1.05, fill 0.42 against 0.25, a warm rim), so her face and jumper are
    the brightest, most saturated figure in the frame, not the walls or the lamp shade"""
    if key in ('her', 'mother'):
        rl = dict(rl, key_k=1.40, fill_k=0.42, rim='#FFE2B8', rim_k=0.85)
    return R.person(key, pose, expr, origin, yaw, look=rl, tag=tag, **kw)


# ------------------------------------------------------------------ the rooms, dressed per frame group
# R3-P5: the postcard held up to the window light beside his face, not over it (3.55-3.75 hid his face in KF14)
SIT_CARD = dict(bp2.POSES['sit_tablet'], prop='paper', head=(-14, 10, 0), hands=((-0.55, -1.20, 3.10), (-0.05, -1.30, 3.25)))
SIT_READ = dict(bp2.POSES['typing'], head=(0, -16, 0))


def room_A(state):
    """her flat. state: 'alone' (KF01), 'pair' (KF11-12: her answer, her flatmate on the phone), 'end' (KF35: her phone)"""
    rl, LP = room('rA', XA, F_HER, wall='#8E6E62', lamp=(-1.15, 0.75))
    chair('rA_chair', XA + 0.0, IN_Y + 1.55, F_HER)
    if state == 'end':
        figure('her', 'sit_phone', 'curious', (XA + 0.0, IN_Y + 1.40, F_HER), 0.0, rl, LP, tag='her')
    else:
        figure('her', 'typing', 'smile' if state == 'pair' else 'focused', (XA + 0.0, IN_Y + 1.40, F_HER), 0.0, rl, LP, tag='her')
    if state == 'pair':
        figure('phone', 'phone', 'talk', (XA - 1.05, IN_Y + 0.75, F_HER), -28.0, rl, LP, tag='flatmate')
    return rl, LP


def room_B():
    """the lease reader at his desk, his grandfather in the armchair by the window with the postcard"""
    rl, LP = room('rB', XB, F_HER, wall='#7E6A58', lamp=(0.95, 0.75), plant=False)
    chair('rB_chair', XB + 0.55, IN_Y + 1.55, F_HER)
    figure('lease', SIT_READ, 'focused', (XB + 0.55, IN_Y + 1.40, F_HER), 0.0, rl, LP, tag='lease')
    # the armchair
    a = bgeo.Acc()
    ax, ay = XB - 1.25, IN_Y + 1.25
    a.box((ax, ay, F_HER + 0.25), (0.85, 0.8, 0.5)); a.box((ax, ay + 0.35, F_HER + 0.7), (0.85, 0.15, 0.8))
    a.box((ax - 0.38, ay, F_HER + 0.55), (0.12, 0.8, 0.2)); a.box((ax + 0.38, ay, F_HER + 0.55), (0.12, 0.8, 0.2))
    a.build('rB_arm', blib.painted('rB_arm', 'plain', dict(c='#8A4E44', bscale=4.0, dab=0.08), 'paint', rl))
    figure('older', SIT_CARD, 'smile', (ax, ay - 0.05, F_HER + 0.03), 18.0, rl, LP, tag='older', seat=1.4)
    return rl, LP


MOTHER2 = dict(bp2.CAST['phone'], skin=BP['skin_b'], hair=BP['hair_dark'], style='bob', top='#7A6E9A', top_kind='sweater',
               bottom='#4A4458', bottom_kind='trousers', H=1.64)
bp2.CAST['mother2'] = MOTHER2


def room_F():
    """the family one floor below her: father and son at the table, the mother passing the dish"""
    rl, LP = room('rF', XA, F_FAM, wall='#8A6650', lamp=None, shelf=True, desk=False, picture=True, plant=False)
    LP = np.array((XA, IN_Y + 1.6, F_FAM + 2.3))
    t = bgeo.Acc()
    t.box((XA + 0.2, IN_Y + 1.3, F_FAM + 0.74), (1.9, 0.9, 0.05))
    for dx in (-0.85, 0.85):
        for dy in (-0.35, 0.35):
            t.box((XA + 0.2 + dx, IN_Y + 1.3 + dy, F_FAM + 0.37), (0.06, 0.06, 0.74))
    t.build('rF_table', blib.painted('rF_table', 'plain', dict(c='#7A5A44', bscale=5.0, dab=0.05), 'paint', rl, emit_add=lamp_pool_fn(LP, 0.45)))
    pend = bgeo.Acc()
    bp2.lathe(pend, LP + np.array((0, 0, 0.25)), LP + np.array((0, 0, -0.02)), [(0, 0.06, 0.06), (1, 0.24, 0.24)], seg=24, cap=False)
    pend.build('rF_pendant', blib.mat_emit('rF_pendant', '#F7D9A8'))
    plates = bgeo.Acc()
    for (px, py) in ((XA - 0.45, IN_Y + 1.55), (XA + 0.6, IN_Y + 1.55), (XA + 0.85, IN_Y + 1.1)):
        bp2.lathe(plates, (px, py, F_FAM + 0.765), (px, py, F_FAM + 0.785), [(0, 0.13, 0.13), (1, 0.14, 0.14)], seg=18)
    plates.build('rF_plates', blib.painted('rF_plates', 'plain', dict(c='#ECE6DA'), 'paint', rl))
    for (x_, y_, yw, nm) in ((XA - 0.45, IN_Y + 1.95, 0.0, 'rF_c1'), (XA + 0.6, IN_Y + 1.95, 0.0, 'rF_c2')):
        chair(nm, x_, y_, F_FAM, yw)
    figure('father', 'sit_phone', 'smile', (XA - 0.45, IN_Y + 1.85, F_FAM), 0.0, rl, LP, tag='father',
           hands=((-0.42, -1.0, 2.95), (0.42, -1.0, 2.95)), prop='dish', head=(-20, -8, 0))
    figure('son', 'sit_phone', 'curious', (XA + 0.6, IN_Y + 1.85, F_FAM + 0.12), 0.0, rl, LP, tag='son')
    # R3-P3/P4 (Revision 8.4): the mother is her (one design, CAST 'mother' = 'her'), standing at the table's west end
    # where the camera sees her (at XA + 1.35 she stood behind the east jamb from every room-key angle), the dish passing
    figure('mother', 'dish', 'smile', (XA - 1.10, IN_Y + 1.25, F_FAM), 40.0, rl, LP, tag='mother', head=(20, -6, 0))   # 3/4 to the lens, toward the table
    return rl, LP
