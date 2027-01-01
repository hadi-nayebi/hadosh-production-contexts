"""Armature (FK spine/neck/head/fingers, IK arms and legs with poles, eye/lid/brow bones), per-part weights
by bone-segment distance restricted to the bones that part may follow, and posing helpers."""
import math
import numpy as np
import bpy
from mathutils import Matrix, Vector, Euler, Quaternion

FINGER_NAMES = ['index', 'middle', 'ring', 'pinky']


def nrm(v):
    v = np.asarray(v, float)
    return v / np.linalg.norm(v)


def build_armature(d, J, head_info, hand_info, coll):
    name = d['name']
    arm = bpy.data.armatures.new(name + '_rig')
    ob = bpy.data.objects.new(name + '_rig', arm)
    coll.objects.link(ob)
    arm.display_type = 'STICK'
    bpy.context.view_layer.objects.active = ob
    bpy.ops.object.mode_set(mode='EDIT')
    eb = arm.edit_bones
    h = J['h']; B = J['B']

    def bone(nm, head, tail, parent=None, roll_to=None, connect=False, deform=True):
        b = eb.new(nm)
        b.head = Vector(head); b.tail = Vector(tail)
        if roll_to is not None:
            b.align_roll(Vector(roll_to))
        if parent:
            b.parent = eb[parent]
            b.use_connect = connect
        b.use_deform = deform
        return b
    FRONT = (0, -1, 0)
    bone('root', (0, 0, 0), (0, 0.25 * B, 0), roll_to=(0, 0, 1), deform=False)
    bone('hips', J['pelvis'], J['waist'], 'root', roll_to=FRONT)
    bone('spine', J['waist'], J['chest'], 'hips', roll_to=FRONT, connect=True)
    bone('chest', J['chest'], J['neck_base'], 'spine', roll_to=FRONT, connect=True)
    bone('neck', J['neck_base'], J['neck_top'], 'chest', roll_to=FRONT, connect=True)
    bone('head', J['neck_top'], J['head_top'], 'neck', roll_to=FRONT, connect=True)
    W = head_info['W']
    for e in head_info['eyes']:
        s = e['side']; c = W(e['center'][None, :])[0]
        bone('eye.' + s, c, c + np.array([0, -0.12 * h, 0]), 'head', roll_to=(0, 0, 1))
        bone('lidU.' + s, c, c + np.array([0, -0.10 * h, 0.02 * h]), 'head', roll_to=(0, 0, 1))
        bone('lidL.' + s, c, c + np.array([0, -0.10 * h, -0.02 * h]), 'head', roll_to=(0, 0, 1))
    for br in head_info['brows']:
        s = br['side']; c = W(br['pos'][None, :])[0]
        bone('brow.' + s, c, c + np.array([0, -0.06 * h, 0]), 'head', roll_to=(0, 0, 1))
    bones_w, dors, tdors = hand_info
    for side, sx in (('L', 1), ('R', -1)):
        mir = np.array([sx, 1, 1])
        def m(p):
            return np.asarray(p) * mir
        bone('clav.' + side, J['clav_root.' + side], J['shoulder.' + side], 'chest', roll_to=(0, 0, 1))
        bone('upperarm.' + side, J['shoulder.' + side], J['elbow.' + side], 'clav.' + side, roll_to=(0, 1, 0))
        bone('forearm.' + side, J['elbow.' + side], J['wrist.' + side], 'upperarm.' + side, roll_to=(0, 1, 0), connect=True)
        Mh = J['handM.' + side]
        hand_tail = J['wrist.' + side] + Mh[:, 0] * 0.42 * J['handL']
        dz = Mh[:, 2]
        bone('hand.' + side, J['wrist.' + side], hand_tail, 'forearm.' + side, roll_to=dz, connect=True)
        dz_side = dors if side == 'L' else dors * np.array([-1, 1, 1])
        td_side = tdors if side == 'L' else tdors * np.array([-1, 1, 1])
        for fn in FINGER_NAMES:
            pts = bones_w[fn] if side == 'L' else bones_w[fn] * mir
            par = 'hand.' + side
            for k, seg in enumerate(('1', '2', '3')):
                nm = f'{fn}{seg}.{side}'
                bone(nm, pts[k], pts[k + 1], par, roll_to=dz_side, connect=(k > 0))
                par = nm
        T = bones_w['thumb'] if side == 'L' else bones_w['thumb'] * mir
        par = 'hand.' + side
        for k, seg in enumerate(('1', '2', '3')):
            nm = f'thumb{seg}.{side}'
            bone(nm, T[k], T[k + 1], par, roll_to=td_side, connect=(k > 0))
            par = nm
        bone('thigh.' + side, J['hip.' + side], J['knee.' + side], 'hips', roll_to=FRONT)
        bone('shin.' + side, J['knee.' + side], J['ankle.' + side], 'thigh.' + side, roll_to=FRONT, connect=True)
        bone('foot.' + side, J['ankle.' + side], J['ball.' + side], 'shin.' + side, roll_to=(0, 0, 1), connect=True)
        bone('toe.' + side, J['ball.' + side], J['toe.' + side], 'foot.' + side, roll_to=(0, 0, 1), connect=True)
        # IK controls (non-deforming), children of root
        bone('ik_hand.' + side, J['wrist.' + side], hand_tail, 'root', roll_to=dz, deform=False)
        bone('pole_arm.' + side, J['elbow.' + side] + np.array([sx * 0.05 * B, 0.35 * B, 0]),
             J['elbow.' + side] + np.array([sx * 0.05 * B, 0.40 * B, 0]), 'root', deform=False)
        bone('ik_foot.' + side, J['ankle.' + side], J['ball.' + side], 'root', roll_to=(0, 0, 1), deform=False)
        bone('pole_knee.' + side, J['knee.' + side] + np.array([0, -0.45 * B, 0]),
             J['knee.' + side] + np.array([0, -0.50 * B, 0]), 'root', deform=False)
    bpy.ops.object.mode_set(mode='OBJECT')
    pb = ob.pose.bones
    for p in pb:
        p.rotation_mode = 'XYZ'
    for side in ('L', 'R'):
        c = pb['forearm.' + side].constraints.new('IK')
        c.target = ob; c.subtarget = 'ik_hand.' + side
        c.pole_target = ob; c.pole_subtarget = 'pole_arm.' + side
        c.chain_count = 2
        cr = pb['hand.' + side].constraints.new('COPY_ROTATION')
        cr.target = ob; cr.subtarget = 'ik_hand.' + side
        c2 = pb['shin.' + side].constraints.new('IK')
        c2.target = ob; c2.subtarget = 'ik_foot.' + side
        c2.pole_target = ob; c2.pole_subtarget = 'pole_knee.' + side
        c2.chain_count = 2
        cr2 = pb['foot.' + side].constraints.new('COPY_ROTATION')
        cr2.target = ob; cr2.subtarget = 'ik_foot.' + side
        calibrate_pole(ob, c, 'upperarm.' + side, 'forearm.' + side)
        calibrate_pole(ob, c2, 'thigh.' + side, 'shin.' + side)
    return ob


