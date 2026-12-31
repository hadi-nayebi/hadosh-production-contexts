"""Round 4 2017 office key frames (05-keyframes): KF24-KF29 inside the 2017 house's second-floor office, at night.
usage: MESA_SHADER_CACHE_DISABLE=true KF=<id> python3.13 r4office.py [pct] [spp]
The room (x -1358..-1349.5, y -7.75..-0.9, floor 7.0, ceiling 9.9) has its two south windows on the lane, a long
whiteboard on the north wall with a marker tray, a work table with open dictionaries, 2017 laptops, papers and
coffee cups, desk lamps and a pendant; the team of three (res1 at the board with the marker, res2 at the table,
res3 the reader at the window with the printout). People are the proof's figures lit by the room's lamps (the board's
own light on their faces in KF29). Board writing is in the hand face, sized as must-read (true em 63 px or more)."""
import os
import sys
import math
import time
import numpy as np
import bpy
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import r4lib as R   # noqa: E402
import pfigure as PF  # noqa: E402

K, D, L, A, B, G = R.K, R.D, R.L, R.A, R.B, R.G
ID = int(os.environ['KF'])
args = [a for a in sys.argv[1:] if not a.startswith('--')]
PCT = int(args[0]) if args else 100
SPP = int(args[1]) if len(args) > 1 else 32
k = R.keys4.BY_ID[ID]
T0 = time.time()
info = dict(id=ID, t=k['t'], line=k['line'], fam='office', spp=SPP)
sc, cam, co = R.setup(k, spp=SPP, pct=PCT, haze_D=900.0, clip=(0.03, 3.0e4))
R.palette('night')
info['_cam'] = cam
X0, X1, Y0, Y1, Z0, Z1 = -1358.0, -1349.5, -7.75, -0.9, 7.0, 9.9
BOARD = (-1357.7, -1353.3, 7.85, 9.3)          # x0 x1 z0 z1 on the north wall (y -0.92)
BY = -0.93
PEND = np.array([-1354.5, -4.2, 9.2])
DLAMP = np.array([-1350.1, -4.6, 8.25])        # the desk lamp on the east wall desk
READER = (-1351.6, -7.2, 7.0)                   # the reader seated by the east window, facing west (yaw 270)
PAPER = np.array([-1351.95, -7.2, 7.95])        # his printout held at his chest, tilted 50 deg toward his eyes
GLOW = ID == 29
LAMPS = [(PEND, '#FFC88A', 1.25, 1.6, 0.45), (DLAMP, '#FFC27A', 0.9, 0.9, 0.35)]
if GLOW:
    LAMPS.append((np.array([-1355.5, -1.3, 8.6]), '#FFD99A', 1.6, 1.4, 0.4))


def lit(name, c, k_amb=0.30):
    return K.mat_lamplit(name, 'flat', dict(c=c), LAMPS, amb=('#4E4660', k_amb), ao=0.0, haze=20.0)


