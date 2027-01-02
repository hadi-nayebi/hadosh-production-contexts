"""Poses by armature only (bone rotations and IK controls), plus the simple props each pose needs."""
import math
import numpy as np
import bpy
from mathutils import Vector, Matrix, Euler
import crig
import cmat
from ccore import mesh_object, quad_sphere


def Jp(rig, bone):
    """Posed bone head in world space."""
    return rig.matrix_world @ rig.pose.bones[bone].head


def J(rig, bone, end='head'):
    b = rig.data.bones[bone]
    v = b.head_local if end == 'head' else b.tail_local
    return rig.matrix_world @ v


def box(name, center, size, col, rough=0.7, rot_z=0.0, bevel=0.01):
    bpy.ops.mesh.primitive_cube_add(size=1.0, location=center)
    ob = bpy.context.object
    ob.name = name
    ob.scale = size
    ob.rotation_euler = (0, 0, math.radians(rot_z))
    if bevel:
        m = ob.modifiers.new('bev', 'BEVEL'); m.width = bevel; m.segments = 3
    ob.data.materials.append(cmat.flat_material(name, col, rough=rough))
    for c in ob.users_collection:
        pass
    return ob


def cyl(name, p0, p1, r, col, rough=0.6, verts=16):
    p0 = Vector(p0); p1 = Vector(p1)
    d = p1 - p0
    bpy.ops.mesh.primitive_cylinder_add(radius=r, depth=d.length, location=(p0 + p1) / 2, vertices=verts)
    ob = bpy.context.object
    ob.name = name
    ob.rotation_euler = d.to_track_quat('Z', 'Y').to_euler()
    ob.data.materials.append(cmat.flat_material(name, col, rough=rough))
    return ob


def chair(pos, seat_z=0.46, col='#6A4030', face=0.0):
    x, y = pos
    parts = [box('seat', (x, y, seat_z - 0.025), (0.44, 0.42, 0.05), col)]
    parts.append(box('back', (x, y + 0.21, seat_z + 0.28), (0.42, 0.04, 0.5), col))
    for dx in (-0.19, 0.19):
        for dy in (-0.18, 0.18):
            parts.append(cyl('leg', (x + dx, y + dy, 0), (x + dx, y + dy, seat_z - 0.05), 0.018, col))
    return parts


def desk(center, size=(1.2, 0.65), top_z=0.73, col='#7A5038'):
    x, y = center
    parts = [box('desk', (x, y, top_z - 0.02), (size[0], size[1], 0.04), col)]
    for dx in (-size[0] / 2 + 0.05, size[0] / 2 - 0.05):
        for dy in (-size[1] / 2 + 0.05, size[1] / 2 - 0.05):
            parts.append(cyl('dleg', (x + dx, y + dy, 0), (x + dx, y + dy, top_z - 0.04), 0.022, col))
    return parts


def laptop(center, top_z, open_deg=105, col='#8A8AA0', screen_col='#FFF0DC', screen_str=1.6):
    """Laptop with the user at +y (behind it) in its local frame: hinge on the far side (-y), screen facing +y."""
    x, y = center
    base = box('lap_base', (x, y, top_z + 0.009), (0.33, 0.23, 0.018), col, rough=0.35, bevel=0.004)
    kb = box('lap_keys', (x, y + 0.01, top_z + 0.0185), (0.28, 0.1, 0.002), '#3A3A48', rough=0.6, bevel=0)
    hinge = Vector((x, y - 0.115, top_z + 0.018))
    a = math.radians(open_deg)
    d = Vector((0, -math.cos(a), math.sin(a)))   # from hinge up along the lid, leaning away from the user
    lid = box('lap_lid', hinge + d * 0.11, (0.33, 0.010, 0.22), col, rough=0.35, bevel=0.004)
    lid.rotation_euler = (-(math.pi / 2 - a), 0, 0)
    scr = box('lap_screen', hinge + d * 0.11 + Vector((0, math.sin(a), math.cos(a))) * 0.0058, (0.30, 0.001, 0.19), '#F4E8D8', bevel=0)
    scr.rotation_euler = lid.rotation_euler
    scr.data.materials.clear(); scr.data.materials.append(cmat.emit_material('screen', screen_col, screen_str))
    return [base, kb, lid, scr]


