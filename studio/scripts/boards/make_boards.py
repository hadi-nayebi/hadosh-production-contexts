"""Builds studio/02-boards/boards.blend (one scene per board) and renders the boards.

Run:  python3.13 make_boards.py [key|lines|all] [--only K01,L03b] [--no-render]
Key frames (§6 K1-K13) render to 02-boards/key/K01.jpg ...; line boards to
02-boards/boards/L01.jpg ... (JPEG, quality 90; shot plan revision 4) Every board's camera is the plan's camera at that time
(campath.py); the world is the plan's geometry (world.py, sets.py).
"""
import math
import os
import sys
import json
import time
import numpy as np
import bpy

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from gpdraw import mix_hex, FW, FH                       # noqa: E402
import world as Wd                                       # noqa: E402
from world import P                                      # noqa: E402
import sets as St                                        # noqa: E402
import campath                                           # noqa: E402
from boardkit import F, render_board, mmss               # noqa: E402
from scenes import *                                     # noqa: E402,F401,F403

OUT = '/home/claude/q4/wt/studio/02-boards'


# ============================================================ key frames
def d_K1(cv, cam, b):
    Wd.sky(cv, cam)
    St.opening_block(cv, cam, rooms=('woman',))
    # the hero line at window scale, just outside the opening (0.45 m line height at 22 m)
    lh = 22.0/48.9
    o = np.array([Wd.XW+0.35, 0.0, 22.62])
    cv.text('hamburger', F['lora'], o, [0, 1, 0], [0, 0, 1], lh, P['cream'], measure='hero line, line 1')
    cv.text('near me?', F['lora'], o-np.array([0, 0, lh]), [0, 1, 0], [0, 0, 1], lh, P['cream'])


def word_pockets(cv, cam, maxd=2500, skip=None):
    """soft brighter pockets in the shaded underside where rising words enter the base"""
    for (x, y, i, j) in Wd.LANES:
        if Wd.hsh(i, j, 60) > 0.9:
            continue
        if skip and skip(x, y):
            continue
        if math.hypot(x-cam.pos[0], y-cam.pos[1]) > maxd:
            continue
        Wd.deck_pocket(cv, cam, x, y, 32.0, 0.8)


def under_hero(x, y):
    """no pocket behind the hero line or its beads (must-read text)"""
    return 1350 < x < 1850 and abs(y) < 160


def d_K2(cv, cam, b, t=8.4):
    Wd.sky(cv, cam)
    Wd.draw_deck(cv, cam, top=1400, cell=120.0)
    word_pockets(cv, cam, skip=under_hero)
    # small cream lines rising into the frame from its bottom edge, everywhere, toward the base
    Wd.draw_rising_words(cv, cam, density=0.9, zmax=592, zmin=480, maxd=4000, maxpx=40)
    bead_row(cv, cam, t)


def d_K3(cv, cam, b):
    t = b['t']
    Wd.sky(cv, cam)
    Wd.ground(cv, cam)
    Wd.draw_city(cv, cam, maxd=6000, windows=False)
    city_lights(cv, cam)
    Wd.draw_far_decks(cv, cam)
    top = deck_top(t)
    Wd.draw_deck(cv, cam, top=top)
    for k in range(3):     # a soft trail of light below the rising top: the motion
        z = top-40-k*45
        if z > 620:
            cv.line([(Wd.FACE+1, y, z) for y in np.arange(-6000, 451, 150)], '#F0CF95', w=3-k*0.7, alpha=0.6-0.15*k, layer=5, depth=900-k)
    cv.notes.append(f'deck top {top:.0f} m (thickness {top-600:.0f} m)')


def wide_wall(cv, cam):
    Wd.sky(cv, cam)
    Wd.ground(cv, cam)
    Wd.draw_city(cv, cam, maxd=6000, windows=False)
    city_lights(cv, cam)
    Wd.draw_far_decks(cv, cam)
    Wd.draw_deck(cv, cam, top=1400)


def rows_at(t):
    """the fill front: one continuous eased rise from 1 row to 10.67 over 0:28.2-0:35.2"""
    return 1.0+9.67*sig((t-28.2)/7.0)


