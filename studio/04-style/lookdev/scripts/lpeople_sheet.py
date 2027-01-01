"""People test sheet panels (1920x1080, Cycles, 16 spp, no denoiser; pre-lit by each scene's motivated sources).
python3.13 lpeople_sheet.py --scene NAME [--pct 50]
Scenes: lineup (the cast, model-sheet light), faces (heads at 160-200 px), typing (her at her window: the screen and the
desk lamp), size (the same set from outside: her at 35-45 % of frame height), phone (the neighbour on her balcony at
dusk), reading (the grandfather lifts a page into the floor lamp's light), board (the 2017 team at the whiteboard),
dish (the family at the kitchen table under the pendant)."""
import os
import sys
import math
import time
import json
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import bpy  # noqa: E402
import lscene as S  # noqa: E402
import lshade as SH  # noqa: E402
import lsdf as SD  # noqa: E402
import lbody as LB  # noqa: E402
import lcast as LC  # noqa: E402
import lprops as PR  # noqa: E402
import lset as ST  # noqa: E402

scene = sys.argv[sys.argv.index('--scene') + 1]
pct = int(sys.argv[sys.argv.index('--pct') + 1]) if '--pct' in sys.argv else 100
sc = S.scene('people_' + scene, spp=16, pct=pct)
T0 = time.time()
INFO = {}


def place(ch, pose, origin=(0, 0, 0), yaw=0.0, tag=None):
    parts, sk = LB.build(ch, pose)
    R = SD.rot((0, 0, 1), yaw); o = np.asarray(origin, float)
    for (n, V, T, a, k) in parts:
        SH.add_part('%s_%s' % (tag or ch['name'], n), V @ R.T + o, T, a, k,
                    cell=0.003 if (n.startswith('head') or n.startswith('hand')) else 0.006)
    # world anchors for measuring
    sk['world'] = lambda p: np.asarray(p) @ R.T + o
    return sk


def frac_height(cam, pts):
    """fraction of frame height spanned by world points"""
    ys = [cam.px(np.asarray(p))[1] for p in pts]
    return (max(ys) - min(ys)) / 1080.0, min(ys), max(ys)


def room_box(c, w, d, h, wall='#C9A98E', floor='#6E5244', back_only=False):
    c = np.asarray(c, float)
    PR.wall('room_back', c + (0, -d / 2, h / 2), (1, 0, 0), w, h, wall)
    if not back_only:
        PR.wall('room_left', c + (-w / 2, 0, h / 2), (0, -1, 0), d, h, wall)
        PR.wall('room_right', c + (w / 2, 0, h / 2), (0, 1, 0), d, h, wall)
    PR.quad('room_floor', c + (0, 0, 0.0), (1, 0, 0), (0, 1, 0), w, d, floor, nu=30, nv=30)


def facade_with_window(y_in, x0, x1, z0, z1, win, col='#D7CDB9', thick=0.28, reveal_col='#C2B6A2'):
    """a stone wall (outer face at y_in + thick) with one window opening win=(xa, xb, za, zb); soft reveal edges"""
    xa, xb, za, zb = win

    def f(X, Y, Z):
        slab = SD.rbox(X, Y, Z, ((x0 + x1) / 2, y_in + thick / 2, (z0 + z1) / 2), ((x1 - x0) / 2, thick / 2, (z1 - z0) / 2), 0.01)
        hole = SD.rbox(X, Y, Z, ((xa + xb) / 2, y_in + thick / 2, (za + zb) / 2), ((xb - xa) / 2, thick, (zb - za) / 2), 0.02)
        d = SD.smax(slab, -hole, 0.015)
        # a sill proud of the wall, a lintel band
        d = SD.smin(d, SD.rbox(X, Y, Z, ((xa + xb) / 2, y_in + thick + 0.03, za - 0.04), ((xb - xa) / 2 + 0.08, 0.06, 0.035), 0.012), 0.005)
        d = SD.smin(d, SD.rbox(X, Y, Z, ((x0 + x1) / 2, y_in + thick + 0.015, zb + 0.30), ((x1 - x0) / 2, 0.035, 0.06), 0.015), 0.005)
        return d
    PR.sdf_part('facade', f, (x0 - 0.05, y_in - 0.05, z0 - 0.05), (x1 + 0.05, y_in + thick + 0.15, z1 + 0.05), 0.012, col, cell=0.03)
    # window frame (casement open inward against the reveal) as thin rounded bars
    def fr(X, Y, Z):
        yb = y_in + 0.06
        d = SD.rbox(X, Y, Z, (xa + 0.03, yb, (za + zb) / 2), (0.03, 0.03, (zb - za) / 2), 0.008)
        d = np.minimum(d, SD.rbox(X, Y, Z, (xb - 0.03, yb, (za + zb) / 2), (0.03, 0.03, (zb - za) / 2), 0.008))
        d = np.minimum(d, SD.rbox(X, Y, Z, ((xa + xb) / 2, yb, zb - 0.03), ((xb - xa) / 2, 0.03, 0.03), 0.008))
        return d
    PR.sdf_part('frame', fr, (xa - 0.02, y_in, za - 0.02), (xb + 0.02, y_in + 0.12, zb + 0.02), 0.006, '#E9E2D4', cell=0.02)


