"""Layout cast (06-layout): the nine rigged characters linked read-only (library overrides), placed and acted.

Each character: collection CH_<name> from 04-style/characters/blend/<name>.blend, overridden so its rig can be posed
and keyed; object colours from the design sheet (designs.md) so the layout reads who is who; poses from the character
team's helpers (cposes.py), computed with the rig at the origin (the helpers work in the rig's own frame: it faces
-y) and keyed on the bones, then the rig object is placed in the world. Props are parented to hand bones.
Facial shape keys live on linked meshes (not overridable here), so expressions are carried by the head, brows, lids
and eyes (bones) only; the smile is for the animation stage.
"""
import math
import bpy
from mathutils import Vector, Matrix, Euler
import lw_common as C

import crig      # noqa: E402  (character team's rig helpers, read-only)
import cposes    # noqa: E402

PAL = {
    'her': ('#EDBFA0', '#5E8C7E', '#3C4360', '#2A1A16'),
    'neighbour': ('#B97E5C', '#D98A8A', '#5A3550', '#1E1616'),
    'grandfather': ('#E2A88E', '#B8925E', '#6A6A72', '#BEB8B0'),
    'father': ('#C58E6A', '#B05A3C', '#3A4258', '#2A1E1C'),
    'mother': ('#D9A07E', '#4E7A94', '#5A5660', '#5A2E22'),
    'son': ('#C9946E', '#E0AE3E', '#40506E', '#3A2820'),
    'team_writer': ('#F0C2A4', '#6A3048', '#33343F', '#9A4A2A'),
    'team_reader': ('#D8A27E', '#E6DCC6', '#5E4E44', '#3A2A22'),
    'team_coder': ('#8E5E44', '#4A6A9A', '#55565E', '#1E1818'),
}
RIGS = {}


def _set_expr_bones(rig, smile=0.0, open_=0.0, brow=0.0, blink=0.0, look=(0.0, 0.0), brow_tilt=0.0):
    for side in ('L', 'R'):
        pb = rig.pose.bones['brow.' + side]
        pb.location = Vector((0, 0, 0.004 * brow))
        rig.pose.bones['lidU.' + side].rotation_euler = Euler((math.radians(-55 * blink), 0, 0), 'XYZ')
        rig.pose.bones['lidL.' + side].rotation_euler = Euler((math.radians(12 * blink), 0, 0), 'XYZ')
        rig.pose.bones['eye.' + side].rotation_euler = Euler((math.radians(look[1]), 0, math.radians(look[0])), 'XYZ')


cposes.set_expr = _set_expr_bones          # shape keys sit on linked meshes: bones only in layout


def link(name):
    f = C.CHARS + '/blend/%s.blend' % name
    with bpy.data.libraries.load(f, link=True) as (src, dst):
        dst.collections = ['CH_' + name]
    col = dst.collections[0]
    sc = bpy.context.scene
    parent = bpy.data.collections.get('cast') or bpy.data.collections.new('cast')
    if parent.name not in sc.collection.children:
        sc.collection.children.link(parent)
    parent.children.link(col)
    ov = col.override_hierarchy_create(sc, bpy.context.view_layer)
    try:
        parent.children.unlink(col)
    except RuntimeError:
        pass
    rig = [o for o in ov.all_objects if o.type == 'ARMATURE'][0]
    rig.override_library.is_system_override = False
    skin, top, bottom, hair = PAL[name]
    for o in ov.all_objects:
        part = o.name.split('_rig')[0]
        p = o.name.lower()
        c = top
        if any(k in p for k in ('head', 'ear.', 'hands', 'forearms', 'lid', 'shins', 'nose')):
            c = skin
        elif 'mouth' in p:
            c = '#C07868'
        elif any(k in p for k in ('hair', 'brow')):
            c = hair
        elif any(k in p for k in ('pelvis', 'trouser', 'skirt')):
            c = bottom
        elif 'shoes' in p:
            c = '#3A3038'
        elif 'shirtcollar' in p:
            c = '#E8E0D0'
        elif 'catch' in p:
            c = '#FFFFFF'
        elif 'eye.' in p:
            c = '#2A2024'
        elif 'glasses' in p:
            c = '#3A3040'
        o.color = C.hexc(c)
    RIGS[name] = rig
    return rig


def key_all(rig, frame):
    for pb in rig.pose.bones:
        pb.keyframe_insert('location', frame=frame)
        if pb.rotation_mode == 'QUATERNION':
            pb.keyframe_insert('rotation_quaternion', frame=frame)
        else:
            pb.keyframe_insert('rotation_euler', frame=frame)


