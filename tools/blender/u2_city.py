"""U2b · the whole model city at night (L15-L17). Same city, same month cube as U1, now at night.
Layers (same camera): base = the city by moonlight with dim windows (network and industry dark);
net = the amber token network along every street (emission only, black elsewhere, occluded by the city);
ind = the old industrial district lit cold blue (emission only). The player adds them with 'lighter'.
Usage: u2_city.py [spp=N] [scale=1] [layers=base,net,ind]"""
import sys, math, random, json; sys.path.insert(0, '/home/claude/q4/blender')
from scene_u1 import *
import bpy_extras
args = dict(a.split('=') for a in sys.argv[1:] if '=' in a)
SPP = int(args.get('spp', '48')); SCL = float(args.get('scale', '1')); LAY = args.get('layers', 'base,net,ind').split(',')
OUT = '/home/claude/q4/render/u2city/'
W, Hh = int(2880*SCL), int(1620*SCL)          # 1.5x the film frame: room for a slow push from wide to closer
IND = (2300.0, -2500.0, 950.0)                 # industrial district: centre x, y, half-size (south of the river)
reset()
city(clear=(cx, cy, s*0.72+60), extent=8000, core=(cx, cy), core_r=3200, carve=[(IND[0], IND[1], IND[2])])
for o in list(bpy.data.objects):
    if o.name.startswith('doomed'): bpy.data.objects.remove(o)
# night facades on the city: a window grid at real floor scale, ~18% lit, dim warm white
cm = bpy.data.objects['city'].data.materials[0]; nt = cm.node_tree; b = nt.nodes['Principled BSDF']
b.inputs['Base Color'].default_value = (0.42, 0.41, 0.39, 1)
geo = nt.nodes.new('ShaderNodeNewGeometry'); sp = nt.nodes.new('ShaderNodeSeparateXYZ'); nt.links.new(geo.outputs['Position'], sp.inputs[0])
def M(op, a, bb=None):
    n = nt.nodes.new('ShaderNodeMath'); n.operation = op
    for i, v in enumerate([a, bb]):
        if v is None: continue
        if isinstance(v, (int, float)): n.inputs[i].default_value = v
        else: nt.links.new(v, n.inputs[i])
    return n.outputs[0]
cu = M('DIVIDE', M('ADD', sp.outputs['X'], sp.outputs['Y']), 5.0); cz = M('DIVIDE', sp.outputs['Z'], 3.6)
cell = nt.nodes.new('ShaderNodeCombineXYZ'); nt.links.new(M('FLOOR', cu), cell.inputs[0]); nt.links.new(M('FLOOR', cz), cell.inputs[1])
wn = nt.nodes.new('ShaderNodeTexWhiteNoise'); wn.noise_dimensions = '3D'; nt.links.new(cell.outputs[0], wn.inputs['Vector'])
nz = nt.nodes.new('ShaderNodeSeparateXYZ'); nt.links.new(geo.outputs['Normal'], nz.inputs[0])
side = M('LESS_THAN', M('ABSOLUTE', nz.outputs['Z']), 0.5)
lit = M('MULTIPLY', M('MULTIPLY', M('GREATER_THAN', wn.outputs['Value'], 0.82), side), M('GREATER_THAN', sp.outputs['Z'], 4.0))
b.inputs['Emission Color'].default_value = (1.0, 0.88, 0.72, 1); nt.links.new(M('MULTIPLY', lit, 0.55), b.inputs['Emission Strength'])
# the month cube, glowing in the dark like in U1
c26 = box(cx, cy, s, s, s, resin('c26n', glow=0.55, edge=8.0), bevel=0.004, name='c26')

# ---- the amber network: every street centre line (same grid as the city generator) ----
random.seed(4); extent = 8000
xs = [-extent]
while xs[-1] < extent: xs.append(xs[-1]+random.choice([120, 130, 150, 170]) + (55 if len(xs) % 5 == 0 else 24))
ys = [-extent]
while ys[-1] < extent: ys.append(ys[-1]+random.choice([110, 120, 140, 160]) + (55 if len(ys) % 6 == 0 else 24))
def emis(name, col, strength):
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree
    for n in list(nt.nodes):
        if n.type != 'OUTPUT_MATERIAL': nt.nodes.remove(n)
    e = nt.nodes.new('ShaderNodeEmission'); e.inputs[0].default_value = (*col, 1); e.inputs[1].default_value = strength
    nt.links.new(e.outputs[0], nt.nodes['Material Output'].inputs['Surface']); return m
