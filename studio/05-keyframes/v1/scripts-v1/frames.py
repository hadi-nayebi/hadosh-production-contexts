"""Quadrillion key frames: the composed frames, in film order.

Each frame: film time, line, the one idea, camera (position, aim point, lens) and the per-frame state of the world.
Film clock = WAV clock of Quadrillion-v8-take01 + 1.600 s.
"""
import math
import numpy as np
import bpy
import kfw as K
import geo as G
import world as W
import sets as S
from kfw import lin, mix, Geo, h01

OPTIONAL = ['people_open', 'people_end', 'team_read', 'team_draw', 'team_born', 'plant_windows', 'lights_elec',
            'lights_tok']


def reset():
    for n in OPTIONAL:
        ob = bpy.data.objects.get(n)
        if ob:
            ob.hide_render = True
    W.deck_visible(True)
    W.deck_thickness(1.0)
    S.show_rows(0)
    for n in ('city', 'city_windows', 'city_far', 'trees', 'lamps', 'bridges', 'harbour', 'hero_shells', 'hero_windows',
              'rooms', 'office', 'plant', 'pylons', 'wires', 'ground', 'hills', 'region', 'ferry'):
        ob = bpy.data.objects.get(n)
        if ob:
            ob.hide_render = False
    S.clear('f_'); S.clear('rain'); S.clear('w_'); S.clear('pg_')
    S.TXT.clear()
    K.TINT.clear()
    bpy.data.objects['ferry'].location = (0, 0, 0)


def no_deck():
    W.deck_visible(False)
    for obs in S.STRIP.values():
        for ob in obs:
            ob.hide_render = True


def show(*names):
    for n in names:
        bpy.data.objects[n].hide_render = False


def hide(*names):
    for n in names:
        ob = bpy.data.objects.get(n)
        if ob:
            ob.hide_render = True


HER_ROOF = (-148.5, 64.0, 24.4, 'new', 900)
FACE = G.HER_FACE_Y


def opening_text(name, body, xc, z, em, toward=None, lines=1):
    """text in a window opening on her floor (plane of the facade, facing the river)"""
    return S.txt(name, body, em, (xc, FACE - 0.05, z), (1, 0, 0), (0, 0, 1), must=True, lsp=0.95)


def token_capsule(g, c, w, h, right, col):
    r = np.array(right, float); u = np.array([0, 0, 1.0]); n = np.cross(r, u)
    g.obox(c, tuple(r), tuple(u), tuple(n), w / 2, h / 2, h * 0.12, col, lit=False)
    for s in (-1, 1):
        g.rod(tuple(np.array(c) + r * s * w / 2 - n * 0.0), tuple(np.array(c) + r * s * w / 2 + n * 0.01), h / 2, h / 2, col, n=12, lit=False)


# ------------------------------------------------------------------ the frames
def kf01(f):
    """her window, before the question rises"""
    show('people_open')
    xc = G.ROOMS['R1']
    opening_text('f_query', 'hamburger\nnear me?', xc - 0.05, 22.1, 0.22)


def kf02(f):
    show('people_open')
    # the hero line over the river, rising; other words from windows on both banks
    S.txt('f_hero', 'hamburger near me?', 1.0, (-150.0, 32.0, 29.5), *K.facing((-150.0, 32.0, 29.5), f['cam']), must=True)
    src = []
    for k in range(34):
        side = 1 if k % 2 == 0 else -1
        x = -120 - 560 * h01(k, 71) ** 1.3
        z = 8 + 16 * h01(k, 72)
        src.append((x, G.bank_line(x, side) - side * 1.0, z, 0, -side * (6 + 18 * h01(k, 73))))
    S.rising_words(f['cam'], src, k_per=1, size_law=1 / 34.0, zmax=230, prefix='w_', seed=3)
    S.rain(f['cam'], f['lens'], [], k_beads=0)


def kf03(f):
    # the hero line at the base, split into its tokens; neighbours arriving at their own pockets
    g = Geo()
    toks = ['ham', 'bur', 'ger', 'near', 'me', '?']
    cam = np.array(f['cam'])
    c0 = np.array((-176.0, 16.0, 262.0))   # the line arrives over the river, below a glow pocket
    r, u = K.facing(tuple(c0), f['cam'])
    r = np.array(r)
    em = 8.4
    x = -0.5 * (sum(len(t) for t in toks) * 0.62 * em + 5 * 1.4 * em * 0.4)
    for k, t in enumerate(toks):
        w = len(t) * 0.6 * em + 0.5 * em
        gap = 0.35 * em + (0.5 * em if k in (3, 4) else 0.0)
        cc = c0 + r * (x + w / 2) + np.array([0, 0, 1.0]) * (math.sin(k * 1.3) * 1.2 + (k - 2.5) * 0.6)
        token_capsule(g, tuple(cc - np.cross(r, [0, 0, 1]) * 0.2), w, em * 1.35, r, lin('#E8A94A'))
        ob = S.txt('f_tok%d' % k, t, em, tuple(cc + np.cross(r, [0, 0, 1]) * 1.2), tuple(r), (0, 0, 1), col='#3A2E26', must=(k == 0))
        x += w + gap
    K.to_mesh('f_caps', g, haze=False)
    src = []
    for k in range(26):
        x0 = -240 - 1200 * h01(k, 81) ** 1.2; y0 = -260 + 560 * h01(k, 82)
        if math.hypot(x0 - f['cam'][0], y0 - f['cam'][1]) < 260:
            continue
        src.append((x0, y0, 120 + 150 * h01(k, 83), 0, 0))
    S.rising_words(f['cam'], src, k_per=1, size_law=1 / 34.0, zmax=292, prefix='w_', seed=5)


