"""U2's everyday jobs as real objects in the night city (review 2, blocker 1: no flat UI cards).

Each object is rendered alone, front-on through an orthographic camera (1 unit = 100 px), on a transparent
film, lit like the river scene: a soft cool key from the upper left, a warm rim from the city behind and the
screen's own light. The engine places each plate as a camera-facing panel and draws the live content (typing,
waveform, summary, split flaps) on the screen, paper or board; the anchors file gives that area in plate px.

  laptop  1600x1320  a search typed on a laptop (L09)          screen face-on: the deck foreshortens below it
  tablet  1000x780   a voice becomes text on a tablet (L10)
  paper    780x1020  a long document becomes a summary (L10)   slight curl at the lower right, soft drop shadow
  board   1760x900   a station departures board (L13)         hangs from two rods that feather out at the top
Usage: u2_objects.py [spp=N] [only=name] -> /home/claude/q4/render/u2/<name>.png and <name>_anchors.json"""
import sys, os, math, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from maquette import *
from bpy_extras.object_utils import world_to_camera_view
args = dict(a.split('=') for a in sys.argv[1:] if '=' in a)
SPP = int(args.get('spp', '96')); ONLY = args.get('only'); OUT = '/home/claude/q4/render/u2/'
os.makedirs(OUT, exist_ok=True)

def mat(name, col, rough=0.5, metal=0.0, emit=None, es=0.0):
    m = bpy.data.materials.new(name); m.use_nodes = True; b = m.node_tree.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value = (*col, 1); b.inputs['Roughness'].default_value = rough; b.inputs['Metallic'].default_value = metal
    if emit: b.inputs['Emission Color'].default_value = (*emit, 1); b.inputs['Emission Strength'].default_value = es
    return m

def tilt(o, deg, pivot_z=0.0):   # tip an object back about the x axis through its bottom edge
    o.rotation_euler[0] = math.radians(-deg)

def lights():
    sky(top=(0.02, 0.03, 0.06), horizon=(0.06, 0.07, 0.11), strength=1.0)                             # the night sky, for reflections in metal and glass
    area(-6, -10, 9, 10, 10, 1600, (0.80, 0.86, 1.0), rot=(math.radians(55), 0, math.radians(-30)))    # cool key, upper left front
    f = area(0, -16, 4, 18, 8, 380, (1.0, 0.93, 0.84), rot=(math.radians(90), 0, 0))                    # soft front fill, so paper reads as paper
    f.visible_glossy = False                                                                             # but never mirrored in the screens (their content needs a dark ground)
    area(4, 8, 5, 14, 4, 700, (1.0, 0.62, 0.30), rot=(math.radians(-70), 0, math.radians(160)))      # warm rim: the city behind
    area(0, -12, -4, 16, 3, 120, (0.55, 0.62, 0.85), rot=(math.radians(100), 0, 0))                  # faint fill from the river below

def area(x, y, z, w, h, energy, col, rot):
    d = bpy.data.lights.new('a', 'AREA'); d.shape = 'RECTANGLE'; d.size = w; d.size_y = h; d.energy = energy; d.color = col
    o = bpy.data.objects.new('a', d); bpy.context.collection.objects.link(o); o.location = (x, y, z); o.rotation_euler = rot; return o

def ortho(width_units, w_px, h_px, down_deg, centre_z):
    S = bpy.context.scene; S.render.resolution_x = w_px; S.render.resolution_y = h_px; S.render.resolution_percentage = 100   # anchors need the real frame
    c = bpy.data.cameras.new('cam'); c.type = 'ORTHO'; c.ortho_scale = width_units; c.sensor_fit = 'HORIZONTAL'
    o = bpy.data.objects.new('cam', c); bpy.context.collection.objects.link(o); bpy.context.scene.camera = o
    a = math.radians(down_deg); D = 40
    o.location = (0, -D * math.cos(a), centre_z + D * math.sin(a)); o.rotation_euler = (math.radians(90 - down_deg), 0, 0)
    return o