def finish(name, cam, lamps, amb, rim=None, sheen=None, haze=0, extra=None):
    t0 = time.time()
    SH.light(lamps, cam.pos, amb=amb, rim=rim, sheen=sheen, haze=haze)
    INFO['light_s'] = round(time.time() - t0, 1)
    INFO['build_s'] = round(t0 - T0, 1)
    out = os.path.join(S.RENDERS, 'people_%s.png' % name)
    INFO['render_s'] = round(S.render(out, label='people_' + name, times=True), 1)
    INFO.update(extra or {})
    jp = os.path.join(S.RENDERS, 'people_info.json')
    d = json.load(open(jp)) if os.path.exists(jp) else {}
    d[name] = INFO
    json.dump(d, open(jp, 'w'), indent=1)
    print('INFO', name, INFO, flush=True)


DUSK_AMB = ('#6E6488', 0.50)

# --------------------------------------------------------------------------------------------- typing / size
if scene in ('typing', 'size'):
    S.D.world_gradient([(-5, '#C39FA8'), (0, '#E7B494'), (8, '#C39FA8'), (25, '#8F83AA'), (70, '#3B3A66')], az=(282.0, 3.0, '#F6C690', 0.85))
    PR.chair('chair', (0.0, -0.50, 0.0), 0.0)
    PR.table('desk', (0.0, 0.32, 0.0), 1.10, 0.62, 0.74, col='#7A5240')
    hinge, Rl = PR.laptop('laptop', (0.0, 0.36, 0.742), 0.0, open_deg=108)
    pose = dict(P=(0.0, -0.36, 0.585), spine=(9, 0, 0), head=(13, 0, 0),
                wrist={'R': (0.105, 0.115, 0.775), 'L': (-0.105, 0.115, 0.775)},
                hand={'R': ((0.06, 1.0, -0.22), (0.0, 0.0, 1.0)), 'L': ((-0.06, 1.0, -0.22), (0.0, 0.0, 1.0))},
                grip={'R': 'type', 'L': 'type'},
                elbow={'R': (0.7, -1.0, -0.6), 'L': (-0.7, -1.0, -0.6)},
                ankle={'R': (0.12, 0.02, 0.075), 'L': (-0.12, -0.04, 0.075)},
                knee={'R': (0.1, 1.0, 0.3), 'L': (-0.1, 1.0, 0.3)},
                expr=dict(smile=0.35, lid=0.36, gaze=(0, -10), brow=0.15), catch=(0.0, 0.8, 0.2))
    sk = place(LC.HER, pose)
    # the room: back wall, a shelf line, a picture; the facade with her window in front of the desk
    room_box((0.0, -0.4, 0.0), 3.6, 2.4, 2.9, wall='#B89A86', floor='#5E463C')
    facade_with_window(0.80, -2.6, 2.6, 0.0, 3.4, (-0.70, 0.70, 0.80, 2.45))
    PR.floor_lamp('lamp', (-0.95, -0.6, 0.0), (-0.95, -0.6, 1.55))
    scr = hinge + Rl @ np.array([0.0, -0.02, 0.11])
    lamps = [dict(pos=tuple(scr), col='#CFDCF4', power=0.50, radius=0.12, wrap=0.55, near=0.18),
             dict(pos=(-0.95, -0.6, 1.55), col='#FFD8A4', power=1.7, radius=0.12, wrap=0.45),
             dict(kind='dir', dir=(-0.6, 0.75, 0.25), col='#B9AED8', power=0.35, wrap=0.6, shadow=True)]   # dusk sky through the window
    if scene == 'typing':
        cam = S.look_cam((0.50, 2.05, 1.42), (0.0, -0.30, 1.06), 45)
    else:
        # the layout's re-staging (review-keyframes-v4 section 5): a 40 mm lens 4.0 m from her, outside the window
        cam = S.look_cam((0.70, 3.62, 1.45), (0.0, -0.30, 1.07), 40)
    top = sk['head_pivot'] + np.array([0, 0, 0.36 * 1.12])
    f, y0, y1 = frac_height(cam, [top, (0.0, 0.10, 0.74)])
    hf, _, _ = frac_height(cam, [top, sk['head_pivot'] + np.array([0, 0.0, -0.02])])
    finish(scene, cam, lamps, ('#5E5274', 0.30), rim=dict(dir=(-0.8, -0.5, 0.4), col='#FFC79A', k=0.45),
           sheen=dict(dir=(-0.6, -0.4, 0.7), col='#FFE2C0', k=0.22),
           extra=dict(her_frac_head_to_desk=round(f, 3), face_px=round(hf * 1080, 1), cam=list(map(float, cam.pos)), lens=40))

