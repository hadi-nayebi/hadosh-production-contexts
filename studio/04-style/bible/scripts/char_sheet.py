"""Character model sheet panels (rendered in the chosen render rule; composed by compose_sheets.py).

  lineup     the whole cast, standing, three-quarter view, with their height
  turn       her turnaround: front, three-quarter, side, back
  faces      her expressions (neutral, smile, curious, talk, surprised, focused) and the other faces at a glance
  poses      key poses with their props and furniture (film transparent: the sheet also cuts silhouettes from alpha)
  window     her at her desk behind her window at the film's distance (C5: 13.5 m, 45 mm): readable or not
usage: python3.13 char_sheet.py PANEL OUT [--mode paint] [--res W H]
"""
import sys
import os
import math
import argparse
import json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
import bpy
import blib
import bgeo
import bpeople
from blib import BP

ap = argparse.ArgumentParser()
ap.add_argument('panel')
ap.add_argument('out')
ap.add_argument('--mode', default='paint')
ap.add_argument('--res', type=int, nargs=2, default=(1920, 1080))
ap.add_argument('--spp', type=int, default=16)
ap.add_argument('--transparent', action='store_true')
a = ap.parse_args([x for x in sys.argv[1:] if x != '--'])
mode = a.mode

# the interior key: a warm lamp from the figure's left-front, a cool window rim from behind-right
LOOK_ROOM = dict(blib.LOOK_DUSK, key_dir=(-0.55, -0.70, 0.45), key='#FFE0B8', key_k=1.05, shadow='#6E5C74', fill='#8A92BC',
                 fill_k=0.25, occl='#4A3C52', occl_k=0.30, occl_dist=0.25, rim='#C8D2F4', rim_k=0.55, haze_D=1.0e6, haze_max=0.0,
                 term=(0.38, 0.56), brush_n=0.25, brush_t=0.08)
look = LOOK_ROOM
sc = blib.new_scene('chars_'+a.panel, 'cycles', a.res[0], a.res[1])
blib.set_engine(sc, mode, spp=a.spp)
sc.render.film_transparent = a.transparent
# a painted paper backdrop (camera only)
blib.sky_world([(-30, '#D9D0C4'), (0, '#E4DCCF'), (30, '#EEE8DE')], [(-30, '#D9D0C4'), (0, '#E4DCCF'), (30, '#EEE8DE')], west=(-0.6, -0.7))


def floor(c='#CFC5B8'):
    f = bgeo.Acc(); f.quad((-40, -40, 0), (40, -40, 0), (40, 40, 0), (-40, 40, 0))
    f.build('floor', blib.painted('floor', 'plain', dict(c=c, bscale=0.8, dab=0.05), mode, look))


def furniture(kind, x, y, yaw=0.0):
    """simple painted props: a chair (seat 0.50 m), a desk (0.74 m), a table, a board"""
    wood = blib.painted('wood_'+kind+str(x), 'plain', dict(c='#8A6A52', bscale=5.0, dab=0.08, aniso=(1, 4, 1)), mode, look)
    acc = bgeo.Acc()
    if kind == 'chair':
        acc.box((x, y+0.05, 0.47), (0.46, 0.46, 0.06))
        acc.box((x, y+0.27, 0.80), (0.46, 0.05, 0.62))
        for dx in (-0.2, 0.2):
            for dy in (-0.15, 0.25):
                acc.box((x+dx, y+dy, 0.22), (0.04, 0.04, 0.45))
    if kind == 'desk':
        acc.box((x, y, 0.72), (1.4, 0.7, 0.05))
        for dx in (-0.65, 0.65):
            for dy in (-0.3, 0.3):
                acc.box((x+dx, y+dy, 0.36), (0.05, 0.05, 0.72))
    if kind == 'table':
        acc.box((x, y, 0.74), (1.8, 1.0, 0.05))
        for dx in (-0.8, 0.8):
            for dy in (-0.42, 0.42):
                acc.box((x+dx, y+dy, 0.37), (0.06, 0.06, 0.74))
    ob = acc.build(kind+str(x), wood)
    return ob


P = a.panel
if P == 'lineup':
    floor()
    order = [('her', 'stand', 'smile', -20), ('phone', 'stand', 'talk', -15), ('lease', 'stand', 'neutral', -18), ('older', 'stand', 'smile', -20),
             ('father', 'stand', 'smile', -18), ('son', 'stand', 'curious', -15), ('res1', 'stand', 'curious', -18), ('res2', 'stand', 'neutral', -16),
             ('res3', 'stand', 'smile', -18)]
    x = -4.8
    for (k, pose, ex, yaw) in order:
        bpeople.person(k, pose, ex, origin=(x, 0, 0), yaw_deg=yaw, mode=mode, look=look)
        x += 1.2
    blib.camera((0.0, -10.6, 1.05), (0.0, 0.0, 0.86), focal=35.0)
