# Unit 6 B059.1/B060 slot machine v2 (Hadi 14:56: real classic reel slot machine, front faces camera,
# grey body, three reels with different white raised words, lever pull spins and lands three new words).
# Blender 4.2 Cycles. usage:
#   blender -b --disable-autoexec --python slot_v2.py -- OUTDIR MODE [W H SAMPLES]
#   MODE: still1|still2|still3|close3|anim|blend
import bpy, math, sys, random, json, os
from mathutils import Vector, Matrix, Euler

argv = sys.argv[sys.argv.index('--') + 1:]
OUT, MODE = argv[0], argv[1]
RW = int(argv[2]) if len(argv) > 2 else 1920
RH = int(argv[3]) if len(argv) > 3 else 1080
SPP = int(argv[4]) if len(argv) > 4 else 96
HERE = os.path.dirname(os.path.abspath(__file__)) if '__file__' in dir() else OUT
PAL = json.load(open(os.path.join(os.path.dirname(HERE), 'palette_v5.json')))
FONT = '/usr/share/fonts/truetype/noto/NotoSans-SemiCondensedSemiBold.ttf'

bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
font = bpy.data.fonts.load(FONT)

# ---------------- materials ----------------
def principled(name, col, rough=0.4, metal=0.0, coat=0.0, emit=0.0, ecol=None, spec=0.5):
    m = bpy.data.materials.new(name); m.use_nodes = True
    b = m.node_tree.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value = (*col, 1)
    b.inputs['Roughness'].default_value = rough
    b.inputs['Metallic'].default_value = metal
    b.inputs['Coat Weight'].default_value = coat
    b.inputs['Coat Roughness'].default_value = 0.08
    b.inputs['Specular IOR Level'].default_value = spec
    if emit:
        b.inputs['Emission Color'].default_value = (*(ecol or col), 1)
        b.inputs['Emission Strength'].default_value = emit
    return m

def brushed(name, col, rough=0.3, metal=1.0, scale=(1, 60, 60)):
    """metal with anisotropic-looking brushed streaks (noise stretched along X drives roughness)"""
    m = principled(name, col, rough, metal); nt = m.node_tree; b = nt.nodes['Principled BSDF']
    tc = nt.nodes.new('ShaderNodeTexCoord'); mp = nt.nodes.new('ShaderNodeMapping')
    mp.inputs['Scale'].default_value = scale
    nz = nt.nodes.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = 8; nz.inputs['Detail'].default_value = 6
    mr = nt.nodes.new('ShaderNodeMapRange'); mr.inputs['To Min'].default_value = rough * 0.6; mr.inputs['To Max'].default_value = rough * 1.4
    nt.links.new(tc.outputs['Object'], mp.inputs['Vector']); nt.links.new(mp.outputs['Vector'], nz.inputs['Vector'])
    nt.links.new(nz.outputs['Fac'], mr.inputs['Value']); nt.links.new(mr.outputs['Result'], b.inputs['Roughness'])
    return m

def glass_mat():
    m = bpy.data.materials.new('glass'); m.use_nodes = True; nt = m.node_tree
    for n in list(nt.nodes): nt.nodes.remove(n)
    out = nt.nodes.new('ShaderNodeOutputMaterial'); mix = nt.nodes.new('ShaderNodeMixShader')
    tr = nt.nodes.new('ShaderNodeBsdfTransparent'); tr.inputs['Color'].default_value = (0.92, 0.95, 0.97, 1)
    gl = nt.nodes.new('ShaderNodeBsdfGlossy'); gl.inputs['Roughness'].default_value = 0.03
    lw = nt.nodes.new('ShaderNodeLayerWeight'); lw.inputs['Blend'].default_value = 0.05
    ad = nt.nodes.new('ShaderNodeMath'); ad.operation = 'ADD'; ad.inputs[1].default_value = 0.012
    nt.links.new(lw.outputs['Fresnel'], ad.inputs[0]); nt.links.new(ad.outputs[0], mix.inputs['Fac'])
    nt.links.new(tr.outputs[0], mix.inputs[1]); nt.links.new(gl.outputs[0], mix.inputs[2])
    nt.links.new(mix.outputs[0], out.inputs['Surface'])
    return m