# --------------------------------------------------------------------------------------------- lineup
elif scene == 'lineup':
    S.D.world_color('#5C5672')
    # v2: her first on the left of frame (the camera looks down -y, so frame-left is +x), tighter spacing, closer lens
    xs = np.linspace(2.95, -2.95, len(LC.CAST))
    for i, ch in enumerate(LC.CAST):
        yaw = 18.0 * (1 if i % 2 else -1)
        e = dict(smile=0.45 + 0.2 * (i % 3 == 0), lid=0.3, gaze=(0, -2), brow=0.15 * (i % 2))
        pose = dict(head=(3, -yaw * 0.5, 0), expr=e)
        place(ch, pose, origin=(xs[i], 0.0, 0.0), yaw=yaw, tag='c%d' % i)
    PR.quad('floor', (0, 2.0, 0), (1, 0, 0), (0, 1, 0), 14.0, 12.0, '#4A4458', nu=60, nv=40)
    cam = S.look_cam((0.0, 7.7, 1.05), (0.0, 0.0, 0.90), 42)
    lamps = [dict(pos=(-3.0, 5.0, 4.0), col='#FFE2C4', power=26.0, radius=0.6, wrap=0.45),
             dict(pos=(4.0, 4.0, 1.5), col='#B8C4F0', power=6.0, radius=0.8, wrap=0.5, shadow=False)]
    finish(scene, cam, lamps, ('#6A5E7E', 0.55), rim=dict(dir=(1, -0.6, 0.4), col='#FFC79A', k=0.5),
           sheen=dict(dir=(-0.6, 0.8, 0.7), col='#FFE6CC', k=0.25))

# --------------------------------------------------------------------------------------------- faces
elif scene == 'faces':
    import lhead as LHd
    S.D.world_color('#5C5672')
    exprs = [dict(smile=0.6, lid=0.3), dict(smile=0.0, open=0.5, lid=0.28, brow=0.3), dict(smile=0.4, lid=0.42, brow=-0.1),
             dict(smile=0.7, lid=0.3), dict(smile=0.3, lid=0.3, brow=0.2), dict(smile=0.8, lid=0.25, brow=0.4),
             dict(smile=0.2, lid=0.36, brow=0.0, gaze=(10, -4)), dict(smile=0.0, open=0.35, lid=0.3), dict(smile=0.5, lid=0.32)]
    for i, ch in enumerate(LC.CAST):
        col, row = i % 5, i // 5
        o = np.array([(2 - col) * 0.36 - 0.18 * row, 0.0, -row * 0.44])
        for (n, V, T, a, k) in LHd.head_parts(ch['head'], exprs[i], catch_dir=(-0.4, 0.3, 0.6)):
            SH.add_part('f%d_%s' % (i, n), V + o, T, a, k, cell=0.003)
    cam = S.look_cam((0.0, 3.05, -0.20), (0.0, 0.0, -0.22), 50)
    lamps = [dict(pos=(-1.2, 2.2, 1.4), col='#FFE2C4', power=7.0, radius=0.4, wrap=0.45),
             dict(pos=(1.8, 1.4, 0.0), col='#B8C4F0', power=1.8, radius=0.6, wrap=0.5, shadow=False)]
    finish(scene, cam, lamps, ('#6A5E7E', 0.55), rim=dict(dir=(1, -0.6, 0.4), col='#FFC79A', k=0.5),
           sheen=dict(dir=(-0.6, 0.8, 0.7), col='#FFE6CC', k=0.25))

