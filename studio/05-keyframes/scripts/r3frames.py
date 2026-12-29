"""Round 3 per-frame overrides for r3run.py: which frames get the bible's deck, her block and rooms, the office team,
and every round-3 text and stream that replaces round 2's (decisions in keyframes.md section R3)."""
import math
import numpy as np
import bpy
import r3lib as R
import kfw as K, geo as G, world as W, sets as S, frames as F

ROOMS_HER = {1, 11, 12, 13, 14, 34, 35}
HER_BLOCK_FRAMES = {1, 2, 10, 11, 12, 13, 14, 15, 33, 34, 35, 36}
FN = {}


def setup_kw(fid):
    # the bible's haze rule: about 30 % at the far side of each stage (street 250 m, city 3 km, region 60 km); the
    # layout's per-frame haze distance H is the stage's scale, so haze_D = H (30 % at 0.36 H)
    H = F.FRAMES[fid - 1]['haze'][1]
    # R3-L1 key cheat: the bible's key (-0.66, -0.66, 0.38) comes from the west-south-west, straight down the barrel of
    # every sea frame (the camera looks north-west at the deck's east face): the face fell into one flat shade. Turned
    # 38 deg to the south-south-west (azimuth 208) and kept for the whole film, so the south and east flanks the
    # camera sees are modelled 3/4 (lit plane, shade plane) and the afterglow sky still glows behind them.
    return dict(haze_D=float(H), haze_max=0.80, key_dir=(-0.40, -0.80, 0.42))


def bible_deck(fid):
    return True


def hero_kw(fid):
    return {}


def deck_kw(fid, f):
    return {}


def paint_layout_deck():
    pass


BLOCK_ROOMS = {2: [('A', 'alone')], 10: [('A', 'pair'), ('B', None)], 15: [('A', 'pair'), ('B', None)],
               33: [('A', 'end'), ('F', None)], 36: [('A', 'end')]}


def after(fid, f, cam):
    """the bible's block (and its lit rooms) wherever her block is in frame outside the room shots"""
    if fid in BLOCK_ROOMS:
        her_block(BLOCK_ROOMS[fid])
    if 23 <= fid <= 29:
        office_team(fid)
    if fid == 21:
        town_clouds(f)
    ob = bpy.data.objects.get('f_plume')
    if ob is not None and not ob.hide_render:
        bpy.data.objects.remove(ob)
        R.plume('f_plume3', G.PLANT['stacks'], G.PLANT['stack_h'])


# ------------------------------------------------------------------ her block, the rooms and their people (R3-S2, S6)
LAYOUT_HERO = ('hero_shells', 'hero_windows', 'rooms', 'people_open', 'people_end')


def em_for(p, cam, lens, px):
    """text size (m) whose em is px at the 1080p frame, at point p"""
    d = float(np.linalg.norm(np.array(p) - np.array(cam)))
    return px * d / (1920.0 * lens / 36.0)


def otext(name, body, x, z, f, px=72.0, y=None, must=True, font='lora', col='#FCF3E0', lsp=0.95):
    """text in the plane of her facade's openings (facing the river), em px at the 1080p frame"""
    import r3sets as RS
    p = (x, (RS.FACE - 0.06) if y is None else y, z)
    return S.txt(name, body, em_for(p, f['cam'], f['lens'], px), p, (1, 0, 0), (0, 0, 1), font=font, col=col, must=must, lsp=lsp)


def cumulus3(name, c, w, h, seed):
    """R3-C5: the layout's sphere-cluster cumulus (the newborn seed of lines 34-35) drawn as the cloud design itself:
    the bible's 'seed' cell (flat-based, wider than tall, three heads) at 1.3 x the layout's width; town clouds are
    drawn by town_clouds, the swallow cell is gone with the hero cloud"""
    if name.startswith('f_tc') or name == 'f_swallow':
        return None
    return R.cloud_at(name, c[0], c[1], c[2], 1.3 * w, layout='seed' if w < 400 else 'bank', glow=0.25)