def fluted(name, col, ecol, strength, rough=0.08, bands=55.0):
    """iter6: fluted (ribbed) backlit glass like vintage award/belly glass, not a flat colour card."""
    m = principled(name, col, rough=rough, coat=1.0, emit=strength, ecol=ecol)
    nt = m.node_tree; b = nt.nodes['Principled BSDF']
    tc = nt.nodes.new('ShaderNodeTexCoord')
    wv = nt.nodes.new('ShaderNodeTexWave'); wv.wave_type = 'BANDS'; wv.bands_direction = 'X'; wv.inputs['Scale'].default_value = bands
    wv.inputs['Distortion'].default_value = 0.0
    sep = nt.nodes.new('ShaderNodeSeparateXYZ')
    mr = nt.nodes.new('ShaderNodeMapRange'); mr.inputs['To Min'].default_value = strength * 0.35; mr.inputs['To Max'].default_value = strength
    gz = nt.nodes.new('ShaderNodeMapRange'); gz.inputs['From Min'].default_value = -0.5; gz.inputs['From Max'].default_value = 0.5
    gz.inputs['To Min'].default_value = 1.0; gz.inputs['To Max'].default_value = 0.45
    mul = nt.nodes.new('ShaderNodeMath'); mul.operation = 'MULTIPLY'
    nt.links.new(tc.outputs['Generated'], wv.inputs['Vector'])
    nt.links.new(wv.outputs['Fac'], mr.inputs['Value'])
    nt.links.new(tc.outputs['Object'], sep.inputs['Vector']); nt.links.new(sep.outputs['Z'], gz.inputs['Value'])
    nt.links.new(mr.outputs['Result'], mul.inputs[0]); nt.links.new(gz.outputs['Result'], mul.inputs[1])
    nt.links.new(mul.outputs[0], b.inputs['Emission Strength'])
    return m

CHROME = principled('chrome', (0.92, 0.93, 0.95), rough=0.06, metal=1.0)
SATIN = brushed('satin', (0.78, 0.79, 0.82), rough=0.22)
BODY = principled('body', (0.40, 0.41, 0.44), rough=0.30, metal=1.0, coat=0.6)   # brushed/polished grey metal (iter5: reviewer said painted grey read as plastic)
BODY_LT = principled('body_lt', (0.22, 0.225, 0.24), rough=0.36, metal=1.0, coat=0.5)
GRAPH = principled('graphite', (0.035, 0.037, 0.042), rough=0.45, metal=0.3)
CAV = principled('cavity', (0.012, 0.012, 0.014), rough=0.7)
REEL = principled('reel', (0.11, 0.113, 0.125), rough=0.55, metal=0.0, coat=0.15)
REELRIM = principled('reelrim', (0.07, 0.072, 0.08), rough=0.35, metal=0.6)
WORD = principled('word', (0.95, 0.95, 0.95), rough=0.3, emit=0.9, ecol=(1, 1, 1))
KNOB = principled('knob', (0.015, 0.015, 0.018), rough=0.12, coat=1.0, spec=0.7)
GLASS = glass_mat()
# iter6 (reviewer e71dd89e): one non-chrome accent like refs 1/4: lit award glass on top, deep red belly glass, red payline pointers
AWARD = fluted('awardglass', (0.05, 0.04, 0.03), (1.0, 0.60, 0.28), 1.5, bands=70.0)
BELLY = fluted('bellyglass', (0.035, 0.004, 0.006), (0.75, 0.04, 0.035), 0.55, bands=45.0)
REDPTR = principled('redptr', (0.6, 0.02, 0.02), rough=0.2, emit=4.0, ecol=(1.0, 0.05, 0.03))

def link(o, m):
    o.data.materials.clear(); o.data.materials.append(m)

def smooth(o, ang=35):
    for p in o.data.polygons: p.use_smooth = True
    try:
        o.data.set_sharp_from_angle(angle=math.radians(ang))
    except Exception:
        pass

def bevel(o, w, seg=4):
    md = o.modifiers.new('bev', 'BEVEL'); md.width = w; md.segments = seg; md.limit_method = 'ANGLE'
    md.harden_normals = False
    return md