# --------------------------------------------------------------------------------------------- phone (balcony at dusk)
elif scene == 'phone':
    S.D.world_gradient([(-5, '#C39FA8'), (0, '#E7B494'), (8, '#C39FA8'), (25, '#8F83AA'), (70, '#3B3A66')], az=(282.0, 3.0, '#F6C690', 0.85))
    # she stands at her balcony rail, phone at her right ear, left hand on the rail; the camera across the street
    R = SD.rot((0, 0, 1), -35)
    ph_c = None
    pose = dict(P=(0.0, 0.0, 0.83), spine=(-2, 2, 0), head=(-4, -12, 6),
                wrist={'R': (0.175, -0.035, 1.30), 'L': (-0.14, 0.33, 1.02)},
                hand={'R': ((-0.22, -0.05, 1.0), (0.95, 0.1, 0.1)), 'L': ((0.0, 1.0, -0.1), (0.0, 0.1, 1.0))},
                grip={'R': 'phone', 'L': 'rest'},
                elbow={'R': (1.0, 0.2, -0.6), 'L': (-0.8, -0.5, -0.4)},
                expr=dict(smile=0.35, open=0.4, lid=0.28, brow=0.35, gaze=(-18, 4)), catch=(-0.6, 0.6, 0.4))
    sk = place(LC.NEIGHBOUR, pose)
    o, Rh = sk['hand']['R']
    PR.phone('phone', o + Rh @ np.array([-0.004, 0.080, -0.024]), PR.frame_from(Rh @ np.array([0, 1.0, 0]), -Rh[:, 2] * 1.0), screen=True)
    # balcony: slab, rail with balusters; the room behind: a lit doorway
    PR.sdf_part('balcony', lambda X, Y, Z: SD.rbox(X, Y, Z, (0, 0.25, -0.07), (0.9, 0.55, 0.07), 0.02), (-1, -0.4, -0.2), (1, 0.85, 0.05), 0.01, '#B9A8A2', cell=0.03)

    def rail(X, Y, Z):
        d = SD.capsule(X, Y, Z, (-0.85, 0.72, 1.0), (0.85, 0.72, 1.0), 0.022)
        for i in range(13):
            x = -0.80 + i * (1.60 / 12)
            d = np.minimum(d, SD.capsule(X, Y, Z, (x, 0.72, 0.0), (x, 0.72, 1.0), 0.010))
        return d
    PR.sdf_part('rail', rail, (-0.95, 0.65, -0.02), (0.95, 0.8, 1.05), 0.005, '#3A3244', cell=0.02)
    facade_with_window(-0.55, -2.4, 2.4, -0.2, 3.2, (-0.65, 0.65, 0.0, 2.35), col='#C8B0AA')
    PR.wall('room_back', (0.0, -2.2, 1.4), (1, 0, 0), 2.4, 2.8, '#C29A80')
    PR.floor_lamp('lamp', (0.55, -1.6, 0.0), (0.55, -1.6, 1.5))
    lamps = [dict(kind='dir', dir=(-0.75, 0.45, 0.30), col='#FFC8A0', power=0.9, wrap=0.4),           # the afterglow, low from the west
             dict(kind='dir', dir=(0.1, 0.6, 0.8), col='#A8A2D8', power=0.45, wrap=0.6, shadow=False),  # the dusk sky
             dict(pos=(0.55, -1.6, 1.5), col='#FFD49A', power=1.1, radius=0.12, wrap=0.4)]             # the room's lamp behind her (v2: 2.4 was tuned while the bulb blocked it)
    cam = S.look_cam((1.6, 3.6, 1.55), (0.0, 0.0, 1.30), 50)
    finish(scene, cam, lamps, ('#6E6488', 0.40), rim=dict(dir=(-0.4, -0.9, 0.3), col='#FFCC94', k=0.7),
           sheen=dict(dir=(-0.75, 0.45, 0.3), col='#FFE2C0', k=0.25))

