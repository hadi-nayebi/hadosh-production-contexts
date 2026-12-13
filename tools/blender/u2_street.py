"""U2 · Work — a night street of stations in the model city. Plaster maquette, warm pools of lamp
light, the amber token stream drawn by the player along the street. One scene, five plate cameras
(a truck along the street): S1 search kiosk, S2 microphone + page stack, S3 the row of stations
receding (scale), S4 the translation signpost, S5 the copper cable beside the token channel.
Each plate is rendered at 2304x1188 (film frame 1920x1080 at the centre, 20%/10% overscan) as
main (opaque) + fg (foreground posts/trees, alpha) so the player can parallax them.
Usage: u2_street.py [only=S1,S2,...] [spp=N] [scale=1.0] [layers=main,fg]"""
import sys, os, json, math, random
sys.path.insert(0, '/home/claude/q4/blender')
from maquette import *
import bpy_extras
args = dict(a.split('=') for a in sys.argv[1:] if '=' in a)
ONLY = args['only'].split(',') if 'only' in args else None
SPP = int(args.get('spp', '64')); SCL = float(args.get('scale', '1.0'))
LAYERS = args.get('layers', 'main,fg').split(',')
OUT = '/home/claude/q4/render/u2/'
OSX, OSY = 1.2, 1.1; W, H = int(2304*SCL), int(1188*SCL)
reset(); sc = bpy.context.scene
rnd = random.Random(7)

# ---------------- materials ----------------
PL   = plaster('pl', (0.80, 0.78, 0.74), 0.85)
PL2  = plaster('pl2', (0.70, 0.68, 0.64), 0.85)
ROAD = plaster('road', (0.30, 0.29, 0.285), 0.9)
CURB = plaster('curb', (0.86, 0.84, 0.80), 0.8)
PAPER = plaster('paper', (0.95, 0.93, 0.89), 0.6)
_pb = PAPER.node_tree.nodes['Principled BSDF']; _pb.inputs['Emission Color'].default_value = (1, 0.96, 0.9, 1); _pb.inputs['Emission Strength'].default_value = 0.06
DARK = plaster('dark', (0.06, 0.055, 0.05), 0.9)
def copper():
    m = bpy.data.materials.new('copper'); m.use_nodes = True; b = m.node_tree.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value = (0.95, 0.52, 0.32, 1); b.inputs['Metallic'].default_value = 1.0; b.inputs['Roughness'].default_value = 0.28
    return m
CU = copper()
def lamp_glass():
    m = bpy.data.materials.new('lampglass'); m.use_nodes = True; b = m.node_tree.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value = (1, 0.85, 0.6, 1); b.inputs['Emission Color'].default_value = (1.0, 0.78, 0.50, 1)
    b.inputs['Emission Strength'].default_value = 6.0; return m
LG = lamp_glass()
def facade(name, col):
    """plaster facade with a procedural window grid; ~22% of windows lit warm (deterministic hash)."""
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; b = nt.nodes['Principled BSDF']
    b.inputs['Roughness'].default_value = 0.85
    geo = nt.nodes.new('ShaderNodeNewGeometry'); sp = nt.nodes.new('ShaderNodeSeparateXYZ'); nt.links.new(geo.outputs['Position'], sp.inputs[0])
    def M(op, a, bb=None):
        n = nt.nodes.new('ShaderNodeMath'); n.operation = op
        for i, v in enumerate([a, bb]):
            if v is None: continue
            if isinstance(v, (int, float)): n.inputs[i].default_value = v
            else: nt.links.new(v, n.inputs[i])
        return n.outputs[0]
    u = M('ADD', sp.outputs['X'], sp.outputs['Y'])
    cu = M('DIVIDE', u, 1.15); cz = M('DIVIDE', sp.outputs['Z'], 2.2)
    fu = M('FRACT', cu); fz = M('FRACT', cz)
    wu = M('MULTIPLY', M('GREATER_THAN', fu, 0.34), M('LESS_THAN', fu, 0.66))
    wz = M('MULTIPLY', M('GREATER_THAN', fz, 0.40), M('LESS_THAN', fz, 0.76))
    win = M('MULTIPLY', M('MULTIPLY', wu, wz), M('GREATER_THAN', sp.outputs['Z'], 1.2))
    cell = nt.nodes.new('ShaderNodeCombineXYZ'); nt.links.new(M('FLOOR', cu), cell.inputs[0]); nt.links.new(M('FLOOR', cz), cell.inputs[1])
    wn = nt.nodes.new('ShaderNodeTexWhiteNoise'); wn.noise_dimensions = '3D'; nt.links.new(cell.outputs[0], wn.inputs['Vector'])
    lit = M('MULTIPLY', win, M('GREATER_THAN', wn.outputs['Value'], 0.74))
    mix = nt.nodes.new('ShaderNodeMix'); mix.data_type = 'RGBA'; mix.inputs['A'].default_value = (*col, 1); mix.inputs['B'].default_value = (0.10, 0.095, 0.09, 1)
    nt.links.new(win, mix.inputs['Factor']); nt.links.new(mix.outputs['Result'], b.inputs['Base Color'])
    b.inputs['Emission Color'].default_value = (1.0, 0.86, 0.68, 1)
    nt.links.new(M('MULTIPLY', lit, 0.32), b.inputs['Emission Strength'])
    return m