def box(name, loc, size, m, bev=0.0, seg=4, parent=None):
    bpy.ops.mesh.primitive_cube_add(size=1, location=loc); o = bpy.context.object; o.name = name
    o.scale = size; bpy.ops.object.transform_apply(scale=True)
    link(o, m)
    if bev: bevel(o, bev, seg); smooth(o)
    if parent: o.parent = parent
    return o

def cylx(name, c, r, length, m, verts=64, parent=None, axis='X'):
    rot = {'X': (0, math.pi / 2, 0), 'Y': (math.pi / 2, 0, 0), 'Z': (0, 0, 0)}[axis]
    bpy.ops.mesh.primitive_cylinder_add(radius=r, depth=length, vertices=verts, location=c, rotation=rot)
    o = bpy.context.object; o.name = name; link(o, m); smooth(o, 40)
    if parent: o.parent = parent
    return o

def seg_cyl(name, p0, p1, r, m, verts=24, parent=None):
    p0, p1 = Vector(p0), Vector(p1); d = p1 - p0
    bpy.ops.mesh.primitive_cylinder_add(radius=r, depth=d.length, vertices=verts, location=(p0 + p1) / 2)
    o = bpy.context.object; o.name = name; o.rotation_mode = 'QUATERNION'
    o.rotation_quaternion = d.to_track_quat('Z', 'Y'); link(o, m); smooth(o, 40)
    if parent: o.parent = parent
    return o

def sphere(name, c, r, m, parent=None):
    bpy.ops.mesh.primitive_uv_sphere_add(radius=r, location=c, segments=48, ring_count=24)
    o = bpy.context.object; o.name = name; link(o, m); smooth(o, 80)
    if parent: o.parent = parent
    return o

def empty(name, loc=(0, 0, 0), parent=None):
    o = bpy.data.objects.new(name, None); sc.collection.objects.link(o); o.location = loc
    if parent: o.parent = parent
    return o

def boolean_diff(target, cutter):
    md = target.modifiers.new('cut', 'BOOLEAN'); md.operation = 'DIFFERENCE'; md.object = cutter; md.solver = 'EXACT'
    cutter.parent = target.parent; cutter.display_type = 'WIRE'; cutter.hide_render = True
    # boolean before bevel
    target.modifiers.move(len(target.modifiers) - 1, 0)

# ---------------- world: dark void to camera, soft studio surround for reflections ----------------
w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True; nt = w.node_tree
for n in list(nt.nodes): nt.nodes.remove(n)
wout = nt.nodes.new('ShaderNodeOutputWorld')
lp = nt.nodes.new('ShaderNodeLightPath')
void = nt.nodes.new('ShaderNodeBackground'); void.inputs['Color'].default_value = (0.010, 0.012, 0.019, 1)
studio = nt.nodes.new('ShaderNodeBackground')
tc = nt.nodes.new('ShaderNodeTexCoord'); sep = nt.nodes.new('ShaderNodeSeparateXYZ')
ramp = nt.nodes.new('ShaderNodeValToRGB')
nt.links.new(tc.outputs['Generated'], sep.inputs[0]); nt.links.new(sep.outputs['Z'], ramp.inputs['Fac'])
cr = ramp.color_ramp
cr.elements[0].position = 0.0; cr.elements[0].color = (0.01, 0.01, 0.012, 1)
cr.elements[1].position = 1.0; cr.elements[1].color = (0.35, 0.37, 0.42, 1)
e = cr.elements.new(0.52); e.color = (0.02, 0.022, 0.026, 1)
e = cr.elements.new(0.60); e.color = (2.2, 2.25, 2.4, 1)   # bright horizon softbox band -> long chrome highlight
e = cr.elements.new(0.70); e.color = (0.12, 0.125, 0.14, 1)
nt.links.new(ramp.outputs['Color'], studio.inputs['Color']); studio.inputs['Strength'].default_value = 1.0
mixw = nt.nodes.new('ShaderNodeMixShader')
nt.links.new(lp.outputs['Is Glossy Ray'], mixw.inputs['Fac'])
nt.links.new(void.outputs[0], mixw.inputs[1]); nt.links.new(studio.outputs[0], mixw.inputs[2])
nt.links.new(mixw.outputs[0], wout.inputs['Surface'])

