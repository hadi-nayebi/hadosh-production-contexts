"""The 2017 room (round 15, plan/STYLE.md), built into the soft city when soft_city.py runs with SC_ROOM=1.

Why (r13 review B4: act 3 was 36 s of one page, one sentence at a time, and "the room is never established"): act 3 happens in a
researcher's study behind the 2017 window, and the viewer should see it as a place: a wooden desk under a brass lamp, books, a mug,
printouts, shelves along the walls, a tall window behind the desk onto the old town at dusk. Section Zero's taste (its sunlit workshop:
wood, paper, ceramic, plants, warm light, open shadows) decides the materials; the place is our own.

Geometry is in the film's three.js metres (the room the camera already moves through: the paper's pages stand at z -29.45, 4.45 x 6.07 m,
bottom 1.585 m; the window the camera enters by is at z -20.5, x -303..-297, y 4.2..7.8). The paper is drawn on that scale, so the desk
and everything on it are built at the same scale (a sheet 4.45 m tall is an A4 page at 15x): a mug 1.5 m tall, books 3.6 m long.
The pages themselves stay the engine's plates (they turn with the narration); here is only the sheet under them, lit by the same lamp.
"""
import math
import bpy, bmesh
from mathutils import Vector, Matrix

PX, PZ, PB = -299.662, -29.47, 1.585        # the paper's centre x, plane z, bottom y (units/world.json page17_*)
DESK_Y = 1.55
X0, X1, ZF, ZB, YC = -312.0, -288.0, -20.5, -36.0, 12.0   # room: side walls, front wall (the window), back wall, ceiling