FAC = facade('fac', (0.46, 0.45, 0.43)); FAC2 = facade('fac2', (0.38, 0.37, 0.36))

# ---------------- geometry helpers ----------------
def cyl(x, y, z, r, h, m, name='cyl', seg=32, r2=None):
    me = bpy.data.meshes.new(name); bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, cap_tris=False, segments=seg, radius1=r, radius2=r if r2 is None else r2, depth=h)
    for v in bm.verts: v.co.z += h/2
    bm.to_mesh(me); bm.free(); o = bpy.data.objects.new(name, me); bpy.context.collection.objects.link(o)
    o.location = (x, y, z); me.materials.append(m)
    for p in me.polygons: p.use_smooth = True
    return o
def sphere(x, y, z, r, m, name='sph'):
    me = bpy.data.meshes.new(name); bm = bmesh.new(); bmesh.ops.create_uvsphere(bm, u_segments=32, v_segments=16, radius=r)
    bm.to_mesh(me); bm.free(); o = bpy.data.objects.new(name, me); bpy.context.collection.objects.link(o)
    o.location = (x, y, z); me.materials.append(m)
    for p in me.polygons: p.use_smooth = True
    return o
def torus(x, y, z, R, r, m, rot=(math.pi/2, 0, 0), name='tor'):
    bpy.ops.mesh.primitive_torus_add(major_radius=R, minor_radius=r, major_segments=64, minor_segments=16, location=(x, y, z), rotation=rot)
    o = bpy.context.active_object; o.name = name; o.data.materials.append(m)
    for p in o.data.polygons: p.use_smooth = True
    return o
def plight(x, y, z, w, col=(1.0, 0.74, 0.46), r=0.25, name='pl'):
    d = bpy.data.lights.new(name, 'POINT'); d.energy = w; d.color = col; d.shadow_soft_size = r
    o = bpy.data.objects.new(name, d); bpy.context.collection.objects.link(o); o.location = (x, y, z); return o
def alight(x, y, z, w, size, col=(1.0, 0.84, 0.62), name='spot'):
    """a warm spot above-front of a station: a pool of light with a soft edge and real shadows"""
    d = bpy.data.lights.new(name, 'SPOT'); d.energy = w*9; d.color = col; d.shadow_soft_size = 0.35
    d.spot_size = math.radians(48 + size*6); d.spot_blend = 0.55
    o = bpy.data.objects.new(name, d); bpy.context.collection.objects.link(o); o.location = (x, y-1.2, z+2.2)
    o.rotation_euler = (Vector((x, 6.4, 1.2)) - Vector((x, y-1.2, z+2.2))).to_track_quat('-Z', 'Y').to_euler(); return o