def kf04(f):
    S.show_rows(0, strip_alpha=0)


def kf05(f):
    # May 2024: the month was a thin bright film at the base (frame at 0:13.6, just before the swell)
    W.deck_thickness(1.0 / 330.0)
    hide('deck_under')
    gf = Geo()
    for (xa, xb) in ((-12000, -3000), (-3000, G.FACE_X)):
        gf.face([(xa, -22000, G.BASE), (xb, -22000, G.BASE), (xb, 8000, G.BASE), (xa, 8000, G.BASE)], lin('#C9A98A'), lit=False)
    K.to_mesh('f_filmunder', gf)
    S.show_rows(0, strip_alpha=0)
    for obs in S.STRIP.values():
        for ob in obs:
            ob.hide_render = True
    bpy.data.objects['ferry'].location = (1500.0, -620.0, 0.0)
    # the film's glint: a bright line where the 2024 month sat (its thickness at the base)
    g = Geo()
    g.face([(G.FACE_X + 30, -9000, G.BASE + 1), (G.FACE_X + 30, 9000, G.BASE + 1), (G.FACE_X + 30, 9000, G.BASE + 4.5), (G.FACE_X + 30, -9000, G.BASE + 4.5)], lin('#FFF4E0'), lit=False)
    K.to_mesh('f_film', g)


def kf06(f):
    # line 6-7: pages leave the coast's windows and rise to the cliff's foot, where the strip forms
    S.show_rows(0)
    for ob in S.STRIP['row0'][1:]:
        ob.hide_render = True        # the strip's text not yet formed: its band only
    g = Geo()
    for k in range(520):
        # source: a window on an east-facing coastal facade (x -40..-20) along y -900..1400
        y0 = -900 + 2300 * h01(k, 91); z0 = 6 + 22 * h01(k, 92); x0 = -22.0
        t = h01(k, 93)
        x = x0 + (G.FACE_X + 26 - x0) * t ** 1.5
        z = z0 + (G.BASE + 8 - z0) * t
        y = y0 + 40 * math.sin(k)
        s = 4.0 + 7.0 * t
        r, u = K.facing((x, y, z), f['cam'])
        r = np.array(r); up = np.array([0, 0, 1.0])
        tilt = (h01(k, 94) - 0.5) * 0.5
        rr = r * math.cos(tilt) + up * math.sin(tilt); uu = -r * math.sin(tilt) + up * math.cos(tilt)
        c = np.array([x, y, z])
        g.face([c - rr * s * 0.38 - uu * s * 0.5, c + rr * s * 0.38 - uu * s * 0.5, c + rr * s * 0.38 + uu * s * 0.5, c - rr * s * 0.38 + uu * s * 0.5], lin('#F0E6D2'), lit=False)
        for ln in range(4):
            zz = -0.3 + ln * 0.18
            g.face([c - rr * s * 0.28 + uu * s * zz, c + rr * s * 0.25 + uu * s * zz, c + rr * s * 0.25 + uu * s * (zz + 0.05), c - rr * s * 0.28 + uu * s * (zz + 0.05)], lin('#9A8E84'), lit=False)
    K.to_mesh('pg_pages', g)
    S.rain(f['cam'], f['lens'], [], k_beads=0)


def kf07(f):
    # line 8: the whole wall and the strip at its foot, glinting: a tenth
    S.show_rows(0)
    bpy.data.objects['ferry'].location = (1250.0, -500.0, 0.0)
    g = Geo()
    x = G.FACE_X + 29.2
    g.face([(x, -7000, G.BASE + 2 + G.ROW - 1.0), (x, 9000, G.BASE + 2 + G.ROW - 1.0), (x, 9000, G.BASE + 2 + G.ROW + 3.0), (x, -7000, G.BASE + 2 + G.ROW + 3.0)], lin('#FFF4E0'), lit=False)
    K.to_mesh('f_glint', g)


def kf08(f):
    # line 10: ten and two-thirds identical copies stand in one column on the same face
    S.show_rows(11)
    bpy.data.objects['ferry'].location = (1100.0, -420.0, 0.0)


def kf09(f):
    # line 11: the push past the rows: the same snippets, row on row
    S.show_rows(11)


def kf10(f):
    # lines 12-13: the first rain leaves the deck and lands on her roof and her neighbours'
    show('people_open')
    near = sorted(W.ROOFS, key=lambda r: math.hypot(r[0] - HER_ROOF[0], r[1] - HER_ROOF[1]))[:22]
    roofs = near + [HER_ROOF]
    S.rain(f['cam'], f['lens'], roofs, k_beads=3)


def _room_shot(f):
    show('people_open')
    roofs = [r for r in W.ROOFS if r[0] > -900] + [HER_ROOF]
    S.rain(f['cam'], f['lens'], roofs, k_beads=2)


def kf11(f):
    _room_shot(f)
    opening_text('f_answer', 'Quay Diner\n400 m', G.ROOMS['R1'] - 0.05, 22.1, 0.22)