elif P == 'turn':
    floor()
    for i, yaw in enumerate((0, 35, 90, 180)):
        bpeople.person('her', 'stand', 'neutral', origin=(-2.1+i*1.4, 0, 0), yaw_deg=yaw, mode=mode, look=look, tag=f'her_t{i}')
    blib.camera((0.0, -8.4, 0.95), (0.0, 0.0, 0.86), focal=50.0)
elif P == 'faces':
    floor()
    ex = ['neutral', 'smile', 'curious', 'talk', 'surprised', 'focused']
    for i, e in enumerate(ex):
        bpeople.person('her', 'stand', e, origin=(-1.25+i*0.5, 0, 0), yaw_deg=-12, mode=mode, look=look, tag=f'her_{e}')
    blib.camera((0.0, -5.2, 1.42), (0.0, 0.0, 1.40), focal=70.0)
elif P == 'faces2':
    floor()
    for i, k in enumerate(['phone', 'lease', 'older', 'father', 'son', 'res1', 'res2', 'res3']):
        z0 = 0.0 if k != 'son' else 0.30
        bpeople.person(k, 'stand', ('talk', 'focused', 'smile', 'smile', 'surprised', 'curious', 'neutral', 'smile')[i],
                       origin=(-1.75+i*0.5, 0, z0), yaw_deg=-12, mode=mode, look=look)
    blib.camera((0.0, -7.4, 1.42), (0.0, 0.0, 1.38), focal=70.0)
elif P == 'poses':
    if not a.transparent:
        floor()
    # her typing at her desk; the phone woman; the lease reader; the older man with tablet; the family at dinner;
    # the 2017 team: res1 pointing at the board, res2 reading the paper, res3 typing
    furniture('chair', -5.6, 0.15); furniture('desk', -5.6, -0.62)
    bpeople.person('her', 'typing', 'focused', origin=(-5.6, 0.12, 0), mode=mode, look=look)
    bpeople.person('phone', 'phone', 'talk', origin=(-4.1, 0, 0), yaw_deg=-10, mode=mode, look=look)
    bpeople.person('lease', 'reading', 'focused', origin=(-2.8, 0, 0), yaw_deg=-10, mode=mode, look=look)
    furniture('chair', -1.4, 0.15)
    bpeople.person('older', 'sit_tablet', 'smile', origin=(-1.4, 0.12, 0), mode=mode, look=look)
    furniture('table', 0.9, -0.55)
    furniture('chair', 0.1, 0.15)
    bpeople.person('mother', 'sit_phone', 'smile', origin=(0.1, 0.12, 0), mode=mode, look=look, tag='mother')
    bpeople.person('father', 'dish', 'smile', origin=(1.2, 0.35, 0), mode=mode, look=look)
    furniture('chair', 2.2, 0.15)
    bpeople.person('son', 'sit_phone', 'curious', origin=(2.2, 0.12, 0), mode=mode, look=look)
    bpeople.person('res1', 'point', 'talk', origin=(3.5, 0, 0), yaw_deg=-10, mode=mode, look=look)
    bpeople.person('res2', 'reading', 'curious', origin=(4.8, 0, 0), yaw_deg=-10, mode=mode, look=look)
    furniture('chair', 6.1, 0.15); furniture('desk', 6.1, -0.62)
    bpeople.person('res3', 'typing', 'focused', origin=(6.1, 0.12, 0), mode=mode, look=look)
    blib.camera((0.25, -16.0, 1.4), (0.25, 0.0, 0.9), focal=45.0)