# ---------------- local space (left): 13 straight arrows from origin, axes, faded XY grid ----------------
O = Vector((-1.95, 0.35, -0.25))
AXR, GRR, CR = PAL['axis']['radius'], PAL['grid']['radius'], PAL['concept_radius']
AXM = principled('axis', tuple(PAL['axis']['color']), rough=0.5, emit=0.5)

def arrow(o, tip, r, m, head=3.0, hl=None):
    tip = Vector(tip); o = Vector(o); d = (tip - o).normalized(); hl = hl or r * 7
    seg_cyl('shaft', o, tip - d * hl, r, m, 20)
    bpy.ops.mesh.primitive_cone_add(radius1=r * head, depth=hl, vertices=32, location=tip - d * hl / 2)
    c = bpy.context.object; c.rotation_mode = 'QUATERNION'; c.rotation_quaternion = d.to_track_quat('Z', 'Y'); link(c, m); smooth(c, 50)

for d in ((1, 0, 0), (0, 1, 0), (0, 0, 1)):
    arrow(O, O + Vector(d) * 1.75, AXR, AXM, head=2.5, hl=0.07)

# grid: one curve object, emission+alpha falloff by distance from origin (soft, monotonic)
gm = bpy.data.materials.new('grid'); gm.use_nodes = True; g = gm.node_tree
for n in list(g.nodes): g.nodes.remove(n)
go = g.nodes.new('ShaderNodeOutputMaterial'); gmix = g.nodes.new('ShaderNodeMixShader')
gtr = g.nodes.new('ShaderNodeBsdfTransparent'); gem = g.nodes.new('ShaderNodeEmission')
gem.inputs['Color'].default_value = (*PAL['grid']['color'], 1); gem.inputs['Strength'].default_value = 0.2
geo = g.nodes.new('ShaderNodeNewGeometry'); vd = g.nodes.new('ShaderNodeVectorMath'); vd.operation = 'DISTANCE'
vd.inputs[1].default_value = tuple(O)
mr = g.nodes.new('ShaderNodeMapRange'); mr.inputs['From Min'].default_value = 0.15; mr.inputs['From Max'].default_value = 2.1
mr.inputs['To Min'].default_value = 1.0; mr.inputs['To Max'].default_value = 0.0; mr.interpolation_type = 'SMOOTHSTEP'
g.links.new(geo.outputs['Position'], vd.inputs[0]); g.links.new(vd.outputs['Value'], mr.inputs['Value'])
g.links.new(mr.outputs['Result'], gmix.inputs['Fac']); g.links.new(gtr.outputs[0], gmix.inputs[1]); g.links.new(gem.outputs[0], gmix.inputs[2])
g.links.new(gmix.outputs[0], go.inputs['Surface'])
cu = bpy.data.curves.new('grid', 'CURVE'); cu.dimensions = '3D'; cu.bevel_depth = GRR; cu.bevel_resolution = 1
S, N = 0.3, 9
for i in range(-N, N + 1):
    for horiz in (0, 1):
        sp = cu.splines.new('POLY'); sp.points.add(1)
        a, b = -N * S, N * S; c = i * S
        p0 = (O.x + a, O.y + c, O.z) if horiz else (O.x + c, O.y + a, O.z)
        p1 = (O.x + b, O.y + c, O.z) if horiz else (O.x + c, O.y + b, O.z)
        sp.points[0].co = (*p0, 1); sp.points[1].co = (*p1, 1)
gobj = bpy.data.objects.new('grid', cu); sc.collection.objects.link(gobj); cu.materials.append(gm)

random.seed(613)
dirs = []
for k in range(13):   # 3D spread (not a flat fan): azimuth all round, varied elevation
    az = math.radians(-35 + k * (300 / 13) + random.uniform(-8, 8)); el = math.radians(random.uniform(6, 52))
    dirs.append(Vector((math.cos(az) * math.cos(el), math.sin(az) * math.cos(el), math.sin(el))).normalized())