def standing_base(rig):
    crig.reset_pose(rig)


def typing(rig, seat_z=0.47, desk_z=0.73, lean=10, head_down=14, look=-6):
    """Seated at a desk, both hands on the laptop keys, head tilted down toward the screen."""
    crig.reset_pose(rig)
    hip = J(rig, 'hips')
    pb = rig.pose.bones
    drop = hip.z - (seat_z + 0.085)
    pb['hips'].location = Vector((0, 0, 0))
    # hips bone local axes: Y up (along the bone), Z front -> translate in armature space via matrix
    M = pb['hips'].matrix.copy(); M.translation += Vector((0, 0.05, -drop))
    pb['hips'].matrix = M
    bpy.context.view_layer.update()
    crig.rot(rig, 'spine', x=lean * 0.5)
    crig.rot(rig, 'chest', x=lean * 0.5)
    crig.rot(rig, 'neck', x=head_down * 0.4)
    crig.rot(rig, 'head', x=head_down * 0.6, y=look, z=4)
    for side, sx in (('L', 1), ('R', -1)):
        crig.move_ik(rig, 'ik_foot.' + side, offset=(sx * 0.03, -0.30, 0.0))
        crig.move_ik(rig, 'pole_knee.' + side, offset=(sx * 0.05, -0.2, 0.0))
        tgt = Vector((sx * 0.085, -0.30, desk_z + 0.04))
        crig.move_ik(rig, 'ik_hand.' + side, target=tgt, aim=((-sx * 0.25, -1.0, -0.12), (sx * -0.05, 0.1, 1.0)))
        crig.move_ik(rig, 'pole_arm.' + side, offset=(sx * 0.35, 0.1, -0.3))
        crig.curl(rig, side, {'index': (22, 30, 18), 'middle': (20, 28, 16), 'ring': (24, 30, 16), 'pinky': (28, 30, 16),
                              'thumb': (5, 10, 10)}, spread={'index': 2, 'ring': -2, 'pinky': -5})
    bpy.context.view_layer.update()


def set_expr(rig, smile=0.0, open_=0.0, brow=0.0, blink=0.0, look=(0.0, 0.0), brow_tilt=0.0):
    """Face via shape keys (head and mouth) and bones (brows, lids, eyes)."""
    name = rig['design']
    for part in ('head', 'mouth'):
        ob = bpy.data.objects.get(f'{name}_{part}')
        if ob and ob.data.shape_keys:
            kb = ob.data.shape_keys.key_blocks
            kb['smile'].value = smile
            kb['open'].value = open_
    h = rig['height'] / rig.get('hr', 5.5)
    for side, sx in (('L', 1), ('R', -1)):
        pb = rig.pose.bones['brow.' + side]
        # brow bone: local Y forward, Z up -> raise = +Z in local space
        pb.location = Vector((0, 0, brow * 0.02 * h))
        pb.rotation_euler = Euler((0, math.radians(brow_tilt * sx), 0), 'XYZ')
        rig.pose.bones['lidU.' + side].rotation_euler = Euler((math.radians(-55 * blink), 0, 0), 'XYZ')
        rig.pose.bones['lidL.' + side].rotation_euler = Euler((math.radians(12 * blink), 0, 0), 'XYZ')
        rig.pose.bones['eye.' + side].rotation_euler = Euler((math.radians(look[1]), 0, math.radians(look[0])), 'XYZ')
    bpy.context.view_layer.update()


