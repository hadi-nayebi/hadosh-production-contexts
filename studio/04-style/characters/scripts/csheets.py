"""Sheet panels: lineup (idle), turnaround (her), faces (expressions), poses with hand close-ups.
Usage: csheets.py lineup|turn|faces|poses [spp]. Panels go to ../bake/sheets/ with a times json."""
import sys, os, math, json, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy
from mathutils import Vector, Matrix, Euler
import crender as R, cposes as P, csets as S, crig, cmat
from cdesigns import ORDER, CAST

OUT = os.path.join(R.ROOT, 'bake', 'sheets')
os.makedirs(OUT, exist_ok=True)
TIMES = {}


def rend(name, label=''):
    bpy.context.scene.render.resolution_percentage = int(os.environ.get('PCT', '100'))
    dt = R.render(os.path.join(OUT, name + '.png'), label)
    TIMES[name] = dict(s=round(dt, 1), res=[bpy.context.scene.render.resolution_x, bpy.context.scene.render.resolution_y],
                       spp=bpy.context.scene.cycles.samples, load=round(os.getloadavg()[0], 1))


def save_times(tag):
    p = os.path.join(OUT, f'times_{tag}.json')
    with open(p, 'w') as f:
        json.dump(TIMES, f, indent=1)


def hsize(name):
    d = CAST[name]
    return d['H'] / d['hr']


def face_center(rig, name):
    pv = rig.matrix_world @ rig.pose.bones['head'].matrix.translation
    up = (rig.matrix_world.to_3x3() @ rig.pose.bones['head'].matrix.to_3x3()) @ Vector((0, 1, 0))
    return pv + up * 0.36 * hsize(name)


def lineup(spp):
    sc = R.new_scene((1920, 760), spp=spp, denoise=True)
    for i, n in enumerate(ORDER):
        x = (i - 4) * 0.62
        rig, coll = R.append_char(n, offset=(x, 0, 0), rot_z=6)
        P.idle(rig, i)
        P.set_expr(rig, smile=0.45 if n not in ('grandfather',) else 0.3)
    R.studio_lights(center=(0, 0, 0.9), scale=2.2)
    R.floor(col='#3E3452'); R.backdrop(col='#4A4062')
    R.camera((0, -9.5, 1.0), (0, 0, 0.86), lens=45)
    rend('lineup')


def turn(spp):
    for k, (ang, nm) in enumerate(((0, 'front'), (35, 'three_quarter'), (90, 'side'), (180, 'back'))):
        sc = R.new_scene((600, 900), spp=spp, denoise=True)
        rig, coll = R.append_char('her', rot_z=ang)
        P.idle(rig, 0)
        P.set_expr(rig, smile=0.4)
        R.studio_lights(center=(0, 0, 0.85), scale=1.3)
        R.floor(col='#3E3452'); R.backdrop(col='#4A4062', y=2.5)
        R.camera((0, -3.9, 0.95), (0, 0, 0.80), lens=50)
        rend('turn_' + nm)


EXPR_HER = [('neutral', dict()), ('smile', dict(smile=1.0)), ('talking', dict(open_=0.7, smile=0.3, brow=0.3)),
            ('surprised', dict(open_=0.55, brow=1.0)), ('reading', dict(smile=0.15, blink=0.38, look=(0, -20), brow=-0.2)),
            ('blink', dict(smile=0.4, blink=1.0))]
EXPR_CAST = {'neighbour': dict(open_=0.6, smile=0.35, brow=0.4), 'grandfather': dict(smile=0.35, blink=0.25, look=(0, -8)),
             'father': dict(smile=0.8), 'mother': dict(smile=0.7, brow=0.2), 'son': dict(smile=1.0, brow=0.3),
             'team_writer': dict(smile=0.8, look=(-6, 4)), 'team_reader': dict(smile=0.2, blink=0.3, look=(0, -14)),
             'team_coder': dict(smile=0.6, open_=0.2)}