def calibrate_pole(ob, con, b1, b2):
    """Pick the pole angle that leaves the rest pose unchanged."""
    rest = ob.data.bones[b2].head_local.copy()
    rest_t = ob.data.bones[b2].tail_local.copy()
    best = None
    for deg in range(-180, 180, 5):
        con.pole_angle = math.radians(deg)
        bpy.context.view_layer.update()
        p = ob.pose.bones[b2]
        err = (p.head - rest).length + (p.tail - rest_t).length
        if best is None or err < best[0]:
            best = (err, deg)
    con.pole_angle = math.radians(best[1])
    bpy.context.view_layer.update()
    return best

# ---------------------------------------------------------------- weights


def seg_dist(P, a, b):
    a = np.asarray(a); b = np.asarray(b)
    ab = b - a
    t = np.clip(((P - a) @ ab) / max(ab @ ab, 1e-12), 0, 1)
    return np.linalg.norm(P - (a + t[:, None] * ab), axis=1)


def dist_weights(P, arm_ob, bone_factors, power=4.0, top=3, eps=0.003):
    names = list(bone_factors)
    D = np.stack([seg_dist(P, np.array(arm_ob.data.bones[n].head_local), np.array(arm_ob.data.bones[n].tail_local)) for n in names], 1)
    Wt = np.array([bone_factors[n] for n in names])[None, :] / (D + eps) ** power
    if len(names) > top:
        idx = np.argsort(-Wt, axis=1)[:, top:]
        np.put_along_axis(Wt, idx, 0.0, axis=1)
    Wt /= Wt.sum(1, keepdims=True)
    return names, Wt