def room():
    RV, RF, RC = [], [], []
    lamps = [(p, D.lin3(c), kk, r) for (p, c, kk, r, _) in LAMPS]
    amb = D.lin3('#2A2834')
    faces = [(np.array([0, -1.0, 0]), [(X0, Y1, Z0), (X1, Y1, Z0), (X1, Y1, Z1), (X0, Y1, Z1)]),
             (np.array([0, 0, 1.0]), [(X0, Y0, Z0), (X1, Y0, Z0), (X1, Y1, Z0), (X0, Y1, Z0)]),
             (np.array([0, 0, -1.0]), [(X0, Y1, Z1), (X1, Y1, Z1), (X1, Y0, Z1), (X0, Y0, Z1)]),
             (np.array([1.0, 0, 0]), [(X0, Y0, Z0), (X0, Y1, Z0), (X0, Y1, Z1), (X0, Y0, Z1)]),
             (np.array([-1.0, 0, 0]), [(X1, Y1, Z0), (X1, Y0, Z0), (X1, Y0, Z1), (X1, Y1, Z1)])]
    wallc = {0: '#6E6A5E', 1: '#4A3A34', 2: '#7A7468', 3: '#6A6658', 4: '#6A6658'}
    for fi, (n, P) in enumerate(faces):
        P = np.array(P, float); a, b_, c4 = P[0], P[1], P[3]
        base = len(RV); nn = 20
        albedo = D.lin3(wallc[fi])
        for j in range(nn + 1):
            for i in range(nn + 1):
                p = a + (b_ - a) * i / nn + (c4 - a) * j / nn
                c = amb.copy()
                for (lp, lc, kk, r) in lamps:
                    v = lp - p; dd = np.linalg.norm(v)
                    c = c + lc * kk * max(0.0, float(n @ (v / dd))) / (1 + (dd / r) ** 2)
                RV.append(p); RC.append(c * albedo * 1.6)
        for j in range(nn):
            for i in range(nn):
                q = base + j * (nn + 1) + i
                RF.append([q, q + 1, q + nn + 2, q + nn + 1])
    D.mesh('office_room', np.array(RV), RF, mat=A.mat_prelit('office_room_m', haze_scale=20), pattrs={'col': np.array(RC, np.float32)})
    # the south wall with its two window openings (night outside: the lane's lamps far below)
    sw = []
    for (xa, xb) in ((X0, -1355.7), (-1354.5, -1352.1), (-1350.9, X1)):
        sw.append((((xa + xb) / 2, Y0 - 0.12, (Z0 + Z1) / 2), (xb - xa, 0.25, Z1 - Z0), 0.0))
    for (xa, xb) in ((-1355.7, -1354.5), (-1352.1, -1350.9)):
        sw.append((((xa + xb) / 2, Y0 - 0.12, (Z0 + 7.9) / 2), (xb - xa, 0.25, 0.9), 0.0))
        sw.append((((xa + xb) / 2, Y0 - 0.12, (9.4 + Z1) / 2), (xb - xa, 0.25, Z1 - 9.4), 0.0))
    for (c, s, y) in sw:
        B.box('swall', c, s, mat=lit('swall', '#6A6658'))
    D.mesh('night_out', np.array([(X0, Y0 - 6.0, Z0 - 2), (X1, Y0 - 6.0, Z0 - 2), (X1, Y0 - 6.0, Z1 + 3), (X0, Y0 - 6.0, Z1 + 3)]), [[0, 1, 2, 3]],
           mat=A.mat_prelit('night_out_m', const='#1A1E3A', haze_scale=50))
    # skirting, the board (frame, tray, markers), shelves of books, a printer, a coat on a hook
    B.box('board', ((BOARD[0] + BOARD[1]) / 2, BY, (BOARD[2] + BOARD[3]) / 2), (BOARD[1] - BOARD[0], 0.02, BOARD[3] - BOARD[2]),
          mat=K.mat_lamplit('board_m', 'flat', dict(c='#F2F0EA'), LAMPS, amb=('#9A96B0', 0.55), ao=0.0, haze=20.0,
                            emit_add='#5A4428' if GLOW else None))
    for (xx, zz, w, h) in ((BOARD[0] - 0.02, (BOARD[2] + BOARD[3]) / 2, 0.04, BOARD[3] - BOARD[2] + 0.06), (BOARD[1] + 0.02, (BOARD[2] + BOARD[3]) / 2, 0.04, BOARD[3] - BOARD[2] + 0.06),
                           ((BOARD[0] + BOARD[1]) / 2, BOARD[3] + 0.02, BOARD[1] - BOARD[0] + 0.08, 0.04)):
        B.box('bframe', (xx, BY + 0.02, zz), (w, 0.03, h), mat=lit('bframe', '#9A9AA4'))
    B.box('tray', ((BOARD[0] + BOARD[1]) / 2, BY + 0.06, BOARD[2] - 0.03), (BOARD[1] - BOARD[0], 0.08, 0.025), mat=lit('tray', '#8A8A94'))
    for i, c in enumerate(('#2A4A8A', '#B83A3A', '#2A2A2A')):
        B.box('marker', (BOARD[0] + 0.5 + 0.18 * i, BY + 0.07, BOARD[2] - 0.005), (0.13, 0.02, 0.02), mat=lit('mk%d' % i, c))
    R_books(-1352.9, -1350.2, -1.0, 8.6)
    R_books(-1352.9, -1350.2, -1.0, 9.05)


