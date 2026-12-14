"""U2 -> U3: the 2017 office front at night, seen square on, with one picture window cut out (alpha 0).

The engine places this plate as a camera-facing panel 60 units wide, centred on the window, and the lit
room plate (assets/u3/paper.webp) sits behind it. The camera ends its push centred on the window at the
distance where the opening just overfills the frame, so the room seen through the glass is exactly the
first frame of the desk chapter and the cut into it is invisible (review 2, blocker 3).

Geometry (1 unit = 1 m on the facade, 48 px per unit in the 2880x1620 plate):
  building 37 wide (x -18.5..18.5), cornice top at z 12.3, sky above and beside it transparent
  three columns of ribbon windows 8 x 4.5 at x -12, 0, 12; floors every 7.5 at z -15, -7.5, 0, 7.5
  recessed glass (0.35 deep), protruding sills, aluminium frames, concrete panel joints
  the hero window (x 0, z 0) has no glass: a holdout, so the room plate shows through
Close plate: view=close renders only the central 16 x 9 units (lens scaled from the same camera position, so
its projection is identical to the wide plate's) at 3200x1800 = 200 px per unit; the engine lays it just in
front of the wide plate with feathered edges, so the window's reveals stay sharp when the camera is inside them.
Usage: u3_facade.py [spp=N] [out=PATH] [view=wide|close]"""
import sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from maquette import *
args = dict(a.split('=') for a in sys.argv[1:] if '=' in a)
SPP = int(args.get('spp', '96')); OUT = args.get('out', '/home/claude/q4/render/u3/facade.png'); VIEW = args.get('view', 'wide')
reset(); sc = bpy.context.scene

def emis(name, col, strength):
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree
    for n in list(nt.nodes):
        if n.type != 'OUTPUT_MATERIAL': nt.nodes.remove(n)
    e = nt.nodes.new('ShaderNodeEmission'); e.inputs[0].default_value = (*col, 1); e.inputs[1].default_value = strength
    nt.links.new(e.outputs[0], nt.nodes['Material Output'].inputs['Surface']); return m

def concrete(name, col, rough=0.85, joints=True):
    m = plaster(name, col, rough); nt = m.node_tree; b = nt.nodes['Principled BSDF']
    tc = nt.nodes.new('ShaderNodeTexCoord'); no = nt.nodes.new('ShaderNodeTexNoise'); no.inputs['Scale'].default_value = 0.9; no.inputs['Detail'].default_value = 8
    nt.links.new(tc.outputs['Object'], no.inputs['Vector'])
    rp = nt.nodes.new('ShaderNodeValToRGB'); rp.color_ramp.elements[0].color = (*[c*0.82 for c in col], 1); rp.color_ramp.elements[1].color = (*[min(1, c*1.12) for c in col], 1)
    nt.links.new(no.outputs['Fac'], rp.inputs[0]); src = rp.outputs[0]
    if joints:   # precast panel joints: one panel per floor and column, dark 2 cm seams
        br = nt.nodes.new('ShaderNodeTexBrick'); br.offset = 0.0; br.inputs['Scale'].default_value = 1.0
        br.inputs['Brick Width'].default_value = 6.0; br.inputs['Row Height'].default_value = 3.75; br.inputs['Mortar Size'].default_value = 0.025
        br.inputs['Color1'].default_value = (1, 1, 1, 1); br.inputs['Color2'].default_value = (0.93, 0.93, 0.93, 1); br.inputs['Mortar'].default_value = (0.35, 0.35, 0.35, 1)
        mp = nt.nodes.new('ShaderNodeMapping'); mp.inputs['Rotation'].default_value = (math.radians(90), 0, 0)
        nt.links.new(tc.outputs['Object'], mp.inputs['Vector']); nt.links.new(mp.outputs[0], br.inputs['Vector'])
        mul = nt.nodes.new('ShaderNodeMix'); mul.data_type = 'RGBA'; mul.blend_type = 'MULTIPLY'; mul.inputs['Factor'].default_value = 1.0
        nt.links.new(src, mul.inputs[6]); nt.links.new(br.outputs['Color'], mul.inputs[7]); src = mul.outputs[2]
        bump = nt.nodes.new('ShaderNodeBump'); bump.inputs['Strength'].default_value = 0.35; nt.links.new(br.outputs['Fac'], bump.inputs['Height']); nt.links.new(bump.outputs[0], b.inputs['Normal'])
    nt.links.new(src, b.inputs['Base Color']); return m