def kf12(f):
    _room_shot(f)
    xc = G.ROOMS['R2']
    opening_text('f_voice', 'Running\nlate.', xc + 0.1, 22.15, 0.22)
    hp = (xc + 0.3 + 0.06, FACE + 0.3 + 0.70 - 0.08, G.HER_FLOOR + 1.52 * 1.70 / 1.65)
    S.sound_rings('f_rings', hp, (xc + 0.2, FACE - 0.4, hp[2] + 0.35))


def kf13(f):
    _room_shot(f)
    xc = G.ROOMS['R3']
    # the lease pages lift off the laptop one after another and fan up into the opening, loose, each tilted its own way
    g = Geo()
    for k in range(10):
        t = k / 9.0
        c = np.array((xc - 0.1 + (t - 0.5) * 1.5 + 0.05 * math.sin(k * 2.3), FACE + 0.45 - 0.35 * t, G.HER_FLOOR + 0.95 + 1.05 * t ** 0.9))
        a = (k - 4.5) * 0.17 + 0.12 * math.sin(k * 1.9)
        rr = np.array((math.cos(a), 0.15 * math.sin(k), math.sin(a))); uu = np.array((-math.sin(a), -0.35, math.cos(a)))
        uu = uu / np.linalg.norm(uu)
        g.face([c - rr * 0.105 - uu * 0.148, c + rr * 0.105 - uu * 0.148, c + rr * 0.105 + uu * 0.148, c - rr * 0.105 + uu * 0.148], lin('#F2ECDE'), lit=False)
        for ln in range(5):
            o = c + uu * (0.09 - ln * 0.04) - np.array((0, 0.002, 0))
            g.face([o - rr * 0.07, o + rr * 0.07, o + rr * 0.07 + uu * 0.008, o - rr * 0.07 + uu * 0.008], lin('#A8A096'), lit=False)
    K.to_mesh('f_pages', g, haze=False)
    opening_text('f_summary', "12-month lease,\n60 days' notice", xc + 0.0, 22.2, 0.215)


def kf14(f):
    _room_shot(f)
    xc = G.ROOMS['R4']
    S.txt('f_es', 'Llego el martes.', 0.16, (xc - 0.05, FACE - 0.04, 21.38), (1, 0, 0), (0, 0, 1), font='hand', col='#F3E6C8')
    opening_text('f_en', 'I arrive\non Tuesday.', xc + 0.0, 22.2, 0.235)


def kf15(f):
    # lines 18-19: the camera lifts off her floor; speech everywhere along both banks
    show('people_open')
    roofs = [r for r in W.ROOFS if r[0] > -1300] + [HER_ROOF]
    S.rain(f['cam'], f['lens'], roofs, k_beads=2)
    g = Geo()
    src = []
    for side in (1, -1):
        for x in np.arange(-560, -100, 7.0):
            for zf in (7.2, 10.4, 13.6, 16.8, 20.0):
                if h01(int(x), int(zf), side, 3) > 0.18:
                    continue
                y = G.bank_line(x, side) - side * 0.3
                c = (x, y, zf + 1.7)
                for k in range(3):
                    r = 0.9 + 0.8 * k
                    pts = [(c[0] + r * math.cos(a), c[1] - side * (0.8 + 0.8 * k), c[2] + r * math.sin(a) * 0.7) for a in np.linspace(0.5, 2.64, 7)]
                    for p, q in zip(pts[:-1], pts[1:]):
                        g.rod(p, q, 0.2, 0.2, lin('#F3E6C8'), n=4, lit=False, caps=False)
                if h01(int(x), int(zf), side, 4) < 0.45:
                    src.append((x, y, zf + 3.5, 0, -side * (4 + 10 * h01(int(x), side, 5))))
    S.rising_words(f['cam'], src, k_per=1, size_law=1 / 26.0, zmax=150, prefix='w_', seed=9)
    K.to_mesh('f_speech', g)


def kf16(f):
    # lines 20-21: answers everywhere, one ceiling feeding every roof
    S.rain(f['cam'], f['lens'], list(W.ROOFS) + [HER_ROOF], k_beads=2)


def kf17(f):
    # line 22: the power station and its current beside the cloud and its rain, both reaching the same block
    show('plant_windows')
    S.plume('f_plume', G.PLANT['stacks'], G.PLANT['stack_h'])
    roofs = [r for r in W.ROOFS if r[1] > -470 or r[0] < -1100]
    S.rain(f['cam'], f['lens'], roofs, k_beads=1, skip_near_plant=320.0, reach=1400.0)
    # one block where both streams arrive: the current along the feeder from the substation lights it,
    # the rain's shaft lands on its roof (the thesis in one subject)
    bx, by = (-560.0, -95.0)
    g = Geo()
    g.box(bx - 22, bx + 22, by - 14, by + 14, 0, 26, lin('#8A817A'), cols={'t': lin('#4C484E')})
    for k in range(5):
        for j in range(7):
            g.face([(bx - 19 + j * 6, by - 14.06, 5 + k * 4.2), (bx - 15.5 + j * 6, by - 14.06, 5 + k * 4.2), (bx - 15.5 + j * 6, by - 14.06, 7 + k * 4.2), (bx - 19 + j * 6, by - 14.06, 7 + k * 4.2)], lin('#FFE2A8'), lit=False)
    sx, sy = G.SUBSTATIONS[0]
    g.rod((sx, sy, 1.0), (bx, by - 14.5, 1.0), 0.9, 0.9, lin('#CFE0F2'), n=4, lit=False)
    for t in np.linspace(0, 1, 7):
        g.sphere((sx + (bx - sx) * t, sy + (by - 14.5 - sy) * t, 1.2), 2.2, lin('#EAF4FF'), nu=6, nv=4, lit=False)
    g.face([(bx - 1.6, by, 26.2), (bx + 1.6, by, 26.2), (bx + 1.6, by, G.BASE - 4), (bx - 1.6, by, G.BASE - 4)], lin('#E8A94A'), lit=False)
    # the cooling-water canal from the sea to the turbine hall: the frame's leading line into the station
    g.face([(40.0, -770.0, 0.5), (40.0, -800.0, 0.5), (-285.0, -815.0, 0.5), (-285.0, -790.0, 0.5)], lin('#59627F'), lit=False)
    g.face([(-285.0, -815.0, 0.5), (40.0, -800.0, 0.5), (40.0, -800.0, 2.2), (-285.0, -815.0, 2.2)], lin('#6A6262'))
    for k in range(6):
        x = -240 + k * 48
        g.box(x, x + 30, -760, -740, 0, 4 + 3 * (k % 2), lin('#5E5658'), cols={'t': lin('#4A464A')})
    K.to_mesh('f_hero_block', g)


