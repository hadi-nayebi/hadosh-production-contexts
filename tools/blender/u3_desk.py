"""U3 · Origin (and U4's desk shot): a 2017 desk in a plaster room behind one lit window, at night.
Plates (same set, different cameras), each 2304x1188 (film frame centred, 20%/10% overscan):
  win    - outside: the facade at night, one window lit (2880x1620, room for a push into it)
  paper  - the 2017 paper on its reading stand under the lamp (title drawn by the player)
  cards  - two standing cards on the desk (English / German), the thread drawn by the player
  top    - the clear desk surface in the lamp pool, where the token tiles play out
  ruler  - U4: a long plaster ruler on the desk from 2017 to today, three small job cards
  tower0..tower6 - U3 L23: the same view with 0..6 layers of the Transformer built
Usage: u3_desk.py [only=win,paper,...] [spp=N] [scale=1]"""
import sys, os, json, math, random
sys.path.insert(0, '/home/claude/q4/blender')
from maquette import *
import bpy_extras
args = dict(a.split('=') for a in sys.argv[1:] if '=' in a)
ONLY = args['only'].split(',') if 'only' in args else None
SPP = int(args.get('spp', '64')); SCL = float(args.get('scale', '1.0'))
OUT = args.get('out', '/home/claude/q4/render/u3/')
reset(); sc = bpy.context.scene; rnd = random.Random(3)
PL = plaster('pl', (0.80, 0.78, 0.74), 0.85); PLD = plaster('pld', (0.62, 0.60, 0.57), 0.85)
WALL = plaster('wall', (0.55, 0.53, 0.50), 0.9); FLOOR = plaster('floor', (0.42, 0.40, 0.38), 0.9)
PAPER = plaster('paper', (0.95, 0.93, 0.89), 0.6)
_pb = PAPER.node_tree.nodes['Principled BSDF']; _pb.inputs['Emission Color'].default_value = (1, 0.96, 0.9, 1); _pb.inputs['Emission Strength'].default_value = 0.04
def emis(name, col, strength):
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree
    for n in list(nt.nodes):
        if n.type != 'OUTPUT_MATERIAL': nt.nodes.remove(n)
    e = nt.nodes.new('ShaderNodeEmission'); e.inputs[0].default_value = (*col, 1); e.inputs[1].default_value = strength
    nt.links.new(e.outputs[0], nt.nodes['Material Output'].inputs['Surface']); return m
BULB = emis('bulb', (1.0, 0.86, 0.66), 30.0)
def cyl(x, y, z, r, h, m, name='cyl', seg=32, r2=None):
    me = bpy.data.meshes.new(name); bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, cap_tris=False, segments=seg, radius1=r, radius2=r if r2 is None else r2, depth=h)
    for v in bm.verts: v.co.z += h/2
    bm.to_mesh(me); bm.free(); o = bpy.data.objects.new(name, me); bpy.context.collection.objects.link(o)
    o.location = (x, y, z); me.materials.append(m)
    for p in me.polygons: p.use_smooth = True
    return o
ANCH = {}
def quad(name, x, y, z, w, h):  # a vertical card facing +y (toward the room): corners TL,TR,BR,BL
    ANCH[name] = [(x+w/2, y+0.007, z+h), (x-w/2, y+0.007, z+h), (x-w/2, y+0.007, z), (x+w/2, y+0.007, z)]   # screen TL,TR,BR,BL (+x is screen-left)

# ---------------- the room (units: metres, a model room at 1:1 for simplicity) ----------------
# floor y from -2.6 (window wall) to 3.4; x -3..3; height 3.0. The desk stands against the window wall.
box(0, 0.4, 6.0, 6.0, 0.05, FLOOR, z=-0.05, bevel=0, name='floor')
box(0, 0.4, 6.0, 6.0, 0.05, WALL, z=3.0, bevel=0, name='ceiling')
box(-3.0, 0.4, 0.1, 6.0, 3.0, WALL, bevel=0, name='wallL'); box(3.0, 0.4, 0.1, 6.0, 3.0, WALL, bevel=0, name='wallR')
box(0, 3.4, 6.0, 0.1, 3.0, WALL, bevel=0, name='wallB')
# window wall (y=-2.6) with one opening 1.5 x 1.3 at sill 1.0, centred x=0.4
WX, WZ, WW, WH = 0.4, 1.0, 1.5, 1.3
FACW = plaster('facw', (0.30, 0.29, 0.28), 0.9)
for (x0, x1, z0, z1) in [(-9, WX-WW/2, -0.1, 12), (WX+WW/2, 9, -0.1, 12), (WX-WW/2, WX+WW/2, -0.1, WZ), (WX-WW/2, WX+WW/2, WZ+WH, 12)]:
    box((x0+x1)/2, -2.65, x1-x0, 0.2, z1-z0, FACW, z=z0, bevel=0, name='frontwall')