NET = emis('net', (1.0, 0.42, 0.06), 9.0); NETA = emis('neta', (1.0, 0.50, 0.10), 16.0)
specs, aspecs = [], []
inind = lambda x, y: abs(x-IND[0]) < IND[2]+40 and abs(y-IND[1]) < IND[2]+40
for i, x in enumerate(xs):
    gx = 24 if i % 5 else 55; xg = x  # the street centre sits on the grid line
    for j in range(len(ys)-1):
        y0, y1 = ys[j], ys[j+1]
        if inind(xg, (y0+y1)/2): continue
        (aspecs if i % 5 == 0 else specs).append((xg, (y0+y1)/2, 7 if i % 5 == 0 else 3.5, y1-y0, 0.8))
for j, y in enumerate(ys):
    for i in range(len(xs)-1):
        x0, x1 = xs[i], xs[i+1]
        if inind((x0+x1)/2, y): continue
        (aspecs if j % 6 == 0 else specs).append(((x0+x1)/2, y, x1-x0, 7 if j % 6 == 0 else 3.5, 0.8))
net = instanced_boxes('net', specs, NET); neta = instanced_boxes('neta', aspecs, NETA)

# ---- the industrial district: chimneys, gasholders, long sheds, a rail yard ----
def cyl(x, y, z, r, h, m, name='cyl', seg=32, r2=None):
    me = bpy.data.meshes.new(name); bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, cap_tris=False, segments=seg, radius1=r, radius2=r if r2 is None else r2, depth=h)
    for v in bm.verts: v.co.z += h/2
    bm.to_mesh(me); bm.free(); o = bpy.data.objects.new(name, me); bpy.context.collection.objects.link(o)
    o.location = (x, y, z); me.materials.append(m)
    for p in me.polygons: p.use_smooth = True
    return o
PLI = plaster('ind', (0.55, 0.54, 0.52), 0.85)
BLUE = emis('blue', (0.42, 0.62, 1.0), 14.0); BLUE2 = emis('blue2', (0.50, 0.70, 1.0), 5.0)
rr = random.Random(11); IX, IY, IR = IND
indobj, indlight = [], []
for k in range(12):    # long sheds with a lit clerestory band
    x = IX-IR+120+k*150; y = IY+rr.uniform(-350, 150); w = 110; d = rr.uniform(300, 520); h = rr.uniform(22, 32)
    indobj.append(box(x, y, w, d, h, PLI, bevel=0.01, name='shed'))
    indlight.append(box(x, y, w*0.15, d*0.96, 2.5, BLUE2, z=h, bevel=0, name='clerestory'))
for k in range(10):    # chimneys with a lit ring near the top
    x = IX+rr.uniform(-IR+80, IR-80); y = IY+rr.uniform(-IR+80, IR-80); h = rr.uniform(170, 260); r = rr.uniform(12, 17)
    indobj.append(cyl(x, y, 0, r*1.25, h, PLI, r2=r, name='chimney'))
    indlight.append(cyl(x, y, h*0.86, r*1.32, 5, BLUE, name='ring')); indlight.append(cyl(x, y, h-2, r*1.05, 2.4, BLUE, name='rim'))
for k in range(3):    # gasholders
    x = IX+IR-180-k*170; y = IY-IR+170; indobj.append(cyl(x, y, 0, 70, 55, PLI, seg=48, name='gasholder'))
    for q in range(3): indlight.append(cyl(x, y, 14+q*16, 70.8, 1.6, BLUE2, seg=48, name='band'))
for k in range(14):   # rail yard: parallel tracks with a cold line light
    y = IY+IR-60-k*14; indobj.append(box(IX, y, 2*IR-60, 6, 0.8, PLI, bevel=0, name='track'))
    indlight.append(box(IX, y, 2*IR-80, 1.6, 0.4, BLUE2, z=0.8, bevel=0, name='rail'))