def anchors(name, corners, w_px, h_px):
    bpy.context.view_layer.update(); sc = bpy.context.scene; cam = sc.camera; pts = []
    for p in corners:
        v = world_to_camera_view(sc, cam, Vector(p)); pts.append([round(v.x * w_px, 1), round((1 - v.y) * h_px, 1)])
    xs = [p[0] for p in pts]; ys = [p[1] for p in pts]
    return {'box': [min(xs), min(ys), round(max(xs) - min(xs), 1), round(max(ys) - min(ys), 1)], 'corners': pts}

def finish(name, w, h, info):
    render(OUT + name + '.png', w=w, h=h, samples=SPP, transparent=True, exposure=0.0, look='AgX - Medium High Contrast')
    json.dump(info, open(OUT + name + '_anchors.json', 'w'), indent=1); print('wrote', name, info)

def mats():   # reset() clears materials, so every object makes its own
    global WHITEB, ALU, DARKALU, BEZEL, SCREEN, KEYS, PAPER, STEEL, FLAPWELL, LAMP
    WHITEB = mat('whiteb', (0.80, 0.80, 0.78), 0.25)
    ALU = mat('alu', (0.60, 0.61, 0.63), 0.32, 0.9)
    DARKALU = mat('dalu', (0.20, 0.21, 0.23), 0.4, 0.85)
    BEZEL = mat('bezel', (0.012, 0.013, 0.016), 0.18)
    SCREEN = mat('screen', (0.01, 0.012, 0.02), 0.32, emit=(0.030, 0.045, 0.090), es=1.0)   # an unlit-content screen: deep navy glow
    KEYS = mat('keys', (0.03, 0.03, 0.035), 0.6)
    PAPER = mat('paper', (0.86, 0.84, 0.79), 0.85)
    STEEL = mat('steel', (0.055, 0.06, 0.07), 0.45, 0.6)
    FLAPWELL = mat('well', (0.006, 0.007, 0.01), 0.7)
    LAMP = mat('lamp', (1.0, 0.6, 0.2), 0.3, emit=(1.0, 0.55, 0.18), es=6.0)

def laptop():
    reset(); mats(); lights()
    LW, LH, SW, SH, DD = 14.6, 9.4, 13.6, 8.5, 9.0         # lid, screen, deck depth (units of 100 px)
    lid_tilt = 18.0                                         # the lid leans back exactly as far as the camera looks down: the screen faces it
    deck = box(0, -DD / 2 + 0.2, LW, DD, 0.22, ALU, z=0, bevel=0.06, name='deck')
    kb = box(0, -DD / 2 + 0.6, LW - 1.6, DD * 0.48, 0.02, KEYS, z=0.22, bevel=0, name='keys'); kb.location.y = -DD * 0.58
    pad = box(0, -DD * 0.18, 4.2, 2.6, 0.01, DARKALU, z=0.22, bevel=0.05, name='pad'); pad.location.y = -DD * 0.86 + 1.3
    lid = box(0, 0.12, LW, 0.12, LH, ALU, z=0.2, bevel=0.04, name='lid')
    bez = box(0, 0.05, LW - 0.06, 0.02, LH - 0.06, BEZEL, z=0.23, bevel=0, name='bezel')
    scr = box(0, 0.035, SW, 0.01, SH, SCREEN, z=0.2 + (LH - SH) / 2 + 0.12, bevel=0, name='screen')
    for o in (lid, bez, scr):
        o.rotation_euler[0] = math.radians(-lid_tilt); o.location.z = o.location.z   # about the hinge line (y ~ 0, z ~ 0.2)
    bpy.context.view_layer.update()
    W, H = 1600, 1320
    ortho(16.0, W, H, lid_tilt, centre_z=LH * 0.40)
    sz0 = scr.matrix_world
    cs = [scr.matrix_world @ Vector((sx * SW / 2, -0.006, sz)) for sx, sz in ((-1, 0), (1, 0), (1, SH), (-1, SH))]
    bpy.context.view_layer.update()
    info = anchors('laptop', cs, W, H); info['why'] = 'screen area in plate px (live search drawn there)'
    finish('laptop', W, H, info)