box(WX, -2.65, 18, 0.2, 3.2, FACW, z=-3.3, bevel=0, name='frontwall_low')
box(WX, -2.64, WW, 0.04, 0.05, PL, z=WZ+WH*0.5, bevel=0, name='mullion_h'); box(WX, -2.64, 0.04, 0.04, WH, PL, z=WZ, bevel=0, name='mullion_v')
box(WX, -2.50, WW+0.2, 0.25, 0.05, PL, z=WZ-0.05, bevel=0.1, name='sill')
# the facade outside (seen in the 'win' plate): a plaster building front with a dim window grid
FAC = plaster('fac', (0.40, 0.39, 0.37), 0.9)
for k in range(-4, 5):
    for r in range(0, 4):
        if k == 0 and r == 0: continue
        x = WX + k*2.6; z = WZ + r*3.0
        lit = rnd.random() < 0.30
        box(x, -2.76, WW, 0.02, WH, emis(f'w{k}{r}', (1.0, 0.80, 0.58), 0.35) if lit else emis(f'd{k}{r}', (0.10, 0.13, 0.20), 0.14), z=z, bevel=0, name='facwin')
# ---------------- the desk and its things ----------------
DX, DY, DZ = 0.4, -1.95, 0.76         # desk top centre (under the window), top height
box(DX, DY, 2.0, 0.85, 0.05, PL, z=DZ-0.05, bevel=0.02, name='desktop')
for sx in (-0.92, 0.92):
    for sy in (-0.36, 0.36): box(DX+sx, DY+sy, 0.06, 0.06, DZ-0.05, PLD, bevel=0.05, name='leg')
# the desk's front: a modesty panel with two drawers across the front, so a camera at desk height sees the desk's
# own face below its top, not the void under it (review 5, blocker 1: the cards plate had 245 black rows)
box(DX, DY+0.405, 1.92, 0.025, DZ-0.17, PLD, z=0.12, bevel=0.004, name='deskfront')
for sx in (-0.48, 0.48):
    box(DX+sx, DY+0.425, 0.80, 0.02, 0.20, PL, z=DZ-0.30, bevel=0.004, name='drawer')
    kn = cyl(DX+sx, DY+0.435, DZ-0.20, 0.014, 0.03, PLD, name='knob'); kn.rotation_euler = (-math.pi/2, 0, 0)