def kf18(f):
    # line 23: climbing beside the wall: its whole height running north along the coast, the city a sliver beneath it
    show('lights_elec')
    bpy.data.objects['ferry'].location = (-300.0, -400.0, 0.0)


def high(f):
    """region scale: the local ground goes, the region's night land shows; the deck dims to a lit cloud field"""
    hide('ground', 'city', 'city_windows', 'city_far', 'trees', 'lamps', 'bridges', 'harbour', 'hero_shells',
         'hero_windows', 'rooms', 'office', 'plant', 'pylons', 'wires', 'ferry')
    show('lights_elec')
    for n in ('deck_top', 'deck_face'):
        K.TINT[n] = (0.62, lin('#C9925A'), 0.12)


def kf19(f):
    high(f)


def kf20(f):
    high(f)


def kf21(f):
    high(f)
    show('lights_tok')
    W.deck_thickness(0.6)


def kf22(f):
    # line 26: the rewind: the deck breaks up and lifts, the rain climbs back, one thread stays
    no_deck()
    g = Geo()
    for k in range(260):
        x = -2600 + 3000 * h01(k, 41); y = -1400 + 2600 * h01(k, 42)
        if h01(k, 43) < 0.35:
            continue
        r = 60 + 90 * h01(k, 44)
        g.sphere((x, y, G.BASE + 10), r, mix(lin('#6E5C68'), lin('#B8A6B0'), h01(k, 45)), nu=10, nv=5, sz=0.22)
    K.to_mesh('f_breakup', g)
    # threads lifting (lower ends risen), and the one that stays, to the 2017 window
    t = Geo()
    for k, r in enumerate(W.ROOFS[::9]):
        x, y, z = r[0], r[1], r[2]
        if x < -2400:
            continue
        lift = 80 + 160 * h01(k, 47)
        t.face([(x - 0.6, y, z + lift), (x + 0.6, y, z + lift), (x + 0.6, y, G.BASE), (x - 0.6, y, G.BASE)], lin('#8A6A4A'), lit=False)
    wx = (S.oxyz(6.5, 0, 0)[0]); wy = G.OFFICE_FACE_Y - 1.5
    t.face([(wx - 0.9, wy, 9.0), (wx + 0.9, wy, 9.0), (wx + 0.9, wy, G.BASE), (wx - 0.9, wy, G.BASE)], lin('#E8A94A'), lit=False)
    K.to_mesh('f_threads', t)


def kf23(f):
    # line 27: the 2017 building on its riverside lane; the last thread into its lit window
    no_deck()
    show('team_read')
    wx = S.oxyz(6.5, 0, 0)[0]
    g = Geo()
    for k in range(18):
        z0 = 9.6 + k * 6.0
        x0 = wx + 0.02 * k
        g.face([(x0 - 0.03, G.OFFICE_FACE_Y - 0.6, z0), (x0 + 0.03, G.OFFICE_FACE_Y - 0.6, z0), (x0 + 0.03, G.OFFICE_FACE_Y - 0.6 - 0.03 * k, z0 + 6), (x0 - 0.03, G.OFFICE_FACE_Y - 0.6 - 0.03 * k, z0 + 6)], lin('#E8A94A'), lit=False)
    g.sphere((wx, G.OFFICE_FACE_Y - 0.8, 10.4), 0.12, lin('#FFF4E0'), lit=False)
    K.to_mesh('f_thread', g)


def kf24(f):
    no_deck()
    show('team_read')
    pc = np.array(S.PAPER['pc'])
    up = np.array((-0.55, 0, 0.835)); right = np.array((0, 1.0, 0)); n = np.array((0.835, 0, 0.55))
    S.txt('f_title', 'Attention Is All You Need', 0.0138, tuple(pc + up * 0.105 + n * 0.003), tuple(right), tuple(up), font='times', col='#2A2420', must=True)
    # author block and two-column body as texture
    g = Geo()
    for k in range(3):
        c = pc + up * (0.082 - k * 0.006) + n * 0.002
        g.face([c - right * 0.06, c + right * 0.06, c + right * 0.06 + up * 0.002, c - right * 0.06 + up * 0.002], lin('#8A847C'), lit=False)
    for col in (-1, 1):
        for k in range(26):
            c = pc + right * col * 0.047 + up * (0.055 - k * 0.0068) + n * 0.002
            g.face([c - right * 0.04, c + right * 0.04, c + right * 0.04 + up * 0.0025, c - right * 0.04 + up * 0.0025], lin('#A49E96'), lit=False)
    K.to_mesh('f_body', g, haze=False)