FG = []   # foreground objects (own layer)
# ---------------- the street ----------------
X0, X1 = -30, 420
box((X0+X1)/2, 0, X1-X0, 9.0, 0.02, ROAD, z=-0.02, bevel=0, name='road')                 # carriageway y -4.5..4.5
box((X0+X1)/2, -6.0, X1-X0, 3.0, 0.16, CURB, bevel=0.02, name='walk_near')               # near sidewalk
box((X0+X1)/2, 6.25, X1-X0, 3.5, 0.16, CURB, bevel=0.02, name='walk_far')                # far sidewalk y 4.5..8
box((X0+X1)/2, 40, X1-X0+200, 70, 0.02, PL2, z=-0.03, bevel=0, name='ground')
box((X0+X1)/2, -20, X1-X0+200, 25, 0.02, PL2, z=-0.03, bevel=0, name='ground_near')
# lane marks (plaster inlays, every 6 m)
for x in range(X0, X1, 6): box(x+1.5, 0, 3.0, 0.14, 0.012, CURB, bevel=0, name='mark')
# far frontage: low plaster buildings, with gaps for the station plinths' backdrop
x = X0
while x < X1:
    w = rnd.uniform(7, 15); h = rnd.choice([5.5, 6.5, 7.5, 9.0, 10.5])
    box(x+w/2, 22.0, w-0.6, 10, h, FAC if rnd.random() < 0.6 else FAC2, bevel=0.01, name='bldg'); x += w
# near frontage (seen only in the long views down the street)
x = X0
while x < X1:
    w = rnd.uniform(7, 15); h = rnd.choice([5.5, 6.5, 7.5, 9.0, 10.5])
    box(x+w/2, -16.0, w-0.6, 10, h, FAC if rnd.random() < 0.6 else FAC2, bevel=0.01, name='bldg_near'); x += w
# skyline behind (taller, hazier)
x = X0-40
while x < X1+40:
    w = rnd.uniform(10, 22); h = rnd.uniform(18, 55); yy = rnd.uniform(32, 70)
    box(x+w/2, yy, w-1.0, rnd.uniform(10, 18), h, FAC2, bevel=0.006, name='sky'); x += w*rnd.uniform(0.8, 1.3)
# street lamps on the far sidewalk, every 14 m (warm pools on the street)
LAMPS = []
for x in [x for x in range(X0+5, X1, 14) if min(abs(x-s_) for s_ in (4, 10, 16, 30, 36, 42, 140, 168)) > 4.0]:
    cyl(x, 5.0, 0.16, 0.07, 5.2, PL, name='lamppost'); box(x, 4.55, 0.1, 1.0, 0.1, PL, z=5.2, bevel=0, name='arm')
    cyl(x, 4.1, 5.05, 0.22, 0.18, LG, name='lamphead'); plight(x, 4.1, 4.9, 170); LAMPS.append(x)
# near-sidewalk foreground (own layer): slim lamp posts only. (Plaster trees were tried and dropped:
# unlit from the camera side they rendered as black discs over the subject.)
for x in range(X0+7, X1, 14):
    FG.append(cyl(x, -6.6, 0.16, 0.09, 6.0, PL, name='fgpost'))

# ---------------- stations (far sidewalk, y≈6) ----------------
ANCH = {}   # 3D points projected per plate
def plinth(x, w=1.6, d=1.2, h=0.6): return box(x, 6.0, w, d, h, PL, z=0.16, bevel=0.03, name='plinth')
def card(name, x, y, z, w, h):
    o = box(x, y, w, 0.06, h, PAPER, z=z, bevel=0.02, name=name)
    ANCH[name] = [(x-w/2, y-0.031, z+h), (x+w/2, y-0.031, z+h), (x+w/2, y-0.031, z), (x-w/2, y-0.031, z)]
    cyl(x-w/2+0.25, y+0.1, 0.16, 0.035, z-0.16, PL, name='cardleg'); cyl(x+w/2-0.25, y+0.1, 0.16, 0.035, z-0.16, PL, name='cardleg')
    d = bpy.data.lights.new(name+'_spot', 'SPOT'); d.energy = 260*w*h; d.color = (1.0, 0.90, 0.74); d.shadow_soft_size = 0.3
    d.spot_size = math.radians(70); d.spot_blend = 0.6; L = bpy.data.objects.new(name+'_spot', d); bpy.context.collection.objects.link(L)
    L.location = (x, y-3.2, z+h+2.6); L.rotation_euler = (Vector((x, y, z+h/2)) - L.location).to_track_quat('-Z', 'Y').to_euler()
    return o