# lamp: base, two arms, shade, bulb, a warm spot down onto the desk
LX, LY = DX-0.72, DY+0.22
cyl(LX, LY, DZ, 0.11, 0.025, PLD, name='lampbase')
a1 = cyl(LX, LY, DZ+0.02, 0.012, 0.42, PLD, name='arm1'); a1.rotation_euler = (math.radians(-12), math.radians(18), 0)
a2 = cyl(LX+0.13, LY-0.08, DZ+0.42, 0.012, 0.36, PLD, name='arm2'); a2.rotation_euler = (math.radians(30), math.radians(55), 0)
shade = cyl(LX+0.40, LY-0.20, DZ+0.50, 0.10, 0.13, PL, r2=0.035, name='shade'); shade.rotation_euler = (math.radians(20), math.radians(-35), 0)
d = bpy.data.lights.new('lamp', 'SPOT'); d.energy = float(args.get('lampe', '200')); d.color = (1.0, 0.80, 0.55); d.spot_size = math.radians(float(args.get('spot', '115'))); d.spot_blend = 0.7; d.shadow_soft_size = 0.05
lamp = bpy.data.objects.new('lamp', d); bpy.context.collection.objects.link(lamp); lamp.location = (LX+0.42, LY-0.22, DZ+0.50)
lamp.rotation_euler = (Vector((DX+float(args.get('aimx', '-0.15')), DY+float(args.get('aimy', '0.05')), DZ)) - lamp.location).to_track_quat('-Z', 'Y').to_euler()
pt = bpy.data.lights.new('fill', 'POINT'); pt.energy = 5; pt.color = (1.0, 0.82, 0.6); pt.shadow_soft_size = 0.6
f = bpy.data.objects.new('fill', pt); bpy.context.collection.objects.link(f); f.location = (DX+0.6, DY+1.4, 2.2)
# props: a mug, a pen, a closed stack of papers (texture only)
cyl(DX+0.78, DY+0.16, DZ, 0.045, 0.10, PL, name='mug')
pen = cyl(DX+0.45, DY-0.25, DZ+0.006, 0.006, 0.15, PLD, name='pen'); pen.rotation_euler = (0, math.radians(90), math.radians(25))
for k in range(9): box(DX-0.84+rnd.uniform(-0.01, 0.01), DY-0.26, 0.30, 0.22, 0.004, PAPER, z=DZ+k*0.0045, bevel=0, name='stack').rotation_euler = (0, 0, math.radians(rnd.uniform(-4, 4)))
# reading stand with the paper (paper face drawn by the player)
G_PAPER = []
SX, SY = DX+0.18, DY+0.05
G_PAPER.append(box(SX, SY-0.07, 0.36, 0.05, 0.02, PLD, z=DZ, bevel=0.1, name='standfoot'))
st = box(SX, SY-0.02, 0.40, 0.02, 0.44, PLD, z=DZ+0.02, bevel=0.03, name='standback'); st.rotation_euler = (math.radians(14), 0, 0); G_PAPER.append(st)
pp = box(SX, SY, 0.36, 0.006, 0.48, PAPER, z=DZ+0.03, bevel=0.0, name='paper2017'); pp.rotation_euler = (math.radians(14), 0, 0); G_PAPER.append(pp)
TL = math.radians(14); PH_ = 0.48; ZT = DZ+0.03+PH_*math.cos(TL); YT = SY+0.004-PH_*math.sin(TL)
ANCH['paper'] = [(SX+0.18, YT, ZT), (SX-0.18, YT, ZT), (SX-0.18, SY+0.004, DZ+0.03), (SX+0.18, SY+0.004, DZ+0.03)]   # screen TL,TR,BR,BL
# two standing cards (L19): English and German
G_CARDS = []
for nm, x in [('card_en', DX+0.42), ('card_de', DX-0.35)]:   # cameras look toward -y, so +x is screen-left
    G_CARDS.append(box(x, DY+0.05, 0.62, 0.012, 0.22, PAPER, z=DZ+0.012, bevel=0.0, name=nm))
    G_CARDS.append(box(x, DY+0.01, 0.40, 0.08, 0.012, PLD, z=DZ, bevel=0.1, name=nm+'_foot'))
    quad(nm, x, DY+0.05, DZ+0.012, 0.62, 0.22)
# U4 ruler: a long plaster ruler across the desk, tick marks every 5 cm (texture only, years drawn by the player)
G_RULER = [box(DX, DY+0.15, 1.86, 0.09, 0.016, PL, z=DZ, bevel=0.15, name='ruler')]   # in front of the job cards
for k in range(0, 37):
    G_RULER.append(box(DX-0.90+k*0.05, DY+0.175, 0.004, 0.02 if k % 2 else 0.035, 0.002, PLD, z=DZ+0.016, bevel=0, name='tick'))
ANCH['ruler'] = [(DX+0.85-k*(1.70/9), DY+0.15, DZ+0.016) for k in range(10)]     # 2017 .. 2026 positions
G_JOBS = []
for k, x in enumerate([DX+0.58, DX, DX-0.58]):
    G_JOBS.append(box(x, DY-0.20, 0.50, 0.01, 0.26, PAPER, z=DZ+0.01, bevel=0, name=f'job{k}'))
    G_JOBS.append(box(x, DY-0.24, 0.32, 0.06, 0.01, PLD, z=DZ, bevel=0.1, name=f'jobfoot{k}'))
    quad(f'job{k}', x, DY-0.20, DZ+0.01, 0.50, 0.26)