def board_text(stage):
    """the whiteboard's writing at a stage: 'transl' (line 29), 'cup' (line 30), 'arch' (31), 'arcs' (32), 'born' (33)"""
    bx = S.oxyz(0.06, 0, 0)[0]
    R = (0, 1, 0); U = (0, 0, 1)
    y = lambda oy: S.oxyz(0, oy, 0)[1]
    z = lambda oz: S.oxyz(0, 0, oz)[2]
    ink = '#3A2E26'
    if stage in ('transl', 'cup'):
        S.txt('f_b1', 'The cat sat on the mat.', 0.085, (bx, y(1.35), z(1.95)), R, U, font='hand', col=ink, align='LEFT')
        S.txt('f_b2', 'Die Katze saß auf der Matte.', 0.085, (bx, y(1.55), z(1.76)), R, U, font='hand', col=ink, align='LEFT')
        S.txt('f_b3', 'Le chat était assis sur le tapis.', 0.085, (bx, y(1.55), z(1.57)), R, U, font='hand', col=ink, align='LEFT')
    if stage == 'cup':
        ob = S.txt('f_b4', 'She poured coffee into her', 0.115, (bx, y(1.35), z(1.22)), R, U, font='hand', col=ink, align='LEFT', must=True)
        wdt = max(v[0] for v in ob.bound_box) - min(v[0] for v in ob.bound_box)
        S.txt('f_cup', 'cup', 0.13, (bx, y(1.35 + wdt + 0.12), z(1.22)), R, U, font='hand', col='#8A5A14', align='LEFT')
        # the blank's underline under "cup"
        g = Geo()
        g.face([(bx, y(1.35 + wdt + 0.08), z(1.14)), (bx, y(1.35 + wdt + 0.42), z(1.14)), (bx, y(1.35 + wdt + 0.42), z(1.15)), (bx, y(1.35 + wdt + 0.08), z(1.15))], lin(ink), lit=False)
        K.to_mesh('f_blank', g, haze=False)
    if stage in ('arch', 'arcs', 'born'):
        # two stacks of blocks (the architecture), drawn large on the board's left half
        g = Geo()
        for sx in (1.45, 2.35):
            for k in range(6):
                zc = 0.98 + k * 0.165
                for (a, b, c, d) in (((sx - 0.3, zc), (sx + 0.3, zc), (sx + 0.3, zc + 0.012), (sx - 0.3, zc + 0.012)),
                                     ((sx - 0.3, zc + 0.12), (sx + 0.3, zc + 0.12), (sx + 0.3, zc + 0.132), (sx - 0.3, zc + 0.132)),
                                     ((sx - 0.3, zc), (sx - 0.288, zc), (sx - 0.288, zc + 0.132), (sx - 0.3, zc + 0.132)),
                                     ((sx + 0.288, zc), (sx + 0.3, zc), (sx + 0.3, zc + 0.132), (sx + 0.288, zc + 0.132))):
                    g.face([(bx, y(p[0]), z(p[1])) for p in (a, b, c, d)], lin(ink), lit=False)
                # a little attention fan drawn inside each block
                for j in range(3):
                    g.face([(bx, y(sx - 0.18 + j * 0.12), z(zc + 0.03)), (bx, y(sx - 0.16 + j * 0.12), z(zc + 0.03)),
                            (bx, y(sx - 0.1 + j * 0.12), z(zc + 0.1)), (bx, y(sx - 0.12 + j * 0.12), z(zc + 0.1))], lin('#B9772A'), lit=False)
        # an arrow from one stack to the other
        g.face([(bx, y(1.75), z(1.5)), (bx, y(2.05), z(1.5)), (bx, y(2.05), z(1.512)), (bx, y(1.75), z(1.512))], lin(ink), lit=False)
        K.to_mesh('f_arch', g, haze=False)
    if stage in ('arcs', 'born'):
        g = Geo()
        # the callout ellipse with its sentence; arcs from the earlier words to the blank, "cup" landing
        cy0, cz0, ry, rz = 3.55, 1.5, 1.25, 0.45
        pts = [(cy0 + ry * math.cos(a), cz0 + rz * math.sin(a)) for a in np.linspace(0, 2 * math.pi, 64)]
        for p, q in zip(pts[:-1], pts[1:]):
            g.rod((bx, y(p[0]), z(p[1])), (bx, y(q[0]), z(q[1])), 0.007, 0.007, lin(ink), n=4, lit=False, caps=False)
        s0 = 2.62; sw = 1.42; cupy = s0 + sw + 0.22
        arcs = [(s0 + sw * 13.5 / 26, cupy, 0.36, 0.016), (s0 + sw * 7.5 / 26, cupy, 0.44, 0.011), (s0 + sw * 1.5 / 26, cupy, 0.5, 0.006)]
        for (ya, yb, hgt, w) in arcs:
            prev = None
            for t in np.linspace(0, 1, 24):
                p = (bx + 0.002, y(ya + (yb - ya) * t), z(1.52 + hgt * math.sin(math.pi * t)))
                if prev is not None:
                    g.rod(prev, p, w, w, lin('#B9772A' if stage == 'arcs' else '#E8A94A'), n=4, lit=False, caps=False)
                prev = p
        K.to_mesh('f_arcs', g, haze=False)
        ob = S.txt('f_sent', 'She poured coffee into her', 0.105, (bx + 0.003, y(2.62), z(1.38)), R, U, font='hand', col=ink, align='LEFT', must=(stage == 'arcs'))
        wdt = max(v[0] for v in ob.bound_box) - min(v[0] for v in ob.bound_box)
        S.txt('f_cup', 'cup', 0.12, (bx + 0.003, y(2.62 + wdt + 0.1), z(1.38)), R, U, font='hand', col='#8A5A14', align='LEFT')