def glass(name, tint=(0.05, 0.07, 0.11)):
    m = bpy.data.materials.new(name); m.use_nodes = True; b = m.node_tree.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value = (*tint, 1); b.inputs['Roughness'].default_value = 0.04; b.inputs['Metallic'].default_value = 0.0
    b.inputs['Transmission Weight'].default_value = 0.92; b.inputs['IOR'].default_value = 1.5; return m

def holdout(name='hole'):
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree
    for n in list(nt.nodes):
        if n.type != 'OUTPUT_MATERIAL': nt.nodes.remove(n)
    h = nt.nodes.new('ShaderNodeHoldout'); nt.links.new(h.outputs[0], nt.nodes['Material Output'].inputs['Surface']); return m

def cutbox(o, x, y, w, d, z, h):
    c = box(x, y, w, d, h, plaster('cut'), z=z, bevel=0, name='cutter'); c.hide_render = True; c.display_type = 'WIRE'
    mod = o.modifiers.new('cut', 'BOOLEAN'); mod.operation = 'DIFFERENCE'; mod.object = c; mod.solver = 'EXACT'

def area(x, y, z, w, h, energy, col, rot=(math.radians(-90), 0, 0)):
    d = bpy.data.lights.new('a', 'AREA'); d.shape = 'RECTANGLE'; d.size = w; d.size_y = h; d.energy = energy; d.color = col
    o = bpy.data.objects.new('a', d); bpy.context.collection.objects.link(o); o.location = (x, y, z); o.rotation_euler = rot; return o

def point(x, y, z, energy, col, r=0.3):
    d = bpy.data.lights.new('p', 'POINT'); d.energy = energy; d.color = col; d.shadow_soft_size = r
    o = bpy.data.objects.new('p', d); bpy.context.collection.objects.link(o); o.location = (x, y, z); return o

WALL = concrete('wall', (0.20, 0.195, 0.19)); TRIM = concrete('trim', (0.42, 0.40, 0.37), joints=False)
ALU = plaster('alu', (0.16, 0.17, 0.18), 0.35); ALU.node_tree.nodes['Principled BSDF'].inputs['Metallic'].default_value = 0.9
ROOMW = plaster('roomw', (0.78, 0.62, 0.44), 0.9); DARKIN = plaster('darkin', (0.03, 0.035, 0.05), 0.9)
GL = glass('glass'); HOLE = holdout()
NIGHTGL = emis('nightgl', (0.035, 0.05, 0.10), 0.5)   # unlit rooms: the faint sky the dark glass gives back, so they read as glass, not holes
W, H, REC = 8.0, 4.5, 0.35
COLS, ROWS = (-12.0, 0.0, 12.0), (-15.0, -7.5, 0.0, 7.5)
# lit rooms: warm reading light, a cooler screen-lit office, one late light two floors down; the rest dark
LIT = {(-12.0, 7.5): ((1.0, 0.78, 0.52), 260), (12.0, -7.5): ((1.0, 0.82, 0.60), 160), (12.0, 7.5): ((0.70, 0.80, 1.0), 120), (-12.0, -15.0): ((1.0, 0.80, 0.56), 120)}
LIT = {k: (c, e * 3) for k, (c, e) in LIT.items()}   # test 2: rooms read grey; three times the light

wall = box(0, 0.3, 37.0, 0.6, 31.0, WALL, z=-18.7, bevel=0, name='wall')        # face at y 0, top at z 12.3
for x in COLS:
    for z in ROWS: cutbox(wall, x, 0.3, W, 0.8, z - H/2, H)