# U3 L23: the Transformer - six stacked layers, each a plaster board carrying a row of token tiles,
# with a faint amber seam between layers (attention inside). Seen against the window. Plates: tower0 (desk
# without it) and tower (with it); the player reveals it layer by layer with a rising clip.
G_TOWER = []; G_TL = []
AMB = emis('seam', (1.0, 0.50, 0.14), 0.9)
TX, TY, NL, PITCH = DX, DY-0.08, 6, 0.085
for L in range(NL):
    z = DZ + L*PITCH; n0 = len(G_TOWER)
    G_TOWER.append(box(TX, TY, 0.56, 0.32, 0.018, PL, z=z, bevel=0.15, name=f'tl{L}'))
    G_TOWER.append(box(TX, TY, 0.50, 0.26, 0.004, AMB, z=z+0.018, bevel=0, name=f'seam{L}'))
    for k in range(6):
        G_TOWER.append(box(TX-0.20+k*0.08, TY+0.06, 0.062, 0.05, 0.032, PAPER, z=z+0.022, bevel=0.2, name=f'tt{L}{k}'))
    for sx in (-0.25, 0.25):
        for sy in (-0.13, 0.13): G_TOWER.append(cyl(TX+sx, TY+sy, z+0.018, 0.009, PITCH-0.018, PLD, name='post', seg=12))
    G_TL.append(G_TOWER[n0:])
ANCH['tower_levels'] = [(TX, TY+0.16, DZ+L*PITCH) for L in range(NL)] + [(TX, TY+0.16, DZ+NL*PITCH+0.02)]
ANCH['tower_side'] = [(TX+0.28, TY+0.16, DZ), (TX-0.28, TY+0.16, DZ), (TX-0.28, TY+0.16, DZ+NL*PITCH+0.02), (TX+0.28, TY+0.16, DZ+NL*PITCH+0.02)]
ANCH['tower_feed'] = [(TX+0.0, TY-0.16, DZ+NL*PITCH*0.5)]
# outside: the night city beyond the window - distant blocks whose window grids are lit at random
BACK = bpy.data.materials.new('backdrop'); BACK.use_nodes = True; nt = BACK.node_tree
for n in list(nt.nodes):
    if n.type != 'OUTPUT_MATERIAL': nt.nodes.remove(n)
tc = nt.nodes.new('ShaderNodeTexCoord'); sx = nt.nodes.new('ShaderNodeSeparateXYZ'); cx = nt.nodes.new('ShaderNodeCombineXYZ')
nt.links.new(tc.outputs['Object'], sx.inputs[0]); nt.links.new(sx.outputs['X'], cx.inputs['X']); nt.links.new(sx.outputs['Z'], cx.inputs['Y'])
def vm(op, a, b=None):
    n = nt.nodes.new('ShaderNodeVectorMath'); n.operation = op; nt.links.new(a, n.inputs[0])
    if b is not None:
        if isinstance(b, tuple): n.inputs[1].default_value = b
        else: nt.links.new(b, n.inputs[1])
    return n.outputs[0]
def mth(op, a, b):
    n = nt.nodes.new('ShaderNodeMath'); n.operation = op; nt.links.new(a, n.inputs[0])
    if isinstance(b, (int, float)): n.inputs[1].default_value = b
    else: nt.links.new(b, n.inputs[1])
    return n.outputs[0]
q = vm('DIVIDE', cx.outputs[0], (3.0, 3.2, 1.0))           # window bays 3.0 m wide, storeys 3.2 m
cell = vm('FLOOR', q); fr = vm('FRACTION', q)
fs = nt.nodes.new('ShaderNodeSeparateXYZ'); nt.links.new(fr, fs.inputs[0])
mask = mth('MULTIPLY', mth('LESS_THAN', fs.outputs['X'], 0.55), mth('LESS_THAN', fs.outputs['Y'], 0.58))
wn = nt.nodes.new('ShaderNodeTexWhiteNoise'); wn.noise_dimensions = '3D'; nt.links.new(cell, wn.inputs['Vector'])
lit = mth('GREATER_THAN', wn.outputs['Value'], 0.80)
wn2 = nt.nodes.new('ShaderNodeTexWhiteNoise'); wn2.noise_dimensions = '4D'; nt.links.new(cell, wn2.inputs['Vector']); wn2.inputs['W'].default_value = 7.0
strength = mth('MULTIPLY', mth('MULTIPLY', mask, lit), mth('ADD', mth('MULTIPLY', wn2.outputs['Value'], 0.30), 0.18))   # dim, varied windows: a far city, not a grid of lamps
em = nt.nodes.new('ShaderNodeEmission'); em.inputs[0].default_value = (1.0, 0.82, 0.60, 1); nt.links.new(strength, em.inputs[1])
df = nt.nodes.new('ShaderNodeBsdfDiffuse'); df.inputs[0].default_value = (0.05, 0.05, 0.055, 1)
ad = nt.nodes.new('ShaderNodeAddShader'); nt.links.new(em.outputs[0], ad.inputs[0]); nt.links.new(df.outputs[0], ad.inputs[1])
nt.links.new(ad.outputs[0], nt.nodes['Material Output'].inputs['Surface'])
for k in range(260):
    y = -rnd.uniform(320, 900); x = WX + rnd.uniform(-0.75, 0.75)*(-y); w = rnd.uniform(18, 46); h = rnd.uniform(60, 300)
    o = box(x, y, w, rnd.uniform(8, 16), h, BACK, z=-6, bevel=0, name='backdrop')
    o.visible_diffuse = False; o.visible_shadow = False   # the far city is seen, it does not light the set