def town_clouds(f):
    """R3-W4 (line 25b): each town's own small cloud is a cumulus of the hero's design (the layout's sphere clusters,
    f_tc*, removed); same towns, same tops as frames.kf21's honey threads"""
    for ob in [o for o in bpy.data.objects if o.name.startswith('f_tc')]:
        bpy.data.objects.remove(ob)
    Re = 6371000.0
    cam = f['cam']
    for n, (tx, ty, s_) in enumerate(W._town_centres()):
        if s_ < 0.75 or G.is_sea(tx, ty) or math.hypot(tx - cam[0], ty - cam[1]) > 90000 or math.hypot(tx + 1200.0, ty) < 4000.0:
            continue
        z0 = -((tx + 3000) ** 2 + (ty - 2000) ** 2) / (2 * Re) + 5
        top = z0 + 2600 + 1800 * s_
        R.cloud_far('f_tc3_%03d' % n, tx, ty, top - 40.0, 1500.0 * s_, layout=('bank', 'tower')[n % 2], angle=(n * 37) % 180)


def her_block(rooms):
    import r3sets as RS
    F.hide(*LAYOUT_HERO)
    RS.her_block()
    out = {}
    for r in rooms:
        if r[0] == 'A':
            out['A'] = RS.room_A(r[1])
        elif r[0] == 'B':
            out['B'] = RS.room_B()
        elif r[0] == 'F':
            out['F'] = RS.room_F()
    return out


def rain_near(f, r=600.0):
    roofs = [q for q in W.ROOFS if math.hypot(q[0], q[1] - 60) < r]
    S.rain(f['cam'], f['lens'], roofs, k_beads=2, wmin=3.0)


def r_kf01(f):
    """line 1, 'Did you know?': her at the laptop; her search waits in the opening beside her head (it rises in KF02)"""
    import r3sets as RS
    her_block([('A', 'alone')])
    otext('f_query', 'hamburger\nnear me?', RS.XA - 0.15, RS.F_HER + 2.30, f, px=70)   # R3-T2: inside the opening, over the dark back wall


def r_kf11(f):
    """line 14: the answer comes back to her laptop; her flatmate stands at the window behind"""
    import r3sets as RS
    her_block([('A', 'pair')])
    rain_near(f)
    otext('f_answer', 'Quay Diner\n400 m', RS.XA - 0.20, RS.F_HER + 2.35, f, px=70)   # R3-T2: off the picture, inside the opening


def r_kf12(f):
    """line 15: her flatmate's voice leaves the phone as rings and becomes text above her shoulder"""
    import r3sets as RS
    her_block([('A', 'pair')])
    rain_near(f)
    hp = (RS.XA - 1.05 - 0.16, RS.IN_Y + 0.62, RS.F_HER + 1.50)
    tp = (RS.XA - 0.75, RS.FACE - 0.06, RS.F_HER + 2.30)   # R3-T2: the whole block inside the opening
    otext('f_voice', 'Running\nlate.', tp[0], tp[2], f, px=70)
    S.sound_rings('f_rings', hp, (tp[0] + 0.1, tp[1], tp[2] - 0.35), n=3, r0=0.07, dr=0.06)


def r_kf13(f):
    """line 16: the lease's pages lift off his laptop, out of the opening past the window head; the summary waits in the
    opening"""
    import r3sets as RS
    her_block([('B', None)])
    rain_near(f)
    from kfw import Geo, lin
    g = Geo()
    xc = RS.XB + 0.55
    for k in range(11):
        t = k / 10.0
        # R3: the fan rises from the laptop's left edge almost straight up past his shoulder to end beside the summary
        # (never across his face or the summary's glyphs)
        c = np.array((xc - 0.15 - 0.20 * t, RS.IN_Y + 0.95 - 1.55 * t, RS.F_HER + 0.95 + 2.35 * t ** 1.15))
        a = (k - 5) * 0.16 + 0.12 * math.sin(k * 1.9)
        rr = np.array((math.cos(a), 0.15 * math.sin(k), math.sin(a))); uu = np.array((-math.sin(a), -0.35, math.cos(a)))
        uu = uu / np.linalg.norm(uu)
        g.face([c - rr * 0.105 - uu * 0.148, c + rr * 0.105 - uu * 0.148, c + rr * 0.105 + uu * 0.148, c - rr * 0.105 + uu * 0.148], lin('#F2ECDE'), lit=False)
        for ln in range(5):
            o = c + uu * (0.09 - ln * 0.04) - np.array((0, 0.002, 0))
            g.face([o - rr * 0.07, o + rr * 0.07, o + rr * 0.07 + uu * 0.008, o - rr * 0.07 + uu * 0.008], lin('#A8A096'), lit=False)
    K.to_mesh('f_pages', g, haze=False)
    otext('f_summary', "12-month lease,\n60 days' notice", RS.XB - 0.75, RS.F_HER + 2.16, f, px=65)   # R3: inside title-safe, left of the fan