# --------------------------------------------------------------------------------------------- reading (page lifted into lamp light)
elif scene == 'reading':
    S.D.world_color('#2E2A3C')
    PR.armchair('armchair', (0.0, -0.05, 0.0), 0.0)
    page_c = np.array([0.10, 0.38, 1.10])
    pose = dict(P=(0.0, -0.06, 0.53), spine=(-4, 0, 0), head=(16, 6, 0),
                wrist={'R': (0.19, 0.30, 0.84), 'L': (-0.07, 0.31, 0.83)},
                hand={'R': ((-0.35, 0.35, 0.85), (0.4, 0.85, 0.2)), 'L': ((0.35, 0.35, 0.85), (-0.4, 0.85, 0.2))},
                grip={'R': 'pinch', 'L': 'pinch'},
                elbow={'R': (0.8, -0.3, -0.8), 'L': (-0.8, -0.3, -0.8)},
                ankle={'R': (0.14, 0.36, 0.075), 'L': (-0.12, 0.30, 0.075)},
                knee={'R': (0.1, 1.0, 0.2), 'L': (-0.1, 1.0, 0.2)},
                expr=dict(smile=0.45, lid=0.42, brow=0.25, gaze=(4, -14)), catch=(0.6, 0.5, 0.5))
    sk = place(LC.GRANDFATHER, pose)
    oR, RhR = sk['hand']['R']; oL, RhL = sk['hand']['L']
    pc = (oR + RhR @ np.array([-0.01, 0.09, 0.01]) + oL + RhL @ np.array([0.01, 0.09, 0.01])) / 2 + np.array([0.0, 0.0, 0.05])
    u = (oR - oL); u[2] = 0; u /= np.linalg.norm(u)
    face = sk['head_pivot'] + np.array([0, 0.1, 0.1])
    nrm = face - pc; nrm /= np.linalg.norm(nrm)
    v = np.cross(nrm, u); v /= np.linalg.norm(v)
    if v[2] < 0:
        v = -v
    # v2: the page held into the lamp glows with the light coming through it (seen from the lens it is back-lit);
    # an emissive warm paper value, not a grey card
    PR.quad('page', pc + nrm * 0.004, u, v, 0.21, 0.297, SH.lin3('#F2D8B4') * 0.95, kind='glow', nu=24, nv=24, bend=-0.01)
    PR.floor_lamp('lamp', (-0.62, -0.30, 0.0), (-0.52, -0.12, 1.50))
    room_box((0.0, 0.2, 0.0), 3.4, 2.6, 2.8, wall='#6E5A62', floor='#3E3238', back_only=False)
    lamps = [dict(pos=(-0.52, -0.12, 1.50), col='#FFD6A0', power=1.6, radius=0.10, wrap=0.40, near=0.2),
             dict(kind='dir', dir=(-0.8, 0.5, 0.4), col='#7A84C0', power=0.12, wrap=0.6, shadow=False)]
    cam = S.look_cam((1.20, 1.80, 1.42), (0.03, 0.12, 1.08), 40)
    finish(scene, cam, lamps, ('#3E3650', 0.30), rim=dict(dir=(0.8, 0.3, 0.5), col='#FFC890', k=0.45),
           sheen=dict(dir=(0.6, 0.6, 0.6), col='#FFE2C0', k=0.3))