box(WX, -14, 80, 22, 0.1, plaster('street', (0.20, 0.20, 0.21), 0.9), z=-3.2, bevel=0, name='street')
for k in range(-4, 5):  # the building's lower floor line, so the window sits on an upper storey
    box(WX+k*2.6, -2.78, 2.6, 0.06, 0.08, PL, z=WZ-0.25, bevel=0, name='cornice')
sl = bpy.data.lights.new('streetlamp', 'SPOT'); sl.energy = 90; sl.color = (1.0, 0.78, 0.52); sl.spot_size = math.radians(55); sl.spot_blend = 0.9; sl.shadow_soft_size = 0.3
so = bpy.data.objects.new('streetlamp', sl); bpy.context.collection.objects.link(so); so.location = (WX-3.2, -6.0, -2.4)
so.rotation_euler = (Vector((WX-1.5, -2.8, 2.6)) - so.location).to_track_quat('-Z', 'Y').to_euler()
mo = bpy.data.lights.new('moon', 'SUN'); mo.energy = 0.08; mo.color = (0.62, 0.72, 1.0); mo.angle = math.radians(3)
mob = bpy.data.objects.new('moon', mo); bpy.context.collection.objects.link(mob); mob.rotation_euler = (math.radians(62), 0, math.radians(-25))
gw = bpy.data.lights.new('roomglow', 'AREA'); gw.energy = 700; gw.size = 1.4; gw.color = (1.0, 0.80, 0.55)
GLOW = bpy.data.objects.new('roomglow', gw); bpy.context.collection.objects.link(GLOW); GLOW.location = (WX, -1.2, 1.9)
GLOW.rotation_euler = (Vector((WX, -3, 1.6)) - GLOW.location).to_track_quat('-Z', 'Y').to_euler()
sky(top=(0.003, 0.005, 0.012), horizon=(0.016, 0.022, 0.040), strength=1.0)
ANCH['window'] = [(WX-WW/2, -2.7, WZ+WH), (WX+WW/2, -2.7, WZ+WH), (WX+WW/2, -2.7, WZ), (WX-WW/2, -2.7, WZ)]
ANCH['win_c'] = [(WX, -2.7, WZ+WH/2)]
ANCH['desk_mid'] = [(DX, DY, DZ)]; ANCH['desk_corners'] = [(DX-1.0, DY-0.42, DZ), (DX+1.0, DY-0.42, DZ), (DX+1.0, DY+0.42, DZ), (DX-1.0, DY+0.42, DZ)]
# ---------------- cameras ----------------
CAMS = {
  'win':   dict(loc=(WX, -12.0, 2.6), tgt=(WX, -2.6, 1.7), lens=50, wide=1.5, hgt=1.5, vis=G_PAPER, fstop=2.8),
  'paper': dict(loc=(SX+0.10, DY+1.25, DZ+0.44), tgt=(SX, SY, DZ+0.24), lens=42, vis=G_PAPER, focus=(SX, SY, DZ+0.24), fstop=1.4),
  'cards': dict(loc=(DX+0.03, DY+1.80, DZ+0.44), tgt=(DX+0.03, DY+0.05, DZ+0.12), lens=40, vis=G_CARDS, focus=(DX, DY+0.05, DZ+0.1), fstop=1.6),
  'top':   dict(loc=(DX, DY+1.10, DZ+0.70), tgt=(DX, DY-0.02, DZ), lens=34, vis=[], focus=(DX, DY, DZ), fstop=2.2),
  'ruler': dict(loc=(DX+0.05, DY+1.70, DZ+0.66), tgt=(DX, DY+0.05, DZ+0.08), lens=30, vis=G_RULER+G_JOBS, focus=(DX, DY, DZ+0.05), fstop=2.2),
}
# the tower plates: the same view with 0..6 layers built, so every plate carries its own correct light and shadow
for k in range(NL+1):
    CAMS[f'tower{k}'] = dict(loc=(DX+0.05, DY+1.75, DZ+0.55), tgt=(DX, DY-0.3, DZ+0.22), lens=46, vis=[o for g in G_TL[:k] for o in g],
                             focus=(DX, DY-0.08, DZ+0.25), fstop=2.8, spp=48)