def r_kf14(f):
    """line 17: his grandfather holds the postcard to the light; the Spanish lifts off the card, the English forms above"""
    import r3sets as RS
    her_block([('B', None)])
    rain_near(f)
    ax = RS.XB - 1.25
    otext('f_en', 'I arrive\non Tuesday.', RS.XB - 0.60, RS.F_HER + 2.30, f, px=70)   # R3-T2: inside the opening
    otext('f_es', 'Llegó el martes.', ax - 0.10, RS.F_HER + 1.62, f, px=34, y=RS.IN_Y + 0.62, font='hand', col='#F3E6C8', must=False)


def r_kf34(f):
    """line 38: one floor below her, the family at dinner; the son's phone answers the question they asked it"""
    import r3sets as RS
    her_block([('F', None)])
    rain_near(f)
    otext('f_bus', 'Bus 12\nat 7:40.', RS.XA - 0.55, RS.F_FAM + 2.42, f, px=70)   # R3-T2: inside the opening


def r_kf35(f):
    """line 39: her, closer: one word typed on her phone, 'river'"""
    import r3sets as RS
    her_block([('A', 'end')])
    otext('f_word', 'river', RS.XA - 0.55, RS.F_HER + 2.15, f, px=80)    # R3: over the dark curtain, clear of the picture


FN.update({1: r_kf01, 11: r_kf11, 12: r_kf12, 13: r_kf13, 14: r_kf14, 34: r_kf34, 35: r_kf35})


def r_kf05(f):
    """line 5 (R3-S9, Revision 8.4): May 2024's month is one small cumulus of the hero's design, standing where the hero
    cloud will stand (over the city's centre), its volume 1/330 of the hero's (both measured on their meshes; the
    numbers print as VOLUME and go into keyframes.md R3); over the line it swells into the hero cloud"""
    import hero3
    F.film_2024()
    F.hide('f_film')
    bpy.data.objects['ferry'].location = (900.0, -1500.0, 0.0)
    for n in ('deck_under', 'deck_top', 'deck_face', 'deck_bayface', 'deck_break'):
        bpy.data.objects[n].hide_render = True
    h = hero3.load('hero_tmp')
    vh = mesh_volume(h)
    bpy.data.objects.remove(h)
    t = R.cloud_at('m_test', 0.0, 0.0, G.BASE, 820.0, layout='bank')
    vt = mesh_volume(t)
    bpy.data.objects.remove(t)
    W = 820.0 * (vh / 330.0 / vt) ** (1.0 / 3.0)
    ob = R.cloud_at('m2024', -1150.0, -100.0, G.BASE, W, layout='bank', angle=28.0)
    v = mesh_volume(ob)
    STATE_05['vol'] = v
    print('VOLUME hero %.3f km3, 2024 cell W %.0f m %.4f km3, ratio %.0f' % (vh / 1e9, W, v / 1e9, vh / v), flush=True)


STATE_05 = {}


def mesh_volume(ob):
    import bmesh
    bm = bmesh.new(); bm.from_mesh(ob.data)
    v = bm.calc_volume(signed=False); bm.free()
    print('VOLUME %s %.4f km3' % (ob.name, v / 1e9), flush=True)
    return v


FN.update({5: r_kf05})


# ------------------------------------------------------------------ the 2017 team as the bible's people (R3-P2)
TEAM_KEY = {'A': 'res2', 'B': 'res1', 'Cc': 'res3'}
import bpeople3 as _bp2  # noqa: E402
# R3-P5: the paper at chest height (3.55-3.75 lifted it over his face, read as 'paper on his head'); the chin hand at
# the chin (4.10 was on the crown: a facepalm)
SIT_PAPER = dict(_bp2.POSES['sit_tablet'], prop='paper', head=(-6, -22, 0), hands=((-0.30, -1.10, 3.00), (0.32, -1.18, 3.12)))
SIT_CHIN = dict(_bp2.POSES['sit_tablet'], prop=None, head=(0, -14, 0), hands=((-0.30, -0.95, 2.75), (0.08, -0.62, 3.50)))
SIT_REST = dict(_bp2.POSES['sit_tablet'], prop=None, head=(0, 6, 0))