# --------------------------------------------------------------------------------------------- board (the 2017 team)
elif scene == 'board':
    S.D.world_color('#2A2638')
    bc = np.array([0.0, -1.0, 1.45])
    PR.sdf_part('board_frame', lambda X, Y, Z: SD.rbox(X, Y, Z, bc + (0, -0.03, 0), (1.05, 0.02, 0.62), 0.01), bc - (1.1, 0.1, 0.7), bc + (1.1, 0.05, 0.7), 0.006, '#B8B4AC', cell=0.03)
    tex = PR.board_texture([('She poured coffee into her {cup}', None, 250)], 'board_next_word_v2.png')
    wu, wv = PR.board_texture.word_uv
    word = bc + np.array([(0.5 - wu) * 2.0, -0.01, (0.5 - wv) * 1.125])     # the word's place on the board (front view)
    PR.quad('board', bc + (0, -0.005, 0), (1, 0, 0), (0, 0, 1), 2.0, 1.125, '#FFFFFF', image=tex, nu=40, nv=24, face=bc + (0, 3.0, 0))
    # her, writing: at the board's left half, writing with her right hand, half turned to the room (and the lens)
    pose = dict(P=(float(word[0]) + 0.36, -0.55, 0.84), yaw=150.0, spine=(3, 4, -14), head=(-8, -38, 0),
                wrist={'R': tuple(word + np.array([0.10, 0.10, -0.08]))}, hand={'R': ((-0.4, -0.6, 0.6), (0.2, 0.9, 0.3))},
                grip={'R': 'marker', 'L': 'relaxed'},
                elbow={'R': (-0.2, 0.7, -0.8)},
                expr=dict(smile=0.5, open=0.3, lid=0.3, brow=0.3, gaze=(-10, 0)), catch=(-0.6, 0.6, 0.4))
    sk = place(LC.TEAM_W, pose, tag='tw')
    o, Rh = sk['hand']['R']
    PR.marker('marker', o + Rh @ np.array([-0.018, 0.092, -0.028]), Rh @ np.array([0.25, -0.55, 0.8]))
    # the two colleagues at the table on the right, looking at the board
    PR.table('table', (1.25, 0.45, 0.0), 1.0, 0.75, 0.74, col='#6E5240')
    PR.chair('chair', (1.55, 0.95, 0.0), 150.0)
    p1 = dict(P=(1.50, 0.86, 0.58), yaw=150.0, spine=(6, 0, 0), head=(-4, -6, 0),
              wrist={'R': (1.22, 0.55, 0.79), 'L': (1.50, 0.45, 0.79)},
              hand={'R': ((-0.6, -0.8, -0.15), (0, 0, 1.0)), 'L': ((-0.4, -0.9, -0.15), (0, 0, 1.0))},
              grip={'R': 'rest', 'L': 'rest'}, elbow={'R': (-0.8, 0.6, -0.5), 'L': (0.8, -0.3, -0.5)},
              ankle={'R': (1.30, 0.55, 0.075), 'L': (1.55, 0.50, 0.075)}, knee={'R': (-0.5, -1.0, 0.3), 'L': (-0.5, -1.0, 0.3)},
              expr=dict(smile=0.3, lid=0.34, brow=0.35, gaze=(-8, 4)))
    place(LC.TEAM_M1, p1, tag='tm1')
    p2 = dict(P=(0.80, 0.70, 0.88), yaw=165.0, spine=(-3, -4, 0), head=(-6, -10, 0),
              wrist={'R': (0.66, 0.50, 1.10), 'L': (0.96, 0.52, 1.12)},
              hand={'R': ((0.8, -0.2, 0.3), (0, -0.6, 0.8)), 'L': ((-0.8, -0.2, 0.3), (0, -0.6, 0.8))},
              grip={'R': 'rest', 'L': 'rest'}, elbow={'R': (-0.6, 0.4, -0.8), 'L': (0.6, 0.4, -0.8)},
              expr=dict(smile=0.55, lid=0.3, brow=0.2, gaze=(-4, 6)))
    place(LC.TEAM_M2, p2, tag='tm2')
    room_box((0.0, -0.03, 0.0), 4.4, 2.06, 2.9, wall='#7A6660', floor='#4A3A36', back_only=True)
    PR.pendant('lamp', (0.9, 0.2, 2.15))
    # two picture lamps over the board (concept KF26's pools of light on the board) instead of one hot pendant spot
    for i_, xl in enumerate((0.55, -0.45)):
        ST.desk_lamp('blamp%d' % i_, (xl, -0.86, 2.22), (xl, -0.80, 2.10))
    lamps = [dict(pos=(0.9, 0.2, 2.05), col='#FFD49A', power=1.1, radius=0.22, wrap=0.45),
             dict(pos=(0.55, -0.80, 2.07), col='#FFD49A', power=0.35, radius=0.06, wrap=0.4),
             dict(pos=(-0.45, -0.80, 2.07), col='#FFD49A', power=0.35, radius=0.06, wrap=0.4),
             dict(pos=(0.0, -0.85, 1.45), col='#F4F0E6', power=0.35, radius=0.6, wrap=0.6, shadow=False),   # the board's bounce
             dict(kind='dir', dir=(0.8, 0.4, 0.4), col='#7A84C0', power=0.10, wrap=0.6, shadow=False)]
    cam = S.look_cam((-1.45, 2.75, 1.95), (0.35, -0.40, 1.32), 32)
    finish(scene, cam, lamps, ('#4A4060', 0.34), rim=dict(dir=(-0.2, -1.0, 0.4), col='#FFE8CC', k=0.4),
           sheen=dict(dir=(-0.2, 0.0, 1.0), col='#FFE2C0', k=0.3))