def kf25(f):
    no_deck()
    show('team_read')
    board_text('transl')


def kf26(f):
    no_deck()
    import people as Pp
    g = Geo()
    Pp.figure(g, 'B', S.oxyz(0.62, 3.75, 0), math.pi * 1.08, 'standing', 'marker_l')
    Pp.figure(g, 'A', S.oxyz(1.5, 5.0, 0), math.pi * 1.15, 'standing', 'arms_crossed')
    Pp.figure(g, 'Cc', S.oxyz(3.0, 4.0, 0), math.pi * 0.98, 'seated', 'laptop')
    K.to_mesh('f_team', g, haze=False)
    board_text('cup')
    g = Geo()
    o = S.oxyz(1.55, 4.62, 0.75)
    g.rod(o, (o[0], o[1], o[2] + 0.1), 0.045, 0.045, lin('#E8E2D6'), n=12)
    g.rod((o[0], o[1], o[2] + 0.1), (o[0], o[1], o[2] + 0.101), 0.038, 0.038, lin('#4A3226'), n=12, lit=False)
    K.to_mesh('f_mug', g, haze=False)


def kf27(f):
    no_deck()
    show('team_draw')
    board_text('arch')


def kf28(f):
    no_deck()
    g = Geo()
    import people as Pp
    Pp.figure(g, 'B', S.oxyz(0.55, 1.75, 0), math.pi * 0.86, 'standing', 'marker')
    Pp.figure(g, 'A', S.oxyz(1.9, 5.0, 0), math.pi * 1.15, 'standing', 'arms_crossed')
    Pp.figure(g, 'Cc', S.oxyz(3.0, 4.0, 0), math.pi * 0.98, 'seated', 'laptop')
    K.to_mesh('f_team', g, haze=False)
    board_text('arcs')


def kf29(f):
    no_deck()
    show('team_born')
    board_text('arcs')
    bpy.data.objects['f_sent']['must'] = False     # read in line 32; here the board is the light, not the words
    # the board glows honey; text from the lane's windows streams in through the window behind the camera
    bx = S.oxyz(0.05, 0, 0)[0]
    g = Geo()
    y0, y1 = S.oxyz(0, 1.1, 0)[1], S.oxyz(0, 5.3, 0)[1]
    z0, z1 = S.oxyz(0, 0, 0.85)[2], S.oxyz(0, 0, 2.15)[2]
    wx = S.oxyz(0.012, 0, 0)[0]
    for k in range(6):
        e = 0.08 + (5 - k) * 0.09
        g.face([(wx + k * 0.0015, y0 - e, z0 - e), (wx + k * 0.0015, y1 + e, z0 - e), (wx + k * 0.0015, y1 + e, z1 + e), (wx + k * 0.0015, y0 - e, z1 + e)],
               mix(lin('#B8905E'), lin('#F0C27A'), k / 5), lit=False)
    bs = S.oxyz(0.058, 0, 0)[0]
    g.face([(bs, y0, z0), (bs, y1, z0), (bs, y1, z1), (bs, y0, z1)], lin('#F6E2B8'), lit=False)
    K.to_mesh('f_glow', g, haze=False)
    src = np.array(S.oxyz(2.9, 0.05, 1.7)); dst = np.array(S.oxyz(0.1, 3.2, 1.5))
    words = ['the', 'river', 'of', 'news', 'Katze', 'said', 'merci', 'and', 'tapis', 'went', 'home', 'λόγος']
    for k, wd in enumerate(words):
        t = (k + 0.5) / len(words)
        p = src + (dst - src) * t + np.array([0.25 * math.sin(k * 2.1), 0.3 * math.cos(k * 1.7), 0.25 * math.sin(k * 1.3)])
        em = 0.05 + 0.09 * (1 - t)
        r, u = K.facing(tuple(p), f['cam'])
        S.txt('f_w%02d' % k, wd, em, tuple(p), r, u, col='#F3E6C8')


def kf30(f):
    # line 34: outside, the drawing's light rises off the building as motes and gathers downwind into a newborn cloud
    no_deck()
    g = Geo()
    wx, wy = S.oxyz(2.9, 0, 0)[0], G.OFFICE_FACE_Y
    for k in range(240):
        t = h01(k, 51)
        z = 9.5 + 160 * t ** 1.25
        x = wx + 110 * t ** 1.5 + 8 * math.sin(k * 1.7) * t
        y = wy - 3 + 22 * (h01(k, 52) - 0.5) * t + 70 * t ** 2
        s = 0.22 + 1.6 * t
        g.sphere((x, y, z), s, mix(lin('#E8A94A'), lin('#FFF4E0'), h01(k, 53)), nu=6, nv=4, lit=False)
    K.to_mesh('f_motes', g)
    S.cumulus('f_seed', (wx + 110, wy + 70, 168), 100, 45, 7, n=18)


