"""U2b, 75-94 s (the industry is modelled at about twice real height, so it reads from 9 km beside the 1.5 km cube): the whole model city at night, seen from above (beats b11 and b12).
Same city generator as chapter one; the month cube is NOT rendered here: the player draws it as tokens
hanging over the city, so the plate is rendered from the player's own camera and lies behind it.

Coordinates: 1 player unit = 100 m.  player (x, y, z) = (X/100 + 403, Z/100 + G, -Y/100 - 106.5)
so the city's month-cube site (cx, cy) sits under the token cube at player (400, *, -110) and the ground is y = G.

Passes, all from the same camera, added by the player with 'lighter':
  base  the city by moonlight, dim windows; the industrial district dark
  net1/net2/net3  the amber token network along every street, lighting the street canyons
        (split later by tools/assets/city_layers.py into rings around the cube, for the spreading wave)
  pool  the warm light the hanging cube throws on the roofs below it
  ind   the industrial district by the river lit cold blue: floodlights, chimney rings, rails
Usage: u2_city.py [spp=N] [scale=1] [layers=base,net,pool,ind] [out=DIR]"""
import sys, os, math, random, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from scene_u1 import *
import bmesh, bpy_extras
from mathutils import Vector
args = dict(a.split('=') for a in sys.argv[1:] if '=' in a)
SPP = int(args.get('spp', '64')); SCL = float(args.get('scale', '1')); LAY = args.get('layers', 'base,net,pool,ind').split(',')
OUT = args.get('out', '/home/claude/q4/render/u2city2/'); os.makedirs(OUT, exist_ok=True)
W, Hh = int(2880*SCL), int(1620*SCL)
G = 16.63
def B(p): return Vector(((p[0]-403)*100, -(p[2]+106.5)*100, (p[1]-G)*100))     # player -> Blender metres
# the player's camera at 76.4 s (widest point of the push), looking at T; the plate is drawn at T
T = (392.0, 20.0, -100.0); AX = Vector((0.45, 0.45, 0.77)).normalized(); D0 = 100.0
CAMP = tuple(Vector(T) + AX*D0)
IND = B((372, G, -86)); IR = 1100.0                     # industrial district: centre and half-size, astride the river

reset()
city(clear=(cx, cy, 0), extent=12000, core=(cx, cy), core_r=3200, carve=[(IND.x, IND.y, IR)])
for o in list(bpy.data.objects):
    if o.name.startswith('doomed'): bpy.data.objects.remove(o)
# massing (review 3 blocker 3: from 9 km the generator's 10-24 m blocks read as a flat grid, a circuit board): every block is
# raised 1.8x, as the industry is, and four districts get towers, so the city has skylines that cast long moon shadows across
# the streets. Each box is 8 vertices in a row (world_city.instanced_boxes), so a box is raised whole and never torn.
TOWN = [((cx, cy), 2600, 1.0), ((cx+3600, cy+2300), 1500, 0.8), ((cx-4200, cy-1300), 1700, 0.75), ((cx+1700, cy-4400), 1300, 0.65)]
rt = random.Random(23); me = bpy.data.objects['city'].data; V = me.vertices
for k in range(0, len(V), 8):
    zs = [V[k+q].co.z for q in range(8)]; top = max(zs)
    if top <= 0: continue
    x = sum(V[k+q].co.x for q in range(8))/8; y = sum(V[k+q].co.y for q in range(8))/8
    c = max(w*math.exp(-((x-px)**2+(y-py)**2)/(R*R)) for (px, py), R, w in TOWN)
    h = top*1.8 + (rt.choice([60, 110, 170, 240, 320])*c*rt.uniform(0.8, 1.2) if rt.random() < 0.45*c else 0.0)
    for q in range(8):
        if V[k+q].co.z > 0.5*top: V[k+q].co.z = h
me.update()
# night facades: a window grid at real floor scale, ~18% lit, dim warm white; WINK switches it off for light passes
cm = bpy.data.objects['city'].data.materials[0]; nt = cm.node_tree; b = nt.nodes['Principled BSDF']
b.inputs['Base Color'].default_value = (0.42, 0.41, 0.39, 1)
geo = nt.nodes.new('ShaderNodeNewGeometry'); sp = nt.nodes.new('ShaderNodeSeparateXYZ'); nt.links.new(geo.outputs['Position'], sp.inputs[0])
def M(op, a, bb=None):
    n = nt.nodes.new('ShaderNodeMath'); n.operation = op
    for i, v in enumerate([a, bb]):
        if v is None: continue
        if isinstance(v, (int, float)): n.inputs[i].default_value = v
        else: nt.links.new(v, n.inputs[i])
    return n
