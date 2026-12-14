# Unit 6 B059.1 axis-switching device options for Hadi (14:26 item 4). One scene per option.
# Blender 4.2, Cycles CPU low samples. Same scene style as U5/U6: dark void, lit 3D straight arrows from the
# local origin (Hadi 14:26 item 1), faded grey XY grid (item 2), axes/grid/concept arrows distinct (item 3).
# Camera shifted so the frame opens room on the right, where the device sits (item 4).
# usage: blender -b --disable-autoexec --python slot_options_u06.py -- OUTDIR LETTER
import bpy, math, sys, random
from mathutils import Vector
argv = sys.argv[sys.argv.index('--') + 1:]
OUT, LET = argv[0], argv[1]

def clear():
    bpy.ops.wm.read_factory_settings(use_empty=True)

def mat(name, col, emit=0.0, rough=0.4, metal=0.0, alpha=1.0, trans=0.0):
    m = bpy.data.materials.new(name); m.use_nodes = True
    b = m.node_tree.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value = (*col, 1)
    b.inputs['Roughness'].default_value = rough
    b.inputs['Metallic'].default_value = metal
    b.inputs['Emission Color'].default_value = (*col, 1)
    b.inputs['Emission Strength'].default_value = emit
    b.inputs['Alpha'].default_value = alpha
    b.inputs['Transmission Weight'].default_value = trans
    return m

def link(o, m):
    o.data.materials.append(m)

def cyl(p0, p1, r, m, verts=16):
    p0, p1 = Vector(p0), Vector(p1); d = p1 - p0
    bpy.ops.mesh.primitive_cylinder_add(radius=r, depth=d.length, vertices=verts, location=(p0 + p1) / 2)
    o = bpy.context.object; o.rotation_mode = 'QUATERNION'
    o.rotation_quaternion = d.to_track_quat('Z', 'Y'); link(o, m); return o

def cone(p, d, r, h, m):
    d = Vector(d).normalized()
    bpy.ops.mesh.primitive_cone_add(radius1=r, depth=h, vertices=20, location=Vector(p) + d * h / 2)
    o = bpy.context.object; o.rotation_mode = 'QUATERNION'
    o.rotation_quaternion = d.to_track_quat('Z', 'Y'); link(o, m); return o

def arrow(o, tip, r, m):
    tip = Vector(tip); d = (tip - Vector(o)).normalized()
    cyl(o, tip - d * 0.22, r, m); cone(tip - d * 0.22, d, r * 3.0, 0.22, m)

def text(s, loc, size, m, rot=(math.radians(90), 0, 0)):
    bpy.ops.object.text_add(location=loc, rotation=rot)
    t = bpy.context.object; t.data.body = s; t.data.size = size
    t.data.align_x = 'CENTER'; t.data.extrude = 0.01; link(t, m); return t

def box(loc, sc, m, rot=(0, 0, 0)):
    bpy.ops.mesh.primitive_cube_add(location=loc, rotation=rot); o = bpy.context.object
    o.scale = sc; link(o, m)
    bpy.ops.object.modifier_add(type='BEVEL'); o.modifiers['Bevel'].width = 0.02; o.modifiers['Bevel'].segments = 3
    return o

clear()
sc = bpy.context.scene
sc.render.engine = 'CYCLES'; sc.cycles.samples = 12; sc.cycles.device = 'CPU'
sc.cycles.use_denoising = True
sc.render.resolution_x, sc.render.resolution_y = 800, 450
w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True
w.node_tree.nodes['Background'].inputs[0].default_value = (0.012, 0.014, 0.022, 1)
w.node_tree.nodes['Background'].inputs[1].default_value = 1.0

# palette (Hadi 14:26 item 3): axes = thin cool white-grey; grid = faint mid grey hairlines; concept arrows = thick saturated
AX = mat('axis', (0.75, 0.8, 0.9), emit=0.6)
GRID = mat('grid', (0.35, 0.37, 0.42), emit=0.25)
COLS = [(0.95, 0.45, 0.4), (0.55, 0.9, 0.35), (0.35, 0.6, 1.0), (1.0, 0.8, 0.3), (0.8, 0.45, 0.95),
        (0.3, 0.9, 0.85), (1.0, 0.55, 0.75), (0.95, 0.65, 0.3), (0.5, 0.75, 1.0), (0.75, 0.95, 0.5),
        (1.0, 0.4, 0.55), (0.6, 0.5, 1.0), (0.95, 0.95, 0.6)]