def R_books(x0, x1, y, z):
    B.box('shelf', ((x0 + x1) / 2, y - 0.12, z - 0.02), (x1 - x0, 0.26, 0.03), mat=lit('shelf', '#5A3E30'))
    cols = ['#7A4A44', '#4E5E7A', '#8A7A4E', '#5E7A5E', '#6E4E6E', '#9A6A4A']
    x = x0 + 0.02; i = 0
    while x < x1 - 0.06:
        w = 0.03 + 0.03 * L.h(x, z, 1.0); hgt = 0.20 + 0.09 * L.h(x, z, 2.0)
        B.box('bk', (x + w / 2, y - 0.12, z + hgt / 2), (w, 0.20, hgt), mat=lit('bk%d' % (i % 6), cols[i % 6]))
        x += w + 0.004; i += 1


def table_and_props():
    tc = np.array([-1355.2, -4.4])
    B.box('table', (tc[0], tc[1], Z0 + 0.74), (2.4, 1.0, 0.04), mat=lit('table', '#8A6A4E'))
    for sx in (-1.1, 1.1):
        for sy in (-0.42, 0.42):
            B.box('tleg', (tc[0] + sx, tc[1] + sy, Z0 + 0.37), (0.05, 0.05, 0.74), mat=lit('tleg', '#3A3036'))
    # open dictionaries (two-page spreads with lines of text as texture), a closed stack, 2017 laptops, cups, papers
    for i, (dx, dy, yaw) in enumerate(((-0.75, -0.15, 12.0), (0.05, 0.22, -8.0))):
        c = (tc[0] + dx, tc[1] + dy, Z0 + 0.79)
        B.box('dictcover%d' % i, c, (0.42, 0.30, 0.03), rotz=yaw, mat=lit('dcover%d' % i, '#6A2E2A' if i == 0 else '#2E4A6A'))
        B.box('dictpages%d' % i, (c[0], c[1], c[2] + 0.02), (0.40, 0.28, 0.012), rotz=yaw, mat=lit('dpages', '#EAE2CC'))
        for j in range(9):
            for side in (-1, 1):
                a = math.radians(yaw)
                off = np.array([side * 0.10, -0.11 + 0.025 * j])
                q = np.array([math.cos(a) * off[0] - math.sin(a) * off[1], math.sin(a) * off[0] + math.cos(a) * off[1]])
                B.box('dline', (c[0] + q[0], c[1] + q[1], c[2] + 0.027), (0.15, 0.004, 0.001), rotz=yaw, mat=lit('dline', '#8A8478'))
    for j in range(4):
        B.box('stack', (tc[0] + 0.9, tc[1] - 0.25, Z0 + 0.78 + 0.05 * j), (0.30, 0.22, 0.045), rotz=4 * j, mat=lit('stk%d' % j, ['#5A3A44', '#3A4A5A', '#6A5A3A', '#4A5A4A'][j]))
    for (dx, dy, yaw) in ((0.75, 0.1, 160.0),):
        c = (tc[0] + dx, tc[1] + dy, Z0 + 0.77)
        B.box('lapbase', c, (0.34, 0.24, 0.02), rotz=yaw, mat=lit('lapb', '#B4B6C0'))
        B.box('lapscr', (c[0], c[1] + 0.12, c[2] + 0.13), (0.34, 0.015, 0.23), rotz=yaw, mat=A.mat_glow('lapscr', '#BFD4F2', strength=0.9, haze=False))
    for (dx, dy) in ((-0.3, -0.35), (0.45, 0.35), (-1.05, 0.3)):
        R.cyl('cup', (tc[0] + dx, tc[1] + dy, Z0 + 0.76), (tc[0] + dx, tc[1] + dy, Z0 + 0.86), 0.04, '#E8E2D8', seg=14, haze_scale=20)
    for (dx, dy, yaw) in ((0.35, -0.25, 8.0), (-0.2, 0.3, -14.0), (0.95, -0.3, 22.0)):
        B.box('paper', (tc[0] + dx, tc[1] + dy, Z0 + 0.765), (0.21, 0.297, 0.002), rotz=yaw, mat=lit('paper', '#EEE8DA'))
    for (cx, cy, yaw) in ((-1354.4, -5.2, 0.0), (-1356.4, -3.6, 180.0)):
        K.chair('ch', np.array([cx, cy, Z0]), yaw, lit('chw', '#3A3A44'), lit('chs', '#4A4A58'))
    # the reader's desk by the east window with its lamp
    B.box('wdesk', (-1350.1, -4.6, Z0 + 0.74), (0.6, 1.2, 0.04), mat=lit('wdesk', '#7A5A44'))
    B.box('wdleg', (-1350.1, -4.6, Z0 + 0.37), (0.5, 1.1, 0.72), mat=lit('wdleg', '#4A3A3A'))
    B.lathe('dlamp_sh', [(0.11, 0), (0.04, 0.12)], DLAMP[0], DLAMP[1], seg=16, mat=A.mat_glow('dlsh', '#FFDCA0', strength=0.8, haze=False), z0=DLAMP[2] - 0.05)
    B.tube('dlamp_arm', np.array([[DLAMP[0], DLAMP[1], Z0 + 0.76], DLAMP + np.array([0, 0, -0.03])]), 0.01, lit('dla', '#2E2E36'), seg=6)
    B.tube('pcord', np.array([[PEND[0], PEND[1], Z1], PEND + np.array([0, 0, 0.12])]), 0.006, lit('pc', '#1E1A20'), seg=6)
    B.lathe('pendant', [(0.30, 0), (0.08, 0.18)], PEND[0], PEND[1], seg=22, mat=A.mat_glow('pend', '#FFD69A', strength=0.9, haze=False), z0=PEND[2] - 0.08)