for k, v in enumerate(dirs):
    col = tuple(PAL['concepts'][k]['color'])
    m = principled('c%d' % k, col, rough=0.3, emit=0.28)
    arrow(O, O + v * random.uniform(1.05, 1.5), CR, m)
sphere('origin', O, 0.055, principled('o', (1, 0.96, 0.88), emit=5))

# ---------------- the slot machine (built in its own frame, front = -Y) ----------------
M = empty('machine')
W, D, H = 1.42, 0.90, 1.92           # cabinet
WIN_W, WIN_H, WIN_Z = 1.16, 0.62, 1.30
FY = -D / 2                           # front face y

plinth = box('plinth', (0, 0, 0.06), (W + 0.10, D + 0.08, 0.12), GRAPH, bev=0.02, parent=M)
body = box('body', (0, 0, 0.12 + H / 2), (W, D, H), BODY, bev=0.035, parent=M)
crown = box('crown', (0, 0.0, 0.12 + H + 0.06), (W + 0.04, D + 0.04, 0.12), CHROME, bev=0.05, seg=6, parent=M)
cap = box('cap', (0, 0.0, 0.12 + H + 0.14), (W - 0.06, D - 0.06, 0.06), BODY, bev=0.025, parent=M)
# window cavity
cutter = box('winCut', (0, FY + 0.30, WIN_Z), (WIN_W, 0.70, WIN_H), CAV)
boolean_diff(body, cutter)
# dark liner inside cavity (top, bottom, sides, back) so the reels sit in shadow
box('linBack', (0, FY + 0.62, WIN_Z), (WIN_W, 0.02, WIN_H), CAV, parent=M)
box('linTop', (0, FY + 0.31, WIN_Z + WIN_H / 2 - 0.005), (WIN_W, 0.62, 0.01), CAV, parent=M)
box('linBot', (0, FY + 0.31, WIN_Z - WIN_H / 2 + 0.005), (WIN_W, 0.62, 0.01), CAV, parent=M)
for s in (-1, 1):
    box('linSide', (s * (WIN_W / 2 - 0.005), FY + 0.31, WIN_Z), (0.01, 0.62, WIN_H), CAV, parent=M)
# chrome bezel (thick, bevelled ring around window)
bz = box('bezel', (0, FY - 0.03, WIN_Z), (WIN_W + 0.16, 0.07, WIN_H + 0.16), CHROME, bev=0.03, seg=5, parent=M)
bzc = box('bezCut', (0, FY - 0.03, WIN_Z), (WIN_W, 0.3, WIN_H), CAV)
boolean_diff(bz, bzc)
# glass
bpy.ops.mesh.primitive_plane_add(size=1, location=(0, FY + 0.01, WIN_Z), rotation=(math.pi / 2, 0, 0))
gl = bpy.context.object; gl.scale = (WIN_W, WIN_H, 1); link(gl, GLASS); gl.parent = M
# payline pointers
for s in (-1, 1):
    bpy.ops.mesh.primitive_cone_add(vertices=3, radius1=0.035, depth=0.02, location=(s * (WIN_W / 2 - 0.035), FY + 0.03, WIN_Z),
                                    rotation=(math.pi / 2, 0, math.radians(90 if s < 0 else -90)))
    p = bpy.context.object; link(p, REDPTR); p.parent = M; p.rotation_euler = (math.pi / 2, math.radians(-90 * s), 0)

# header: recessed dark-glass panel with chrome frame + ribs
box('hdrPanel', (0, FY - 0.005, 1.84), (W - 0.22, 0.02, 0.22), AWARD, bev=0.01, parent=M)
hb = box('hdrFrame', (0, FY - 0.02, 1.84), (W - 0.16, 0.04, 0.28), CHROME, bev=0.015, parent=M)
hc = box('hdrCut', (0, FY - 0.02, 1.84), (W - 0.24, 0.3, 0.20), CAV); boolean_diff(hb, hc)
for i in range(0):
    seg_cyl('hrib', (-(W - 0.32) / 2, FY - 0.012, 1.785 + i * 0.036), ((W - 0.32) / 2, FY - 0.012, 1.785 + i * 0.036), 0.007, SATIN, 16, parent=M)