def idle(rig, variant=0):
    """Relaxed standing: arms down with soft elbows, weight on one leg, head tilt. Variants are fixed per character."""
    crig.reset_pose(rig)
    V = [dict(shift=1, tilt=6, turn=-8, arm=(0.05, 0.06)), dict(shift=-1, tilt=-5, turn=6, arm=(0.07, 0.04)),
         dict(shift=1, tilt=3, turn=10, arm=(0.04, 0.05))][variant % 3]
    pb = rig.pose.bones
    B = rig['height'] * (1 - 1 / rig.get('hr', 5.5))
    sh = V['shift']
    M = pb['hips'].matrix.copy(); M.translation += Vector((sh * 0.018, 0, -0.01)); pb['hips'].matrix = M
    bpy.context.view_layer.update()
    crig.rot(rig, 'hips', z=sh * 3)
    crig.rot(rig, 'spine', z=-sh * 2)
    crig.rot(rig, 'chest', z=-sh * 2, y=V['turn'] * 0.3)
    crig.rot(rig, 'neck', x=-2)
    crig.rot(rig, 'head', y=V['turn'] * 0.6, z=V['tilt'])
    for side, sx in (('L', 1), ('R', -1)):
        shv = Jp(rig, 'upperarm.' + side)
        a = V['arm'][0 if side == 'L' else 1]
        tgt = shv + Vector((sx * a * B, -0.02 * B, -0.405 * B))
        crig.move_ik(rig, 'ik_hand.' + side, target=tgt, aim=((sx * 0.08, -0.12, -1.0), (sx * 1.0, -0.25, 0.0)))
        crig.move_ik(rig, 'pole_arm.' + side, offset=(sx * 0.1, 0.1, 0.0))
        crig.curl(rig, side, {'index': (12, 18, 10), 'middle': (16, 22, 12), 'ring': (20, 24, 12), 'pinky': (24, 26, 12),
                              'thumb': (8, 12, 10)}, spread={'index': 3, 'pinky': -4})
    # weight leg straight under the hip; free leg relaxed, foot turned out a little
    crig.move_ik(rig, 'ik_foot.' + ('L' if sh > 0 else 'R'), offset=(sh * 0.01, 0.0, 0.0))
    free = 'R' if sh > 0 else 'L'
    crig.move_ik(rig, 'ik_foot.' + free, offset=(-sh * 0.02, -0.05, 0.0), rot_axis_angle=((0, 0, 1), -sh * 14))
    bpy.context.view_layer.update()


def bone_world(rig, bone):
    return rig.matrix_world @ rig.pose.bones[bone].matrix


def phone_prop(rig, side='R'):
    M = bone_world(rig, 'hand.' + side)
    ob = box('phone', (0, 0, 0), (0.072, 0.009, 0.15), '#2A2A34', rough=0.3, bevel=0.006)
    ob.matrix_world = M @ Matrix.Translation((0.0, 0.055, -0.03 if side == 'R' else -0.03))
    ob.scale = (0.07, 0.15, 0.009)   # width across the hand, length along it, thin through the palm
    bpy.context.view_layer.update()
    return ob