def build(S, b3, N, L, math_, haze, simple, link_mesh):
    """adds the room to scene S; b3 maps three.js coordinates to Blender's"""
    def box(bm, c, size, rot=0.0):
        m = Matrix.Translation(b3(c)) @ Matrix.Rotation(rot, 4, 'Z') @ Matrix.Diagonal((size[0], size[2], size[1], 1))   # size in three.js (x, y up, z)
        bmesh.ops.create_cube(bm, size=1, matrix=m)
    def mat(name, color, rough=0.7, noise=None, emis=None, es=0.0):
        m, nt, b = simple(name, color, rough)
        if noise:   # a soft grain (wood, plaster): two values of the colour mixed by noise along one axis
            tc = N(nt, 'ShaderNodeTexCoord'); mp = N(nt, 'ShaderNodeMapping'); mp.inputs['Scale'].default_value = noise[0]; L(nt, tc.outputs['Object'], mp.inputs[0])
            nz = N(nt, 'ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = 1.0; nz.inputs['Detail'].default_value = 6; nz.inputs['Distortion'].default_value = 0.6; L(nt, mp.outputs[0], nz.inputs['Vector'])
            mx = N(nt, 'ShaderNodeMixRGB'); mx.inputs[1].default_value = (*color, 1); mx.inputs[2].default_value = (*noise[1], 1); L(nt, nz.outputs['Fac'], mx.inputs[0]); L(nt, mx.outputs[0], b.inputs['Base Color'])
        if emis:
            b.inputs['Emission Color'].default_value = (*emis, 1); b.inputs['Emission Strength'].default_value = es
        return m
    WOOD = mat('r_wood', (0.30, 0.17, 0.09), 0.45, noise=((0.08, 2.5, 0.08), (0.20, 0.10, 0.05)))
    FLOOR = mat('r_floor', (0.24, 0.15, 0.09), 0.55, noise=((0.05, 1.5, 0.05), (0.16, 0.09, 0.05)))
    PLASTER = mat('r_plaster', (0.62, 0.55, 0.46), 0.9, noise=((0.15, 0.15, 0.15), (0.55, 0.48, 0.40)))
    PAPER = mat('r_paper', (0.86, 0.80, 0.70), 0.8)
    CERAMIC = mat('r_ceramic', (0.22, 0.42, 0.40), 0.25)          # Section Zero's glazed teal, the one accent
    BRASS = mat('r_brass', (0.62, 0.44, 0.20), 0.3)
    BULB = mat('r_bulb', (1.0, 0.85, 0.6), 0.5, emis=(1.0, 0.78, 0.5), es=14.0)
    BOOKS = [mat('r_book%d' % i, c, 0.6) for i, c in enumerate([(0.36, 0.12, 0.08), (0.14, 0.22, 0.18), (0.48, 0.36, 0.20), (0.18, 0.18, 0.28), (0.52, 0.42, 0.30), (0.30, 0.20, 0.12)])]
    objs = []
    def put(name, bm, m): objs.append(link_mesh(name, bm, m))

    # the shell: floor, ceiling, walls (the back wall has a tall window onto the old town; the front wall has the window the camera enters by)
    bm = bmesh.new(); box(bm, [-300, -0.1, -28.25], [X1 - X0, 0.2, ZF - ZB]); put('r_floor', bm, FLOOR)
    bm = bmesh.new()
    box(bm, [-300, YC + 0.1, -28.25], [X1 - X0, 0.2, ZF - ZB])
    box(bm, [X0 - 0.1, YC / 2, -28.25], [0.2, YC, ZF - ZB]); box(bm, [X1 + 0.1, YC / 2, -28.25], [0.2, YC, ZF - ZB])
    WX0, WX1, WY0, WY1 = -306.0, -294.0, 4.6, 10.6                       # the back window
    box(bm, [-300, WY0 / 2, ZB - 0.15], [X1 - X0, WY0, 0.3]); box(bm, [-300, (WY1 + YC) / 2, ZB - 0.15], [X1 - X0, YC - WY1, 0.3])
    box(bm, [(X0 + WX0) / 2, (WY0 + WY1) / 2, ZB - 0.15], [WX0 - X0, WY1 - WY0, 0.3]); box(bm, [(WX1 + X1) / 2, (WY0 + WY1) / 2, ZB - 0.15], [X1 - WX1, WY1 - WY0, 0.3])
    FX0, FX1, FY0, FY1 = -303.0, -297.0, 4.2, 7.8                       # the front window (frame17)
    box(bm, [-300, FY0 / 2, ZF + 0.15], [X1 - X0, FY0, 0.3]); box(bm, [-300, (FY1 + YC) / 2, ZF + 0.15], [X1 - X0, YC - FY1, 0.3])
    box(bm, [(X0 + FX0) / 2, (FY0 + FY1) / 2, ZF + 0.15], [FX0 - X0, FY1 - FY0, 0.3]); box(bm, [(FX1 + X1) / 2, (FY0 + FY1) / 2, ZF + 0.15], [X1 - FX1, FY1 - FY0, 0.3])
    put('r_walls', bm, PLASTER)
    # the back window's frame and mullions (wood), its sill
    bm = bmesh.new()
    for x in (WX0, -300.0, WX1): box(bm, [x, (WY0 + WY1) / 2, ZB - 0.05], [0.35, WY1 - WY0, 0.25])
    for y in (WY0, (WY0 + WY1) / 2, WY1): box(bm, [-300, y, ZB - 0.05], [WX1 - WX0 + 0.35, 0.3, 0.25])
    box(bm, [-300, WY0 - 0.1, ZB + 0.35], [WX1 - WX0 + 1.2, 0.25, 0.9])
    put('r_frame', bm, WOOD)
    # outside the back window: the old town at dusk, out of focus (the camera focuses on the paper): a sky gradient and soft window lights
    om = bpy.data.materials.new('r_outside'); nt = om.node_tree; nt.nodes.clear(); o = N(nt, 'ShaderNodeOutputMaterial')
    tc = N(nt, 'ShaderNodeTexCoord'); sp = N(nt, 'ShaderNodeSeparateXYZ'); L(nt, tc.outputs['UV'], sp.inputs[0])
    rp = N(nt, 'ShaderNodeValToRGB'); rp.color_ramp.elements[0].color = (0.10, 0.09, 0.14, 1); rp.color_ramp.elements[1].color = (0.62, 0.42, 0.42, 1); L(nt, sp.outputs[1], rp.inputs[0])
    rp.color_ramp.elements.new(0.55).color = (0.22, 0.17, 0.24, 1)
    vo = N(nt, 'ShaderNodeTexVoronoi'); vo.inputs['Scale'].default_value = 34.0; L(nt, tc.outputs['UV'], vo.inputs['Vector'])
    dots = N(nt, 'ShaderNodeMapRange'); dots.inputs[1].default_value = 0.30; dots.inputs[2].default_value = 0.10; L(nt, vo.outputs['Distance'], dots.inputs[0])
    lowz = N(nt, 'ShaderNodeMapRange'); lowz.inputs[1].default_value = 0.62; lowz.inputs[2].default_value = 0.40; L(nt, sp.outputs[1], lowz.inputs[0])
    dm = math_(nt, 'MULTIPLY', math_(nt, 'MULTIPLY', dots.outputs[0], lowz.outputs[0]), math_(nt, 'GREATER_THAN', vo.outputs['Color'], 0.45))   # out-of-focus lit windows of the old town, low in the window
    ad = N(nt, 'ShaderNodeMixRGB', blend_type='ADD'); ad.inputs[2].default_value = (1.0, 0.70, 0.40, 1); L(nt, dm, ad.inputs[0]); L(nt, rp.outputs[0], ad.inputs[1])
    em = N(nt, 'ShaderNodeEmission'); em.inputs['Strength'].default_value = 1.6; L(nt, ad.outputs[0], em.inputs['Color']); L(nt, em.outputs[0], o.inputs[0])
    bpy.ops.mesh.primitive_plane_add(size=1); op = bpy.context.object; op.name = 'r_outside'
    op.location = b3([-300, (WY0 + WY1) / 2 + 1.0, ZB - 6.0]); op.rotation_euler = (math.radians(90), 0, 0); op.scale = (26.0, 14.0, 1); op.data.materials.append(om)
    # the desk, and on it: the sheet under the turning pages on a small easel, books, a mug, pencils, printouts, a closed notebook
    bm = bmesh.new(); box(bm, [-299.5, DESK_Y - 0.3, -30.5], [23.0, 0.6, 10.0]); put('r_desk', bm, WOOD)
    bm = bmesh.new(); box(bm, [PX, PB + 6.074 / 2, PZ - 0.04], [4.453, 6.074, 0.05]); put('r_sheet', bm, PAPER)
    bm = bmesh.new(); box(bm, [PX, PB + 2.6, PZ - 0.9], [1.4, 5.2, 0.15], 0.0); box(bm, [PX, PB + 0.15, PZ - 0.45], [3.8, 0.3, 1.0]); put('r_easel', bm, WOOD)
    bm = bmesh.new(); m0 = len(objs)
    for k, (dx, dz, rot, h) in enumerate(((-4.9, -31.0, 0.08, 0.5), (-4.8, -31.0, -0.05, 0.45), (-5.0, -31.1, 0.15, 0.55))):
        bb = bmesh.new(); box(bb, [PX + dx, DESK_Y + 0.25 + 0.5 * k, dz], [3.6, h, 2.6], rot); put('r_bookA%d' % k, bb, BOOKS[k])
    for k in range(5):   # a row of books standing on the desk against the back wall, left
        bb = bmesh.new(); box(bb, [PX - 9.0 + 0.62 * k, DESK_Y + 1.9 + 0.12 * (k % 2), -35.2], [0.55, 3.8 + 0.25 * (k % 3), 2.4]); put('r_bookR%d' % k, bb, BOOKS[(k + 2) % 6])
    bm = bmesh.new(); bmesh.ops.create_cone(bm, cap_ends=True, segments=32, radius1=0.62, radius2=0.66, depth=1.5, matrix=Matrix.Translation(b3([PX - 6.2, DESK_Y + 0.75, -27.6]))); put('r_mug', bm, CERAMIC)
    bm = bmesh.new()
    for k, (dx, rot) in enumerate(((3.0, 0.25), (3.4, 0.18))): bmesh.ops.create_cone(bm, cap_ends=True, segments=8, radius1=0.08, radius2=0.08, depth=2.7, matrix=Matrix.Translation(b3([PX + dx, DESK_Y + 0.08, -26.8 - 0.25 * k])) @ Matrix.Rotation(math.pi / 2, 4, 'Y') @ Matrix.Rotation(rot, 4, 'X'))
    put('r_pencils', bm, mat('r_pencil', (0.70, 0.52, 0.12), 0.5))
    bm = bmesh.new()
    for k in range(4): box(bm, [PX - 3.6 + 0.12 * k, DESK_Y + 0.02 + 0.01 * k, -27.3 - 0.1 * k], [3.1, 0.01, 4.4], 0.10 * k - 0.15)
    put('r_prints', bm, PAPER)
    bm = bmesh.new(); box(bm, [PX + 5.6, DESK_Y + 0.15, -27.4], [2.7, 0.3, 3.7], -0.2); put('r_notebook', bm, BOOKS[3])
    # bookshelves on both side walls, full of books (spines in Section Zero's palette)
    for side, xw in ((-1, X0 + 1.2), (1, X1 - 1.2)):
        bm = bmesh.new()
        for y in (0.5, 3.2, 5.9, 8.6): box(bm, [xw, y, -28.0], [2.4, 0.2, 14.0])
        box(bm, [xw + side * 1.1, 5.0, -28.0], [0.2, 10.0, 14.0])
        put('r_shelf%d' % side, bm, WOOD)
        for row, y in enumerate((0.6, 3.3, 6.0)):
            z = -34.5; k = 0
            while z < -21.5:
                w = 0.45 + 0.25 * ((k * 7 + row * 3) % 4) / 3.0; hh = 1.7 + 0.6 * ((k * 5 + row) % 3) / 2.0
                bb = bmesh.new(); box(bb, [xw, y + hh / 2, z + w / 2], [1.8, hh, w * 0.92]); put('r_b%d_%d_%d' % (side, row, k), bb, BOOKS[(k + row + (side > 0)) % 6])
                z += w; k += 1
    # the lamp: a brass base and arm, a shade over the paper, its bulb; the light falls on the paper from the upper right
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, segments=24, radius1=1.4, radius2=1.2, depth=0.3, matrix=Matrix.Translation(b3([PX + 6.2, DESK_Y + 0.15, -32.0])))
    for a, b in (([PX + 6.2, DESK_Y + 0.3, -32.0], [PX + 6.0, 7.4, -31.6]), ([PX + 6.0, 7.4, -31.6], [PX + 4.6, 9.4, -27.4])):   # the arm reaches forward over the paper
        A, Bv = b3(a), b3(b); d = Bv - A; mid = (A + Bv) / 2
        bmesh.ops.create_cone(bm, cap_ends=True, segments=12, radius1=0.12, radius2=0.12, depth=d.length, matrix=Matrix.Translation(mid) @ d.to_track_quat('Z', 'Y').to_matrix().to_4x4())
    shade_c = b3([PX + 4.2, 9.1, -26.9]); aim = (b3([PX + 0.4, 3.8, PZ]) - shade_c).normalized()   # in front of the paper, upper right, so its face is lit
    # the shade's open mouth (radius1, at its local -z end) faces the paper
    bmesh.ops.create_cone(bm, cap_ends=False, segments=32, radius1=1.9, radius2=0.5, depth=1.6, matrix=Matrix.Translation(shade_c) @ aim.to_track_quat('-Z', 'Y').to_matrix().to_4x4())
    put('r_lamp', bm, BRASS)
    bm = bmesh.new(); bmesh.ops.create_uvsphere(bm, u_segments=16, v_segments=10, radius=0.45, matrix=Matrix.Translation(shade_c + aim * 0.3)); put('r_bulb', bm, BULB)
    sl = bpy.data.lights.new('r_lamp_light', 'SPOT'); sl.energy = 1500; sl.color = (1.0, 0.78, 0.52); sl.spot_size = math.radians(140); sl.spot_blend = 0.9; sl.shadow_soft_size = 0.9
    so = bpy.data.objects.new('r_lamp_light', sl); S.collection.objects.link(so); so.location = shade_c + aim * 0.9
    so.rotation_euler = aim.to_track_quat('-Z', 'Y').to_euler()
    fill = bpy.data.lights.new('r_fill', 'AREA'); fill.energy = 1800; fill.color = (0.70, 0.62, 0.80); fill.size = 10.0   # the dusk through the back window: a soft lavender fill
    fo = bpy.data.objects.new('r_fill', fill); S.collection.objects.link(fo); fo.location = b3([-300, 7.6, ZB + 0.6]); fo.rotation_euler = (b3([-300, 4.0, -24.0]) - fo.location).to_track_quat('-Z', 'Y').to_euler()
    # round 15 (r15 stills at 99.6 and 100.9 s: around the page the study fell to near-black, a cold room at night, not the warm lived-in
    # study of plan/STYLE.md; the paper itself shadowed the back wall from any light in front of it): a broad warm glow from the ceiling just in
    # front of the back wall, the lamp's light bounced, washes the back wall, the shelves and the desk's far edge
    bounce = bpy.data.lights.new('r_bounce', 'AREA'); bounce.energy = 1400; bounce.color = (1.0, 0.84, 0.66); bounce.size = 10.0
    bo = bpy.data.objects.new('r_bounce', bounce); S.collection.objects.link(bo); bo.location = b3([-300, YC - 0.4, ZB + 2.5]); bo.rotation_euler = (0, 0, 0); bo.visible_camera = False
    return objs