cu = M('DIVIDE', M('ADD', sp.outputs['X'], sp.outputs['Y']).outputs[0], 5.0).outputs[0]; cz = M('DIVIDE', sp.outputs['Z'], 3.6).outputs[0]
cell = nt.nodes.new('ShaderNodeCombineXYZ'); nt.links.new(M('FLOOR', cu).outputs[0], cell.inputs[0]); nt.links.new(M('FLOOR', cz).outputs[0], cell.inputs[1])
wn = nt.nodes.new('ShaderNodeTexWhiteNoise'); wn.noise_dimensions = '3D'; nt.links.new(cell.outputs[0], wn.inputs['Vector'])
nz = nt.nodes.new('ShaderNodeSeparateXYZ'); nt.links.new(geo.outputs['Normal'], nz.inputs[0])
side = M('LESS_THAN', M('ABSOLUTE', nz.outputs['Z']).outputs[0], 0.5).outputs[0]
lit = M('MULTIPLY', M('MULTIPLY', M('GREATER_THAN', wn.outputs['Value'], 0.78).outputs[0], side).outputs[0], M('GREATER_THAN', sp.outputs['Z'], 4.0).outputs[0]).outputs[0]
WINK = M('MULTIPLY', lit, 1.6)
b.inputs['Emission Color'].default_value = (1.0, 0.88, 0.72, 1); nt.links.new(WINK.outputs[0], b.inputs['Emission Strength'])

def emis(name, col, strength):
    m = bpy.data.materials.new(name); m.use_nodes = True; t = m.node_tree
    for n in list(t.nodes):
        if n.type != 'OUTPUT_MATERIAL': t.nodes.remove(n)
    e = t.nodes.new('ShaderNodeEmission'); e.inputs[0].default_value = (*col, 1); e.inputs[1].default_value = strength
    t.links.new(e.outputs[0], t.nodes['Material Output'].inputs['Surface']); return m

# ---- the amber network: every street centre line (the city generator's own grid, same seed) ----
random.seed(4); extent = 12000
xs = [-extent]
while xs[-1] < extent: xs.append(xs[-1]+random.choice([120, 130, 150, 170]) + (55 if len(xs) % 5 == 0 else 24))
ys = [-extent]
while ys[-1] < extent: ys.append(ys[-1]+random.choice([110, 120, 140, 160]) + (55 if len(ys) % 6 == 0 else 24))
NET = emis('net', (1.0, 0.42, 0.06), 6.0); NETA = emis('neta', (1.0, 0.50, 0.10), 12.0)
specs, aspecs = [], []
inind = lambda x, y: abs(x-IND.x) < IR+40 and abs(y-IND.y) < IR+40
for i, x in enumerate(xs):
    for j in range(len(ys)-1):
        y0, y1 = ys[j], ys[j+1]
        if inind(x, (y0+y1)/2): continue
        (aspecs if i % 5 == 0 else specs).append((x, (y0+y1)/2, 8 if i % 5 == 0 else 3.5, y1-y0, 0.8))
for j, y in enumerate(ys):
    for i in range(len(xs)-1):
        x0, x1 = xs[i], xs[i+1]
        if inind((x0+x1)/2, y): continue
        (aspecs if j % 6 == 0 else specs).append(((x0+x1)/2, y, x1-x0, 8 if j % 6 == 0 else 3.5, 0.8))
net = instanced_boxes('net', specs, NET); neta = instanced_boxes('neta', aspecs, NETA)

# ---- the industrial district by the river: a power station, chimneys, sawtooth sheds, gasholders, rail yard, quay cranes ----
def cone(x, y, z, r1, r2, h, m, name='cone', seg=40):
    me = bpy.data.meshes.new(name); bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, cap_tris=False, segments=seg, radius1=r1, radius2=r2, depth=h)
    for v in bm.verts: v.co.z += h/2
    bm.to_mesh(me); bm.free(); o = bpy.data.objects.new(name, me); bpy.context.collection.objects.link(o)
    o.location = (x, y, z); me.materials.append(m)
    for p in me.polygons: p.use_smooth = True
    return o