def phone_call(rig, rail_z=1.02):
    crig.reset_pose(rig)
    crig.rot(rig, 'spine', x=-3)
    crig.rot(rig, 'chest', x=-4, y=-6)
    crig.rot(rig, 'neck', x=-6)
    crig.rot(rig, 'head', x=-10, y=-6, z=-10)
    bpy.context.view_layer.update()
    # right hand at the ear with the phone, elbow down and forward (not behind the head)
    hd = Jp(rig, 'head')
    h = rig['height'] / rig.get('hr', 5.5)
    ear = hd + Vector((-0.42 * h, -0.02 * h, 0.22 * h))
    crig.move_ik(rig, 'ik_hand.R', target=ear + Vector((-0.075, 0.05, -0.13)), aim=((0.08, 0.05, 1.0), (-1.0, 0.0, 0.1)))
    crig.move_ik(rig, 'pole_arm.R', offset=(-0.2, -0.3, -0.6))
    crig.curl(rig, 'R', {'index': (25, 30, 15), 'middle': (35, 35, 18), 'ring': (42, 40, 20), 'pinky': (48, 40, 20),
                         'thumb': (20, 20, 20)})
    # left hand resting on the railing
    crig.move_ik(rig, 'ik_hand.L', target=Vector((0.17, -0.30, rail_z + 0.03)), aim=((0.1, -1.0, -0.35), (0.1, -0.2, 1.0)))
    crig.move_ik(rig, 'pole_arm.L', offset=(0.3, 0.1, -0.2))
    crig.curl(rig, 'L', {'index': (30, 40, 20), 'middle': (32, 42, 20), 'ring': (34, 42, 20), 'pinky': (36, 42, 20), 'thumb': (10, 10, 10)})
    crig.move_ik(rig, 'ik_foot.R', offset=(0.0, 0.06, 0.0), rot_axis_angle=((0, 0, 1), 12))
    bpy.context.view_layer.update()
    set_expr(rig, smile=0.35, open_=0.55, brow=0.4, look=(-8, 12))


def reading(rig, seat_z=0.45):
    """Seated, holding a page up into the lamp light in both hands, looking down at it."""
    crig.reset_pose(rig)
    pb = rig.pose.bones
    hip = J(rig, 'hips')
    drop = hip.z - (seat_z + 0.09)
    M = pb['hips'].matrix.copy(); M.translation += Vector((0, 0.08, -drop)); pb['hips'].matrix = M
    bpy.context.view_layer.update()
    crig.rot(rig, 'spine', x=-6)
    crig.rot(rig, 'chest', x=4)
    crig.rot(rig, 'neck', x=10)
    crig.rot(rig, 'head', x=10, z=4)
    for side, sx in (('L', 1), ('R', -1)):
        crig.move_ik(rig, 'ik_foot.' + side, offset=(sx * 0.05, -0.32, 0.0), rot_axis_angle=((0, 0, 1), sx * 8))
        crig.move_ik(rig, 'pole_knee.' + side, offset=(sx * 0.1, -0.2, 0.0))
    bpy.context.view_layer.update()
    hd = Jp(rig, 'head')
    page_c = hd + Vector((0, -0.47, -0.19))
    for side, sx in (('L', 1), ('R', -1)):
        tgt = page_c + Vector((sx * 0.115, 0.01, -0.06))
        crig.move_ik(rig, 'ik_hand.' + side, target=tgt, aim=((-sx * 0.2, -0.35, 1.0), (sx * 0.9, 0.35, 0.1)))
        crig.move_ik(rig, 'pole_arm.' + side, offset=(sx * 0.3, 0.0, -0.4))
        crig.curl(rig, side, {'index': (20, 25, 10), 'middle': (30, 35, 15), 'ring': (40, 40, 18), 'pinky': (45, 40, 18),
                              'thumb': (-5, 15, 15)})
    bpy.context.view_layer.update()
    set_expr(rig, smile=0.15, blink=0.35, look=(0, -22))
    page = box('page', page_c + Vector((0, 0.0, 0.0)), (0.21, 0.003, 0.29), '#F2EADA', rough=0.9, bevel=0)
    page.rotation_euler = (math.radians(-36), 0, 0)
    return page