for k in range(16):   # floodlight masts
    x = IX+rr.uniform(-IR, IR); y = IY+rr.uniform(-IR, IR)
    indobj.append(cyl(x, y, 0, 1.6, 45, PLI, name='mast')); indlight.append(cyl(x, y, 45, 4.5, 2.5, BLUE, name='flood'))
box(IX, IY, 2*IR+40, 2*IR+40, 0.6, plaster('yard', (0.30, 0.30, 0.31), 0.9), bevel=0, name='yard')

# ---- moonlight and sky ----
sun(elev=26, azim=150, energy=0.9, angle=1.0, col=(0.60, 0.70, 1.0))
sky(top=(0.004, 0.006, 0.014), horizon=(0.018, 0.024, 0.044), strength=1.0)
apply_haze(1500, 9000, col=(0.018, 0.024, 0.044), amount=0.95, power=1.1)
# camera: high oblique from the south-east; the industrial district in the near left, the cube far right of centre
TGT = Vector((1000.0, -1100.0, 0.0)); CAM = Vector((4700.0, -5900.0, 2600.0))
cam = camera(CAM, TGT, lens=30/1.5, clip=60000); cam.data.sensor_fit = 'HORIZONTAL'
sc = bpy.context.scene; sc.render.resolution_x, sc.render.resolution_y = W, Hh
def project(pts):
    bpy.context.view_layer.update(); out = {}
    for k, ps in pts.items():
        out[k] = []
        for p in ps:
            co = bpy_extras.object_utils.world_to_camera_view(sc, sc.camera, Vector(p))
            out[k].append([round(co.x*2880, 1), round((1-co.y)*1620, 1), round(co.z, 1)])
    return out
avenues = {f'ave_x{i}': [(xs[i], y, 1) for y in range(-7000, 7001, 250)] for i in range(0, len(xs), 5)}
avenues.update({f'ave_y{j}': [(x, ys[j], 1) for x in range(-7000, 7001, 250)] for j in range(0, len(ys), 6)})
A = {'cube_top': [(cx, cy, s)], 'cube_base': [(cx, cy, 0)], 'ind': [(IX, IY, 0), (IX-IR, IY-IR, 0), (IX+IR, IY+IR, 0), (IX-IR, IY+IR, 0), (IX+IR, IY-IR, 0)]}
A.update(avenues)
json.dump(project(A), open(OUT+'anchors.json', 'w'))
BLACK = emis('black', (0, 0, 0), 0.0)
def only(emitters):
    """emission-only pass: every other mesh becomes black (still occludes); no sun, no sky."""
    saved = {}
    for o in bpy.data.objects:
        if o.type != 'MESH': continue
        if o in emitters: o.hide_render = False; continue
        saved[o.name] = [m for m in o.data.materials]
        for i in range(len(o.data.materials)): o.data.materials[i] = BLACK
    for o in bpy.data.objects:
        if o.type == 'LIGHT': o.hide_render = True
    sc.world.node_tree.nodes['Background'].inputs['Strength'].default_value = 0.0
    return saved
def restore(saved):
    for n, ms in saved.items():
        o = bpy.data.objects[n]
        for i, m in enumerate(ms): o.data.materials[i] = m
    for o in bpy.data.objects:
        if o.type == 'LIGHT': o.hide_render = False
    sc.world.node_tree.nodes['Background'].inputs['Strength'].default_value = 1.0
if 'base' in LAY:
    for o in [net, neta]+indlight: o.hide_render = True
    render(OUT+'base.png', W, Hh, samples=SPP)
    for o in [net, neta]+indlight: o.hide_render = False
if 'net' in LAY:
    for o in indlight: o.hide_render = True
    sv = only([net, neta]); render(OUT+'net.png', W, Hh, samples=max(16, SPP//2)); restore(sv)
    for o in indlight: o.hide_render = False
if 'ind' in LAY:
    for o in [net, neta]: o.hide_render = True
    sv = only(indlight); render(OUT+'ind.png', W, Hh, samples=max(16, SPP//2)); restore(sv)
    for o in [net, neta]: o.hide_render = False
print('city done')