GROUPS = G_PAPER + G_CARDS + G_RULER + G_JOBS + G_TOWER
# page light: a soft warm area light from the reader's side, on only for the plates whose words sit on
# vertical paper faces (paper, cards, job cards). The desk lamp is a downward spot, so without it those faces
# fall into shade and dark ink on them misses 4.5:1. Motivated as the lamp pool's bounce back toward the reader.
PGE = float(args.get('pagee', '9'))
pl_d = bpy.data.lights.new('pagelight', 'AREA'); pl_d.energy = PGE; pl_d.size = 0.9; pl_d.color = (1.0, 0.86, 0.66)
pl_d.spread = math.radians(70)
PAGELIT = {'paper': (SX, SY, DZ+0.26), 'cards': (DX+0.03, DY+0.05, DZ+0.12), 'ruler': (DX, DY+0.05, DZ+0.10)}
PLO = bpy.data.objects.new('pagelight', pl_d); bpy.context.collection.objects.link(PLO)
# light linking: the page light reaches only the paper faces (paper, cards, job cards); the room, desk and lamp keep their night light
PFC = bpy.data.collections.new('pagefaces')
for o in bpy.data.objects:
    if o.type == 'MESH' and (o.name.startswith('paper2017') or o.name in ('card_en', 'card_de') or o.name in ('job0', 'job1', 'job2')):
        PFC.objects.link(o)
PLO.light_linking.receiver_collection = PFC
print('pagefaces', [o.name for o in PFC.objects])
for name, cm in CAMS.items():
    if ONLY and name not in ONLY: continue
    for o in GROUPS: o.hide_render = o not in cm['vis']
    GLOW.hide_render = name != 'win'
    PLO.hide_render = name not in PAGELIT
    if name in PAGELIT:
        tg = Vector(PAGELIT[name]); cl = Vector(cm['loc'])
        PLO.location = tg + (cl - tg).normalized() * 1.1 + Vector((0, 0, 0.25))
        PLO.rotation_euler = (tg - PLO.location).to_track_quat('-Z', 'Y').to_euler()
    for o in [o for o in bpy.data.objects if o.type == 'CAMERA']: bpy.data.objects.remove(o)
    wide = cm.get('wide', 1.2); hgt = cm.get('hgt', 1.1); PW, PH = int(1920*wide), int(1080*hgt)
    fd = (Vector(cm.get('focus', cm['tgt'])) - Vector(cm['loc'])).length
    cam = camera(cm['loc'], cm['tgt'], lens=cm['lens']/wide, clip=500, fstop=None if 'nodof' in args else cm.get('fstop'), focus=fd); cam.data.sensor_fit = 'HORIZONTAL'
    cam.data.clip_start = 0.01
    W, H = int(PW*SCL), int(PH*SCL); sc.render.resolution_x, sc.render.resolution_y = W, H
    bpy.context.view_layer.update(); out = {}
    for k, pts in ANCH.items():
        out[k] = []
        for p in pts:
            co = bpy_extras.object_utils.world_to_camera_view(sc, cam, Vector(p))
            out[k].append([round(co.x*PW - (PW-1920)/2, 1), round((1-co.y)*PH - (PH-1080)/2, 1), round(co.z, 3)])
    json.dump(out, open(OUT+f'{name}_anchors.json', 'w'))
    render(OUT+f'{name}.png', W, H, samples=min(SPP, cm.get('spp', SPP)))
    print('plate', name)