# --------------------------------------------------------------------------------------------- dish (the family)
elif scene == 'dish':
    S.D.world_color('#2E2A3C')
    PR.table('table', (0.0, 0.0, 0.0), 1.3, 0.85, 0.74, col='#8A6248')
    PR.pendant('lamp', (0.0, 0.0, 1.55))
    # father (left of frame) passes the dish to mother (right); the boy at the far end with his phone, facing us
    dish_c = np.array([0.0, 0.10, 0.935])
    pf = dict(P=(0.64, 0.05, 0.60), yaw=90.0, spine=(14, 0, 0), head=(8, -14, 0),
              wrist={'R': (0.15, 0.00, 0.915), 'L': (0.15, 0.20, 0.915)},
              hand={'R': ((-1.0, 0.25, 0.05), (0, 0, -1.0)), 'L': ((-1.0, -0.25, 0.05), (0, 0, -1.0))},
              grip={'R': 'flat', 'L': 'flat'}, elbow={'R': (0.0, -0.8, -1.0), 'L': (0.0, 0.8, -1.0)},
              ankle={'R': (0.33, -0.12, 0.075), 'L': (0.33, 0.17, 0.075)}, knee={'R': (-1.0, -0.1, 0.3), 'L': (-1.0, 0.1, 0.3)},
              expr=dict(smile=0.75, lid=0.3, brow=0.35, gaze=(10, -8)))
    place(LC.FATHER, pf, tag='fa')
    pm = dict(P=(-0.64, 0.05, 0.60), yaw=-90.0, spine=(16, 0, 0), head=(4, 18, 0),
              wrist={'R': (-0.15, 0.20, 0.925), 'L': (-0.15, 0.00, 0.925)},
              hand={'R': ((1.0, -0.1, 0.0), (0, -0.4, -0.9)), 'L': ((1.0, 0.1, 0.0), (0, 0.4, -0.9))},
              grip={'R': 'flat', 'L': 'flat'}, elbow={'R': (0.0, 0.8, -1.0), 'L': (0.0, -0.8, -1.0)},
              ankle={'R': (-0.33, 0.17, 0.075), 'L': (-0.33, -0.10, 0.075)}, knee={'R': (1.0, 0.1, 0.3), 'L': (1.0, -0.1, 0.3)},
              expr=dict(smile=0.55, open=0.3, lid=0.3, brow=0.3, gaze=(-14, -2)))
    place(LC.MOTHER, pm, tag='mo')
    PR.dish('dish', dish_c + (0.0, 0, -0.03), r=0.12)
    ps = dict(P=(0.0, -0.72, 0.56), yaw=0.0, spine=(14, 0, 0), head=(24, 0, 0),
              wrist={'R': (0.07, -0.42, 0.88), 'L': (-0.07, -0.42, 0.88)},
              hand={'R': ((-0.1, 0.6, 0.8), (0, -0.8, 0.6)), 'L': ((0.1, 0.6, 0.8), (0, -0.8, 0.6))},
              grip={'R': 'phone', 'L': 'phone'}, elbow={'R': (0.8, -0.5, -0.8), 'L': (-0.8, -0.5, -0.8)},
              ankle={'R': (0.10, -0.45, 0.075), 'L': (-0.10, -0.45, 0.075)}, knee={'R': (0.1, 1.0, 0.3), 'L': (-0.1, 1.0, 0.3)},
              expr=dict(smile=0.3, lid=0.48, brow=0.1, gaze=(0, -30)), catch=(0.0, 0.5, 0.8))
    sks = place(LC.SON, ps, tag='so')
    o, Rh = sks['hand']['R']
    PR.phone('phone', o + Rh @ np.array([0.04, 0.08, 0.025]), PR.frame_from((0, 0.6, 0.8), (0, -0.8, 0.6)))
    for (n, c, yw) in (('ch_f', (0.68, 0.05, 0.0), 90.0), ('ch_m', (-0.68, 0.05, 0.0), -90.0), ('ch_s', (0.0, -0.78, 0.0), 0.0)):
        PR.chair(n, c, yw)
    room_box((0.0, -0.6, 0.0), 3.8, 1.6, 2.7, wall='#A88A78', floor='#4E3E38', back_only=True)
    lamps = [dict(pos=(0.0, 0.0, 1.50), col='#FFD9A4', power=2.6, radius=0.22, wrap=0.45),
             dict(kind='dir', dir=(0.6, 0.6, 0.5), col='#8A90C8', power=0.12, wrap=0.6, shadow=False)]
    cam = S.look_cam((0.45, 2.75, 1.85), (0.0, -0.05, 0.92), 35)
    finish(scene, cam, lamps, ('#4E4462', 0.36), rim=dict(dir=(0.0, -1.0, 0.6), col='#FFDDB0', k=0.4),
           sheen=dict(dir=(0.0, 0.0, 1.0), col='#FFE2C0', k=0.3))