def d_K4(cv, cam, b):
    wide_wall(cv, cam)
    r = rows_at(b['t'])
    ribbon(cv, cam, rows=r)
    a, c, e = column_px(cam)
    cv.notes.append(f'fill front {r:.2f} rows; column {a:.0f} to {c:.0f} px, deck end {e:.0f} px (gap {e-c:.0f} px)')


def first_rain(b):
    """line 12-13: the first shafts over the new town (not the dormer row, which takes skylight shafts)"""
    return b.kind == 'new' and b.i != -2


def d_K5(cv, cam, b):
    t = b['t']
    st = {}
    scene_city(cv, cam, t, words=0.12, rain_override=(first_rain, t-39.87, 1), rain_maxd=5000, word_maxd=3000, stats=st)


def answer_text(cv, cam, lines, yc, zc, x=None, lh=None, font=None, measure=None, col=None):
    """window-scale text in a window opening (word law: line height = height / 48.9)"""
    x = Wd.DORMER_X+0.1 if x is None else x
    lh = zc/48.9 if lh is None else lh
    font = font or F['lora']
    n = len(lines)
    for i, ln in enumerate(lines):
        z = zc+(n-1)/2*lh-i*lh-0.3*lh
        cv.text(ln, font, np.array([x, yc, z]), [0, 1, 0], [0, 0, 1], lh, col or P['cream'], depth=float(np.linalg.norm(np.array([x, yc, z])-cam.pos))-0.5,
                measure=measure if i == 0 else None)


DORMER_ROOMS = {0: dict(who=1, shirt=P['blue_cloth'], pose='type', device='monitor'),
                1: dict(who=1, shirt='#9B6E62', pose='phone', device=None, hair='#2A2220'),
                2: dict(who=1, shirt='#7D8A70', pose='type', device='big_monitor'),
                3: dict(who=1, shirt='#8A7F72', pose='card', device='tablet', hair='#B7B0A8')}
SKY_DX = 2.6          # the skylight's x behind the dormer face


def skylight_shaft(cv, cam, yc, beads=(), settle=()):
    """a skylight shaft (rev 4): its thread from the deck base down to the room's skylight (only
    its last metres are in frame, above the roof), the answer's glyph-carrying beads (0.42 m,
    no size fade) sliding down it, and beads gathered in the window opening"""
    xs = Wd.DORMER_X-SKY_DX
    roof = 16.4+(Wd.DORMER_X+0.6-xs)*6.1/5.6
    Wd.thread(cv, cam, xs, yc, 600.0, roof+0.2, nseg=12)
    for z in beads:
        Wd.draw_bead(cv, cam, (xs, yc, z), 0.42)
    for (dy, dz) in settle:
        Wd.draw_bead(cv, cam, (Wd.DORMER_X+0.1, yc+dy, 18.0+dz), 0.42)


def room_y(k):
    return campath.ROOM1+Wd.ROOM_PITCH*k


def d_K6(cv, cam, b):
    Wd.sky(cv, cam)
    rooms = {k: dict(v) for k, v in DORMER_ROOMS.items()}
    rooms[0]['warm'] = True
    St.dormer_row(cv, cam, campath.ROOM1, rooms)
    y1 = room_y(0)
    skylight_shaft(cv, cam, y1, beads=(21.4, 23.1), settle=((-1.0, -0.6), (0.95, 0.66)))
    skylight_shaft(cv, cam, room_y(1))            # room 2's answer is on its way down (beads still high)
    answer_text(cv, cam, ['384,400 km', 'to the Moon.'], y1, 18.1, measure='answer')


def d_K7(cv, cam, b):
    st = {}
    scene_city(cv, cam, b['t'], words=0.6, rain_maxd=7000, word_maxd=5000, stats=st)


def station_box(cam, pad=40):
    """the power station's stacks and hall on screen: no rain thread in front of them (it must read)"""
    pts = [cam.px(np.array([x, y, z])) for x in (-1580.0, -1560.0) for y in (15.0, 105.0) for z in (0.0, 215.0)]
    xs = [p[0] for p in pts]; ys = [p[1] for p in pts]
    return (min(xs)-pad, min(ys)-pad, max(xs)+pad, max(ys)+pad)