def assign(ob, names, Wt, mask=None):
    for k, n in enumerate(names):
        vg = ob.vertex_groups.get(n) or ob.vertex_groups.new(name=n)
        w = Wt[:, k]
        idx = np.nonzero((w > 1e-4) & (mask if mask is not None else True))[0]
        for i in idx:
            vg.add([int(i)], float(w[i]), 'REPLACE')


def verts_of(ob):
    me = ob.data
    P = np.zeros(len(me.vertices) * 3)
    me.vertices.foreach_get('co', P)
    return P.reshape(-1, 3)


def attr_of(ob, name):
    a = ob.data.attributes[name]
    v = np.zeros(len(a.data))
    a.data.foreach_get('value', v)
    return v


def weight_part(ob, tag, arm_ob, hp=None, W_inv=None):
    P = verts_of(ob)
    sides = (('L', P[:, 0] >= 0), ('R', P[:, 0] < 0))
    if tag == 'torso':
        assign(ob, *dist_weights(P, arm_ob, {'hips': 1, 'spine': 1, 'chest': 1, 'neck': 0.4, 'clav.L': 0.6, 'clav.R': 0.6}))
    elif tag == 'neck':
        assign(ob, *dist_weights(P, arm_ob, {'chest': 1.0, 'neck': 0.7, 'clav.L': 0.3, 'clav.R': 0.3}))
    elif tag == 'pelvis':
        assign(ob, *dist_weights(P, arm_ob, {'hips': 1.0, 'spine': 0.6, 'thigh.L': 0.35, 'thigh.R': 0.35}))
    elif tag == 'skirt':
        assign(ob, *dist_weights(P, arm_ob, {'hips': 1.0, 'spine': 0.5, 'thigh.L': 0.55, 'thigh.R': 0.55}, power=2.5))
    elif tag == 'head':
        L = W_inv(P)
        eff = L[:, 2] + 2.0 * np.maximum(0, -L[:, 1] - 0.05)
        wh = np.clip((eff + 0.05) / 0.20, 0, 1)
        wh = wh * wh * (3 - 2 * wh)
        assign(ob, ['head', 'neck'], np.stack([wh, 1 - wh], 1))
    else:
        for side, m in sides:
            if tag == 'sleeves':
                f = {'clav.' + side: 0.5, 'upperarm.' + side: 1, 'forearm.' + side: 1, 'hand.' + side: 0.25}
            elif tag == 'legs':
                f = {'hips': 0.3, 'thigh.' + side: 1, 'shin.' + side: 1, 'foot.' + side: 0.4}
            elif tag == 'shins':
                f = {'thigh.' + side: 0.6, 'shin.' + side: 1, 'foot.' + side: 0.4}
            elif tag == 'forearms':
                f = {'upperarm.' + side: 0.8, 'forearm.' + side: 1, 'hand.' + side: 0.6}
            elif tag == 'shoes':
                f = {'foot.' + side: 1.0, 'toe.' + side: 0.8}
            elif tag == 'hands':
                continue
            else:
                raise ValueError(tag)
            names, Wt = dist_weights(P[m], arm_ob, f)
            full = np.zeros((len(P), len(names))); full[m] = Wt
            assign(ob, names, full, mask=m)
        if tag == 'hands':
            lab = attr_of(ob, 'hpart').astype(int)
            for side, m in sides:
                groups = {0: {'hand.' + side: 1.0, 'index1.' + side: 0.25, 'middle1.' + side: 0.25, 'ring1.' + side: 0.25,
                              'pinky1.' + side: 0.25, 'thumb1.' + side: 0.5}}
                for k, fn in enumerate(FINGER_NAMES):
                    groups[k + 1] = {'hand.' + side: 0.6, f'{fn}1.{side}': 1, f'{fn}2.{side}': 1, f'{fn}3.{side}': 1}
                groups[5] = {'hand.' + side: 0.5, f'thumb1.{side}': 1, f'thumb2.{side}': 1, f'thumb3.{side}': 1}
                for k, f in groups.items():
                    mm = m & (lab == k)
                    if not mm.any():
                        continue
                    names, Wt = dist_weights(P[mm], arm_ob, f, power=5)
                    full = np.zeros((len(P), len(names))); full[mm] = Wt
                    assign(ob, names, full, mask=mm)