corn = box(0, -0.25, 38.2, 1.1, 0.8, TRIM, z=12.3 - 0.8, bevel=0.02, name='cornice')   # cornice and parapet against the sky
par = box(0, 0.2, 37.6, 0.5, 0.6, TRIM, z=12.3, bevel=0.02, name='parapet')
for x in COLS:
    for z in ROWS:
        box(x, -0.12, W + 0.6, 0.5, 0.16, TRIM, z=z - H/2 - 0.16, bevel=0.01, name='sill')                 # sill
        box(x, -0.04, W + 0.3, 0.14, 0.12, TRIM, z=z + H/2, bevel=0.04, name='head')                      # head band
        hero = (x, z) == (0.0, 0.0)
        if not hero:   # aluminium frame and glass (the hero opening has neither: the camera goes through it)
            for (fx, fz, fw, fh) in ((x, z - H/2, W, 0.12), (x, z + H/2 - 0.12, W, 0.12), (x - W/2, z - H/2, 0.12, H), (x + W/2 - 0.12, z - H/2, 0.12, H)):
                box(fx + (fw/2 if fw < 1 else 0), REC - 0.02, fw, 0.1, fh, ALU, z=fz, bevel=0, name='frame')
            box(x, REC, W, 0.02, H, GL, z=z - H/2, bevel=0, name='glass')
            lit = LIT.get((x, z))
            RM = ROOMW if lit else NIGHTGL   # an open room behind the glass: back wall, floor, ceiling, side walls (no front face)
            box(x, REC + 5.0, W + 2.0, 0.1, H + 1.2, RM, z=z - H/2 - 0.6, bevel=0, name='back')
            box(x, REC + 2.6, W + 2.0, 4.9, 0.1, RM, z=z - H/2 - 0.6, bevel=0, name='floor')
            box(x, REC + 2.6, W + 2.0, 4.9, 0.1, RM, z=z + H/2 + 0.5, bevel=0, name='ceil')
            for sx in (-1, 1): box(x + sx*(W/2 + 1.0), REC + 2.6, 0.1, 4.9, H + 1.2, RM, z=z - H/2 - 0.6, bevel=0, name='side')
            if lit:   # a desk and a chair back against the light, so the room reads as a room
                box(x - 1.8, REC + 3.0, 3.2, 1.2, 0.9, DARKIN, z=z - H/2 - 0.6, bevel=0.02, name='desk')
                box(x + 2.4, REC + 1.8, 0.8, 0.8, 1.3, DARKIN, z=z - H/2 - 0.6, bevel=0.05, name='chair')
            if lit:
                col, e = lit; area(x, REC + 2.2, z + H/2 + 0.3, W*0.6, 2.0, e, col, rot=(0, 0, 0))   # a ceiling light facing down
                box(x + 1.6, REC + 4.6, 2.2, 0.1, 1.4, emis('scr', (1.0, 0.62, 0.30) if col[0] > col[2] else (0.45, 0.62, 1.0), 3.0), z=z - 0.6, bevel=0, name='glow')   # a lit surface deep in the room
        else:
            box(x, REC, W, 0.02, H, HOLE, z=z - H/2, bevel=0, name='hole')
            area(x, REC + 1.0, z, W, H, 900, (1.0, 0.80, 0.56), rot=(math.radians(-90), 0, 0))   # the lamp-lit room behind lights the reveals
# night light: dark navy sky dome, warm street light from below, a cold moonlit rim along the parapet
sky(top=(0.010, 0.014, 0.030), horizon=(0.030, 0.036, 0.060), strength=0.9)
for x in (-14, 0, 14): point(x, -30.0, -32.0, 12000, (1.0, 0.70, 0.40), r=1.5)   # street lights below and well in front, so sill shadows stay short
area(0, -30, 30, 50, 4, 420, (0.55, 0.65, 1.0), rot=(math.radians(-50), 0, 0))   # cold sky light from above
camera((0, -60.0, 0), (0, 0, 0), lens=36.0 if VIEW == 'wide' else 36.0 * 60.0 / 16.0)
sc.camera.data.sensor_fit = 'HORIZONTAL'; sc.camera.data.sensor_width = 36.0
os.makedirs(os.path.dirname(OUT), exist_ok=True)
RW, RH = (2880, 1620) if VIEW == 'wide' else (3200, 1800)
render(OUT, w=RW, h=RH, samples=SPP, transparent=True, exposure=0.0, look='AgX - Medium High Contrast')
print('wrote', OUT)