O = Vector((-1.6, 0, 0))
# faded XY grid: hairlines whose emission falls off with distance (separate materials per ring)
for i in range(-6, 7):
    for horiz in (0, 1):
        for seg in range(-6, 6):
            a = seg * 0.4; b = a + 0.4; c = i * 0.4
            p0 = (O.x + a, O.y + c, 0) if horiz else (O.x + c, O.y + a, 0)
            p1 = (O.x + b, O.y + c, 0) if horiz else (O.x + c, O.y + b, 0)
            dist = (Vector(p0) + Vector(p1)) / 2 - O
            f = max(0.0, 1 - dist.length / 2.4)
            if f <= 0.02: continue
            g = mat('g', (0.0, 0.0, 0.0), emit=0.0, rough=1.0); g.node_tree.nodes['Principled BSDF'].inputs['Emission Color'].default_value=(0.42,0.44,0.5,1); g.node_tree.nodes['Principled BSDF'].inputs['Emission Strength'].default_value=0.9*f*f
            cyl(p0, p1, 0.0035, g, 6)
for d in ((1, 0, 0), (0, 1, 0), (0, 0, 1)):
    arrow(O, O + Vector(d) * 1.6, 0.012, AX)
random.seed(13)
for k in range(13):  # straight concept arrows from the local origin
    a = math.radians(15 + k * 11); el = math.radians(random.uniform(10, 70)); v = Vector((math.cos(a) * math.cos(el), math.sin(a) * math.cos(el) * 0.6 + random.uniform(-0.3, 0.3), math.sin(el))).normalized()
    arrow(O, O + v * random.uniform(1.0, 1.45), 0.03, mat('c%d' % k, COLS[k], emit=0.5, rough=0.35))
bpy.ops.mesh.primitive_uv_sphere_add(radius=0.06, location=O); link(bpy.context.object, mat('o', (1, 0.95, 0.85), emit=4))

# device on the right
D = Vector((1.9, 0, 0.7))
WIRE = mat('wire', (0.55, 0.85, 1.0), emit=2.0)
GLASS = mat('glass', (0.7, 0.85, 1.0), rough=0.05, trans=0.95, emit=0.05)
BRASS = mat('brass', (0.85, 0.65, 0.3), rough=0.25, metal=1.0)
DARK = mat('dark', (0.08, 0.09, 0.12), rough=0.5, metal=0.3)
CARD = mat('card', (0.93, 0.88, 0.76), rough=0.7)
INK = mat('ink', (0.12, 0.1, 0.08))
WORDS = ['price', 'carrying', 'time aboard']
wcols = [mat('w0', (1, 0.8, 0.3), emit=1.5), mat('w1', (0.5, 0.9, 0.4), emit=1.5), mat('w2', (0.45, 0.7, 1.0), emit=1.5)]

if LET == 'A':  # glass reel machine
    box(D, (0.85, 0.35, 0.45), DARK)
    for i in range(3):
        x = D.x - 0.55 + i * 0.55
        r = cyl((x - 0.2, -0.3, D.z), (x + 0.2, -0.3, D.z), 0.3, GLASS, 32)
        text(WORDS[i], (x, -0.62, D.z - 0.03), 0.09, wcols[i])
    cyl((D.x + 1.0, 0, D.z), (D.x + 1.0, 0, D.z + 0.7), 0.025, BRASS); bpy.ops.mesh.primitive_uv_sphere_add(radius=0.08, location=(D.x + 1.0, 0, D.z + 0.75)); link(bpy.context.object, mat('knob', (0.9, 0.2, 0.2), emit=0.5))
elif LET == 'B':  # rotary dial bank
    box(D + Vector((0, 0.05, 0)), (0.95, 0.1, 0.4), DARK)
    for i in range(3):
        x = D.x - 0.6 + i * 0.6
        cyl((x, -0.05, D.z), (x, -0.15, D.z), 0.22, BRASS, 48)
        cyl((x, -0.15, D.z), (x + 0.15, -0.16, D.z + 0.12), 0.012, wcols[i])
        for t in range(12):
            a = t * math.pi / 6; cyl((x + 0.26 * math.cos(a), -0.06, D.z + 0.26 * math.sin(a)), (x + 0.3 * math.cos(a), -0.06, D.z + 0.3 * math.sin(a)), 0.006, AX, 6)
        text(WORDS[i], (x, -0.1, D.z - 0.42), 0.08, wcols[i])
elif LET == 'C':  # card shuffle
    for i in range(7):
        a = math.radians(-30 + i * 10)
        box(D + Vector((math.sin(a) * 0.6, -0.05 * i, math.cos(a) * 0.15)), (0.22, 0.01, 0.32), CARD, rot=(0, a, 0))
    for i in range(3):
        box(D + Vector((-0.55 + i * 0.55, -0.5, -0.55)), (0.22, 0.01, 0.3), CARD)
        text(WORDS[i], D + Vector((-0.55 + i * 0.55, -0.52, -0.55)), 0.07, INK)