def pose(rig, frame, fn, *a, **kw):
    """apply a pose helper with the rig at the origin and key every bone at the frame"""
    M = rig.matrix_world.copy()
    rig.matrix_world = Matrix.Identity(4)
    bpy.context.view_layer.update()
    before = set(bpy.data.objects.keys())
    fn(rig, *a, **kw)
    bpy.context.view_layer.update()
    key_all(rig, frame)
    for nm in set(bpy.data.objects.keys()) - before:      # the helpers add their own props; the layout parents its own
        bpy.data.objects.remove(bpy.data.objects[nm], do_unlink=True)
    rig.matrix_world = M
    bpy.context.view_layer.update()


def place(rig, x, y, z, face_deg):
    """face_deg: the direction the person faces, as a bearing (0 north, 90 east); the rig faces its own -y"""
    rig.location = (x, y, z)
    # rig -y -> bearing b: rotation about z by theta where (sin th, -cos th) = (sin b, cos b) -> th = 180 - b
    rig.rotation_euler = (0, 0, math.radians(180.0 - face_deg))


def prop_on_hand(rig, name, size, color, bone='hand.R', offset=(0, 0.06, -0.03), rot=(0, 0, 0)):
    me = bpy.data.meshes.new(name)
    sx, sy, sz = size[0] / 2, size[1] / 2, size[2] / 2
    V = [(-sx, -sy, -sz), (sx, -sy, -sz), (sx, sy, -sz), (-sx, sy, -sz), (-sx, -sy, sz), (sx, -sy, sz), (sx, sy, sz), (-sx, sy, sz)]
    F = [[0, 3, 2, 1], [4, 5, 6, 7], [0, 1, 5, 4], [1, 2, 6, 5], [2, 3, 7, 6], [3, 0, 4, 7]]
    me.from_pydata(V, [], F)
    ob = bpy.data.objects.new(name, me)
    ob.color = C.hexc(color)
    (bpy.data.collections.get('props') or _coll('props')).objects.link(ob)
    ob.parent = rig
    ob.parent_type = 'BONE'
    ob.parent_bone = bone
    # bone parenting puts the child at the bone's tail; offsets are in the bone's frame
    ob.location = offset
    ob.rotation_euler = rot
    return ob


def _coll(name):
    c = bpy.data.collections.new(name)
    bpy.context.scene.collection.children.link(c)
    return c


def F(t):
    return int(round(C.t2f(t)))


# ------------------------------------------------------------------ acting, per character
def her():
    rig = link('her')
    fz = 19.75
    place(rig, 0.2, 56.95, fz, 180.0)                 # faces south, to the window and her laptop
    # typing through the opening beat; Enter at 1.7 s; stops and looks up at the answer at 44.6
    for k, t in enumerate([0.0, 0.5, 1.0, 1.5, 1.75, 2.3, 3.0]):
        pose(rig, F(t), cposes.typing, seat_z=0.47, desk_z=0.71, lean=10, head_down=14 + 3 * (k % 2), look=-6 + 4 * (k % 2))
    pose(rig, F(6.0), cposes.typing, seat_z=0.47, desk_z=0.71, lean=8, head_down=10, look=0)
    for k, t in enumerate([40.0, 42.0, 43.0, 43.6]):
        pose(rig, F(t), cposes.typing, seat_z=0.47, desk_z=0.71, lean=10, head_down=14 + 3 * (k % 2), look=-4)
    pose(rig, F(44.4), cposes.typing, seat_z=0.47, desk_z=0.71, lean=4, head_down=2, look=-14)   # looks up-left at the answer
    pose(rig, F(45.6), cposes.typing, seat_z=0.47, desk_z=0.71, lean=2, head_down=-2, look=-18)
    # Act 4: she holds her phone in both hands, types, the word lifts off it (137.6-138.3)
    for t, hd in ((133.0, 14), (136.6, 12), (137.4, 16), (138.1, 4), (139.5, 0)):
        pose(rig, F(t), phone_hold, head_down=hd)
    ph = prop_on_hand(rig, 'her_phone', (0.075, 0.15, 0.009), '#DDEAF2', bone='hand.R', offset=(0.02, 0.05, -0.02))
    ph.hide_render = True
    ph.keyframe_insert('hide_render', frame=1)
    ph.hide_render = False
    ph.keyframe_insert('hide_render', frame=F(120.0))
    return rig