def sawtooth(x, y, w, d, h, n, m, name='saw'):
    """a long shed (w along x, d along y) whose roof is n north-light teeth"""
    verts, faces = [], []
    def quad(a, b_, c, dd):
        o = len(verts); verts.extend([a, b_, c, dd]); faces.append((o, o+1, o+2, o+3))
    x0, y0 = x-w/2, y-d/2; tw = d/n; th = h*0.35
    quad((x0, y0, 0), (x0+w, y0, 0), (x0+w, y0, h), (x0, y0, h))
    quad((x0+w, y0+d, 0), (x0, y0+d, 0), (x0, y0+d, h), (x0+w, y0+d, h))
    quad((x0, y0+d, 0), (x0, y0, 0), (x0, y0, h), (x0, y0+d, h))
    quad((x0+w, y0, 0), (x0+w, y0+d, 0), (x0+w, y0+d, h), (x0+w, y0, h))
    for k in range(n):
        ya, yb = y0+k*tw, y0+(k+1)*tw
        quad((x0, ya, h), (x0+w, ya, h), (x0+w, yb, h+th), (x0, yb, h+th))      # sloping roof
        quad((x0+w, yb, h), (x0, yb, h), (x0, yb, h+th), (x0+w, yb, h+th))      # glazed north face
        o = len(verts); verts.extend([(x0, ya, h), (x0, yb, h+th), (x0, yb, h)]); faces.append((o, o+1, o+2))
        o = len(verts); verts.extend([(x0+w, ya, h), (x0+w, yb, h), (x0+w, yb, h+th)]); faces.append((o, o+1, o+2))
    me = bpy.data.meshes.new(name); me.from_pydata(verts, [], faces); me.update()
    ob = bpy.data.objects.new(name, me); bpy.context.collection.objects.link(ob); me.materials.append(m); return ob
PLI = plaster('ind', (0.52, 0.51, 0.50), 0.85); BRICK = plaster('brick', (0.42, 0.33, 0.29), 0.9)
STEEL = plaster('steel', (0.30, 0.31, 0.33), 0.55)
BLUE = emis('blue', (0.30, 0.52, 1.0), 22.0); BLUE2 = emis('blue2', (0.36, 0.58, 1.0), 8.0)
rr = random.Random(11); IX, IY = IND.x, IND.y
indlight, indlamps = [], []
box(IX, IY, 2*IR+40, 2*IR+40, 0.6, plaster('yard', (0.10, 0.10, 0.11), 0.9), bevel=0, name='yard')
# power station on the north bank: turbine hall, four cooling towers, two great stacks
PX, PY = IX-420, IY+620
box(PX+120, PY, 700, 220, 150, BRICK, bevel=0.5, name='hall'); indlight.append(box(PX+120, PY-111, 680, 2, 30, BLUE2, z=90, bevel=0, name='hallwin'))
for k in range(4):
    x = PX-330+k*360 if k < 2 else PX-150+(k-2)*360; y = PY+420 if k < 2 else PY+780
    cone(x, y, 0, 170, 104, 300, PLI, name='ct_low'); cone(x, y, 300, 104, 124, 130, PLI, name='ct_top')
    indlight.append(cone(x, y, 424, 125, 125, 8, BLUE, name='ct_rim'))
for k in range(2):
    x = PX+300+k*120; y = PY+150
    cone(x, y, 0, 55, 38, 1000, BRICK, name='stack')
    for q, zz in enumerate((860, 985)): indlight.append(cone(x, y, zz, 42 if q else 45, 42 if q else 45, 14, BLUE, name='stack_ring'))
