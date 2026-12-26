"""Builds studio/02-boards/boards.blend (one scene per board) and renders the boards.

Run:  python3.13 make_boards.py [key|lines|all] [--only K01,L03b] [--no-render]
Key frames (§6 K1-K13) render to 02-boards/key/K01.jpg ...; line boards to
02-boards/boards/L01.jpg ... (JPEG, quality 90; shot plan revision 5) Every board's camera is the plan's camera at that time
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


# ============================================================ one world in time (revision 5)
# Every board is a still of timeline.world_at at the board's time, from the plan's camera at that time,
# so all boards are drawn on the one world and register with each other (R5-25, F29).
import timeline as TL                                     # noqa: E402


def draw(cv, cam, b):
    TL.world_at(cv, cam, b['t'])


def B(id_, line, t, title, moves=(), kind='L', foot=None, near=None, **kw):
    d = dict(id=id_, line=line, t=t, title=title, draw=draw, moves=list(moves), kind=kind, foot=foot, near=near)
    d['file'] = id_+'.jpg'
    d.update(kw)
    return d


KEYS = [
    B('K01', 'pre', 1.0, 'The first window: her line lifts off the screen, at window scale', ['push'], 'K',
      'C1: slow push toward her window (8.3 m out, 22 m up), blending into the crane up by 0:02.4', near=0.5),
    B('K02', '3', 8.4, 'The word becomes tokens at the deck base', ['up'], 'K',
      'C1 end: the six beads hang 1.2 s touching the shaded underside, then sink into it', near=1.0),
    B('K03', '5', 15.5, 'The wall grows: the 2024 film swells to today, seen side-on', ['back'], 'K',
      'C3: one steady pull-back, 1,100 -> 1,150 m off the cliff, 1,000 m up, 24 mm; swell 0:14.21-0:16.71', near=1.0),
    B('K04', '10', 34.0, 'Ten copies of everything people wrote', ['back'], 'K',
      'C3: the copy front rests at 10.67 rows at 0:34.9; the wall\'s billowed top above the last row', near=1.0),
    B('K05', '13', 41.3, 'The rain begins: the first threads land on her block and the new town', ['down', 'tilt_down'], 'K',
      'C4 leg 2: down beside the first rain to her window (tracking class); zoom 24 -> 45 mm rides the descent', near=1.0),
    B('K06', '14', 45.25, 'Her search comes back: "Quay Diner / 400 m" in her window', ['right'], 'K',
      'C5: truck north along her block\'s top floor, 13.5 m out, 45 mm; every read under 300 px/s', near=0.2),
    B('K07', '20', 58.7, 'One flow to the hills: rain on every roof, answers in one instant', ['up', 'back'], 'K',
      'C6: governed rise and retreat over the quay (227 m); the yaw toward the plant begins here', near=1.0),
    B('K08', '22', 64.1, 'Two utilities: the plant\'s current lit the blocks; the rain warms them', ['push', 'yaw_south'], 'K',
      'C7: glide west, yawed 18° toward the plant (325 px tall at the left); rain dimmed for the first clause', near=1.0),
    B('K09', '25', 78.9, 'Two revolutions from the edge of space: Earth at night', ['back', 'down'], 'K',
      'C9 tops out and turns into C10\'s descent (1:19.2); the blue fully grown; honey from "cognitive" (1:19.36)', near=50.0),
    B('K10', '28', 91.0, 'The paper: Attention Is All You Need', [], 'K',
      'C10 ends 0.48 m from the title, 135 mm, looking 45° down; settles at 5 mm/s', near=0.004),
    B('K11', '32', 110.4, 'Attention on the board: the arcs drawn, "cup" landed', ['right'], 'K',
      'C11: drift north along the board, 5.5 m out, 65 mm', near=0.05),
    B('K12', '36', 126.4, 'The newborn cloud swells into the wall again, side-on', ['back'], 'K',
      'C13 at line 5\'s vantage (1,076 m off the cliff, 1,000 m up): K03\'s frame again', near=1.0),
    B('K13', '40', 141.7, 'The last word rises over the river', ['up'], 'K',
      'C15: crane up with "river", east of it at 8/22 of its height, pitch 0°; fade 2:24.4-2:25.4', near=0.5),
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