def phone_hold(rig, head_down=12):
    """seated at her desk, both hands holding a phone in front of the chest, thumbs on the screen"""
    cposes.seated(rig, seat_z=0.47)
    crig.rot(rig, 'spine', x=4)
    crig.rot(rig, 'neck', x=head_down * 0.5)
    crig.rot(rig, 'head', x=head_down * 0.5)
    bpy.context.view_layer.update()
    hd = cposes.Jp(rig, 'head')
    c = hd + Vector((0, -0.34, -0.32))
    for side, sx in (('L', 1), ('R', -1)):
        crig.move_ik(rig, 'ik_hand.' + side, target=c + Vector((sx * 0.05, 0.0, 0.0)), aim=((-sx * 0.3, -0.5, 1.0), (sx * 0.9, 0.4, 0.1)))
        crig.move_ik(rig, 'pole_arm.' + side, offset=(sx * 0.3, 0.1, -0.4))
        crig.curl(rig, side, {'index': (30, 35, 15), 'middle': (40, 40, 18), 'ring': (45, 40, 18), 'pinky': (50, 40, 18),
                              'thumb': (0, 10, 10)})
    bpy.context.view_layer.update()


def neighbour():
    rig = link('neighbour')
    place(rig, -1.9, 54.35, 19.75, 150.0)            # on the balcony, 3/4 to the south-east (toward the camera's side)
    for k, t in enumerate([43.5, 45.4, 45.9, 46.4, 46.9, 47.6, 49.0]):
        pose(rig, F(t), talk, nod=(k % 2) * 6.0)
    prop_on_hand(rig, 'nb_phone', (0.07, 0.15, 0.009), '#2A2A34', bone='hand.R', offset=(0.0, 0.055, -0.03))
    return rig


def talk(rig, nod=0.0):
    cposes.phone_call(rig, rail_z=1.0)
    crig.rot(rig, 'head', x=-10 + nod, y=-6, z=-10)
    bpy.context.view_layer.update()


def grandfather():
    rig = link('grandfather')
    place(rig, -3.9, 56.95, 19.75, 150.0)             # armchair by his window, facing south-east into the lamp and window light
    pose(rig, F(44.0), cposes.reading, seat_z=0.44)
    pose(rig, F(47.2), cposes.reading, seat_z=0.44)
    pose(rig, F(48.6), lift_card, up=0.06, head=4)     # letter lowered, the summary read
    pose(rig, F(49.4), lift_card, up=0.14, head=-4)    # the postcard raised to the lamp
    pose(rig, F(51.2), lift_card, up=0.16, head=-10)   # he reads the English, head up
    pose(rig, F(53.0), lift_card, up=0.12, head=-6)
    letter = prop_on_hand(rig, 'gf_letter', (0.21, 0.29, 0.004), '#F2EADA', bone='hand.L', offset=(-0.09, 0.08, -0.03))
    card = prop_on_hand(rig, 'gf_card', (0.15, 0.10, 0.004), '#E8C89A', bone='hand.R', offset=(0.04, 0.07, -0.03))
    for ob, on, off in ((letter, 43.0, 48.9), (card, 48.9, 60.0)):
        ob.hide_render = True
        ob.keyframe_insert('hide_render', frame=1)
        ob.hide_render = False
        ob.keyframe_insert('hide_render', frame=F(on))
        ob.hide_render = True
        ob.keyframe_insert('hide_render', frame=F(off))
    return rig


def lift_card(rig, up=0.1, head=0.0):
    cposes.reading(rig, seat_z=0.44)
    for side, sx in (('L', 1), ('R', -1)):
        b = rig.pose.bones['ik_hand.' + side]
        M = b.matrix.copy()
        M.translation += Vector((0, 0, up))
        b.matrix = M
    crig.rot(rig, 'head', x=10 + head, z=4)
    bpy.context.view_layer.update()


