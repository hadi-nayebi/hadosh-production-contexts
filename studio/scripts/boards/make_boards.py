"""Builds studio/02-boards/boards.blend (one scene per board) and renders the boards.

Run:  python3.13 make_boards.py [key|lines|all] [--only K01,L03b] [--no-render]
Key frames (§6 K1-K13) render to 02-boards/key/K01.png ...; line boards to
02-boards/boards/L01.png ... Every board's camera is the plan's camera at that time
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


def d_K2(cv, cam, b, t=8.4):
    Wd.sky(cv, cam)
    Wd.draw_deck(cv, cam, top=1400, cell=150.0)
    # cream lines rising from below, everywhere (texture)
    Wd.draw_rising_words(cv, cam, density=0.9, zmax=595, maxd=4000)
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
    # a soft trail of light below the rising top: the motion
    for k in range(3):
        z = top-40-k*45
        if z > 620:
            cv.line([(Wd.FACE+1, y, z) for y in np.arange(-6000, 451, 150)], '#F0CF95', w=3-k*0.7, alpha=0.6-0.15*k, layer=5, depth=900-k)
    cv.notes.append(f'deck top {top:.0f} m (thickness {top-600:.0f} m)')


def d_K4(cv, cam, b):
    Wd.sky(cv, cam)
    Wd.ground(cv, cam)
    Wd.draw_city(cv, cam, maxd=6000, windows=False)
    city_lights(cv, cam)
    Wd.draw_far_decks(cv, cam)
    Wd.draw_deck(cv, cam, top=1400)
    ribbon(cv, cam, rows=10.67)


def d_K5(cv, cam, b):
    t = b['t']
    no_dormer = lambda bl: bl.kind == 'new' and bl.i != -2
    scene_city(cv, cam, t, words=0.12, rain_override=(no_dormer, t-40.5, 1), rain_maxd=5000, word_maxd=3000)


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


def skylight_beads(cv, cam, yc, n=4, top=24.5, settle=()):
    """a skylight shaft's last metres above the roof (word-law bead size) and the beads
    settling in the window opening; below the roof slope the shaft is hidden"""
    xs = Wd.DORMER_X-2.6
    roof = 16.4+(Wd.DORMER_X+0.6-xs)*6.1/5.6
    for k in range(n):
        z = roof+0.3+(top-roof)*(k/(n-1))**1.4
        Wd.draw_bead(cv, cam, (xs, yc, z), Wd.bead_d(z), smear=0.0)
    for (dy, dz) in settle:
        Wd.draw_bead(cv, cam, (Wd.DORMER_X+0.1, yc+dy, 18.0+dz), Wd.bead_d(18.0))


def d_K6(cv, cam, b):
    Wd.sky(cv, cam)
    rooms = {k: dict(v) for k, v in DORMER_ROOMS.items()}
    rooms[0]['warm'] = True
    St.dormer_row(cv, cam, campath.ROOM1, rooms)
    y1 = campath.ROOM1
    skylight_beads(cv, cam, y1, settle=((-1.05, -0.55), (1.0, 0.62)))
    answer_text(cv, cam, ['384,400 km', 'to the Moon.'], y1, 18.1, measure='answer')


def d_K7(cv, cam, b):
    scene_city(cv, cam, b['t'], words=0.6, rain_maxd=7000, word_maxd=5000)


def d_K8(cv, cam, b):
    scene_city(cv, cam, b['t'], words=0.3, grid=True, pulses=True, rain_maxd=6000, word_maxd=3000)


def d_K9(cv, cam, b):
    planet(cv, cam, electric=1.0, decks=1.0, honey=0.4)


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


def d_K12(cv, cam, b):
    t = b['t']
    scene_city(cv, cam, t, words=0.25, rain_maxd=5000, word_maxd=3000)
    warm_point(cv, cam, (-700.0, 80.0, 8.5))


def d_K13(cv, cam, b):
    t = b['t']
    scene_city(cv, cam, t, words=0.2, rain_maxd=4000, word_maxd=2500)
    h = campath.river_word_h(t)
    o = np.array([Wd.XW+2.0, 0.0, h])
    cv.text('river', F['lora'], o, [0, 1, 0], [0, 0, 1], h/48.9, P['cream'], valign='center', measure='river')


# ============================================================ board table
def B(id_, line, t, title, draw, moves=(), kind='L', foot=None, cam=None, near=None, move_text=None, **kw):
    d = dict(id=id_, line=line, t=t, title=title, draw=draw, moves=list(moves), kind=kind, foot=foot,
             near=near, move_text=move_text)
    d['file'] = id_+'.png'
    if cam:
        d['cam'] = cam
    d.update(kw)
    return d


KEYS = [
    B('K01', 'pre', 1.0, 'The first window: her typed line at window scale', d_K1, moves=['push'], kind='K',
      foot='C1: slow push (0.25 m/s) blending into the crane up with the hero line by 0:02.4'),
    B('K02', '3', 8.4, 'The word becomes tokens at the deck base', d_K2, moves=['up'], kind='K', near=1.0,
      foot='C1 end: drifting toward the cliff foot; beads hang 1.2 s, then sink into the base'),
    B('K03', '5', 15.5, 'The wall grows: 2024 film to today, mid-swell', d_K3, kind='K', near=1.0,
      foot='C3: held wide at 1,100 m, turned 6.5° south, drifting north 8 m/s', moves=['right']),
    B('K04', '10', 35.6, 'Ten copies of everything people wrote', d_K4, kind='K', near=1.0,
      foot='C3: held wide, due west; the 11th row fills the last gap; far decks past a gap of open sky', moves=['right']),
    B('K05', '13', 41.8, 'The rain begins: honey shafts onto the new town roofs', d_K5, kind='K', moves=['down', 'tilt_down'],
      foot='C4 leg 2: down beside the first rain toward the dormer row; zoom 24 -> 50 mm rides the descent'),
    B('K06', '14', 45.8, 'A search comes back: the answer forms in the window opening', d_K6, kind='K', moves=['right'],
      foot='C5: truck north along the dormer row, 13.5 m out, two rooms in frame; drift <= 286 px/s while read'),
    B('K07', '20', 60.0, 'One flow to the hills', d_K7, kind='K', moves=['up', 'pull'], cam=((1880.0, 232.5, 230.0), -11.5, 0.0, 28.0),
      foot='C6: rise and retreat over the north quay (K7 gives 230 m; the C6 curve itself is at about 190-200 m here)'),
    B('K08', '22', 66.0, 'Two utilities: current along the ground, honey from above', d_K8, kind='K', moves=['push'],
      foot='C7: glide west along the river; pulses from the station run out along 3 corridors and the feeders'),
    B('K09', '25', 81.5, 'Two revolutions from the edge of space', d_K9, kind='K', near=50.0, moves=['back', 'down'],
      foot='C9 into C10: drift east has turned; the descent toward the old town begins at 1:22.0'),
    B('K10', '28', 92.9, 'The paper: Attention Is All You Need', d_K10, kind='K', near=0.004,
      foot='C10 ends 0.48 m from the title, 135 mm f/11, looking 45° down; settles at 5 mm/s'),
    B('K11', '32', 110.5, 'Attention on the board', d_K11, kind='K', near=0.05, moves=['right'],
      foot='C11: drift north along the board, 5.5 m out, 65 mm; <= 168 px/s while a sentence is read'),
    B('K12', '36', 127.5, 'From that window to today', d_K12, kind='K', moves=['back'], near=1.0,
      foot='C13: travelling backward (east) downstream, facing west; the deck swells overhead'),
    B('K13', '40', 144.0, 'The last word rises over the river', d_K13, kind='K', moves=['up'], near=0.5,
      foot='C15: crane up with "river", camera east of it at 8/22 of its height; fade from 2:27.0'),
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
        log.append(dict(r, t=b['t'], line=b['line'], title=b['title']))
    # remove the empty default scene, save the .blend
    for sc in list(bpy.data.scenes):
        if sc.name == 'Scene' and len(bpy.data.scenes) > 1:
            bpy.data.scenes.remove(sc)
    blend = os.path.join(OUT, 'boards.blend' if not only else 'boards_partial.blend')
    if which == 'all' and not only:
        bpy.ops.wm.save_as_mainfile(filepath=blend, compress=True)
    with open(os.path.join(OUT, f'render-log-{which}.json'), 'w') as fh:
        json.dump([{k: v for k, v in r.items()} for r in log], fh, indent=1)


if __name__ == '__main__':
    main()