def kf31(f):
    # line 35: the newborn cloud grows over the mid city: one ability grows out of another
    no_deck()
    S.cumulus('f_seed', (-960, 140, 300), 420, 210, 9, n=46)
    g = Geo()
    for k in range(140):
        t = h01(k, 55)
        x = -1345 + 360 * t ** 1.2; y = -6 + 140 * t; z = 10 + 290 * t ** 1.1
        g.sphere((x, y, z), 0.4 + 1.6 * t, lin('#F0C88A'), nu=6, nv=4, lit=False)
    K.to_mesh('f_motes', g)


def kf32(f):
    # line 36: the cloud spreads over the whole city and thickens; its rain goes to work on every roof
    roofs = [r for r in W.ROOFS if r[0] > -1600]
    S.rain(f['cam'], f['lens'], roofs, k_beads=2, reach=1300.0)


def kf33(f):
    # line 37: trucking east along the north bank: brick gives way to plaster, then to stone and towers (2017 -> today)
    S.rain(f['cam'], f['lens'], list(W.ROOFS) + [HER_ROOF], k_beads=2, reach=1100.0)


def kf34(f):
    show('people_end')
    S.rain(f['cam'], f['lens'], list(W.ROOFS) + [HER_ROOF], k_beads=2)
    xc = G.ROOMS['R2']
    opening_text('f_son', 'Bus 12\nat 7:40.', xc + 0.45, 22.2, 0.22)


def kf35(f):
    show('people_end')
    S.rain(f['cam'], f['lens'], list(W.ROOFS) + [HER_ROOF], k_beads=2)
    opening_text('f_msg', 'Meet me by the river\nat six.', G.ROOMS['R1'] - 0.05, 22.15, 0.215)


def kf36(f):
    # line 40: "river" rises over the river where her question rose: the opening frame, later in the evening
    show('people_end')
    S.rain(f['cam'], f['lens'], list(W.ROOFS) + [HER_ROOF], k_beads=0, honey=0.5, keep=0.15)
    p = (-150.5, 31.0, 28.0)
    S.txt('f_river', 'river', 1.1, p, *K.facing(p, f['cam']), must=True)


# ------------------------------------------------------------------ the list (time, line, idea, camera)
UNDER = ('#6A5C68', 2600.0)     # haze under the deck at dusk
SEA = ('#8E86A0', 7000.0)