# ribbed chrome band under the window
for i in range(6):
    z = 0.84 + i * 0.026
    seg_cyl('rib', (-W / 2 + 0.04, FY - 0.012, z), (W / 2 - 0.04, FY - 0.012, z), 0.011, CHROME, 20, parent=M)
# lower door: lighter grey inset with chrome frame
box('door', (0, FY - 0.012, 0.50), (W - 0.26, 0.03, 0.50), BELLY, bev=0.02, parent=M)
df = box('doorFrame', (0, FY - 0.02, 0.50), (W - 0.18, 0.04, 0.58), CHROME, bev=0.015, parent=M)
dc = box('doorCut', (0, FY - 0.02, 0.50), (W - 0.26, 0.3, 0.50), CAV); boolean_diff(df, dc)
# vent grille in the door (recessed dark slots, like ref1)
for i in range(0):
    box('slot', (0, FY - 0.03, 0.37 + i * 0.033), (W - 0.42, 0.012, 0.012), CAV, bev=0.004, parent=M)
# coin tray
tray = box('tray', (0, FY - 0.07, 0.19), (0.62, 0.16, 0.08), CHROME, bev=0.03, seg=5, parent=M)
tc_ = box('trayCut', (0, FY - 0.09, 0.215), (0.54, 0.16, 0.06), CAV); boolean_diff(tray, tc_)
# side trim strip (chrome) on both front vertical edges
for s in (-1, 1):
    box('edge', (s * (W / 2 + 0.005), FY + 0.02, 0.12 + H / 2), (0.025, 0.05, H - 0.04), CHROME, bev=0.01, parent=M)

# ---------------- reels ----------------
R, RWID, GAP = 0.37, 0.345, 0.035
REEL_Y = FY + 0.07 + R
STEP = 2 * math.pi / 10
WORDS = [
    ['sails', 'size', 'length', 'hull', 'crew', 'price', 'mast', 'colour', 'keel', 'deck'],
    ['cabins', 'age', 'weight', 'engines', 'fuel', 'carrying', 'draft', 'wake', 'rudder', 'flag'],
    ['comfort', 'speed', 'range', 'depth', 'noise', 'time aboard', 'ports', 'route', 'safety', 'storage'],
]
REST_IDX, LAND_IDX = 1, 5      # rest row: size · age · speed ; landed: price · carrying · time aboard
reels = []
for i in range(3):
    x = (i - 1) * (RWID + GAP)
    piv = empty('reel%d' % i, (x, REEL_Y, WIN_Z), parent=M)
    cylx('drum', (0, 0, 0), R, RWID, REEL, 96, parent=piv)
    for s in (-1, 1):
        cylx('rim', (s * (RWID / 2 + 0.006), 0, 0), R + 0.012, 0.012, REELRIM, 96, parent=piv)
    for k, wtxt in enumerate(WORDS[i]):
        phi = k * STEP
        bpy.ops.object.text_add(); t = bpy.context.object; t.name = 'w_%d_%d' % (i, k)
        t.data.body = wtxt.replace(' ', '\n'); t.data.space_line = 0.78; t.data.font = font; t.data.align_x = 'CENTER'; t.data.align_y = 'CENTER'
        t.data.size = 0.112 if ' ' not in wtxt else 0.098; t.data.extrude = 0.006; t.data.bevel_depth = 0.0015; t.data.bevel_resolution = 2
        t.data.resolution_u = 6
        bpy.context.view_layer.update()
        wdt = t.dimensions.x
        cap = RWID * (0.86 if i < 2 else 0.76)
        if wdt > cap:
            t.data.size *= cap / wdt
        link(t, WORD); t.parent = piv
        n = Vector((0, -math.cos(phi), math.sin(phi))); tv = Vector((0, math.sin(phi), math.cos(phi)))
        mtx = Matrix((Vector((1, 0, 0)), tv, n)).transposed().to_4x4()
        mtx.translation = n * (R + 0.007)
        t.matrix_parent_inverse = Matrix.Identity(4)
        t.matrix_basis = mtx
    reels.append(piv)