elif LET == 'D':  # lever panel
    box(D, (0.9, 0.08, 0.5), DARK)
    for i in range(3):
        x = D.x - 0.55 + i * 0.55
        box((x, -0.09, D.z), (0.03, 0.01, 0.38), mat('slot', (0.02, 0.02, 0.03)))
        tz = D.z - 0.25 + i * 0.22
        cyl((x, -0.1, tz), (x, -0.45, tz + 0.15), 0.02, BRASS)
        bpy.ops.mesh.primitive_uv_sphere_add(radius=0.07, location=(x, -0.47, tz + 0.16)); link(bpy.context.object, wcols[i])
        text(WORDS[i], (x, -0.1, D.z + 0.6), 0.08, wcols[i])
elif LET == 'E':  # glass lottery drum
    bpy.ops.mesh.primitive_uv_sphere_add(radius=0.55, location=D, segments=48, ring_count=24); link(bpy.context.object, GLASS)
    random.seed(5)
    for i in range(14):
        p = D + Vector((random.uniform(-0.3, 0.3), random.uniform(-0.3, 0.3), random.uniform(-0.35, 0.0)))
        bpy.ops.mesh.primitive_uv_sphere_add(radius=0.07, location=p); link(bpy.context.object, mat('b%d' % i, COLS[i % 13], emit=0.8))
    cyl(D + Vector((0, 0, -0.55)), D + Vector((0, 0, -0.95)), 0.05, BRASS)
    for i in range(3):
        bpy.ops.mesh.primitive_uv_sphere_add(radius=0.09, location=D + Vector((-0.45 + i * 0.45, -0.3, -1.05))); link(bpy.context.object, wcols[i])
        text(WORDS[i], D + Vector((-0.45 + i * 0.45, -0.42, -1.3)), 0.07, wcols[i])
elif LET == 'F':  # mixing desk faders
    box(D + Vector((0, 0, -0.3)), (0.95, 0.5, 0.05), DARK, rot=(math.radians(-20), 0, 0))
    for i in range(3):
        x = D.x - 0.55 + i * 0.55
        cyl((x, -0.35, D.z - 0.2), (x, 0.3, D.z - 0.45), 0.012, AX)
        f = 0.2 + 0.25 * i
        box((x, -0.35 + f, D.z - 0.2 - f * 0.38), (0.09, 0.04, 0.05), wcols[i])
        text(WORDS[i], (x, -0.5, D.z - 0.05), 0.08, wcols[i])
elif LET == 'G':  # wireframe reel machine (same machine as A drawn as glowing wire, matches inside-computer material)
    o = box(D, (0.85, 0.35, 0.45), WIRE); bpy.ops.object.modifier_add(type='WIREFRAME'); o.modifiers['Wireframe'].thickness = 0.012
    for i in range(3):
        x = D.x - 0.55 + i * 0.55
        r = cyl((x - 0.2, -0.3, D.z), (x + 0.2, -0.3, D.z), 0.3, WIRE, 16)
        bpy.context.view_layer.objects.active = r; bpy.ops.object.modifier_add(type='WIREFRAME'); r.modifiers['Wireframe'].thickness = 0.008
        text(WORDS[i], (x, -0.62, D.z - 0.03), 0.09, wcols[i])
elif LET == 'H':  # orbiting property orbs that dock into three axis sockets
    random.seed(9)
    for i in range(9):
        a = i * 2 * math.pi / 9
        p = D + Vector((0.65 * math.cos(a), 0.65 * math.sin(a) * 0.4, 0.25 * math.sin(a)))
        bpy.ops.mesh.primitive_uv_sphere_add(radius=0.06, location=p); link(bpy.context.object, mat('orb%d' % i, (0.5, 0.55, 0.65), emit=0.6))
    bpy.ops.mesh.primitive_torus_add(location=D, major_radius=0.65, minor_radius=0.006); link(bpy.context.object, AX)
    for i in range(3):
        p = D + Vector((-0.45 + i * 0.45, -0.2, -0.75))
        bpy.ops.mesh.primitive_torus_add(location=p, major_radius=0.1, minor_radius=0.015, rotation=(math.radians(90), 0, 0)); link(bpy.context.object, AX)
        bpy.ops.mesh.primitive_uv_sphere_add(radius=0.07, location=p); link(bpy.context.object, wcols[i])
        text(WORDS[i], p + Vector((0, -0.05, -0.25)), 0.07, wcols[i])

# key light + camera shifted right (Hadi item 4: camera shifts to open space on the right)
bpy.ops.object.light_add(type='AREA', location=(0.5, -3, 3)); L = bpy.context.object; L.data.energy = 220; L.data.size = 4
L.rotation_euler = (math.radians(45), 0, 0)
bpy.ops.object.camera_add(location=(0.35, -5.4, 1.7)); cam = bpy.context.object
cam.rotation_euler = (math.radians(80), 0, 0); cam.data.lens = 32; sc.camera = cam
sc.render.filepath = f'{OUT}/opt_{LET}.png'
bpy.ops.render.render(write_still=True)