FRAMES = [
    dict(id=1, t='0:01.2', line='1', fn=kf01, cam=(-147.70, 50.0, 21.75), tgt=(-150.80, 56.8, 21.15), lens=30, haze=UNDER),
    dict(id=2, t='0:04.0', line='2', fn=kf02, cam=(-133.0, 24.0, 24.0), tgt=(-253.8, 63.2, 40.0), lens=24, haze=UNDER),
    dict(id=3, t='0:07.6', line='3', fn=kf03, cam=(-63.0, -97.0, 215.0), tgt=(-275.1, 115.1, 250.0), lens=24, haze=UNDER),
    dict(id=4, t='0:11.0', line='4', fn=kf04, cam=(840.0, -2080.0, 28.0), tgt=(80.0, 700.0, 520.0), lens=24, haze=SEA, clip=(1, 80000)),
    dict(id=5, t='0:13.6', line='5', fn=kf05, cam=(1500.0, -3400.0, 130.0), tgt=(200.0, 700.0, 520.0), lens=28, haze=SEA, clip=(1, 80000)),
    dict(id=6, t='0:21.0', line='6-7', fn=kf06, cam=(1000.0, -900.0, 230.0), tgt=(-3.7, 214.7, 250.0), lens=32, haze=SEA, clip=(1, 80000)),
    dict(id=7, t='0:25.9', line='8', fn=kf07, cam=(1700.0, -1720.0, 700.0), tgt=(60.0, -300.0, 740.0), lens=24, haze=SEA, clip=(1, 80000)),
    dict(id=8, t='0:33.0', line='9-10', fn=kf08, cam=(1500.0, -520.0, 700.0), tgt=(60.0, 470.0, 730.0), lens=22, haze=SEA, clip=(1, 80000)),
    dict(id=9, t='0:37.4', line='11', fn=kf09, cam=(520.0, 60.0, 560.0), tgt=(60.0, 860.0, 650.0), lens=28, haze=SEA, clip=(1, 80000)),
    dict(id=10, t='0:41.2', line='12-13', fn=kf10, cam=(-112.0, 22.0, 34.0), tgt=(-175.0, 75.0, 40.0), lens=24, haze=UNDER),
    dict(id=11, t='0:44.3', line='14', fn=kf11, cam=(-147.70, 50.0, 21.75), tgt=(-150.80, 56.8, 21.15), lens=30, haze=UNDER),
    dict(id=12, t='0:46.3', line='15', fn=kf12, cam=(-152.20, 50.0, 21.75), tgt=(-155.30, 56.8, 21.15), lens=30, haze=UNDER),
    dict(id=13, t='0:48.3', line='16', fn=kf13, cam=(-156.70, 50.0, 21.75), tgt=(-159.80, 56.8, 21.15), lens=30, haze=UNDER),
    dict(id=14, t='0:50.9', line='17', fn=kf14, cam=(-161.20, 50.0, 21.75), tgt=(-164.30, 56.8, 21.15), lens=30, haze=UNDER),
    dict(id=15, t='0:55.0', line='18-19', fn=kf15, cam=(-112.0, -8.0, 46.0), tgt=(-260.0, 70.0, 16.0), lens=26, haze=UNDER),
    dict(id=16, t='0:58.6', line='20-21', fn=kf16, cam=(150.0, -15.0, 165.0), tgt=(-1300.0, 20.0, 70.0), lens=24, haze=UNDER),
    dict(id=17, t='1:04.2', line='22', fn=kf17, cam=(115.0, -835.0, 8.0), tgt=(-343.0, -680.0, 46.0), lens=28, haze=UNDER),
    dict(id=18, t='1:10.0', line='23', fn=kf18, cam=(420.0, -1500.0, 720.0), tgt=(260.0, 1500.0, 640.0), lens=24, haze=('#8C8098', 12000.0), clip=(2, 200000)),
    dict(id=19, t='1:13.4', line='23-24', fn=kf19, cam=(5000.0, -13000.0, 6200.0), tgt=(-3500.0, 5000.0, 0.0), lens=18, haze=('#8C8098', 60000.0), clip=(20, 900000), dip=2.5),
    dict(id=20, t='1:16.8', line='25 (industrial)', fn=kf20, cam=(16000.0, -42000.0, 25000.0), tgt=(-25000.0, 15000.0, -4000.0), lens=18, haze=('#3A3A50', 400000.0), clip=(50, 2000000), dip=5.0),
    dict(id=21, t='1:21.2', line='25 (cognitive)', fn=kf21, cam=(7000.0, -19000.0, 9000.0), tgt=(-2000.0, 1500.0, 0.0), lens=18, haze=('#3A3A50', 200000.0), clip=(20, 2000000), dip=3.0),
    dict(id=22, t='1:24.6', line='26', fn=kf22, cam=(-1000.0, -120.0, 150.0), tgt=(-1500.0, 40.0, 20.0), lens=30, haze=('#8E92AC', 3000.0), cool=1.0),
    dict(id=23, t='1:26.8', line='27', fn=kf23, cam=(-1326.0, -24.0, 9.0), tgt=(-1356.0, -8.0, 9.2), lens=35, haze=('#8E92AC', 1500.0), cool=1.0),
    dict(id=24, t='1:30.2', line='28', fn=kf24, cam=None, lens=85, haze=('#8E92AC', 5000.0), cool=1.0, room=((6.78, 0.82, 1.2), 'paper')),
    dict(id=25, t='1:34.6', line='29', fn=kf25, cam=None, lens=22, haze=('#8E92AC', 5000.0), cool=1.0, room=((7.6, 0.55, 1.85), (1.2, 4.2, 1.05))),
    dict(id=26, t='1:40.6', line='30', fn=kf26, cam=None, lens=35, haze=('#8E92AC', 5000.0), cool=1.0, room=((3.5, 1.05, 1.55), (0.03, 2.92, 1.45))),
    dict(id=27, t='1:44.6', line='31', fn=kf27, cam=None, lens=26, haze=('#8E92AC', 5000.0), cool=1.0, room=((4.6, 0.85, 1.7), (0.03, 3.2, 1.3))),
    dict(id=28, t='1:49.6', line='32', fn=kf28, cam=None, lens=38, haze=('#8E92AC', 5000.0), cool=1.0, room=((2.9, 1.5, 1.55), (0.03, 3.35, 1.55))),
    dict(id=29, t='1:54.0', line='33', fn=kf29, cam=None, lens=24, haze=('#8E92AC', 5000.0), cool=1.0, room=((3.4, 0.7, 1.65), (0.3, 3.9, 1.35))),
    dict(id=30, t='1:58.4', line='34', fn=kf30, cam=(-1318.0, -62.0, 10.0), tgt=(-1318.0, 30.0, 45.0), lens=16, haze=('#8E92AC', 2500.0), cool=0.6),
    dict(id=31, t='2:02.6', line='35', fn=kf31, cam=(-1400.0, -190.0, 70.0), tgt=(-960.0, 150.0, 225.0), lens=24, haze=('#8E8AA6', 2600.0), cool=0.3),
    dict(id=32, t='2:06.6', line='36', fn=kf32, cam=(-1060.0, -40.0, 185.0), tgt=(0.0, 40.0, 110.0), lens=24, haze=UNDER),
    dict(id=33, t='2:11.2', line='37', fn=kf33, cam=(-600.0, -90.0, 62.0), tgt=(-490.0, 210.0, 26.0), lens=24, haze=UNDER),
    dict(id=34, t='2:15.3', line='38', fn=kf34, cam=(-152.2, 50.0, 21.75), tgt=(-155.3, 56.8, 21.0), lens=30, haze=UNDER),
    dict(id=35, t='2:17.6', line='39', fn=kf35, cam=(-147.70, 50.0, 21.75), tgt=(-150.80, 56.8, 21.15), lens=30, haze=UNDER),
    dict(id=36, t='2:21.6', line='40', fn=kf36, cam=(-133.0, 24.0, 23.0), tgt=(-253.8, 63.2, 27.0), lens=24, haze=UNDER),
]


def resolve(f):
    if f.get('room'):
        cpos, aim = f['room']
        f['cam'] = S.oxyz(*cpos)
        if aim == 'paper':
            f['tgt'] = tuple(np.array(S.PAPER['pc']) + np.array((-0.55, 0, 0.835)) * 0.03)
        else:
            f['tgt'] = S.oxyz(*aim)
    return f
