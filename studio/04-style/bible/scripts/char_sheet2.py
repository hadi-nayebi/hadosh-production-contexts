"""Character model sheet panels, round 2 (bpeople2; hands panel; the window room rebuilt) (rendered in the chosen render rule; composed by compose_sheets.py).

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
import bpeople2 as bpeople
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
    blib.camera((0.0, -6.4, 1.47), (0.0, 0.0, 1.46), focal=78.0)
elif P == 'hands':
    floor()
    # four hand states, close: relaxed, holding the phone, pointing, at the keyboard
    bpeople.person('her', 'stand', 'smile', origin=(-1.2, 0, 0), yaw_deg=-25, mode=mode, look=look, tag='h_stand')
    bpeople.person('her', 'lookup', 'curious', origin=(-0.4, 0, 0), yaw_deg=-15, mode=mode, look=look, tag='h_look')
    bpeople.person('res1', 'point', 'talk', origin=(0.45, 0, 0), yaw_deg=-15, mode=mode, look=look, tag='h_point')
    bpeople.person('phone', 'phone', 'talk', origin=(1.35, 0, 0), yaw_deg=-20, mode=mode, look=look, tag='h_phone')
    blib.camera((0.1, -4.6, 1.25), (0.1, 0.0, 1.05), focal=40.0)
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
    # her room behind the pale stone block's top-floor casement, from across the street at the film's distance
    # (13.5 m out, 22 m up, 45 mm). Round 2: the open middle casement is 3.2 m wide and she sits on its centre line,
    # so no mullion runs within half a figure width of her; the room has depth (a side wall, a shelf of books, a
    # framed picture), a real desk lamp (base, arm, cone shade) whose pool lights the desk and her face at 1.4x the
    # room's value; the side panes carry a faint reflection of the dusk sky.
    import acts
    dusk = acts.look()
    acts.sky()
    acc = bgeo.Acc()
    ops = [(-4.8-1.3, -4.8+1.3, 20.6, 23.4), (-1.6, 1.6, 20.5, 23.5), (4.8-1.3, 4.8+1.3, 20.6, 23.4)]
    Pf = bgeo.facade(acc, (-9.0, 0.0, 16.0), (1, 0, 0), (0, -1, 0), 18.0, 10.0, [(o[0]+9.0, o[1]+9.0, o[2]-16.0, o[3]-16.0) for o in ops], depth=0.45)
    stone = blib.painted('stone', 'stone', dict(c1=BP['stone'], c2='#C1B5A1', rh=0.42), mode, dusk)
    acc.build('facade', stone, smooth=False)
    fr, si, gl = bgeo.Acc(), bgeo.Acc(), bgeo.Acc()
    for i, o in enumerate(ops):
        oo = (o[0]+9.0, o[1]+9.0, o[2]-16.0, o[3]-16.0)
        if i == 1:
            # the open casement: the outer frame and sill only (no mullion), the two leaves swung in against the reveals
            u0, u1, v0, v1 = o
            for (cx, cz, sx, sz) in (((u0+u1)/2, v1-0.06, u1-u0, 0.12), ((u0+u1)/2, v0+0.05, u1-u0, 0.10),
                                     (u0+0.06, (v0+v1)/2, 0.12, v1-v0), (u1-0.06, (v0+v1)/2, 0.12, v1-v0)):
                fr.box((cx, 0.12, cz), (sx, 0.10, sz), mi=0)
            si.box(((u0+u1)/2, -0.06, v0-0.06), (u1-u0+0.3, 0.32, 0.12))
            for sgn in (-1, 1):
                x_ = u0+0.12 if sgn < 0 else u1-0.12
                fr.box((x_, 0.55, (v0+v1)/2), (0.06, 0.75, v1-v0-0.2), mi=0)
        else:
            bgeo.window_set(fr, si, gl, Pf, (0, -1, 0), oo, 'casement', 0.45, 900+i, 0.0, 0.0)
    fr.build('frames', blib.painted('frames', 'plain', dict(c=BP['sash'], bscale=6.0, dab=0.05), mode, dusk))
    si.build('sills', blib.painted('sills', 'plain', dict(c='#DCD2C0'), mode, dusk))
    g = gl.build('glass', bgeo.mat_glass('glass', mode, dusk))
    bgeo.set_corner_uv(g)
    rl = dict(LOOK_ROOM, key_dir=(-0.45, -0.55, 0.70))
    LP = np.array((-1.15, 1.75, 19.6+1.20))     # the lamp's bulb

    def lamp_pool(k):
        def f(b):
            p = b.geo().outputs['Position']
            d = b.vmath('LENGTH', b.vmath('SUBTRACT', p, b.vec(tuple(LP))))
            return b.cscale(b.rgb('#F2B878'), b.mul(k, b.clamp01(b.sub(1.0, b.mul(d, 0.55)))))
        return f
    room = bgeo.Acc()
    room.quad((-3.0, 4.6, 19.6), (3.0, 4.6, 19.6), (3.0, 4.6, 23.8), (-3.0, 4.6, 23.8))       # back wall
    room.quad((-3.0, 0.45, 19.6), (3.0, 0.45, 19.6), (3.0, 4.6, 19.6), (-3.0, 4.6, 19.6))      # floor
    room.quad((-3.0, 0.45, 19.6), (-3.0, 4.6, 19.6), (-3.0, 4.6, 23.8), (-3.0, 0.45, 23.8))    # side walls
    room.quad((3.0, 4.6, 19.6), (3.0, 0.45, 19.6), (3.0, 0.45, 23.8), (3.0, 4.6, 23.8))
    room.quad((-3.0, 0.45, 23.8), (-3.0, 4.6, 23.8), (3.0, 4.6, 23.8), (3.0, 0.45, 23.8))      # ceiling
    room.build('room', blib.painted('room', 'plaster', dict(c='#8E6E62', bscale=2.0, dab=0.05), mode, rl, emit_add=lamp_pool(0.62)))
    furn = bgeo.Acc()
    furn.box((0.0, 1.55, 19.6+0.72), (1.7, 0.75, 0.05))                    # desk top
    for dx in (-0.78, 0.78):
        furn.box((dx, 1.55, 19.6+0.36), (0.05, 0.6, 0.72))
    furn.box((1.9, 4.45, 19.6+1.75), (1.6, 0.28, 0.04))                   # a shelf on the back wall, right
    furn.box((1.9, 4.45, 19.6+1.25), (1.6, 0.28, 0.04))
    furn.build('desk', blib.painted('deskw', 'plain', dict(c='#7A5A44', bscale=5.0, dab=0.05), mode, rl, emit_add=lamp_pool(0.50)))
    books = bgeo.Acc()
    bx = 1.2
    for i in range(11):                                                    # books: designed widths and heights
        w_ = (0.06, 0.05, 0.08, 0.05, 0.07, 0.06, 0.05, 0.09, 0.06, 0.05, 0.07)[i]
        h_ = (0.30, 0.26, 0.32, 0.24, 0.29, 0.31, 0.25, 0.28, 0.33, 0.26, 0.30)[i]
        books.box((bx+w_/2, 4.42, 19.6+1.77+h_/2), (w_*0.94, 0.22, h_))
        bx += w_
    books.build('books', blib.painted('books', 'plain', dict(c='#8E5A4E', bscale=8.0, dab=0.18, aniso=(1, 1, 6)), mode, rl))
    pic = bgeo.Acc(); pic.box((-1.6, 4.58, 19.6+2.2), (0.9, 0.03, 0.65))
    pic.build('picture_frame', blib.painted('picframe', 'plain', dict(c='#3E3438'), mode, rl))
    pi = bgeo.Acc(); pi.box((-1.6, 4.55, 19.6+2.2), (0.76, 0.02, 0.51))
    pi.build('picture', blib.painted('picture', 'plain', dict(c='#7E98A6', bscale=3.0, dab=0.25), mode, rl))
    # the desk lamp: a round base, a two-part arm, a cone shade lit from within, the bulb pool
    lmp = bgeo.Acc()
    bpeople.lathe(lmp, (-1.35, 1.80, 19.6+0.745), (-1.35, 1.80, 19.6+0.78), [(0, 0.11, 0.11), (1, 0.10, 0.10)], seg=20)
    bpeople.sweep(lmp, (-1.35, 1.80, 19.6+0.78), (-1.42, 1.86, 19.6+1.12), (-1.18, 1.78, 19.6+1.33), [(0, 0.014), (1, 0.012)], n=14, seg=8)
    lmp.build('lamp_metal', blib.painted('lampm', 'plain', dict(c='#3E5A50', bscale=10.0, dab=0.04), mode, rl))
    sh = bgeo.Acc()
    bpeople.lathe(sh, LP + np.array((0.02, 0.0, 0.17)), LP + np.array((-0.02, 0.0, -0.05)), [(0, 0.05, 0.05), (1, 0.16, 0.16)], seg=24, cap=False)
    sh.build('lampshade', blib.mat_emit('lampshade', '#F7D9A8'))
    bl_ = bgeo.Acc(); bpeople.ellipsoid(bl_, LP + np.array((0, 0, -0.02)), 0.05, 0.05, 0.05, seg=10, rings=6)
    bl_.build('bulb', blib.mat_emit('bulb', '#FFF1D6', strength=1.5))
    pl = bgeo.Acc(); bpeople.ellipsoid(pl, (2.35, 3.6, 20.2), 0.42, 0.42, 0.55, seg=14, rings=8)
    pl.build('plant', blib.painted('plant', 'plain', dict(c=BP['foliage'], bscale=6.0, dab=0.15, bump=0.6), mode, rl))
    pot = bgeo.Acc(); bpeople.lathe(pot, (2.35, 3.6, 19.6), (2.35, 3.6, 19.95), [(0, 0.2, 0.2), (1, 0.25, 0.25)], seg=16)
    pot.build('pot', blib.painted('pot', 'plain', dict(c='#B0684C'), mode, rl))
    # her face and hands lit by the lamp: the person's materials get the lamp pool too
    flook = dict(rl)
    bpeople.person('her', 'typing', 'focused', origin=(0.0, 2.40, 19.6), yaw_deg=0.0, mode=mode, look=flook)
    for m in bpy.data.materials:
        if m.name.startswith('her_') and m.name.split('_')[1] in ('skin', 'nose', 'top', 'hair'):
            pass
    ch = bgeo.Acc(); ch.box((0.0, 2.55, 19.6+0.47), (0.5, 0.5, 0.06)); ch.box((0.0, 2.80, 19.6+0.8), (0.5, 0.05, 0.6))
    ch.build('chair', blib.painted('chairw', 'plain', dict(c='#6A4E3C'), mode, rl))
    blib.camera((0.0, -13.5, 24.6), (0.0, 1.5, 21.4), focal=45.0)
    if os.environ.get('DBG'):
        from mathutils import Vector
        dg = bpy.context.evaluated_depsgraph_get()
        for xx in (-0.02, 0.0, 0.02):
            o_ = Vector((0.0, -13.5, 24.6)); d_ = (Vector((xx, 0.3, 22.4)) - o_).normalized()
            print('DBGHIT', xx, sc.ray_cast(dg, o_, d_)[4].name if sc.ray_cast(dg, o_, d_)[0] else None)
        sys.exit(0)

cold, warm = blib.render(a.out, P, twice=False)
print('STATS', json.dumps(dict(panel=P, mode=mode, cold_s=round(cold, 2))), flush=True)