# S1 · search kiosk: a magnifier on a post, query card in, answer card out
SX1 = 10.0
plinth(SX1); cyl(SX1, 6.0, 0.76, 0.09, 1.9, PL, name='kpost'); torus(SX1, 6.0, 3.25, 0.62, 0.10, PL, name='lens')
hd = cyl(SX1+0.42, 6.0, 2.33, 0.075, 0.75, PL, name='handle'); hd.rotation_euler = (0, math.radians(-38), 0)
card('S1_in', SX1-3.7, 5.1, 1.2, 3.9, 1.4); card('S1_out', SX1+4.1, 5.1, 0.9, 4.5, 2.1)
alight(SX1, 3.4, 4.6, 150, 2.4)
ANCH['S1_lens'] = [(SX1, 6.0, 3.25)]
# S2 · microphone (voice -> text) and page stack (document -> summary)
SX2 = 32.0
plinth(SX2-2.6); cyl(SX2-2.6, 6.0, 0.76, 0.32, 0.05, PL, name='micbase'); cyl(SX2-2.6, 6.0, 0.8, 0.05, 1.55, PL, name='micpole')
cyl(SX2-2.6, 6.0, 2.35, 0.26, 0.55, PL, name='micbody'); sphere(SX2-2.6, 6.0, 2.9, 0.26, PL, name='mictop'); sphere(SX2-2.6, 6.0, 2.35, 0.26, PL, name='micbot')
for k in range(4): torus(SX2-2.6, 6.0, 2.42+k*0.13, 0.262, 0.018, PL2, rot=(0, 0, 0), name='grille')
card('S2_voice', SX2-2.6+3.3, 5.0, 1.3, 4.6, 0.95)          # the words the voice became, right of the mic
plinth(SX2+8.6, 2.0, 1.4, 0.5)
for k in range(14):
    box(SX2+8.6+rnd.uniform(-0.05, 0.05), 6.0+rnd.uniform(-0.04, 0.04), 1.5, 1.05, 0.05, PAPER, z=0.66+k*0.055, bevel=0.1, name='page').rotation_euler = (0, 0, math.radians(rnd.uniform(-3, 3)))
card('S2_sum', SX2+12.0, 5.1, 0.9, 3.4, 2.1)
alight(SX2-1, 3.4, 4.6, 170, 3.0); alight(SX2+10, 3.4, 4.6, 170, 3.0)
ANCH['S2_mic'] = [(SX2-2.6, 6.0, 2.6)]; ANCH['S2_stack'] = [(SX2+8.6, 6.0, 1.25)]
# S3 · the row: the same two kinds of station repeated far down the street (millions / billions)
for i, x in enumerate(range(48, 128, 7)):
    plinth(x, 1.2, 1.0, 0.5)
    if i % 2 == 0:
        cyl(x, 6.0, 0.66, 0.07, 1.6, PL, name='kpost'); torus(x, 6.0, 2.75, 0.5, 0.08, PL, name='lens')
    else:
        cyl(x, 6.0, 0.66, 0.04, 1.3, PL, name='micpole'); cyl(x, 6.0, 1.95, 0.21, 0.45, PL, name='micbody'); sphere(x, 6.0, 2.4, 0.21, PL, name='mictop')
    box(x+1.6, 5.3, 1.4, 0.05, 0.9, PAPER, z=0.9, bevel=0.02, name='rowcard')
    alight(x, 4.6, 4.2, 120, 2.5)
ANCH['S3_row'] = [(x, 6.0, 1.6) for x in range(48, 128, 7)]
ANCH['S3_walk'] = [(x, 4.9, 0.35) for x in range(36, 132)]          # the kerb along the row, every metre
# S4 · translation signpost (one sign read in another language)
SX4 = 140.0
plinth(SX4, 1.0, 1.0, 0.4); cyl(SX4, 6.0, 0.56, 0.08, 3.6, PL, name='signpost'); sphere(SX4, 6.0, 4.2, 0.12, PL, name='finial')
card('S4_en', SX4-1.3, 5.75, 2.95, 5.6, 0.9); card('S4_es', SX4+1.3, 5.75, 1.75, 6.4, 0.9)
alight(SX4, 3.4, 5.2, 190, 3.2)
# S5 · end of the street: a copper cable on insulators along the curb, the token channel beside it
SX5 = 168.0
for x in range(150, 420, 4):
    cyl(x, -4.75, 0.16, 0.05, 0.55, PL, name='insulator_post'); sphere(x, -4.75, 0.74, 0.07, PL2, name='insulator')