def writing(rig, board_x=-0.40, mark_y=-0.14):
    """Standing beside a board on her right (plane x = board_x, facing her), writing with the right hand;
    the written line runs ahead of her along the board; she looks at the word she writes (KF26 staging)."""
    crig.reset_pose(rig)
    crig.rot(rig, 'spine', y=-5)
    crig.rot(rig, 'chest', x=-3, y=-8)
    crig.rot(rig, 'neck', x=-5, y=-8)
    crig.rot(rig, 'head', x=-6, y=-16, z=-5)
    bpy.context.view_layer.update()
    hd = Jp(rig, 'head')
    tgt = Vector((board_x + 0.10, mark_y + 0.02, hd.z + 0.02))
    crig.move_ik(rig, 'ik_hand.R', target=tgt, aim=((-0.75, -0.45, 0.45), (0.6, -0.2, 0.75)))
    crig.move_ik(rig, 'pole_arm.R', offset=(0.1, 0.35, -0.5))
    crig.curl(rig, 'R', {'index': (35, 30, 15), 'middle': (50, 45, 20), 'ring': (60, 50, 22), 'pinky': (65, 50, 22),
                         'thumb': (25, 20, 15)})
    shv = Jp(rig, 'upperarm.L')
    B = rig['height'] * (1 - 1 / rig.get('hr', 5.5))
    crig.move_ik(rig, 'ik_hand.L', target=shv + Vector((0.05 * B, -0.03 * B, -0.40 * B)), aim=((0.08, -0.1, -1.0), (1.0, -0.2, 0.0)))
    crig.curl(rig, 'L', {'index': (14, 18, 10), 'middle': (18, 22, 12), 'ring': (22, 24, 12), 'pinky': (26, 26, 12), 'thumb': (8, 12, 10)})
    crig.move_ik(rig, 'ik_foot.R', offset=(-0.03, -0.06, 0.0), rot_axis_angle=((0, 0, 1), -14))
    bpy.context.view_layer.update()
    set_expr(rig, smile=0.6, brow=0.2, look=(0, 4))
    M = bone_world(rig, 'hand.R')
    grip = M @ Vector((0.0, 0.07, -0.035))             # between thumb and index
    tip = Vector((board_x + 0.004, grip.y - 0.01, grip.z + 0.01))   # on the board surface
    d = (grip - tip).normalized()
    mk = cyl('marker', tip + d * 0.012, tip + d * 0.135, 0.0095, '#E8E4DC')
    cap = cyl('marker_cap', tip + d * 0.002, tip + d * 0.014, 0.005, '#C8502A')
    return [mk, cap]


def seated(rig, seat_z=0.46, table_dy=-0.45):
    crig.reset_pose(rig)
    pb = rig.pose.bones
    hip = J(rig, 'hips')
    drop = hip.z - (seat_z + 0.085)
    M = pb['hips'].matrix.copy(); M.translation += Vector((0, 0.05, -drop)); pb['hips'].matrix = M
    bpy.context.view_layer.update()
    for side, sx in (('L', 1), ('R', -1)):
        crig.move_ik(rig, 'ik_foot.' + side, offset=(sx * 0.03, -0.32, 0.0))
        crig.move_ik(rig, 'pole_knee.' + side, offset=(sx * 0.05, -0.2, 0.0))
    bpy.context.view_layer.update()


def pass_dish(rig, dish_world, giving=True):
    """Seated at the table; both hands hold the dish (giving) or reach for it (receiving). dish_world: dish centre."""
    seated(rig)
    crig.rot(rig, 'spine', x=8)
    crig.rot(rig, 'chest', x=6)
    bpy.context.view_layer.update()
    inv = rig.matrix_world.inverted()
    dl = inv @ Vector(dish_world)
    for side, sx in (('L', 1), ('R', -1)):
        tgt = rig.matrix_world @ (dl + Vector((sx * 0.14, 0.02, -0.005)))
        aim_y = rig.matrix_world.to_3x3() @ Vector((-sx * 0.55, -1.0, 0.05))
        aim_z = rig.matrix_world.to_3x3() @ Vector((sx * 0.9, 0.0, 0.5))
        crig.move_ik(rig, 'ik_hand.' + side, target=tgt, aim=(aim_y, aim_z))
        crig.move_ik(rig, 'pole_arm.' + side, offset=(sx * 0.35, 0.1, -0.35))
        crig.curl(rig, side, {'index': (15, 20, 10), 'middle': (18, 22, 12), 'ring': (22, 24, 12), 'pinky': (26, 26, 12),
                              'thumb': (-10, 5, 5)})
    bpy.context.view_layer.update()