def team3(specs):
    """specs: (who, (ox, oy), layout yaw (rad, faces +x at 0), pose, expr, hand target or None).
    The bible's figure faces -y at yaw 0, so its yaw is the layout's + 90 deg."""
    for (who, oxy, yaw, pose, expr, hand) in specs:
        P = pose
        if isinstance(pose, str) and pose in ('sit_paper', 'sit_chin', 'sit_rest'):
            P = dict(sit_paper=SIT_PAPER, sit_chin=SIT_CHIN, sit_rest=SIT_REST)[pose]
        R.person(TEAM_KEY[who], P, expr, S.oxyz(oxy[0], oxy[1], 0), math.degrees(yaw) + 90.0, tag='team_' + who,
                 hand=hand, side=1)


def office_team(fid):
    F.hide('team_read', 'team_draw', 'team_born')
    ob = bpy.data.objects.get('f_team')
    if ob:
        bpy.data.objects.remove(ob)
    pi = math.pi
    if fid in (23, 24):
        team3([('A', (6.5, 1.2), pi, 'sit_paper', 'focused', None),
               ('Cc', (3.3, 5.75), -pi / 2, 'sit_chin', 'neutral', None),
               ('B', (0.75, 3.6), pi, 'stand', 'neutral', None)])
    elif fid == 25:
        team3([('B', (0.6, BSTATE['b25'] + 0.45), pi * 1.03, 'point', 'focused', BSTATE['t25']),
               ('A', (4.1, 5.55), -pi / 2 - 0.3, 'sit_paper', 'focused', None),
               ('Cc', (2.5, 5.75), -pi / 2, 'sit_chin', 'neutral', None)])
    elif fid == 26:
        team3([('B', (0.6, BSTATE['b26'] + 0.45), pi * 1.03, 'point', 'focused', BSTATE['t26']),
               ('A', (1.7, 5.0), pi * 1.15, 'stand', 'curious', None),
               ('Cc', (3.0, 4.0), pi * 0.98, 'typing', 'neutral', None)])
    elif fid == 27:
        team3([('B', (0.62, 3.35), pi * 0.98, 'point', 'focused', F.board_point(2.86, 1.82, 0.07)),
               ('A', (1.45, 4.5), pi * 1.12, 'stand', 'curious', None),
               ('Cc', (3.0, 4.2), pi * 0.98, 'typing', 'neutral', None)])
    elif fid == 28:
        team3([('B', (0.62, 4.55), pi * 1.06, 'point', 'focused', F.ARC_END['p']),
               ('A', (2.1, 5.2), pi * 1.15, 'stand', 'curious', None)])
    elif fid == 29:
        team3([('B', (0.95, 2.4), pi * 0.95, 'stand', 'surprised', None),
               ('A', (1.6, 3.9), pi * 1.1, 'stand', 'smile', None),
               ('Cc', (2.9, 3.2), pi * 0.98, 'sit_rest', 'smile', None)])


BSTATE = {}


def _wrap_board(fid, fn):
    """run round 2's board frame, keeping where B's marker goes (the board text spans it computed)"""
    def g(f):
        orig_reach = None
        import people as Pp
        rec = {}

        def reach(who, pos, yaw, tgt, side='r'):
            rec['tgt'] = tgt; rec['pos'] = pos
            return 'rest'
        orig = Pp.reach
        Pp.reach = reach
        try:
            fn(f)
        finally:
            Pp.reach = orig
        if 'tgt' in rec:
            BSTATE['t%d' % fid] = rec['tgt']
            BSTATE['b%d' % fid] = rec['pos'][1] - S.oxyz(0, 0, 0)[1] - 0.45
    return g


for _i in (25, 26):
    FN[_i] = _wrap_board(_i, getattr(F, 'kf%02d' % _i))


def r_kf24(f):
    """line 28 (R3-S4): from 4 m outside the open east window, he reads the paper at his desk; its title lifts off his page
    into the opening at a readable size"""
    F.no_deck()
    p = S.oxyz(6.5, -0.06, 2.05)
    S.txt('f_title', 'Attention Is\nAll You Need', em_for(p, f['cam'], f['lens'], 70.0), p, (1, 0, 0), (0, 0, 1), font='times',
          col='#FCF3E0', must=True, lsp=0.95)


FN[24] = r_kf24