def people():
    res = {}
    # res1 at the board with the marker (point pose, the marker hand at the board)
    p1 = np.array([-1353.75 if ID in (26, 28) else -1354.6, -1.6, Z0]); y1 = 205.0
    res['res1'] = K.person_lit('res1', 'point', 'curious', tuple(p1), y1, LAMPS, amb=('#4E4660', 0.30), rim=((0.3, -0.9, 0.4), '#FFC79A', 0.30), tag='res1', haze=20.0)
    # res2 seated at the table, turned to the board
    p2 = np.array([-1356.4, -3.6, Z0]); y2 = 170.0
    res['res2'] = K.person_lit('res2', dict(PF.POSES['sit_tablet'], head=(-20, 10, 0)), 'curious', tuple(p2), y2, LAMPS, amb=('#4E4660', 0.30), tag='res2', haze=20.0)
    # res3 the reader at the window with the printout (standing, facing north-west)
    if ID in (24, 25):
        p3 = np.array(READER); y3 = 270.0
        res['res3'] = K.person_lit('res3', dict(PF.POSES['sit_tablet'], head=(0, -24, 0), prop=None), 'focused', tuple(p3), y3, LAMPS, amb=('#4E4660', 0.30), tag='res3', haze=20.0)
        K.chair('chR', p3, y3, lit('chRw', '#3A3A44'), lit('chRs', '#4A4A58'))
    else:
        p3 = np.array([-1354.4, -5.2, Z0]); y3 = 0.0 + 180.0
        res['res3'] = K.person_lit('res3', dict(PF.POSES['sit_tablet'], head=(10, 8, 0)), 'smile', tuple(p3), y3, LAMPS, amb=('#4E4660', 0.30), tag='res3', haze=20.0)
    for kk, ob in res.items():
        K.person_shadows(ob, LAMPS, radii=([0.12, 0.08, 0.10])[:len(LAMPS)], skip=('eye', 'white', 'brow', 'mouth', 'inner', 'cheek', 'screen', 'hair'))
    return res


BOARD_TEXTS = []


def board_text(name, body, x, z, em_m, col='#121A34', align='LEFT'):
    m = D.mat_emit(name + '_m', col, 1.0) if not GLOW else D.mat_emit(name + '_m', col, 1.0)
    ob = D.text(name, body, em_m, np.array([x, BY - 0.016, z]), np.array([-1.0, 0, 0]) * -1.0, np.array([0, 0, 1.0]), m, fkey='hand', align_x=align)
    # the board faces south (-y): text reads with u = +x as seen from the room (looking north)
    BOARD_TEXTS.append((ob, np.array([x, BY - 0.016, z]), em_m, body + ' (dark)'))
    return ob