def face_tile(name, expr, tag, spp, yaw=22):
    sc = R.new_scene((400, 440), spp=spp, denoise=True)
    rig, coll = R.append_char(name, rot_z=yaw)
    P.idle(rig, 0)
    crig.rot(rig, 'head', 0, 0, 0); crig.rot(rig, 'neck', 0, 0, 0)
    bpy.context.view_layer.update()
    P.set_expr(rig, **expr)
    c = face_center(rig, name)
    h = hsize(name)
    R.studio_lights(center=tuple(c), scale=0.55)
    R.backdrop(col='#4A4062', y=c.y + 1.2)
    # head ~190 px of 440: frame height = h * 440 / 190 (the head mesh height is about 1.05 h with hair)
    fh = 1.05 * h * 440 / 190
    D = fh * 85 / 36
    R.camera(c + Vector((0.0, -D, 0.04 * h)), c, lens=85)
    rend(f'face_{tag}')


def faces(spp):
    for nm, ex in EXPR_HER:
        face_tile('her', ex, 'her_' + nm, spp)
    for n in ORDER[1:]:
        face_tile(n, EXPR_CAST[n], n, spp)


def hand_cam(rig, bone, offset, lens=60, frac=0.75, res=(480, 400), target_offset=(0, 0, 0)):
    M = rig.matrix_world @ rig.pose.bones[bone].matrix
    c = M @ Vector((0, 0.06, 0)) + Vector(target_offset)
    cam = bpy.context.scene.camera
    cam.location = c + Vector(offset)
    R.look_at(cam, c)
    cam.data.lens = lens
    bpy.context.scene.render.resolution_x, bpy.context.scene.render.resolution_y = res