c = cyl(0, 0, 0, 0.045, 270, CU, name='cable', seg=24); c.rotation_euler = (0, math.radians(90), 0); c.location = (150, -4.75, 0.74)
box(285, -2.6, 270, 0.9, 0.03, DARK, z=-0.01, bevel=0, name='channel')                    # the token channel in the road
ANCH['S5_cable'] = [(x, -4.75, 0.74) for x in range(152, 420)]
ANCH['S5_channel'] = [(x, -2.6, 0.03) for x in range(152, 420)]
# the token stream path down the street (lane centre), sampled every metre
ANCH['stream'] = [(x, -1.2, 0.05) for x in range(X0, X1)]
ANCH['kerb'] = [(x, 4.9, 0.35) for x in range(X0, X1)]          # just in front of the stations: where the tokens walk the street

# ---------------- night light ----------------
sky(top=(0.004, 0.006, 0.014), horizon=(0.020, 0.026, 0.048), strength=1.0)
sun(elev=32, azim=128, energy=0.22, angle=1.0, col=(0.62, 0.72, 1.0))
apply_haze(30, 140, col=(0.020, 0.026, 0.048), amount=0.92, power=1.15)

# ---------------- plate cameras ----------------
# film lens Lf at 1920 px wide; plate is 20% wider with the same pixel scale -> lens Lf/1.2
CAMS = {
  'S1': dict(loc=(SX1-1.6, -9.0, 2.2), tgt=(SX1+0.6, 6.0, 1.75), lens=34),
  'S2': dict(loc=(SX2+2.6, -11.0, 3.0), tgt=(SX2+4.6, 6.0, 1.55), lens=36, wide=1.55),
  'S3': dict(loc=(40.0, -7.2, 2.6), tgt=(78.0, 7.0, 1.4), lens=30),
  'S4': dict(loc=(SX4-1.5, -9.0, 2.8), tgt=(SX4+0.2, 6.0, 2.1), lens=38),
  'S5': dict(loc=(151.0, -3.7, 1.15), tgt=(200.0, -3.9, 0.55), lens=28, focus=(160.0, -3.7, 0.6), fstop=0.4),
}
def project(points):
    bpy.context.view_layer.update(); cam = sc.camera; out = {}
    for k, pts in points.items():
        res = []
        for p in pts:
            co = bpy_extras.object_utils.world_to_camera_view(sc, cam, Vector(p))
            res.append([round(co.x*PW - (PW-1920)/2, 1), round((1-co.y)*H/SCL - (1188-1080)/2, 1), round(co.z, 2)])
        out[k] = res
    return out
def set_visible(objs, v):
    for o in objs: o.hide_render = not v
for name, cm in CAMS.items():
    if ONLY and name not in ONLY: continue
    for o in [o for o in bpy.data.objects if o.type == 'CAMERA']: bpy.data.objects.remove(o)
    wide = cm.get('wide', OSX); Wp = int(1920*wide*SCL)
    fd = (Vector(cm.get('focus', cm['tgt'])) - Vector(cm['loc'])).length
    cam = camera(cm['loc'], cm['tgt'], lens=cm['lens']/wide, clip=2000, fstop=cm.get('fstop', 0.16), focus=fd)
    cam.data.sensor_fit = 'HORIZONTAL'
    globals()['W'] = Wp; globals()['PW'] = int(1920*wide)
    sc.render.resolution_x, sc.render.resolution_y = W, H
    json.dump(project(ANCH), open(OUT+f'{name}_anchors.json', 'w'))
    if 'main' in LAYERS:
        set_visible(FG, False); render(OUT+f'{name}_main.png', W, H, samples=SPP)
    if 'fg' in LAYERS:
        set_visible(FG, True)
        hide = [o for o in bpy.data.objects if o.type == 'MESH' and o not in FG]
        for o in hide: o.is_holdout = False; o.visible_camera = False   # lit by the scene, not seen
        render(OUT+f'{name}_fg.png', W, H, samples=max(16, SPP//2), transparent=True)
        for o in hide: o.visible_camera = True
    print('plate', name, 'done')