def d_K8(cv, cam, b):
    st = {}
    scene_city(cv, cam, b['t'], words=0.3, grid=True, pulses=True, rain_maxd=6000, word_maxd=3000, stats=st,
               rain_avoid=station_box(cam), spacing=24.0)


def d_K9(cv, cam, b):
    # decks re-formed on "the start of a cognitive revolution" (1:18.92); honey cores just appeared (1:19.36)
    planet(cv, cam, electric=1.0, decks=1.0, honey=0.18)


def d_K10(cv, cam, b):
    Wd.sky(cv, cam)
    St.office_interior(cv, cam, board=None)


def d_K11(cv, cam, b):
    Wd.sky(cv, cam)
    stage = dict(trans=True, next=True, cup1=True, diagram=True, callout=True, arcs=True, cup2=True)
    St.office_interior(cv, cam, board=St.board_drawings(stage), paper=False)


def warm_point(cv, cam, p, px=24):
    cv.dot(p, P['honey'], px*1.8, depth=0.6, alpha=0.35)
    cv.dot(p, P['honey'], px, depth=0.5)
    cv.dot(p, P['warm_white'], px*0.4, depth=0.4)


WIN2017 = (-700.0, 83.0, 8.65)


def d_K12(cv, cam, b):
    t = b['t']
    st = {}
    scene_city(cv, cam, t, words=0.25, rain_maxd=5000, word_maxd=3000, stats=st)
    warm_point(cv, cam, WIN2017)


def river_word(cv, cam, t):
    h = campath.river_word_h(t)
    o = np.array([Wd.XW+2.0, 0.0, h])
    lh = h/48.9
    cv.text('river', F['lora'], o, [0, 1, 0], [0, 0, 1], lh, P['cream'], valign='center', measure='river')
    w = F['lora'].width('river', lh)
    a = cam.px(o-np.array([0, w/2+lh*0.4, lh*0.9])); c = cam.px(o+np.array([0, w/2+lh*0.4, lh*0.9]))
    return (min(a[0], c[0]), min(a[1], c[1]), max(a[0], c[0]), max(a[1], c[1]))


def d_K13(cv, cam, b):
    t = b['t']
    h = campath.river_word_h(t)
    o = np.array([Wd.XW+2.0, 0.0, h]); lh = h/48.9; w = F['lora'].width('river', lh)
    a = cam.px(o-np.array([0, w/2+lh*0.5, lh])); c = cam.px(o+np.array([0, w/2+lh*0.5, lh]))
    box = (min(a[0], c[0]), min(a[1], c[1]), max(a[0], c[0]), max(a[1], c[1]))
    st = {}
    scene_city(cv, cam, t, words=0.2, rain_maxd=4000, word_maxd=2500, rain_avoid=box, stats=st,
               word_region=lambda x, y: not (1500 < x < 1800 and abs(y) < 200))
    river_word(cv, cam, t)


# ============================================================ board table
def B(id_, line, t, title, draw, moves=(), kind='L', foot=None, cam=None, near=None, move_text=None, **kw):
    d = dict(id=id_, line=line, t=t, title=title, draw=draw, moves=list(moves), kind=kind, foot=foot,
             near=near, move_text=move_text)
    d['file'] = id_+'.jpg'
    if cam:
        d['cam'] = cam
    d.update(kw)
    return d