def rigid(ob, bone_name):
    vg = ob.vertex_groups.new(name=bone_name)
    vg.add(list(range(len(ob.data.vertices))), 1.0, 'REPLACE')


def bind(ob, arm_ob):
    ob.parent = arm_ob
    mod = ob.modifiers.new('Armature', 'ARMATURE')
    mod.object = arm_ob
    i = ob.modifiers.find('Armature')
    if i > 0:
        ob.modifiers.move(i, 0)


# ---------------------------------------------------------------- posing


def set_world(arm_ob, bone_name, M4):
    pb = arm_ob.pose.bones[bone_name]
    pb.matrix = arm_ob.matrix_world.inverted() @ M4
    bpy.context.view_layer.update()


def rot(arm_ob, bone_name, x=0, y=0, z=0):
    pb = arm_ob.pose.bones[bone_name]
    pb.rotation_euler = Euler((math.radians(x), math.radians(y), math.radians(z)), 'XYZ')


def reset_pose(arm_ob):
    for pb in arm_ob.pose.bones:
        pb.location = (0, 0, 0)
        pb.rotation_euler = (0, 0, 0)
        pb.rotation_quaternion = (1, 0, 0, 0)
        pb.scale = (1, 1, 1)
    bpy.context.view_layer.update()


def move_ik(arm_ob, bone_name, offset=(0, 0, 0), target=None, rot_axis_angle=None, aim=None):
    """Move an IK control in world space (from rest). target: absolute world head position. aim: (x_dir, z_dir)
    world vectors for the control's local Y (along the hand) and Z (back of hand)."""
    b = arm_ob.data.bones[bone_name]
    M = b.matrix_local.copy()
    inv = arm_ob.matrix_world.inverted()
    head = (inv @ Vector(target)) if target is not None else M.translation + Vector(offset)
    if aim is not None:
        R3 = inv.to_3x3()
        y = (R3 @ Vector(aim[0])).normalized(); z0 = R3 @ Vector(aim[1])
        z = (z0 - z0.dot(y) * y).normalized()
        x = y.cross(z)
        R = Matrix((x, y, z)).transposed()
        M = R.to_4x4()
    elif rot_axis_angle is not None:
        ax, ang = rot_axis_angle
        M = (Matrix.Rotation(math.radians(ang), 4, Vector(ax)) @ M.to_3x3().to_4x4())
    M.translation = head
    set_world(arm_ob, bone_name, arm_ob.matrix_world @ M)


def curl(arm_ob, side, amounts, spread=None):
    """amounts: dict finger -> (deg1, deg2, deg3) curl toward the palm."""
    for fn, degs in amounts.items():
        for k, dgr in enumerate(degs):
            nm = f'{fn}{k + 1}.{side}'
            pb = arm_ob.pose.bones[nm]
            sp = (spread or {}).get(fn, 0.0) if k == 0 else 0.0
            pb.rotation_euler = Euler((math.radians(-dgr), 0, math.radians(sp)), 'XYZ')