# south bank: works with sawtooth sheds, chimneys, gasholders
for k in range(8):
    x = IX-IR+260+k*230; y = IY-420+rr.uniform(-80, 80); d = rr.uniform(420, 620)
    sawtooth(x, y, 200, d, 60, int(d//70), PLI, name='shed')
    indlight.append(box(x, y, 196, d*0.98, 2, BLUE2, z=61, bevel=0, name='shedglow'))
for k in range(6):
    x = IX+rr.uniform(-IR+150, IR-150); y = IY+rr.uniform(-IR+120, -80); h = rr.uniform(620, 820)
    cone(x, y, 0, 46, 30, h, BRICK, name='chimney')
    indlight.append(cone(x, y, h*0.88, 37, 37, 12, BLUE, name='ring')); indlight.append(cone(x, y, h-6, 32, 32, 6, BLUE, name='rim'))
for k in range(3):
    x = IX+IR-240-k*270; y = IY-IR+240; cone(x, y, 0, 120, 120, 150, STEEL, seg=48, name='gasholder')
    for q in range(3): indlight.append(cone(x, y, 35+q*40, 121, 121, 4, BLUE2, seg=48, name='band'))
# rail yard with wagons, and cranes on the quays
for k in range(12):
    y = IY-IR+60+k*16; box(IX, y, 2*IR-80, 6, 0.8, STEEL, bevel=0, name='track')
    indlight.append(box(IX, y, 2*IR-100, 1.4, 0.4, BLUE2, z=0.8, bevel=0, name='rail'))
    for q in range(rr.randint(4, 12)): box(IX-IR+120+rr.uniform(0, 2*IR-240), y, 22, 5, 5, STEEL, bevel=0, name='wagon')
for k in range(5):
    x = IX-IR+250+k*420; y = -1100+320*math.sin(x/1100.0)-160
    for dx in (-50, 50): box(x+dx, y, 12, 12, 200, STEEL, bevel=0, name='crane_leg')
    box(x, y+70, 14, 300, 14, STEEL, z=200, bevel=0, name='crane_jib'); indlight.append(box(x, y+200, 12, 12, 6, BLUE, z=214, bevel=0, name='crane_lamp'))
# floodlights: real lights, so the district's surfaces turn blue, not only its lamps
for k in range(22):
    x = IX+rr.uniform(-IR+60, IR-60); y = IY+rr.uniform(-IR+60, IR-60)
    cone(x, y, 0, 4, 4, 140, STEEL, seg=8, name='mast'); indlight.append(cone(x, y, 140, 12, 12, 6, BLUE, seg=12, name='flood'))
    ld = bpy.data.lights.new('fl', 'POINT'); ld.energy = 1.4e7; ld.color = (0.26, 0.46, 1.0); ld.shadow_soft_size = 8
    lo = bpy.data.objects.new('fl', ld); lo.location = (x, y, 160); bpy.context.collection.objects.link(lo); indlamps.append(lo)
# the hanging cube's warm light on the roofs below it (the cube itself is drawn by the player)
pd = bpy.data.lights.new('pool', 'AREA'); pd.shape = 'SQUARE'; pd.size = s; pd.energy = 2.2e8; pd.color = (1.0, 0.45, 0.10)
pool = bpy.data.objects.new('pool', pd); pool.location = B((400, 22.63, -110)); bpy.context.collection.objects.link(pool)

# ---- moonlight, sky, haze ----
sun(elev=15, azim=150, energy=1.7, angle=0.6, col=(0.60, 0.70, 1.0))   # a low moon: long shadows give the blocks mass (review 3 blocker 3)
sky(top=(0.004, 0.006, 0.014), horizon=(0.018, 0.024, 0.044), strength=1.0)
apply_haze(7000, 11000, col=(0.018, 0.024, 0.044), amount=1.0, power=1.2)
sc = bpy.context.scene
cam = camera(B(CAMP), B(T), clip=90000); cam.data.sensor_fit = 'VERTICAL'; cam.data.angle = math.radians(40.0)
sc.render.resolution_x, sc.render.resolution_y = W, Hh

def project(pts):
    bpy.context.view_layer.update(); out = {}
    for k, p in pts.items():
        co = bpy_extras.object_utils.world_to_camera_view(sc, sc.camera, B(p))
        out[k] = [round(co.x*2880, 1), round((1-co.y)*1620, 1), round(co.z, 1)]
    return out
json.dump({'camera': {'pos': [round(v, 3) for v in CAMP], 'target': list(T), 'fov': 40, 'plate': [2880, 1620], 'plate_width_at_T': round(2*D0*math.tan(math.radians(20))*16/9, 3)},
           'ground_y': G, 'cube_base': project({'c': (400, 22.63, -110)})['c'], 'district': project({'c': (372, G, -86)})['c']}, open(OUT+'anchors.json', 'w'), indent=1)

# haze emissions (the mix's second shader) must not add again in the light passes
haze = [n for m in bpy.data.materials if m.use_nodes for n in m.node_tree.nodes
        if n.type == 'EMISSION' and any(l.to_node.type == 'MIX_SHADER' and l.to_socket == l.to_node.inputs[2] for l in n.outputs[0].links)]
suns = [o for o in bpy.data.objects if o.type == 'LIGHT' and o.data.type == 'SUN']
bg = sc.world.node_tree.nodes['Background']
def state(net_on=False, ind_on=False, pool_on=False, base=False):
    for o in (net, neta): o.hide_render = not net_on
    for o in indlight: o.hide_render = not ind_on
    for o in indlamps: o.hide_render = not ind_on
    pool.hide_render = not pool_on
    for o in suns: o.hide_render = not base
    bg.inputs['Strength'].default_value = 1.0 if base else 0.0
    WINK.inputs[1].default_value = 1.6 if base else 0.0
    for n in haze: n.inputs[1].default_value = 1.0 if base else 0.0
if 'base' in LAY: state(base=True); render(OUT+'base.png', W, Hh, samples=SPP)
if 'net' in LAY: state(net_on=True); render(OUT+'net.png', W, Hh, samples=SPP)
if 'pool' in LAY: state(pool_on=True); render(OUT+'pool.png', W, Hh, samples=SPP)
if 'ind' in LAY: state(ind_on=True); render(OUT+'ind.png', W, Hh, samples=SPP)
print('city done', OUT)