KEYS = [
    B('K01', 'pre', 1.0, 'The first window: her typed line at window scale', d_K1, moves=['push'], kind='K',
      foot='C1: slow push (0.25 m/s) blending into the crane up with the hero line by 0:02.4'),
    B('K02', '3', 8.4, 'The word becomes tokens at the deck base', d_K2, moves=['up'], kind='K', near=1.0,
      foot='C1 end: drifting toward the cliff foot; the beads hang 1.2 s from the shaded underside, then sink into it'),
    B('K03', '5', 15.5, 'The wall grows: 2024 film to today, mid-swell', d_K3, kind='K', near=1.0,
      foot='C3: held wide at 1,100 m, turned 6.5° south, drifting north 8 m/s; swell 0:14.21-0:16.71', moves=['right']),
    B('K04', '10', 35.0, 'Ten copies of everything people wrote', d_K4, kind='K', near=1.0,
      foot='C3: held wide, due west; one sentence column; the 11th row fills the last gap; far decks past open sky', moves=['right']),
    B('K05', '13', 41.3, 'The rain begins: threads from the underside onto the new town roofs', d_K5, kind='K', moves=['down', 'tilt_down'],
      foot='C4 leg 2: down beside the first rain toward the dormer row; zoom 24 -> 50 mm rides the descent'),
    B('K06', '14', 45.8, 'A search comes back: the answer forms in the window opening', d_K6, kind='K', moves=['right'],
      foot='C5: truck north along the dormer row (3.5 m pitch), 13.5 m out, two rooms in frame; <= 237 px/s while read'),
    B('K07', '20', 58.7, 'One flow to the hills', d_K7, kind='K', moves=['up', 'pull'],
      foot='C6: governed rise and retreat over the north quay (216 m here); the city ends where the deck ends'),
    B('K08', '22', 64.1, 'Two utilities: current along the ground, honey from above', d_K8, kind='K', moves=['push'],
      foot='C7: glide west along the river; pulses from the station run out along 3 corridors and the feeders'),
    B('K09', '25', 79.6, 'Two revolutions from the edge of space: Earth at night', d_K9, kind='K', near=50.0, moves=['back', 'down'],
      foot='C9: the drift east has turned; C10\'s descent toward the old town begins at 1:19.9'),
    B('K10', '28', 90.75, 'The paper: Attention Is All You Need', d_K10, kind='K', near=0.004,
      foot='C10 ends 0.48 m from the title, 135 mm f/11, looking 45° down; settles at 5 mm/s'),
    B('K11', '32', 110.4, 'Attention on the board', d_K11, kind='K', near=0.05, moves=['right'],
      foot='C11: drift north along the board, 5.5 m out, 65 mm; <= 126 px/s while the callout is read'),
    B('K12', '36', 126.1, 'From that window to today', d_K12, kind='K', moves=['back'], near=1.0,
      foot='C13: travelling backward (east) downstream at 450 m, facing west; the deck swells overhead'),
    B('K13', '40', 141.7, 'The last word rises over the river', d_K13, kind='K', moves=['up'], near=0.5,
      foot='C15: crane up with "river", camera east of it at 8/22 of its height, pitch 0°; fade 2:24.4-2:25.4'),
]


def main():
    args = sys.argv[1:]
    which = args[0] if args and not args[0].startswith('--') else 'key'
    only = None
    if '--only' in args:
        only = set(args[args.index('--only')+1].split(','))
    render = '--no-render' not in args
    bpy.ops.wm.read_factory_settings(use_empty=True)
    boards = []
    if which in ('key', 'all'):
        boards += [(b, os.path.join(OUT, 'key')) for b in KEYS]
    if which in ('lines', 'all'):
        from boards_lines import LINES
        boards += [(b, os.path.join(OUT, 'boards')) for b in LINES]
    log = []
    for b, od in boards:
        if only and b['id'] not in only:
            continue
        os.makedirs(od, exist_ok=True)
        r = render_board(b, od, write=render)
        print(f"{r['id']}: build {r['build']:.1f} s, render {r['render']:.1f} s, {r['strokes']} strokes")
        for n in r['notes']:
            print('   ', n)
        old = os.path.join(od, b['id']+'.png')        # rev 4: boards are JPEG (quality 90); drop the old PNG
        if render and os.path.exists(old) and os.path.exists(r['path']):
            os.remove(old)
        log.append(dict(r, t=b['t'], line=b['line'], title=b['title']))
    for sc in list(bpy.data.scenes):
        if sc.name == 'Scene' and len(bpy.data.scenes) > 1:
            bpy.data.scenes.remove(sc)
    if which == 'all' and not only:
        bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT, 'boards.blend'), compress=True)
    name = f'render-log-{which}.json' if not only else 'render-log-partial.json'
    with open(os.path.join(OUT, name), 'w') as fh:
        json.dump([{k: v for k, v in r.items()} for r in log], fh, indent=1)


if __name__ == '__main__':
    main()