def poses(spp):
    # A typing (her) at the desk
    sc = R.new_scene((1280, 720), spp=spp, denoise=True, world='#6A5A8A', world_str=0.6)
    rig, coll = R.append_char('her')
    P.typing(rig, lean=8, head_down=10, look=6)
    P.set_expr(rig, smile=0.5, look=(0, -14))
    P.chair((0, 0.05), col='#5A3428'); P.desk((0, -0.42), size=(0.95, 0.55)); P.laptop((0, -0.40), 0.73)
    lp, li = S.lamp((-0.40, -0.55, 0.73), power=45)
    R.area_light('fill', (1.6, -1.2, 1.4), (0, -0.2, 0.9), 70, '#9C8FD0', size=1.6)
    R.area_light('rim', (-0.6, 1.0, 1.7), (0, -0.1, 1.0), 60, '#FFB890', size=0.6)
    R.floor(col='#5A4048'); R.backdrop(col='#6A4A56', y=1.6)
    R.camera((0.95, -1.75, 1.35), (-0.02, -0.25, 0.92), lens=38)
    rend('pose_typing')
    hand_cam(rig, 'hand.R', (-0.22, 0.30, 0.32), lens=50, target_offset=(0.08, -0.05, 0))
    rend('hand_typing')
    # B phone call on the balcony (neighbour)
    sc = R.new_scene((1280, 720), spp=spp, denoise=True, world='#7A6A9C', world_str=1.0)
    rig, coll = R.append_char('neighbour')
    P.phone_call(rig, rail_z=1.02)
    P.phone_prop(rig, 'R')
    for k in range(13):
        x = -0.6 + k * 0.1
        P.cyl('bar', (x, -0.38, 0.0), (x, -0.38, 1.02), 0.012, '#4A3E52')
    P.box('rail', (0, -0.38, 1.03), (1.35, 0.05, 0.03), '#4A3E52', bevel=0.008)
    P.box('floor_b', (0, -0.1, -0.05), (1.5, 0.75, 0.1), '#B8A8C0')
    S.pbox('wall', (0, 0.5, 1.5), (4, 0.2, 3.2), '#A898B4')
    S.pbox('door', (0, 0.39, 1.1), (0.9, 0.03, 2.2), '#6A4A50')
    S.lamp((0.55, 0.3, 0.9), power=30, table=False)
    R.area_light('door_glow', (0.0, 0.25, 1.5), (0, -0.4, 1.3), 70, '#FFC08A', size=0.8)
    R.area_light('sky', (-3, -3, 3), (0, 0, 1.2), 500, '#B8A8E0', size=3)
    R.camera((-1.2, -2.9, 0.95), (0.0, -0.1, 1.15), lens=45)
    rend('pose_phone')
    hand_cam(rig, 'hand.R', (-0.18, -0.38, 0.0), lens=60, target_offset=(0, -0.02, 0.02))
    rend('hand_phone')
    # C reading (grandfather) in the lamp light
    sc = R.new_scene((1280, 720), spp=spp, denoise=True, world='#5A4A70', world_str=0.5)
    rig, coll = R.append_char('grandfather')
    page = P.reading(rig, seat_z=0.45)
    S.pbox('armchair_seat', (0, 0.08, 0.32), (0.75, 0.62, 0.26), '#6A3A3A')
    S.pbox('armchair_back', (0, 0.38, 0.75), (0.75, 0.16, 0.7), '#6A3A3A', rot=(-8, 0, 0))
    for sx in (-1, 1):
        S.pbox('armrest', (sx * 0.34, 0.1, 0.55), (0.12, 0.6, 0.22), '#6A3A3A')
    P.cyl('floorlamp', (0.62, 0.05, 0), (0.62, 0.05, 1.45), 0.015, '#4A3A2A')
    lp, li = S.lamp((0.62, 0.05, 1.12), power=70, table=False)
    R.area_light('fill', (-1.6, -1.6, 1.3), (0, 0, 1.0), 60, '#9C8FD0', size=1.8)
    R.floor(col='#4A3A40'); R.backdrop(col='#5A4452', y=1.2)
    R.camera((-0.9, -2.2, 1.25), (0.05, -0.15, 1.0), lens=40)
    rend('pose_reading')
    hand_cam(rig, 'hand.L', (0.15, -0.35, 0.10), lens=45, target_offset=(-0.1, 0, 0.06))
    rend('hand_page')
    # D writing on the board (team writer): the board stands on her right, the line runs ahead of her
    sc = R.new_scene((1280, 720), spp=spp, denoise=True, world='#6A5A8A', world_str=0.5)
    rig, coll = R.append_char('team_writer')
    mk = P.writing(rig, board_x=-0.40, mark_y=-0.14)
    P.box('board_frame', (-0.43, -0.75, 1.45), (0.02, 2.32, 1.28), '#8A8A94', bevel=0.004)
    S.pbox('board', (-0.415, -0.75, 1.45), (0.02, 2.2, 1.2), '#EEE8EE', bevel=0.003)
    fnt = bpy.data.fonts.load('<builtin>')
    hd = P.Jp(rig, 'head')
    zl = hd.z + 0.0
    for txt, y, col in (('She poured coffee into her', -1.72, '#3A3450'), ('cup', -0.36, '#C8502A')):
        cu = bpy.data.curves.new('txt', 'FONT'); cu.body = txt; cu.font = fnt; cu.size = 0.10
        ob = bpy.data.objects.new('txt', cu); sc.collection.objects.link(ob)
        ob.location = (-0.402, y, zl); ob.rotation_euler = (math.radians(90), 0, math.radians(90))
        ob.data.materials.append(cmat.flat_material('ink', col, rough=0.6))
    P.box('blank', (-0.403, -0.25, zl - 0.012), (0.002, 0.26, 0.007), '#3A3450', bevel=0)
    for y in (-1.3, -0.3):
        P.box('picture_lamp', (-0.32, y, 2.12), (0.12, 0.16, 0.06), '#5A5A60', bevel=0.01)
        R.area_light('plamp', (-0.2, y, 2.08), (-0.41, y, 1.45), 45, '#FFD0A0', size=0.2)
    R.area_light('key', (0.6, -1.2, 2.1), (0, -0.2, 1.4), 90, '#FFC48A', size=1.0)
    R.area_light('fill', (1.6, -1.0, 1.2), (0, 0, 1.2), 60, '#9C8FD0', size=2.0)
    R.area_light('rim', (0.5, 1.2, 1.9), (0, 0, 1.4), 60, '#FFB890', size=0.6)
    R.floor(col='#4A3A40'); R.backdrop(col='#4A4062', y=1.5)
    R.camera((0.55, -2.35, 1.62), (-0.32, -0.42, 1.40), lens=32)
    rend('pose_board')
    hand_cam(rig, 'hand.R', (0.30, -0.32, 0.05), lens=55, target_offset=(0, -0.03, 0))
    rend('hand_marker')
    # E passing a dish at the family table (mother gives, father receives, son with his phone)
    sc = R.new_scene((1280, 720), spp=spp, denoise=True, world='#5A4A70', world_str=0.5)
    S.pbox('table', (0, 0, 0.72), (1.3, 0.85, 0.04), '#7A5038')
    for dx in (-0.58, 0.58):
        for dy in (-0.36, 0.36):
            P.cyl('tleg', (dx, dy, 0), (dx, dy, 0.70), 0.025, '#6A4030')
    dish = Vector((-0.40, 0.12, 0.88))
    mo, _ = R.append_char('mother', offset=(-0.92, 0.02, 0), rot_z=90)
    fa, _ = R.append_char('father', offset=(0.30, 0.78, 0), rot_z=0)
    so, _ = R.append_char('son', offset=(-0.40, 0.76, 0), rot_z=0)
    for rg in (mo, fa, so):
        bpy.context.view_layer.update()
    P.pass_dish(mo, dish, True)
    P.pass_dish(fa, dish + Vector((0.30, 0.08, 0)), False)
    P.set_expr(mo, smile=0.8, look=(0, -8)); P.set_expr(fa, smile=0.7, open_=0.2)
    # son: seated, phone held in both hands in front of him, looking down at it
    P.seated(so, seat_z=0.50)
    crig.rot(so, 'spine', x=6); crig.rot(so, 'neck', x=12); crig.rot(so, 'head', x=14)
    bpy.context.view_layer.update()
    ph = so.matrix_world @ Vector((0, -0.30, 0.86))
    for side, sx in (('L', 1), ('R', -1)):
        R3 = so.matrix_world.to_3x3()
        crig.move_ik(so, 'ik_hand.' + side, target=ph + R3 @ Vector((sx * 0.045, 0.02, -0.02)), aim=(R3 @ Vector((-sx * 0.3, -0.6, 0.8)), R3 @ Vector((sx * 0.9, 0.3, -0.2))))
        crig.move_ik(so, 'pole_arm.' + side, offset=(sx * 0.3, 0.1, -0.3))
        crig.curl(so, side, {'index': (30, 35, 15), 'middle': (35, 35, 15), 'ring': (40, 38, 15), 'pinky': (45, 40, 15), 'thumb': (0, 10, 10)})
    P.set_expr(so, smile=0.9, look=(0, -20))
    bpy.context.view_layer.update()
    pbx = P.box('phone_son', ph + Vector((0, 0.0, 0.02)), (0.07, 0.009, 0.14), '#2A2A34', bevel=0.005)
    pbx.rotation_euler = (math.radians(-35), 0, so.rotation_euler.z)
    d = P.cyl('dish', dish - Vector((0, 0, 0.02)), dish + Vector((0, 0, 0.03)), 0.14, '#E8E0D0')
    P.cyl('food', dish + Vector((0, 0, 0.02)), dish + Vector((0, 0, 0.05)), 0.11, '#C87840')
    for (cx, cy, rz) in ((-1.0, 0.02, 90), (0.30, 0.86, 0), (-0.40, 0.84, 0)):
        S.pbox('chair', (cx, cy, 0.24), (0.42, 0.42, 0.48), '#5A3428', rot=(0, 0, rz))
    lp = P.cyl('pendant', (0, 0, 1.75), (0, 0, 1.6), 0.18, '#C89A5A')
    R.point_light('pendant_light', (0, 0, 1.5), 90, '#FFB870', radius=0.15)
    R.area_light('fill', (-2.0, -2.2, 1.6), (0, 0, 0.9), 80, '#9C8FD0', size=2.0)
    R.area_light('rim', (1.8, 1.8, 1.8), (0, 0, 1.0), 60, '#FFB890', size=1.0)
    R.floor(col='#4A3A40'); R.backdrop(col='#5A4452', y=1.8)
    R.camera((-0.6, -2.6, 1.75), (-0.15, 0.25, 0.95), lens=36)
    rend('pose_dish')
    hand_cam(mo, 'hand.R', (0.05, -0.42, 0.22), lens=50, target_offset=(0.08, 0.05, 0.0))
    rend('hand_dish')


if __name__ == '__main__':
    what = sys.argv[1]
    spp = int(sys.argv[2]) if len(sys.argv) > 2 else 24
    dict(lineup=lineup, turn=turn, faces=faces, poses=poses)[what](spp)
    save_times(what)
