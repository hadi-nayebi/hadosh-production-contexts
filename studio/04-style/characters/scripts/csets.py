"""Minimal sets for the character tests: the KF01 window room, a dinner table room, a board wall, a balcony,
a reading corner. Set pieces are simple painted boxes; they exist only to stage and light the cast."""
import math
import bpy
from mathutils import Vector, Matrix
import cmat
from cposes import box, cyl
import crender as R


def painted_flat(name, col, rough=0.85, strokes=True, scale=(6.0, 14.0)):
    """Flat colour with large painted dabs in generated space (set pieces only)."""
    nb = cmat.NB(name)
    base = nb.n('ShaderNodeRGB'); base.outputs[0].default_value = cmat.lin(col)
    tc = nb.n('ShaderNodeTexCoord')
    mp = nb.n('ShaderNodeMapping'); mp.inputs['Scale'].default_value = (scale[0], scale[0], scale[1])
    nb.L(tc.outputs['Object'], mp.inputs['Vector'])
    vor = nb.n('ShaderNodeTexVoronoi', Scale=1.0)
    nb.L(mp.outputs['Vector'], vor.inputs['Vector'])
    sep = nb.n('ShaderNodeSeparateColor'); nb.L(vor.outputs['Color'], sep.inputs['Color'])
    vm = nb.n('ShaderNodeMath', _operation='MULTIPLY_ADD'); vm.inputs[1].default_value = 0.16; vm.inputs[2].default_value = 0.92
    nb.L(sep.outputs['Red'], vm.inputs[0])
    hm = nb.n('ShaderNodeMath', _operation='MULTIPLY_ADD'); hm.inputs[1].default_value = 0.03; hm.inputs[2].default_value = 0.485
    nb.L(sep.outputs['Green'], hm.inputs[0])
    hsv = nb.n('ShaderNodeHueSaturation'); nb.L(base.outputs[0], hsv.inputs['Color'])
    nb.L(vm.outputs[0], hsv.inputs['Value']); nb.L(hm.outputs[0], hsv.inputs['Hue'])
    p = nb.n('ShaderNodeBsdfPrincipled'); p.inputs['Roughness'].default_value = rough
    p.inputs['Specular IOR Level'].default_value = 0.15
    nb.L(hsv.outputs['Color'], p.inputs['Base Color'])
    nb.L(p.outputs[0], nb.out.inputs['Surface'])
    return nb.m


def pbox(name, center, size, col, rot=(0, 0, 0), bevel=0.01):
    ob = box(name, center, size, col, bevel=bevel)
    ob.rotation_euler = tuple(math.radians(a) for a in rot)
    ob.data.materials.clear(); ob.data.materials.append(painted_flat(name, col))
    return ob


def lamp(pos, shade_col='#F6D6A0', power=35.0, col='#FFB870', table=True):
    x, y, z = pos
    parts = []
    if table:
        parts.append(cyl('lamp_stem', (x, y, z), (x, y, z + 0.32), 0.012, '#8A6A40'))
    sh = bpy.data.meshes.new('shade')
    import bmesh
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=False, cap_tris=False, segments=24, radius1=0.13, radius2=0.08, depth=0.16)
    bm.to_mesh(sh); bm.free()
    ob = bpy.data.objects.new('shade', sh); bpy.context.scene.collection.objects.link(ob)
    ob.location = (x, y, z + 0.36)
    ob.data.materials.append(cmat.emit_material('shade', shade_col, 2.2))
    ob.visible_shadow = False
    parts.append(ob)
    li = R.point_light('lamp_light', (x, y, z + 0.34), power, col, radius=0.05)
    return parts, li


def window_room(sill=0.45, top=2.15, half_w=0.72, depth=0.32, room_d=3.2, wall_col='#A898B4', room_col='#8A6470'):
    """Facade plane y=0 (outside toward -y), opening |x| < half_w, sill..top. Room behind (y > depth)."""
    W = 7.0
    pbox('wall_L', (-half_w - W / 2, depth / 2, 1.0), (W, depth, 8.0), wall_col)
    pbox('wall_R', (half_w + W / 2, depth / 2, 1.0), (W, depth, 8.0), wall_col)
    pbox('wall_B', (0, depth / 2, (sill - 3.0) / 2), (2 * half_w, depth, sill + 3.0), wall_col)
    pbox('wall_T', (0, depth / 2, top + (5.0 - top) / 2), (2 * half_w, depth, 5.0 - top), wall_col)
    pbox('sill', (0, (depth + 0.02 - 0.12) / 2, sill - 0.035), (2 * half_w + 0.2, depth + 0.14, 0.08), '#C8B8C8')
    # open shutters (louvred: slats as shallow boxes) and casement frames
    for sx in (-1, 1):
        cx = sx * (half_w + 0.38)
        pbox('shutter', (cx, -0.05, (sill + top) / 2), (0.7, 0.04, top - sill), '#8A5A58', rot=(0, 0, sx * 12))
        n = 16
        for k in range(n):
            z = sill + 0.08 + k * (top - sill - 0.16) / (n - 1)
            s = pbox('slat', (cx - sx * 0.01, -0.08, z), (0.6, 0.02, 0.035), '#7A4C4C', rot=(25, 0, sx * 12), bevel=0.004)
    # room
    pbox('room_back', (0, room_d, 2.0), (6.0, 0.1, 4.0), room_col)
    pbox('room_floor', (0, depth + (room_d - depth) / 2, -0.05), (4.7, room_d - depth - 0.01, 0.1), '#6A4A44')
    pbox('room_ceil', (0, depth + (room_d - depth) / 2, 2.6), (4.7, room_d - depth - 0.01, 0.1), '#7A5A60')
    pbox('room_side', (-2.4, depth + (room_d - depth) / 2, 1.3), (0.1, room_d - depth - 0.01, 2.6), room_col)
    pbox('room_side2', (2.4, depth + (room_d - depth) / 2, 1.3), (0.1, room_d - depth - 0.01, 2.6), room_col)
    # shelf with books
    pbox('shelf', (0.35, room_d - 0.14, 1.55), (1.1, 0.2, 0.03), '#6A4030')
    cols = ['#8A3A3A', '#3A5A7A', '#C89A4A', '#5A7A4A', '#7A4A6A', '#D8C8A8', '#4A4A6A', '#A86A3A', '#6A8A8A', '#9A5A4A']
    x = -0.15
    for k, c in enumerate(cols):
        w = 0.035 + 0.012 * ((k * 7) % 3)
        hgt = 0.20 + 0.03 * ((k * 5) % 4)
        pbox('book', (x + w / 2, room_d - 0.14, 1.565 + hgt / 2), (w, 0.15, hgt), c, rot=(0, 6 if k == 6 else 0, 0), bevel=0.003)
        x += w + 0.004
    return dict(sill=sill, top=top, half_w=half_w, depth=depth)