elif P == 'window':
    # her room behind the 6-storey pale stone block's top-floor casement (2.8 m wide, centred 22 m up),
    # seen from across the street at the film's C5 distance (13.5 m out, 22 m up, 45 mm)
    dusk = dict(blib.LOOK_DUSK)
    blib.sky_world(blib.SKY_DUSK_W, blib.SKY_DUSK_E, west=(-0.86, -0.38))
    mats = {}
    # facade (stone) with three windows; the room behind the middle one is modelled
    acc = bgeo.Acc()
    ops = [(-4.5-1.4, -4.5+1.4, 20.6, 23.4), (-1.4, 1.4, 20.6, 23.4), (4.5-1.4, 4.5+1.4, 20.6, 23.4)]
    Pf = bgeo.facade(acc, (-9.0, 0.0, 16.0), (1, 0, 0), (0, -1, 0), 18.0, 10.0, [(o[0]+9.0, o[1]+9.0, o[2]-16.0, o[3]-16.0) for o in ops], depth=0.45)
    stone = blib.painted('stone', 'stone', dict(c1=BP['stone'], c2=BP['stone_b']), mode, dusk)
    acc.build('facade', stone, smooth=False)
    fr, si, gl = bgeo.Acc(), bgeo.Acc(), bgeo.Acc()
    for i, o in enumerate(ops):
        oo = (o[0]+9.0, o[1]+9.0, o[2]-16.0, o[3]-16.0)
        # the open casement: frame only, no glass in the middle window (open), glass in the others
        bgeo.window_set(fr, si, gl if i != 1 else bgeo.Acc(), Pf, (0, -1, 0), oo, 'casement', 0.45, 900+i, 1.0, 1.0 if i == 0 else 0.6)
    fr.build('frames', blib.painted('frames', 'plain', dict(c=BP['sash'], bscale=6.0, dab=0.05), mode, dusk))
    si.build('sills', blib.painted('sills', 'plain', dict(c='#DCD2C0'), mode, dusk))
    g = gl.build('glass', bgeo.mat_glass('glass', mode, dusk))
    bgeo.set_corner_uv(g)
    # the room: back wall, floor, a lamp (light pool), a plant; her at the desk facing the window, laptop open
    room = bgeo.Acc()
    room.quad((-2.6, 4.2, 19.6), (2.6, 4.2, 19.6), (2.6, 4.2, 23.6), (-2.6, 4.2, 23.6))
    room.quad((-2.6, 0.45, 19.6), (2.6, 0.45, 19.6), (2.6, 4.2, 19.6), (-2.6, 4.2, 19.6))
    room.quad((-2.6, 0.45, 19.6), (-2.6, 4.2, 19.6), (-2.6, 4.2, 23.6), (-2.6, 0.45, 23.6))
    room.quad((2.6, 4.2, 19.6), (2.6, 0.45, 19.6), (2.6, 0.45, 23.6), (2.6, 4.2, 23.6))
    rl = dict(LOOK_ROOM, key_dir=(-0.55, -0.70, 0.45))

    def lamp_pool(b):
        p = b.geo().outputs['Position']
        d = b.vmath('LENGTH', b.vmath('SUBTRACT', p, b.vec((-1.1, 1.9, 20.6))))
        return b.cscale(b.rgb('#E8B070'), b.mul(0.55, b.clamp01(b.sub(1.0, b.mul(d, 0.45)))))
    room.build('room', blib.painted('room', 'plaster', dict(c='#8E7462', bscale=2.0), mode, rl, emit_add=lamp_pool))
    import importlib
    furn = []
    desk = bgeo.Acc()
    desk.box((0.0, 1.6, 19.6+0.72), (1.6, 0.75, 0.05))
    for dx in (-0.72, 0.72):
        desk.box((dx, 1.6, 19.6+0.36), (0.05, 0.6, 0.72))
    desk.box((-1.1, 1.9, 19.6+0.77+0.25), (0.06, 0.06, 0.5))   # lamp stem
    desk.build('desk', blib.painted('deskw', 'plain', dict(c='#7A5A44', bscale=5.0), mode, rl))
    shade = bgeo.Acc(); shade.box((-1.1, 1.9, 19.6+1.12), (0.34, 0.34, 0.22))
    shade.build('lampshade', blib.mat_emit('lampshade', '#FFE2B0'))
    pl = bgeo.Acc(); bpeople.ellipsoid(pl, (1.9, 3.2, 20.5), 0.45, 0.45, 0.6, seg=14, rings=8)
    pl.build('plant', blib.painted('plant', 'plain', dict(c=BP['foliage'], bscale=6.0, dab=0.15, bump=0.6), mode, rl))
    # she sits facing the window (toward -y), laptop on the desk between her and the window
    bpeople.person('her', 'typing', 'focused', origin=(0.0, 2.45, 19.6), yaw_deg=0.0, mode=mode, look=rl)
    ch = bgeo.Acc(); ch.box((0.0, 2.6, 19.6+0.47), (0.5, 0.5, 0.06)); ch.box((0.0, 2.85, 19.6+0.8), (0.5, 0.05, 0.6)); ch.build('chair', blib.painted('chairw', 'plain', dict(c='#6A4E3C'), mode, rl))
    for ob in bpy.data.objects:
        if ob.name.startswith('her_typing') and ob.type == 'EMPTY':
            pass
    blib.camera((0.0, -13.5, 24.6), (0.0, 1.5, 21.0), focal=45.0)

cold, warm = blib.render(a.out, P, twice=False)
print('STATS', json.dumps(dict(panel=P, mode=mode, cold_s=round(cold, 2))), flush=True)