def tablet():
    reset(); mats(); lights()
    TW, TH, SW, SH = 9.8, 7.0, 9.0, 6.2
    body = box(0, 0.18, TW, 0.36, TH, ALU, z=0.0, bevel=0.12, name='body')
    glass = box(0, -0.005, TW - 0.08, 0.02, TH - 0.08, WHITEB, z=0.04, bevel=0.0, name='glass')   # a white-fronted tablet, so it is not the laptop again
    scr = box(0, -0.02, SW, 0.01, SH, SCREEN, z=(TH - SH) / 2, bevel=0, name='screen')
    for o in (body, glass, scr): o.rotation_euler[0] = math.radians(-4)
    bpy.context.view_layer.update()
    W, H = 1000, 780
    ortho(10.0, W, H, 4.0, centre_z=TH / 2 - 0.3)
    cs = [scr.matrix_world @ Vector((sx * SW / 2, -0.006, sz)) for sx, sz in ((-1, 0), (1, 0), (1, SH), (-1, SH))]
    info = anchors('tablet', cs, W, H); info['why'] = 'screen area in plate px (waveform and transcript drawn there)'
    finish('tablet', W, H, info)

def paper():
    reset(); mats(); lights()
    PW, PH = 7.2, 9.6
    me = bpy.data.meshes.new('sheet'); bm = bmesh.new()
    bmesh.ops.create_grid(bm, x_segments=48, y_segments=64, size=0.5)
    for v in bm.verts:
        x, y = v.co.x * PW, v.co.y * PH
        u = max(0.0, (x / PW + 0.5) + (0.5 - (y / PH + 0.5)) - 1.25)   # the lower right corner lifts a little
        v.co = Vector((x, -0.9 * u * u - 0.02 * math.sin((y / PH) * 3.0), y + PH / 2))
    bm.to_mesh(me); bm.free(); o = bpy.data.objects.new('sheet', me); bpy.context.collection.objects.link(o)
    me.materials.append(PAPER)   # the vertices are already standing in x/z, facing -y
    for p in me.polygons: p.use_smooth = True
    W, H = 780, 1020
    ortho(7.8, W, H, 0.0, centre_z=PH / 2)
    cs = [o.matrix_world @ Vector((sx * PW / 2, 0, sz)) for sx, sz in ((-1, 0), (1, 0), (1, PH), (-1, PH))]
    info = anchors('paper', cs, W, H); info['why'] = 'sheet area in plate px (print and summary drawn there)'
    finish('paper', W, H, info)

def board():
    reset(); mats(); lights()
    BW, BH = 16.8, 5.6
    hous = box(0, 0.4, BW, 0.8, BH, STEEL, z=0, bevel=0.03, name='housing')
    well = box(0, -0.02, BW - 0.8, 0.06, 2.2, FLAPWELL, z=1.1, bevel=0, name='well')       # the recess the flaps sit in
    head = box(0, -0.03, BW - 0.8, 0.04, 1.2, FLAPWELL, z=BH - 1.55, bevel=0, name='header')  # the strip that names the language
    for sx in (-1, 1):
        box(sx * (BW / 2 - 1.4), 0.4, 0.14, 0.14, 6.0, DARKALU, z=BH, bevel=0, name='rod')     # hangers up out of frame
        box(sx * (BW / 2 - 0.5), -0.05, 0.22, 0.06, 0.22, LAMP, z=BH - 1.1, bevel=0.2, name='lamp')   # two small amber status lamps
    bpy.context.view_layer.update()
    W, H = 1760, 900
    ortho(17.6, W, H, 0.0, centre_z=BH / 2 + 1.3)
    def rect(o, w, h):
        z0 = o.location.z; return [Vector((-w / 2, -0.06, z0)), Vector((w / 2, -0.06, z0)), Vector((w / 2, -0.06, z0 + h)), Vector((-w / 2, -0.06, z0 + h))]
    info = {'well': anchors('well', rect(well, BW - 0.8, 2.2), W, H)['box'], 'header': anchors('head', rect(head, BW - 0.8, 1.2), W, H)['box'],
            'housing': anchors('h', rect(hous, BW, BH), W, H)['box'], 'why': 'flap recess, language strip and housing in plate px; the rods run off the top'}
    finish('board', W, H, info)

for name, fn in (('laptop', laptop), ('tablet', tablet), ('paper', paper), ('board', board)):
    if not ONLY or ONLY == name: fn()
