"""Pass 3 character panels, rendered the film's way: CharPaint materials, the scene rig (the sets' lilac ambient and
peach lit tints, a warm motivated key, a rim), characters on their own view layer with Kuwahara 3 over a painted
backdrop (EnvPaint wall and floor) with Kuwahara 4, the canvas over both.
Usage: p3_chars.py face NAME OUT.png [expr] | lineup OUT.png | turn OUT.png | ref OUT.png"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import p3common as C  # noqa: E402
import bpy  # noqa: E402
from mathutils import Vector  # noqa: E402

E, EP = C.E, C.EP
import cposes as P  # noqa: E402
import cdesigns as CD  # noqa: E402

KEYDIR = (-0.80, -0.30, 0.52)      # warm key from camera-left, above (a lamp or low sun)


def base_scene(res, spp=16):
    sc = E.scene('chars', spp=spp, paint_sky=False, streaks=False)
    sc.render.resolution_x, sc.render.resolution_y = res
    sc.render.resolution_percentage = 100
    env = bpy.data.collections.new('ENV'); sc.collection.children.link(env)
    chars = bpy.data.collections.new('CHARS'); sc.collection.children.link(chars)
    before = set(o.name for o in bpy.data.objects)
    wall = E.paint_mat('p3_bdwall', '#7A6690', key=(215.0, 30.0), Light_Mul=0.0, Light_Add=0.42, Stroke_Px=30.0,
                       haze_scale=0.0, Value_Jitter=0.06)
    flo = E.paint_mat('p3_bdfloor', '#5E4E6E', key=(215.0, 30.0), up=(0.0, 1.0, 0.0), Light_Mul=0.0, Light_Add=0.40,
                      haze_scale=0.0, Value_Jitter=0.06)
    import numpy as np
    E.D.mesh('bd_wall', np.array([(-30, 4.0, 0), (30, 4.0, 0), (30, 4.0, 12), (-30, 4.0, 12)]), [[0, 1, 2, 3]], mat=wall)
    E.D.mesh('bd_floor', np.array([(-30, -20, 0), (30, -20, 0), (30, 4.0, 0), (-30, 4.0, 0)]), [[0, 1, 2, 3]], mat=flo)
    C.collect_new(before, env)
    return sc, env, chars


def rig_light(sc, pt=None, pt_col=(0.0, 0.0, 0.0), lens=50.0):
    EP.set_char_rig(sc, key_dir=KEYDIR, lit=(1.14, 0.96, 0.80), shadow=(0.52, 0.47, 0.72), term=(0.98, 0.58, 0.50),
                    pt_pos=pt or (0.0, 0.0, -100.0), pt_col=pt_col, pt_rad=0.5,
                    rim_dir=(0.7, 0.6, 0.35), rim_col=(0.50, 0.34, 0.24), lens=lens)


def finish(sc):
    C.layers(sc)
    C.simple_comp(sc, env_kw=4.0, ch_kw=3.0, glow=False)


def face(name, out, expr='neutral'):
    sc, env, chars = base_scene((800, 900), spp=24)
    rig, coll = C.append_char(name, chars)
    P.idle(rig, 0)
    ex = dict(neutral={}, smile=dict(smile=0.7), talking=dict(open_=0.5, smile=0.2), surprised=dict(open_=0.35, brow=1.0),
              reading=dict(look=(0, -14), smile=0.25), blink=dict(blink=1.0, smile=0.3))[expr]
    P.set_expr(rig, **ex)
    bpy.context.view_layer.update()
    hh = rig.matrix_world @ rig.pose.bones['head'].head
    ht = rig.matrix_world @ rig.pose.bones['head'].tail
    c = (hh + ht) / 2 + Vector((0, 0, -0.02))
    a = math.radians(-24)
    cam = C.new_cam(c + Vector((math.sin(a), -math.cos(a), 0.05)) * 1.6, c, 85.0)
    rig_light(sc, lens=85.0)
    finish(sc)
    hp, top, chin = C.head_px(sc, cam, name)
    print('FACEPX', name, round(hp), flush=True)
    C.timed_render(out, 'face_%s_%s' % (name, expr))


def lineup(out):
    sc, env, chars = base_scene((2400, 960), spp=16)
    x = -4.4
    for i, name in enumerate(CD.ORDER):
        rig, coll = C.append_char(name, chars)
        P.idle(rig, i % 3)
        rig.location = (x, 0.0, 0.0)
        x += 1.1
    bpy.context.view_layer.update()
    C.new_cam((0.0, -11.5, 1.05), (0.0, 0.0, 0.92), 50.0)
    rig_light(sc, lens=50.0)
    finish(sc)
    C.timed_render(out, 'lineup')


def turn(out_prefix, name='her'):
    for k, rz in enumerate((0, -40, -90, 180)):
        sc, env, chars = base_scene((600, 900), spp=16)
        rig, coll = C.append_char(name, chars)
        P.idle(rig, 0)
        rig.rotation_euler = (0, 0, math.radians(rz))
        bpy.context.view_layer.update()
        C.new_cam((0.0, -5.2, 0.95), (0.0, 0.0, 0.85), 50.0)
        rig_light(sc, lens=50.0)
        finish(sc)
        C.timed_render('%s_%d.png' % (out_prefix, k), 'turn_%d' % k)


if __name__ == '__main__':
    mode = sys.argv[1]
    if mode == 'face':
        face(sys.argv[2], sys.argv[3], sys.argv[4] if len(sys.argv) > 4 else 'neutral')
    elif mode == 'lineup':
        lineup(sys.argv[2])
    elif mode == 'turn':
        turn(sys.argv[2])