def family():
    fz = 16.7
    son = link('son')
    place(son, -0.55, 57.4, fz, 270.0)                 # east end of the table, facing west; his phone toward the camera side
    for t, hd in ((130.0, 14), (134.2, 16), (134.9, 8), (136.5, 12)):
        pose(son, F(t), phone_hold, head_down=hd)
    prop_on_hand(son, 'son_phone', (0.07, 0.14, 0.009), '#DDEAF2', bone='hand.R', offset=(0.02, 0.05, -0.02))
    mother = link('mother')
    place(mother, -2.65, 57.35, fz, 90.0)              # west end facing east: glances at the boy's phone
    pose(mother, F(130.0), seat_look, look=0)
    pose(mother, F(134.8), seat_look, look=12)
    pose(mother, F(136.4), seat_look, look=-6)
    father = link('father')
    place(father, -1.6, 57.95, fz, 180.0)              # north side facing south, passes the dish across on "live through it"
    dish_rest = Vector((-0.25, -0.35, 0.78))           # in his own frame (origin at his feet, facing -y)
    pose(father, F(130.0), cposes.pass_dish, dish_rest)
    pose(father, F(135.2), cposes.pass_dish, dish_rest)
    pose(father, F(135.9), cposes.pass_dish, dish_rest + Vector((0.45, -0.1, 0.06)))
    pose(father, F(137.0), cposes.pass_dish, dish_rest + Vector((0.55, -0.1, 0.02)))
    prop_on_hand(father, 'dish', (0.26, 0.26, 0.06), '#F0E6D6', bone='hand.R', offset=(0.13, 0.06, -0.04))
    return son, mother, father


def seat_look(rig, look=0.0):
    cposes.seated(rig)
    crig.rot(rig, 'head', y=look, x=6)
    crig.rot(rig, 'chest', y=look * 0.3)
    bpy.context.view_layer.update()
    for side, sx in (('L', 1), ('R', -1)):
        crig.move_ik(rig, 'ik_hand.' + side, target=Vector((sx * 0.16, -0.36, 0.78)), aim=((-sx * 0.2, -1.0, 0.0), (0.0, 0.0, 1.0)))


def team():
    # the reader at the desk under the east office window, facing west; lifts the printout into the window light on
    # "Attention" (89.4-90.4); the page turns toward the window (south-east) as it rises
    rd = link('team_reader')
    place(rd, -1350.75, -7.05, 7.0, 270.0)
    pose(rd, F(84.0), cposes.reading, seat_z=0.45)
    pose(rd, F(89.3), cposes.reading, seat_z=0.45)
    pose(rd, F(90.4), lift_page, fwd=0.18, side=0.22, up=0.22)
    pose(rd, F(92.6), lift_page, fwd=0.14, side=0.18, up=0.18)
    pose(rd, F(95.0), turn_to, look=-40)               # he turns toward the board as the team works
    page = prop_on_hand(rd, 'printout', (0.21, 0.30, 0.003), '#F6F2EA', bone='hand.L', offset=(-0.11, 0.08, -0.03))
    # the writer at the board (board on her right, writing west along it)
    wr = link('team_writer')
    place(wr, -1355.0, -1.38, 7.0, 270.0)
    for t, my in ((94.0, -0.05), (98.9, -0.10), (99.7, -0.32), (101.0, -0.28), (104.9, 0.05), (105.6, -0.30),
                  (106.9, -0.2), (108.9, -0.55), (110.4, -0.5), (113.0, -0.3)):
        pose(wr, F(t), cposes.writing, board_x=-0.40, mark_y=my)
    prop_on_hand(wr, 'marker', (0.02, 0.13, 0.02), '#E8E4DC', bone='hand.R', offset=(0.0, 0.07, -0.035))
    cd = link('team_coder')
    place(cd, -1356.0, -3.35, 7.0, 35.0)               # at the table's north-west, turned to the board
    pose(cd, F(90.0), seat_look, look=0)
    pose(cd, F(95.2), seat_look, look=-15)             # leafs the dictionary
    pose(cd, F(103.0), seat_look, look=10)             # watches her draw
    pose(cd, F(112.0), seat_look, look=4)
    return rd, wr, cd


def lift_page(rig, fwd=0.15, side=0.2, up=0.2):
    cposes.reading(rig, seat_z=0.45)
    for s in ('L', 'R'):
        b = rig.pose.bones['ik_hand.' + s]
        M = b.matrix.copy()
        M.translation += Vector((side, -fwd, up))      # local +x is his left = south (the window), -y forward, +z up
        b.matrix = M
    crig.rot(rig, 'head', x=4, y=20, z=2)              # he turns his head with the page toward the light
    bpy.context.view_layer.update()


def turn_to(rig, look=-30):
    cposes.seated(rig, seat_z=0.45)
    crig.rot(rig, 'chest', y=look * 0.5)
    crig.rot(rig, 'head', y=look * 0.5, x=4)
    bpy.context.view_layer.update()


def build_all():
    her()
    neighbour()
    grandfather()
    family()
    team()
    return RIGS
