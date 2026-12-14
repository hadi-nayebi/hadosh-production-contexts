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
from mathutils import Euler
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

def ortho_fit(down_deg, yaw_deg, objs, margin=0.35, pxu=100):
    """An orthographic camera looking down by down_deg and turned by yaw_deg about the vertical (negative: we see the
    object's left side and its thickness), framed to the objects' vertices plus a margin at pxu px per unit, so every plate
    keeps the same physical scale whatever its angle. Returns the frame size in px."""
    S = bpy.context.scene; c = bpy.data.cameras.new('cam'); c.type = 'ORTHO'; c.sensor_fit = 'HORIZONTAL'; c.clip_end = 500
    o = bpy.data.objects.new('cam', c); bpy.context.collection.objects.link(o); S.camera = o
    a = math.radians(down_deg); yw = math.radians(yaw_deg); D = 60
    o.rotation_euler = (math.radians(90 - down_deg), 0, yw)
    fwd = Vector((0, math.cos(a), -math.sin(a))); fwd.rotate(Euler((0, 0, yw))); o.location = -fwd * D
    bpy.context.view_layer.update(); inv = o.matrix_world.inverted(); xs = []; ys = []
    for ob in objs:
        for v in ob.data.vertices: q = inv @ (ob.matrix_world @ v.co); xs.append(q.x); ys.append(q.y)
    x0, x1, y0, y1 = min(xs) - margin, max(xs) + margin, min(ys) - margin, max(ys) + margin
    W = int(round((x1 - x0) * pxu)); H = int(round((y1 - y0) * pxu))
    o.location = o.matrix_world @ Vector(((x0 + x1) / 2, (y0 + y1) / 2, 0)); c.ortho_scale = W / pxu
    S.render.resolution_x = W; S.render.resolution_y = H; S.render.resolution_percentage = 100
    bpy.context.view_layer.update(); return W, H

def face(cs, w_px, h_px, fw, fh):
    """The live-content face of a screen or page: its corners in plate px (bottom-left, bottom-right, top-right, top-left)
    and the flat size its content is laid out in. The engine maps content through top-left, top-right and bottom-left
    (an orthographic view is affine, so the map is exact on a flat face)."""
    a = anchors('f', cs, w_px, h_px); bl, br, tr, tl = a['corners']
    return {'box': a['box'], 'corners': a['corners'], 'face': {'w': fw, 'h': fh, 'tl': tl, 'tr': tr, 'bl': bl}}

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
    kb = box(0, -DD / 2 + 0.6, LW - 1.6, DD * 0.48, 0.02, KEYS, z=0.22, bevel=0, name='keys'); kb.location.y = -2.95                    # the keyboard well sits next to the hinge, the pad below it
    KEYCAP = mat('keycap', (0.07, 0.07, 0.08), 0.45)
    kw, kd, gap = (LW - 1.9) / 14, DD * 0.48 / 6, 0.07                      # 14 x 6 keys in the well: a keyboard, not a black slab
    for r in range(6):
        for q in range(14):
            if r == 5 and 4 <= q <= 9:
                if q == 4: box((4 + 9) / 2 * kw - (LW - 1.9) / 2 + kw / 2, 0, kw * 6 - gap, kd - gap, 0.07, KEYCAP, z=0.23, bevel=0.15, name='space').location.y = kb.location.y - DD * 0.24 + (5 - r + 0.5) * kd
                continue
            k = box(q * kw - (LW - 1.9) / 2 + kw / 2, 0, kw - gap, kd - gap, 0.07, KEYCAP, z=0.23, bevel=0.15, name='key')
            k.location.y = kb.location.y - DD * 0.24 + (5 - r + 0.5) * kd
    pad = box(0, -DD * 0.18, 4.2, 2.6, 0.01, DARKALU, z=0.22, bevel=0.05, name='pad'); pad.location.y = -6.95
    lid = box(0, 0.12, LW, 0.12, LH, ALU, z=0.2, bevel=0.04, name='lid')
    bez = box(0, 0.05, LW - 0.06, 0.02, LH - 0.06, BEZEL, z=0.23, bevel=0, name='bezel')
    scr = box(0, 0.035, SW, 0.01, SH, SCREEN, z=0.2 + (LH - SH) / 2 + 0.12, bevel=0, name='screen')
    for o in (lid, bez, scr):
        o.rotation_euler[0] = math.radians(-lid_tilt); o.location.z = o.location.z   # about the hinge line (y ~ 0, z ~ 0.2)
    bpy.context.view_layer.update()
    W, H = ortho_fit(lid_tilt, -26.0, [deck, lid], margin=0.3)
    cs = [scr.matrix_world @ Vector((sx * SW / 2, -0.006, sz)) for sx, sz in ((-1, 0), (1, 0), (1, SH), (-1, SH))]
    info = face(cs, W, H, 1360, 850); info['why'] = 'seen from the front left at three-quarters (yaw 26 deg): the lid edge, the deck and its keys read as a real laptop; the screen face, in plate px, takes the live search'
    finish('laptop', W, H, info)