def ghosting():
    """old, half-erased writing on the board (light grey, 12 % under the board's value): a real board's history"""
    m = D.mat_emit('ghost_m', '#C8C4BC' if not GLOW else '#E0C8A0', 1.0)
    lines = ['p(w | context)', 'enc  ->  dec', 'BLEU 25.8 ?', 'seq2seq + attn', 'heads = 8']
    for i, t in enumerate(lines):
        x = BOARD[0] + 0.3 + 0.9 * (i % 4) + 0.2 * L.h(i, 1.0)
        z = 7.95 + 0.25 * ((i * 3) % 5)
        D.text('ghost%d' % i, t, 0.09, np.array([x, BY - 0.012, z]), np.array([1.0, 0, 0]), np.array([0, 0, 1.0]), m, fkey='hand', align_x='LEFT')


room()
ghosting()
table_and_props()
PEOPLE = people()
TEXTS = []
CREAM = R.cream()
EM = 0.14


def kf24():
    """the paper itself: the printout in his hands, seen over his shoulder from the open window; its title printed
    (recognition size), its two-column body as texture, a pencil note in the margin"""
    c = PAPER
    nrm = np.array([0.64, 0.0, 0.77]); nrm /= np.linalg.norm(nrm)      # toward his eyes (east and up)
    u = np.array([0.0, 1.0, 0.0]); v = np.cross(nrm, u)
    pm = K.mat_lamplit('printout', 'flat', dict(c='#F2ECDE'), LAMPS, amb=('#8A86A0', 0.45), ao=0.0, haze=20.0)
    P = [c + u * su * 0.105 + v * sv * 0.1485 for (su, sv) in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    D.mesh('printout', np.array(P), [[0, 1, 2, 3]], mat=pm)
    ink = D.mat_emit('ink', '#24242C', 1.0)
    t1 = D.text('title', 'Attention Is All You Need', 0.0100, c + v * 0.105 + nrm * 0.002, u, v, ink, fkey='times')
    TEXTS.append((t1, c + v * 0.105, 0.0100, 'Attention Is All You Need (printed, recognition) (dark)'))
    for j in range(16):
        for col in (-1, 1):
            B.box('pline', tuple(c + u * col * 0.048 + v * (0.06 - 0.0105 * j) + nrm * 0.002), (0.085, 0.0012, 0.0015), mat=D.mat_emit('pl', '#7A7A82', 1.0))
    info['title_em_px'] = round(float(D.em_px(cam, c, 0.0100)), 1)


def kf25():
    """the long hope: translations on the board, dictionaries open on the table"""
    board_text('tr1', 'Le chat est sur le tapis.', BOARD[0] + 0.12, 9.02, 0.21)
    board_text('tr2', 'Die Katze ist auf der Matte.', BOARD[0] + 0.12, 8.62, 0.21)
    board_text('tr3', 'The cat is on the mat.', BOARD[0] + 0.12, 8.22, 0.21)


def kf26():
    """a sentence with its next word missing, then predicted: "cup" written into the blank, her marker below it"""
    ob = board_text('s1', 'She poured coffee into her', BOARD[0] + 0.10, 8.80, EM * 1.25)
    bpy.context.view_layer.update()
    xe = BOARD[0] + 0.10 + ob.dimensions.x + 0.10
    board_text('cup', 'cup', xe, 8.80, EM * 1.35, col='#D0602A')
    m = D.mat_emit('blank_m', '#121A34', 1.0)
    B.tube('blank', np.array([[xe - 0.02, BY - 0.016, 8.68], [xe + 0.36, BY - 0.016, 8.68]]), 0.004, m, seg=5)


def stacks(x0, n=6, w=0.42, h=0.09, z0=7.98):
    """the drawn architecture: two stacks of boxes (hand-drawn: slightly uneven rectangles as marker strokes)"""
    m = D.mat_emit('stk_m', '#121A34', 1.0)
    for i in range(n):
        z = z0 + i * (h + 0.04)
        jit = 0.008 * (L.h(x0, i, 1.0) - 0.5)
        P = np.array([[x0 + jit, BY - 0.014, z], [x0 + w, BY - 0.014, z + jit], [x0 + w - jit, BY - 0.014, z + h], [x0, BY - 0.014, z + h - jit], [x0 + jit, BY - 0.014, z]])
        B.tube('stk', P, 0.004, m, seg=5)


def arcs(pts_from, pt_to, col='#D0602A', lift=0.14):
    m = D.mat_emit('arc_m', col, 1.0)
    for i, a in enumerate(pts_from):
        a = np.array(a); b = np.array(pt_to)
        mid = (a + b) / 2 + np.array([0, 0, lift + 0.05 * i])
        P = K.bezier_pts(a, a + (mid - a) * 0.9, b + (mid - b) * 0.9, b, 24)
        B.tube('arc', P, 0.005, m, seg=5)


def kf27():
    """a team builds a new design around attention: the two stacks, the arc motif between them"""
    stacks(BOARD[0] + 0.5); stacks(BOARD[0] + 2.6)
    arcs([(BOARD[0] + 0.95, BY - 0.014, 8.6)], (BOARD[0] + 2.55, BY - 0.014, 8.6), lift=0.20)
    board_text('att', 'attention', BOARD[0] + 1.05, 9.08, 0.21)


def kf28():
    """the earlier words that matter light up and count more"""
    board_text('s1', 'She poured coffee into her cup', BOARD[0] + 0.12, 8.30, 0.165)
    xs = dict(poured=BOARD[0] + 0.62, coffee=BOARD[0] + 1.32, her=BOARD[0] + 2.38, cup=BOARD[0] + 2.85)
    arcs([(xs['poured'], BY - 0.014, 8.42), (xs['coffee'], BY - 0.014, 8.42), (xs['her'], BY - 0.014, 8.42)], (xs['cup'], BY - 0.014, 8.45), lift=0.28)
    stacks(BOARD[0] + 0.3, n=4, z0=8.55, h=0.07); stacks(BOARD[0] + 3.4, n=4, z0=8.55, h=0.07)


def kf29():
    """the Transformer is born and takes in vast collections of text: words pour in through both windows"""
    stacks(BOARD[0] + 0.5); stacks(BOARD[0] + 2.6)
    arcs([(BOARD[0] + 0.95, BY - 0.014, 8.6)], (BOARD[0] + 2.55, BY - 0.014, 8.6), lift=0.20)
    paths = []
    for (wx_, tgt) in ((-1355.1, BOARD[0] + 0.7), (-1351.5, BOARD[0] + 2.8)):
        s0 = np.array([wx_, Y0 - 4.0, 9.6])
        e = np.array([tgt, BY + 0.2, 8.5])
        for dz in (-0.25, 0.0, 0.25):
            paths.append(K.bezier_pts(s0 + np.array([0, 0, dz]), np.array([wx_, Y0 + 0.4, 8.7 + dz]), e + np.array([0, -1.5, 0.4 + dz * 0.5]), e, 60))
    K.token_system('feed', paths, [16] * len(paths), co, cam.fpx, K.mat_token('feed_m', A.PAL['honey_hi'], strength=5.0, haze_scale=20.0),
                   spx=[2.6] * len(paths), lpx=[30.0] * len(paths), spd=[0.12] * len(paths), br=[1.0] * len(paths), fade=(0.85, 0.98),
                   t0=0.0, warp=[1.0] * len(paths), even=[True] * len(paths), fin=0.10, gin=0.15)
    info['streams'] = dict(n=len(paths), crossings=len(K.streams_crossings(cam, paths, cut=(0.0, 0.92))))


{24: kf24, 25: kf25, 26: kf26, 27: kf27, 28: kf28, 29: kf29}[ID]()
for (ob, loc, em_m, label) in BOARD_TEXTS:
    TEXTS.append((ob, loc, em_m, label))
D.bloom(threshold=0.95, size=6, glare='BLOOM', strength=0.35)
info['build_s'] = round(time.time() - T0, 1)
R.render(k, info, TEXTS)