# reel lamp: hidden strip light above the window lighting the reel faces, like real machines
bpy.ops.object.light_add(type='AREA', location=(0, FY + 0.06, WIN_Z + WIN_H / 2 - 0.03), rotation=(math.radians(-35), 0, 0))
lamp = bpy.context.object; lamp.data.shape = 'RECTANGLE'; lamp.data.size = WIN_W * 0.95; lamp.data.size_y = 0.04
lamp.data.energy = 3; lamp.data.color = (1, 0.96, 0.9); lamp.visible_camera = False; lamp.visible_glossy = False; lamp.parent = M
# reel dividers (thin chrome plates between reels, visible through window)
for s in (-1, 1):
    x = s * (RWID + GAP) / 2
    box('div', (x, FY + 0.12, WIN_Z), (0.006, 0.12, WIN_H), SATIN, parent=M)

# ---------------- lever (right side face) ----------------
HUBZ = 1.26
box('leverPlate', (W / 2 + 0.012, 0.0, HUBZ), (0.025, 0.30, 0.34), CHROME, bev=0.012, parent=M)
box('leverBoss', (W / 2 + 0.08, -0.04, HUBZ), (0.14, 0.40, 0.30), CHROME, bev=0.04, seg=5, parent=M)  # chunky side housing, visible in silhouette
cylx('hub', (W / 2 + 0.18, 0.0, HUBZ), 0.12, 0.08, CHROME, 64, parent=M)
cylx('hubCap', (W / 2 + 0.225, 0.0, HUBZ), 0.075, 0.03, SATIN, 64, parent=M)
LP = empty('leverPivot', (W / 2 + 0.235, 0.0, HUBZ), parent=M)
seg_cyl('crank', (0, 0, 0), (0.07, 0, 0), 0.03, CHROME, 24, parent=LP)
seg_cyl('arm', (0.07, 0, 0), (0.07, 0.0, 0.86), 0.024, CHROME, 32, parent=LP)
seg_cyl('collar', (0.07, 0, 0.80), (0.07, 0, 0.86), 0.034, CHROME, 32, parent=LP)
sphere('knob', (0.07, 0.0, 0.94), 0.085, KNOB, parent=LP)
LP.rotation_euler = (math.radians(-6), 0, 0)  # rest: slightly back

# place machine: right third, front turned toward camera
M.location = (2.18, 0.65, -0.52)
M.rotation_euler = (0, 0, math.radians(-10))
M.scale = (1.27, 1.27, 1.27); print("MSCALE", M.scale[:], "KEY")

# ---------------- lights ----------------
def area(name, loc, rot, size, energy, col=(1, 1, 1), shape='RECTANGLE', sy=None):
    bpy.ops.object.light_add(type='AREA', location=loc, rotation=rot); L = bpy.context.object; L.name = name
    L.data.shape = shape; L.data.size = size; L.data.size_y = sy or size; L.data.energy = energy; L.data.color = col
    L.visible_camera = False; L.visible_glossy = True
    return L
area('key', (0.6, -3.6, 3.4), (math.radians(52), 0, math.radians(-25)), 2.8, 520, (1, 0.97, 0.93), sy=1.8)
area('fill', (-1.0, -4.5, 0.8), (math.radians(82), 0, math.radians(-30)), 3.0, 110, (0.85, 0.9, 1.0))
area('rim', (4.2, 2.6, 2.4), (math.radians(60), 0, math.radians(130)), 1.6, 800, (0.85, 0.9, 1.0), sy=0.5)
area('rim2', (0.6, 2.8, 2.6), (math.radians(60), 0, math.radians(-150)), 1.6, 380, (0.9, 0.93, 1.0), sy=0.6)
area('top', (2.0, 0.4, 4.2), (0, 0, 0), 1.6, 120)

# ---------------- camera ----------------
bpy.ops.object.camera_add(location=(0.2, -6.6, 2.45)); cam = bpy.context.object; sc.camera = cam
cam.data.lens = 35; cam.data.sensor_width = 36
tgt = empty('camTarget', (0.2, 0.3, 0.92))
tr = cam.constraints.new('TRACK_TO'); tr.target = tgt; tr.track_axis = 'TRACK_NEGATIVE_Z'; tr.up_axis = 'UP_Y'
cam.data.dof.use_dof = False