# --------------------------------------------------------------------------------------------- window (the size test, v2)
elif scene == 'window':
    # her at her window at dusk, seen from across the street (concept KF01): 40 mm, 4.0 m from her; the ashlar facade
    # with a deep reveal and louvred shutters folded back; a lived-in room behind (shelf, books, plant, picture, desk
    # lamp); light only from the desk lamp, the laptop, a room light off screen and the dusk sky.
    S.D.world_gradient([(-5, '#C39FA8'), (0, '#E7B494'), (8, '#C39FA8'), (25, '#8F83AA'), (70, '#3B3A66')], az=(282.0, 3.0, '#F6C690', 0.85))
    PR.chair('chair', (0.0, -0.50, 0.0), 0.0)
    PR.table('desk', (0.0, 0.40, 0.0), 1.20, 0.62, 0.74, col='#7A5240')
    hinge, Rl = PR.laptop('laptop', (0.02, 0.36, 0.742), 0.0, open_deg=108)
    pose = dict(P=(0.0, -0.36, 0.585), spine=(9, 0, 0), head=(12, -4, 2),
                wrist={'R': (0.105, 0.115, 0.775), 'L': (-0.085, 0.125, 0.775)},
                hand={'R': ((0.06, 1.0, -0.22), (0.0, 0.0, 1.0)), 'L': ((-0.06, 1.0, -0.22), (0.0, 0.0, 1.0))},
                grip={'R': 'type', 'L': 'type'},
                elbow={'R': (0.7, -1.0, -0.6), 'L': (-0.7, -1.0, -0.6)},
                ankle={'R': (0.12, 0.02, 0.075), 'L': (-0.12, -0.04, 0.075)},
                knee={'R': (0.1, 1.0, 0.3), 'L': (-0.1, 1.0, 0.3)},
                expr=dict(smile=0.45, lid=0.36, gaze=(0, -10), brow=0.2), catch=(0.0, 0.8, 0.2))
    sk = place(LC.HER, pose)
    room_box((0.0, -0.4, 0.0), 3.6, 2.4, 2.9, wall='#C89A7E', floor='#6A4A3E')
    ST.shelf_with_books('shelf', -1.15, 0.55, -1.60, 1.62)
    ST.trailing_plant('plant', (0.40, -1.46, 1.62))
    ST.picture('pic', (1.05, -1.585, 1.45), 0.42, 0.34)
    bulb = ST.desk_lamp('dlamp', (0.46, 0.50, 0.745), (0.40, 0.46, 1.14))   # at her right: frame-left, her key
    y_out = 0.80 + 0.34
    win = (-0.78, 0.78, 0.70, 2.32)
    ST.facade('facade', y_out, -2.4, 2.4, 0.0, 3.6, win)
    ST.casement('casement', 0.86, win[0] + 0.02, win[1] - 0.02, win[2] + 0.02, win[3] - 0.02)
    ST.shutter('shutterL', win[0] - 0.02, y_out, win[2] + 0.02, win[3] - 0.02, 0.64, -1)
    ST.shutter('shutterR', win[1] + 0.02, y_out, win[2] + 0.02, win[3] - 0.02, 0.64, +1)
    # a foreground branch across the top-left corner (KF01): 1.1 m in front of the wall, from off-frame left
    ST.branch('branch', (1.95, y_out + 0.62, 1.82), (0.95, y_out + 0.58, 1.50), n=34, spread=0.15)
    scr = hinge + Rl @ np.array([0.0, -0.02, 0.11])
    lamps = [dict(pos=tuple(bulb), col='#FFCC92', power=0.55, radius=0.05, wrap=0.40, near=0.15),   # v2: now unblocked
             dict(pos=tuple(scr), col='#CFDCF4', power=0.20, radius=0.12, wrap=0.55, near=0.18),
             dict(pos=(0.3, -0.9, 2.6), col='#FFC890', power=1.6, radius=0.35, wrap=0.5),      # the room light, off screen above
             dict(kind='dir', dir=(0.25, 0.55, 0.80), col='#B4A8D8', power=0.45, wrap=0.5, shadow=True),   # the dusk sky
             dict(kind='dir', dir=(-0.85, 0.45, 0.22), col='#FFBE96', power=0.28, wrap=0.3, shadow=True)]  # the afterglow, low west
    cam = S.look_cam((0.55, -0.36 + 4.20, 1.24), (0.0, -0.10, 1.12), 40, off=(60, 0))
    top = sk['head_pivot'] + np.array([0, 0, 0.36 * 1.12])
    f, y0, y1 = frac_height(cam, [top, (0.0, 0.10, win[2])])
    hf, _, _ = frac_height(cam, [top, sk['head_pivot'] + np.array([0, 0.0, -0.02])])
    dist = float(np.linalg.norm(np.asarray(cam.pos) - sk['head_pivot']))
    finish(scene, cam, lamps, ('#6A5C80', 0.26), rim=dict(dir=(-0.8, -0.5, 0.4), col='#FFC79A', k=0.40),
           sheen=dict(dir=(-0.6, -0.4, 0.7), col='#FFE2C0', k=0.22),
           extra=dict(her_frac_head_to_sill=round(f, 3), face_px=round(hf * 1080, 1), cam=list(map(float, cam.pos)), lens=40,
                      cam_to_head_m=round(dist, 2)))

if '--blend' in sys.argv:
    S.save_blend(os.path.join(S.LOOK, 'people_%s.blend' % scene))