def tablet():
    reset(); mats(); lights()
    TW, TH, SW, SH = 9.8, 7.0, 9.0, 6.2
    body = box(0, 0.18, TW, 0.36, TH, ALU, z=0.0, bevel=0.12, name='body')
    glass = box(0, -0.005, TW - 0.08, 0.02, TH - 0.08, WHITEB, z=0.04, bevel=0.0, name='glass')   # a white-fronted tablet, so it is not the laptop again
    scr = box(0, -0.02, SW, 0.01, SH, SCREEN, z=(TH - SH) / 2, bevel=0, name='screen')
    for o in (body, glass, scr): o.rotation_euler[0] = math.radians(-4)
    bpy.context.view_layer.update()
    W, H = ortho_fit(8.0, -24.0, [body], margin=0.3)
    cs = [scr.matrix_world @ Vector((sx * SW / 2, -0.006, sz)) for sx, sz in ((-1, 0), (1, 0), (1, SH), (-1, SH))]
    info = face(cs, W, H, 900, 620); info['why'] = 'turned 24 deg so its aluminium edge shows (a slab, not a card); the screen face, in plate px, takes the waveform and the transcript'
    finish('tablet', W, H, info)

def paper():
    """A printed lease (tools/assets/lease_page.py) clipped to a hardboard clipboard: a real page with a header, clauses and
    a signature block, not grey bars. The page's top edge sits under the steel clip; its lower right corner lifts a little."""
    reset(); mats(); lights()
    PW, PH = 7.2, 9.6; BW, BH = 8.2, 11.4
    HARD = mat('hardboard', (0.30, 0.18, 0.09), 0.62)
    board = box(0, 0.06, BW, 0.1, BH, HARD, z=-0.9, bevel=0.08, name='clipboard')
    clip = box(0, -0.12, 3.2, 0.24, 0.9, ALU, z=PH - 0.42, bevel=0.18, name='clip')
    lever = box(0, -0.28, 2.0, 0.12, 0.34, ALU, z=PH + 0.18, bevel=0.3, name='lever')
    tex = bpy.data.images.load(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'textures', 'lease_page.png'))
    pm = bpy.data.materials.new('page'); pm.use_nodes = True; nt = pm.node_tree; b = nt.nodes['Principled BSDF']
    ti = nt.nodes.new('ShaderNodeTexImage'); ti.image = tex; nt.links.new(ti.outputs['Color'], b.inputs['Base Color']); b.inputs['Roughness'].default_value = 0.85
    me = bpy.data.meshes.new('sheet'); bm = bmesh.new()
    bmesh.ops.create_grid(bm, x_segments=48, y_segments=64, size=0.5); uv = bm.loops.layers.uv.new()
    for f in bm.faces:
        for l in f.loops: l[uv].uv = (l.vert.co.x + 0.5, l.vert.co.y + 0.5)
    for v in bm.verts:
        x, y = v.co.x * PW, v.co.y * PH
        u = max(0.0, (x / PW + 0.5) + (0.5 - (y / PH + 0.5)) - 1.25)   # the lower right corner lifts a little
        v.co = Vector((x, -0.05 - 0.9 * u * u - 0.02 * math.sin((y / PH) * 3.0), y + PH / 2))   # 0.05 in front of the board's face
    bm.to_mesh(me); bm.free(); o = bpy.data.objects.new('sheet', me); bpy.context.collection.objects.link(o)
    me.materials.append(pm)
    for p in me.polygons: p.use_smooth = True
    W, H = ortho_fit(6.0, -18.0, [board, lever, o], margin=0.3)
    cs = [o.matrix_world @ Vector((sx * PW / 2, -0.06, sz)) for sx, sz in ((-1, 0), (1, 0), (1, PH), (-1, PH))]
    info = face(cs, W, H, 720, 960); info['why'] = 'the page face in plate px; content is laid out on the 720 x 960 page (the lease texture at half scale): highlighter strokes on its clauses and the summary in its empty lower band'
    info['lease'] = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'textures', 'lease_page.json')))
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