# ---------------- animation: lever pull -> spin -> stop L to R ----------------
sc.render.fps = 24; sc.frame_start = 1; sc.frame_end = 72
def key_lever(f, deg):
    LP.rotation_euler = (math.radians(deg), 0, 0); LP.keyframe_insert('rotation_euler', index=0, frame=f)
key_lever(1, -6); key_lever(6, -6); key_lever(12, 60); key_lever(22, 60); key_lever(32, -6)
a_rest = REST_IDX * STEP
for i, piv in enumerate(reels):
    stop = 44 + i * 8
    a_land = LAND_IDX * STEP + 2 * math.pi * (4 + i)
    # spin direction: reel top moves toward the viewer (classic): angle decreases -> use negative turns
    a_land = LAND_IDX * STEP - 2 * math.pi * (4 + i)
    kf = [(1, a_rest), (11, a_rest), (16, a_rest - 1.2), (stop - 5, a_land + 1.6), (stop, a_land)]
    for f, v in kf:
        piv.rotation_euler = (v, 0, 0); piv.keyframe_insert('rotation_euler', index=0, frame=f)
for o in [LP] + reels:
    fc = o.animation_data.action.fcurves[0]
    for kp in fc.keyframe_points:
        kp.interpolation = 'BEZIER'; kp.handle_left_type = kp.handle_right_type = 'AUTO_CLAMPED'
for piv in reels:
    kps = piv.animation_data.action.fcurves[0].keyframe_points
    kps[2].interpolation = 'LINEAR'
    kps[3].interpolation = 'BACK'; kps[3].easing = 'EASE_OUT'; kps[3].back = 1.2
    kps[1].interpolation = 'SINE'; kps[1].easing = 'EASE_IN'
lfc = LP.animation_data.action.fcurves[0].keyframe_points
lfc[3].interpolation = 'BACK'; lfc[3].easing = 'EASE_OUT'; lfc[3].back = 1.6

# ---------------- render settings ----------------
sc.render.engine = 'CYCLES'; cy = sc.cycles
cy.device = 'CPU'; cy.samples = SPP; cy.use_adaptive_sampling = True; cy.adaptive_threshold = 0.015
cy.use_denoising = True; cy.denoiser = 'OPENIMAGEDENOISE'
cy.max_bounces = 8; cy.glossy_bounces = 5; cy.diffuse_bounces = 3; cy.transmission_bounces = 4; cy.transparent_max_bounces = 12
cy.caustics_reflective = False; cy.caustics_refractive = False; cy.sample_clamp_indirect = 6
sc.render.resolution_x, sc.render.resolution_y = RW, RH; sc.render.resolution_percentage = 100
sc.view_settings.view_transform = 'AgX'; sc.view_settings.look = 'AgX - Medium High Contrast'
sc.render.use_motion_blur = True; sc.render.motion_blur_shutter = 1.0
for _o in bpy.data.objects:
    _o.cycles.motion_steps = 7   # curved (not chord) rotation blur on reels/lever
for o in sc.objects:
    try: o.cycles.motion_steps = 4
    except Exception: pass
sc.render.image_settings.file_format = 'PNG'

def still(f, name):
    sc.frame_set(f); sc.render.filepath = os.path.join(OUT, name); bpy.ops.render.render(write_still=True)

if MODE == 'still1': still(1, 'frame_1_rest.png')
elif MODE == 'still2': still(19, 'frame_2_spin.png')
elif MODE == 'still3': still(72, 'frame_3_landed.png')
elif MODE == 'close3':
    cam.location = (1.6, -4.6, 2.05); tgt.location = (2.05, 0.6, 1.12); cam.data.lens = 35
    still(72, 'frame_3b_landed_close.png')
elif MODE == 'anim':
    sc.render.image_settings.file_format = 'FFMPEG'; sc.render.ffmpeg.format = 'MPEG4'; sc.render.ffmpeg.codec = 'H264'
    sc.render.ffmpeg.constant_rate_factor = 'HIGH'; sc.render.filepath = os.path.join(OUT, 'slot_pull.mp4')
    bpy.ops.render.render(animation=True)
if MODE in ('blend', 'still3'):
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT, 'slot_v2.blend'))
