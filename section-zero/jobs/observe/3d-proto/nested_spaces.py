# P029 prototype — nested local spaces in the token-space tree (REFERENCE ONLY, not a final asset).
# Own script, run with: blender -b --factory-startup --disable-autoexec -P nested_spaces.py -- [opts]
# Env: P029_ENGINE=EEVEE|CYCLES  P029_RES=720x1280  P029_FPS=24  P029_SECONDS=10  P029_OUT=/path/frame_
#      P029_FRAMES=a-b (subset)  P029_SAMPLES=n
# Idea: every glass node is a local origin = its own 3D space showing 3 of many dimensions
# (3 bright labelled axes + faint stubs for the dimensions we are not showing). Boat's local
# space -> pull back: boat + house are two arrows in the "things people made" space
# (size / price / age) -> its extension leads on to "inventions".
import bpy, bmesh, math, os, random
from mathutils import Vector, Matrix, Quaternion

E = os.environ.get
ENGINE = E('P029_ENGINE', 'EEVEE')
RX, RY = [int(v) for v in E('P029_RES', '720x1280').split('x')]
FPS = int(E('P029_FPS', '24')); SECONDS = float(E('P029_SECONDS', '10'))
OUT = E('P029_OUT', '/tmp/p029/f_')
NF = int(round(FPS * SECONDS))
rng = random.Random(7)

def hexcol(h, a=1.0):
    h = h.lstrip('#'); c = [int(h[i:i+2], 16) / 255 for i in (0, 2, 4)]
    lin = [(x / 12.92) if x <= 0.04045 else ((x + 0.055) / 1.055) ** 2.4 for x in c]
    return (*lin, a)

ABYSS, MID, GLASS, GLOW, AMBER, VIOLET, ICE = '#02101A', '#0A2A3D', '#7FD6E8', '#2EE6FF', '#FFB86B', '#B48CFF', '#EAF6FF'

# ---------------------------------------------------------------- scene reset
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
sc.frame_start, sc.frame_end = 1, NF
sc.render.fps = FPS
sc.render.resolution_x, sc.render.resolution_y = RX, RY
sc.render.resolution_percentage = 100
sc.render.image_settings.file_format = 'JPEG'
sc.render.image_settings.quality = 92
sc.render.filepath = OUT
sc.view_settings.view_transform = 'AgX'
sc.view_settings.look = 'AgX - Medium High Contrast'
if ENGINE == 'EEVEE':
    sc.render.engine = 'BLENDER_EEVEE_NEXT'
    ee = sc.eevee
    ee.taa_render_samples = int(E('P029_SAMPLES', '24'))
    try: ee.use_shadows = False
    except Exception: pass
else:
    sc.render.engine = 'CYCLES'
    sc.cycles.device = 'CPU'
    sc.cycles.samples = int(E('P029_SAMPLES', '24'))
    sc.cycles.use_denoising = True
    sc.cycles.max_bounces = 2; sc.cycles.diffuse_bounces = 0; sc.cycles.glossy_bounces = 0; sc.cycles.transmission_bounces = 0; sc.cycles.transparent_max_bounces = 64
    sc.cycles.use_adaptive_sampling = True; sc.cycles.adaptive_threshold = 0.03
    sc.cycles.denoiser = 'OPENIMAGEDENOISE'
sc.render.film_transparent = False

# ---------------------------------------------------------------- world: abyss with a visible midwater glow
w = bpy.data.worlds.new('void'); sc.world = w; w.use_nodes = True
nt = w.node_tree; nt.nodes.clear()
tc = nt.nodes.new('ShaderNodeTexCoord'); mp = nt.nodes.new('ShaderNodeMapping')
mp.inputs['Location'].default_value = (-0.5, -0.42, 0); mp.inputs['Scale'].default_value = (1.25, 0.8, 1)
gr = nt.nodes.new('ShaderNodeTexGradient'); gr.gradient_type = 'SPHERICAL'
ramp = nt.nodes.new('ShaderNodeValToRGB')
ramp.color_ramp.elements[0].color = hexcol(ABYSS); ramp.color_ramp.elements[1].color = hexcol('#123E58')
ramp.color_ramp.elements[1].position = 0.85
bg = nt.nodes.new('ShaderNodeBackground'); bg.inputs['Strength'].default_value = 1.0
outw = nt.nodes.new('ShaderNodeOutputWorld')
nt.links.new(tc.outputs['Window'], mp.inputs['Vector']); nt.links.new(mp.outputs['Vector'], gr.inputs['Vector'])
nt.links.new(gr.outputs['Fac'], ramp.inputs['Fac']); nt.links.new(ramp.outputs['Color'], bg.inputs['Color'])
nt.links.new(bg.outputs['Background'], outw.inputs['Surface'])

# ---------------------------------------------------------------- materials
def mat_glass(name, tint=GLASS, alpha=0.14, rim=GLOW, rim_str=1.3):
    m = bpy.data.materials.new(name); m.use_nodes = True
    try: m.surface_render_method = 'BLENDED'
    except Exception: m.blend_method = 'BLEND'
    m.use_backface_culling = False
    n = m.node_tree.nodes; L = m.node_tree.links; n.clear()
    o = n.new('ShaderNodeOutputMaterial')
    lw = n.new('ShaderNodeLayerWeight'); lw.inputs['Blend'].default_value = 0.22
    em = n.new('ShaderNodeEmission'); em.inputs['Color'].default_value = hexcol(rim)
    body = n.new('ShaderNodeEmission'); body.inputs['Color'].default_value = hexcol(tint); body.inputs['Strength'].default_value = 0.05
    tr = n.new('ShaderNodeBsdfTransparent')
    # rim: emission weighted by facing (edges glow, centre see-through)
    mul = n.new('ShaderNodeMath'); mul.operation = 'MULTIPLY'; mul.inputs[1].default_value = rim_str
    add = n.new('ShaderNodeAddShader'); mix = n.new('ShaderNodeMixShader')
    L.new(lw.outputs['Facing'], mul.inputs[0]); L.new(mul.outputs[0], em.inputs['Strength'])
    L.new(em.outputs[0], add.inputs[0]); L.new(body.outputs[0], add.inputs[1])
    a = n.new('ShaderNodeMath'); a.operation = 'MULTIPLY_ADD'
    a.inputs[1].default_value = 1 - alpha; a.inputs[2].default_value = alpha  # alpha .. 1 toward the rim
    L.new(lw.outputs['Facing'], a.inputs[0])
    m['alpha_node'] = a.name
    fade = n.new('ShaderNodeMath'); fade.operation = 'MULTIPLY'; fade.name = 'FADE'; fade.inputs[1].default_value = 1.0
    L.new(a.outputs[0], fade.inputs[0])
    L.new(fade.outputs[0], mix.inputs['Fac']); L.new(tr.outputs[0], mix.inputs[1]); L.new(add.outputs[0], mix.inputs[2])
    L.new(mix.outputs[0], o.inputs['Surface'])
    return m

def mat_emit(name, col, strength=4.0, alpha=1.0):
    m = bpy.data.materials.new(name); m.use_nodes = True
    try: m.surface_render_method = 'BLENDED'
    except Exception: m.blend_method = 'BLEND'
    n = m.node_tree.nodes; L = m.node_tree.links; n.clear()
    o = n.new('ShaderNodeOutputMaterial'); em = n.new('ShaderNodeEmission'); em.name = 'EM'
    em.inputs['Color'].default_value = hexcol(col); em.inputs['Strength'].default_value = strength
    tr = n.new('ShaderNodeBsdfTransparent'); mix = n.new('ShaderNodeMixShader'); mix.name = 'MIX'
    mix.inputs['Fac'].default_value = alpha
    L.new(tr.outputs[0], mix.inputs[1]); L.new(em.outputs[0], mix.inputs[2]); L.new(mix.outputs[0], o.inputs['Surface'])
    return m

M_GLASS = mat_glass('glass')
M_GLASS_FAR = mat_glass('glass_far', alpha=0.07, rim_str=0.75)

# ---------------------------------------------------------------- helpers: tubes, spheres, text
coll = sc.collection

def tube(pts, r0, r1, mat, name='tube', res=6):
    cu = bpy.data.curves.new(name, 'CURVE'); cu.dimensions = '3D'
    cu.bevel_depth = 1.0; cu.bevel_resolution = 3; cu.use_fill_caps = True
    cu.resolution_u = res
    sp = cu.splines.new('BEZIER'); sp.bezier_points.add(len(pts) - 1)
    for i, (p, bp) in enumerate(zip(pts, sp.bezier_points)):
        bp.co = p; bp.handle_left_type = bp.handle_right_type = 'AUTO'
        t = i / (len(pts) - 1); bp.radius = r0 + (r1 - r0) * t
    ob = bpy.data.objects.new(name, cu); coll.objects.link(ob); ob.data.materials.append(mat)
    return ob

def bez_eval(pts, t):
    # piecewise Catmull-Rom (same shape family as Blender AUTO handles) for placing things on a tube
    n = len(pts) - 1; s = min(max(t, 0), 1) * n; i = min(int(s), n - 1); u = s - i
    p0 = pts[max(i - 1, 0)]; p1 = pts[i]; p2 = pts[i + 1]; p3 = pts[min(i + 2, n)]
    return 0.5 * ((2 * p1) + (-p0 + p2) * u + (2 * p0 - 5 * p1 + 4 * p2 - p3) * u * u + (-p0 + 3 * p1 - 3 * p2 + p3) * u ** 3)

def sphere(loc, r, mat, name='node', seg=32):
    me = bpy.data.meshes.new(name); bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=seg, v_segments=seg // 2, radius=r)
    for f in bm.faces: f.smooth = True
    bm.to_mesh(me); bm.free()
    ob = bpy.data.objects.new(name, me); ob.location = loc; coll.objects.link(ob); me.materials.append(mat)
    return ob

def bend(a, b, k=0.18, n=4, seed=0):
    # gently curved polyline from a to b (organic, never a ruler line)
    r = random.Random(seed); d = b - a
    side = d.cross(Vector((0.3, 0.2, 1.0))).normalized() * d.length * k * (r.random() * 2 - 1)
    up = d.cross(side).normalized() * d.length * k * 0.5 * (r.random() * 2 - 1) if side.length else Vector()
    return [a + d * (i / n) + (side + up) * math.sin(math.pi * i / n) for i in range(n + 1)]

FONT = bpy.data.fonts.load('/usr/share/fonts/truetype/noto/NotoSans-SemiBold.ttf')
FONT_R = bpy.data.fonts.load('/usr/share/fonts/truetype/noto/NotoSans-Regular.ttf')
CAM = None
labels = []

def label(text, loc, size, col, strength=3.0, font=None, align='CENTER'):
    cu = bpy.data.curves.new('lbl_' + text, 'FONT'); cu.body = text; cu.font = font or FONT
    cu.size = size; cu.align_x = align; cu.align_y = 'CENTER'
    ob = bpy.data.objects.new('lbl_' + text, cu); ob.location = loc; coll.objects.link(ob)
    m = mat_emit('m_' + text, col, strength, 0.0); cu.materials.append(m)
    labels.append(ob)
    return ob

# ---------------------------------------------------------------- layout (world units)
ROOT = Vector((0.0, -16.0, -5.0))      # where the burst came from (far behind)
N1 = Vector((0.0, 0.0, 0.0))           # "things people made" local origin
N2 = Vector((2.7, 1.0, 1.55))          # boat local origin
N3 = Vector((-2.35, 1.9, 0.95))        # house local origin
N4 = Vector((1.6, 10.5, 3.2))          # inventions (faint, ahead)

def frame_basis(seed):
    q = Quaternion(Vector((rng.random(), rng.random(), rng.random())).normalized(), 0.6 + rng.random() * 0.9)
    m = q.to_matrix(); return [m.col[0], m.col[1], m.col[2]]

# trunk (root -> N1), extension (N1 -> N4), arrows (N1 -> N2, N1 -> N3)
trunk_pts = bend(ROOT, N1, 0.10, 5, 1)
ext_pts = bend(N1, N4, 0.12, 5, 2)
boat_pts = bend(N1, N2, 0.10, 3, 3)
house_pts = bend(N1, N3, 0.10, 3, 4)
tube(trunk_pts, 0.12, 0.07, M_GLASS, 'trunk', 8)
tube(ext_pts, 0.08, 0.05, M_GLASS, 'extension', 8)

# lit cores inside the glass (warm path).  Strength animated later.
M_LIT_BOAT = mat_emit('lit_boat', '#FF9A3C', 0.0)
M_LIT_HOUSE = mat_emit('lit_house', ICE, 0.0)
M_LIT_TRUNK = mat_emit('lit_trunk', '#FF9A3C', 0.0)
M_LIT_EXT = mat_emit('lit_ext', '#FF9A3C', 0.0)
tube(trunk_pts, 0.05, 0.03, M_LIT_TRUNK, 'trunk_core', 8)
tube(ext_pts, 0.025, 0.018, M_LIT_EXT, 'ext_core', 8)
# arrows: glass sleeve + bright core + cone head just before the child origin
for pts, mcore, nm in ((boat_pts, M_LIT_BOAT, 'boat'), (house_pts, M_LIT_HOUSE, 'house')):
    tube(pts, 0.07, 0.055, M_GLASS, nm + '_sleeve', 8)
    tube(pts[:-1] + [bez_eval(pts, 0.86)], 0.026, 0.026, mcore, nm + '_core', 8)
    tip = bez_eval(pts, 0.90); prev = bez_eval(pts, 0.80); d = (tip - prev).normalized()
    bpy.ops.mesh.primitive_cone_add(vertices=24, radius1=0.085, radius2=0.0, depth=0.26, location=tip)
    cone = bpy.context.active_object; cone.name = nm + '_head'
    cone.rotation_mode = 'QUATERNION'; cone.rotation_quaternion = Vector((0, 0, 1)).rotation_difference(d)
    cone.data.materials.append(mcore)

# glass origin nodes with a hot core
NODES = {}
for nm, p, r in (('n1', N1, 0.30), ('n2', N2, 0.22), ('n3', N3, 0.22), ('n4', N4, 0.26)):
    NODES[nm] = sphere(p, r, M_GLASS, nm)
M_CORE = {nm: mat_emit('core_' + nm, '#FFE9C8' if nm != 'n3' else ICE, 0.0) for nm in NODES}
for nm, p in (('n1', N1), ('n2', N2), ('n3', N3), ('n4', N4)):
    sphere(p, 0.055, M_CORE[nm], 'core_' + nm, 16)

# ---------------------------------------------------------------- local frames: 3 bright axes + faint stubs
AX = {}
def local_frame(center, length, names, col, key, seed):
    b = frame_basis(seed)
    m_ax = mat_emit('ax_' + key, col, 0.0, 0.0)
    m_stub = mat_emit('stub_' + key, GLASS, 0.0, 0.0)
    objs = []
    for i, v in enumerate(b):
        end = center + v * length
        ob = tube([center + v * 0.12, end], 0.012, 0.012, m_ax, f'ax_{key}{i}')
        bpy.ops.mesh.primitive_cone_add(vertices=16, radius1=0.035, radius2=0, depth=0.11, location=end)
        c = bpy.context.active_object; c.rotation_mode = 'QUATERNION'
        c.rotation_quaternion = Vector((0, 0, 1)).rotation_difference(v); c.data.materials.append(m_ax)
        lb = label(names[i], end + v * 0.22, length * 0.16, col, 3.5, FONT_R)
        objs.append(lb)
    # the dimensions we are NOT showing: short faint stubs in other directions
    r = random.Random(seed + 99)
    for k in range(9):
        v = Vector((r.gauss(0, 1), r.gauss(0, 1), r.gauss(0, 1))).normalized()
        tube([center + v * 0.12, center + v * length * (0.30 + 0.25 * r.random())], 0.006, 0.003, m_stub, f'stub_{key}{k}')
    AX[key] = dict(axis=m_ax, stub=m_stub, labels=objs)

local_frame(N2, 0.95, ('size', 'speed', 'cargo'), ICE, 'boat', 11)
local_frame(N1, 1.55, ('size', 'price', 'age'), ICE, 'made', 12)

# boat's members (canoe, yacht, galleon...) as small bulbs on short twigs inside boat's space
def twigs(center, n, length, seed, mat, bulb_mat, rmin=0.012):
    r = random.Random(seed)
    for k in range(n):
        v = Vector((r.gauss(0, 1), r.gauss(0, 1) + 0.4, r.gauss(0, 1) + 0.2)).normalized()
        end = center + v * length * (0.6 + 0.6 * r.random())
        tube(bend(center, end, 0.2, 3, seed * 10 + k), 0.022, rmin, mat, 'twig')
        sphere(end, 0.035 + 0.02 * r.random(), bulb_mat, 'bulb', 16)

M_BULB = mat_glass('bulb', alpha=0.35, rim_str=2.2)
twigs(N2, 6, 0.75, 21, M_GLASS, M_BULB)
twigs(N3, 6, 0.75, 22, M_GLASS, M_BULB)
twigs(N4, 7, 0.9, 23, M_GLASS_FAR, M_BULB)

# ---------------------------------------------------------------- the rest of the tree: faint branching, uneven density
def grow(p, d, length, radius, depth, seed, mat):
    r = random.Random(seed)
    end = p + d * length
    pts = bend(p, end, 0.15, 4, seed)
    tube(pts, radius, radius * 0.62, mat, 'br', 5)
    if depth == 0 or radius < 0.012:
        sphere(end, max(0.03, radius * 1.4), M_BULB, 'tipbulb', 12); return
    kids = 2 + (r.random() < 0.45)
    for k in range(kids):
        nd = (d + Vector((r.gauss(0, .55), r.gauss(0, .55), r.gauss(0, .55)))).normalized()
        grow(end, nd, length * (0.55 + 0.2 * r.random()), radius * 0.62, depth - 1, seed * 3 + k + 1, mat)

# side branches off the trunk and off N1 / N2 / N3 / extension (denser near N1: a cluster)
for k in range(9):
    t = 0.15 + 0.8 * (k / 9); p = bez_eval(trunk_pts, t)
    d = Vector((rng.gauss(0, 1), rng.gauss(0.2, .6), rng.gauss(0.4, 1))).normalized()
    grow(p, d, 2.4 + rng.random() * 1.8, 0.07 - 0.03 * t, 3, 100 + k, M_GLASS_FAR)
for k in range(5):
    d = Vector((rng.gauss(0, 1), rng.gauss(-.2, .8), rng.gauss(0, 1))).normalized()
    grow(N1, d, 1.6 + rng.random(), 0.045, 2, 300 + k, M_GLASS)
for k in range(6):
    t = 0.2 + 0.75 * (k / 6); p = bez_eval(ext_pts, t)
    d = Vector((rng.gauss(0, 1), rng.gauss(0.3, .6), rng.gauss(0.2, 1))).normalized()
    grow(p, d, 1.8 + rng.random() * 1.4, 0.04, 2, 400 + k, M_GLASS_FAR)

# ---------------------------------------------------------------- dust (depth / parallax), one mesh
me = bpy.data.meshes.new('dust'); bm = bmesh.new(); r = random.Random(5)
for k in range(1400):
    c = Vector((r.uniform(-14, 14), r.uniform(-20, 18), r.uniform(-10, 12)))
    res = bmesh.ops.create_icosphere(bm, subdivisions=1, radius=0.008 + 0.02 * r.random() ** 3)
    for v in res['verts']: v.co += c
bm.to_mesh(me); bm.free()
dust = bpy.data.objects.new('dust', me); coll.objects.link(dust)
me.materials.append(mat_emit('dust', '#9FD8EE', 1.4, 0.55))

# ---------------------------------------------------------------- labels (few words, billboards)
L_BOAT = label('boat', N2 + Vector((0.0, 0, -0.42)), 0.24, AMBER, 2.2)
L_HOUSE = label('house', N3 + Vector((0.0, 0, -0.42)), 0.30, ICE, 3.5)
L_MADE = label('things people made', N1 + Vector((0, 0, -0.62)), 0.36, AMBER, 2.2)
L_INV = label('inventions', N4 + Vector((0, 0, -0.55)), 0.62, AMBER, 2.2)

# ---------------------------------------------------------------- camera: one continuous eased move
cam_data = bpy.data.cameras.new('cam'); cam_data.lens = 32; cam_data.sensor_fit = 'VERTICAL'; cam_data.sensor_height = 24
cam_data.clip_start = 0.05; cam_data.clip_end = 200
cam_data.dof.use_dof = True; cam_data.dof.aperture_fstop = 0.3
CAM = bpy.data.objects.new('cam', cam_data); coll.objects.link(CAM); sc.camera = CAM
focus = bpy.data.objects.new('focus', None); coll.objects.link(focus); cam_data.dof.focus_object = focus
for lb in labels:
    c = lb.constraints.new('TRACK_TO'); c.target = CAM; c.track_axis = 'TRACK_Z'; c.up_axis = 'UP_Y'

def orbit(center, radius, az_deg, el_deg):
    az, el = math.radians(az_deg), math.radians(el_deg)
    return center + Vector((math.cos(el) * math.cos(az), math.cos(el) * math.sin(az), math.sin(el))) * radius

mid12 = (N1 + N2 + N3) / 3
# key poses: (time s, camera position, look target, focus point)
KEYS = [
    (0.0,  orbit(N2, 3.3, -70, 14), N2, N2),
    (3.2,  orbit(N2, 3.9, -25, 22), N2 + Vector((-.1, 0, .1)), N2),
    (6.0,  orbit(mid12, 7.4, -40, 26), mid12, N1),
    (8.2,  N1 + Vector((3.2, -1.2, 2.6)) + (N4 - N1) * 0.30, N1 + (N4 - N1) * 0.62, N1 + (N4 - N1) * 0.55),
    (10.0, N1 + Vector((2.0, 0.6, 1.9)) + (N4 - N1) * 0.52, N4, N4),
]
KEYS = [(t * SECONDS / 10.0, a, b, c) for (t, a, b, c) in KEYS]

def hermite(keys, t, idx):
    # cubic Hermite through keys; Catmull-Rom tangents inside, zero velocity at both ends (ease in/out)
    ts = [k[0] for k in keys]; ps = [k[idx] for k in keys]
    if t <= ts[0]: return ps[0]
    if t >= ts[-1]: return ps[-1]
    i = max(j for j in range(len(ts) - 1) if ts[j] <= t)
    def tan(j):
        if j == 0 or j == len(ts) - 1: return Vector((0, 0, 0))
        return (ps[j + 1] - ps[j - 1]) / (ts[j + 1] - ts[j - 1])
    h = ts[i + 1] - ts[i]; u = (t - ts[i]) / h
    m0 = tan(i) * h; m1 = tan(i + 1) * h
    h00 = 2 * u ** 3 - 3 * u ** 2 + 1; h10 = u ** 3 - 2 * u ** 2 + u; h01 = -2 * u ** 3 + 3 * u ** 2; h11 = u ** 3 - u ** 2
    return h00 * ps[i] + h10 * m0 + h01 * ps[i + 1] + h11 * m1

def smooth01(x):
    x = min(max(x, 0.0), 1.0); return x * x * (3 - 2 * x)

def env(t, a, b, c, d):
    # 0 before a, ramps to 1 by b, holds, ramps to 0 from c to d (seconds scaled to clip length)
    s = SECONDS / 10.0; a, b, c, d = a * s, b * s, c * s, d * s
    return smooth01((t - a) / max(b - a, 1e-6)) * (1 - smooth01((t - c) / max(d - c, 1e-6)))

def set_alpha(m, v):
    m.node_tree.nodes['MIX'].inputs['Fac'].default_value = v
    m.node_tree.nodes['MIX'].inputs['Fac'].keyframe_insert('default_value')

def set_str(m, v):
    m.node_tree.nodes['EM'].inputs['Strength'].default_value = v
    m.node_tree.nodes['EM'].inputs['Strength'].keyframe_insert('default_value')

for f in range(1, NF + 1):
    sc.frame_set(f) if False else None
    t = (f - 1) / FPS
    cp = hermite(KEYS, t, 1); tg = hermite(KEYS, t, 2); fp = hermite(KEYS, t, 3)
    CAM.location = cp
    CAM.rotation_mode = 'QUATERNION'; CAM.rotation_quaternion = (tg - cp).to_track_quat('-Z', 'Y')
    CAM.keyframe_insert('location', frame=f); CAM.keyframe_insert('rotation_quaternion', frame=f)
    focus.location = fp; focus.keyframe_insert('location', frame=f)
    # aperture opens a little when we are close, so far things melt into bokeh
    cam_data.dof.aperture_fstop = 0.22 + 0.5 * smooth01((t / SECONDS - 0.3) / 0.4)
    cam_data.dof.keyframe_insert('aperture_fstop', frame=f)
    sc.frame_current = f
    boat_env = env(t, -0.6, 0.5, 4.4, 5.6)
    made_env = env(t, 4.0, 5.4, 8.0, 9.0)
    inv_env = env(t, 7.4, 8.6, 99, 100)
    for m, v in ((AX['boat']['axis'], boat_env), (AX['made']['axis'], made_env)):
        m.node_tree.nodes['MIX'].inputs['Fac'].default_value = v; m.node_tree.nodes['MIX'].inputs['Fac'].keyframe_insert('default_value', frame=f)
        m.node_tree.nodes['EM'].inputs['Strength'].default_value = 3.0; m.node_tree.nodes['EM'].inputs['Strength'].keyframe_insert('default_value', frame=f)
    for m, v in ((AX['boat']['stub'], boat_env * 0.45), (AX['made']['stub'], made_env * 0.45)):
        m.node_tree.nodes['MIX'].inputs['Fac'].default_value = v; m.node_tree.nodes['MIX'].inputs['Fac'].keyframe_insert('default_value', frame=f)
        m.node_tree.nodes['EM'].inputs['Strength'].default_value = 1.2; m.node_tree.nodes['EM'].inputs['Strength'].keyframe_insert('default_value', frame=f)
    vis = {}
    for lb in AX['boat']['labels']: vis[lb] = boat_env
    for lb in AX['made']['labels']: vis[lb] = made_env
    vis[L_BOAT] = env(t, -0.6, 0.5, 99, 100)
    vis[L_HOUSE] = env(t, 4.2, 5.4, 8.6, 9.4)
    vis[L_MADE] = env(t, 4.8, 6.0, 8.8, 9.6)
    vis[L_INV] = inv_env
    for lb, v in vis.items():
        m = lb.data.materials[0]
        m.node_tree.nodes['MIX'].inputs['Fac'].default_value = v
        m.node_tree.nodes['MIX'].inputs['Fac'].keyframe_insert('default_value', frame=f)
    # warm path lights up: boat first, then house + trunk, then the extension toward inventions
    for m, v in ((M_LIT_BOAT, 2.4 * env(t, -0.6, 0.4, 99, 100)),
                 (M_LIT_HOUSE, 1.6 * env(t, 3.8, 5.2, 99, 100)),
                 (M_LIT_TRUNK, 1.8 * env(t, 4.5, 6.2, 99, 100)),
                 (M_LIT_EXT, 2.4 * env(t, 6.6, 8.6, 99, 100))):
        m.node_tree.nodes['EM'].inputs['Strength'].default_value = v
        m.node_tree.nodes['EM'].inputs['Strength'].keyframe_insert('default_value', frame=f)
        m.node_tree.nodes['MIX'].inputs['Fac'].default_value = min(1.0, v / 1.5)
        m.node_tree.nodes['MIX'].inputs['Fac'].keyframe_insert('default_value', frame=f)
    for nm, v in (('n2', 6 * env(t, -0.6, .5, 99, 100)), ('n1', 9 * env(t, 4.2, 5.6, 99, 100)),
                  ('n3', 7 * env(t, 4.0, 5.4, 99, 100)), ('n4', 9 * env(t, 7.6, 9.0, 99, 100))):
        M_CORE[nm].node_tree.nodes['EM'].inputs['Strength'].default_value = v
        M_CORE[nm].node_tree.nodes['EM'].inputs['Strength'].keyframe_insert('default_value', frame=f)
        M_CORE[nm].node_tree.nodes['MIX'].inputs['Fac'].default_value = min(1.0, v / 1.5)
        M_CORE[nm].node_tree.nodes['MIX'].inputs['Fac'].keyframe_insert('default_value', frame=f)

# keyframes per frame are already smooth; make interpolation linear between them
for ad in [o.animation_data for o in bpy.data.objects if o.animation_data] + \
          [m.node_tree.animation_data for m in bpy.data.materials if m.node_tree and m.node_tree.animation_data] + \
          [cam_data.animation_data]:
    if ad and ad.action:
        for fc in ad.action.fcurves:
            for kp in fc.keyframe_points: kp.interpolation = 'LINEAR'

# ---------------------------------------------------------------- compositor: soft glow
sc.view_layers[0].use_pass_mist = True
sc.use_nodes = True; ct = sc.node_tree; ct.nodes.clear()
rl = ct.nodes.new('CompositorNodeRLayers'); gl = ct.nodes.new('CompositorNodeGlare')
gl.glare_type = 'FOG_GLOW'; gl.quality = 'MEDIUM'; gl.threshold = 0.7; gl.size = 7; gl.mix = -0.55
cmp = ct.nodes.new('CompositorNodeComposite')
sc.view_layers[0].use_pass_mist = True
w.mist_settings.start = 2.5; w.mist_settings.depth = 16.0; w.mist_settings.falloff = 'QUADRATIC'
mr = ct.nodes.new('CompositorNodeMath'); mr.operation = 'MULTIPLY'; mr.inputs[1].default_value = 0.72
mx = ct.nodes.new('CompositorNodeMixRGB'); mx.inputs[2].default_value = hexcol('#0B2C40')
ct.links.new(rl.outputs['Mist'], mr.inputs[0]); ct.links.new(mr.outputs[0], mx.inputs['Fac'])
ct.links.new(rl.outputs['Image'], mx.inputs[1])
ct.links.new(mx.outputs[0], gl.inputs['Image'])
if False:
    ct.links.new(rl.outputs['Image'], gl.inputs['Image']); ct.links.new(gl.outputs['Image'], cmp.inputs['Image'])

if E('P029_SAVE'):
    bpy.ops.wm.save_as_mainfile(filepath=E('P029_SAVE'))
lst = E('P029_LIST')
if lst:
    for fno in [int(x) for x in lst.split(',')]:
        sc.frame_set(fno); sc.render.filepath = OUT + '%04d' % fno
        bpy.ops.render.render(write_still=True)
fr = E('P029_FRAMES')
if fr:
    a, b = [int(x) for x in fr.split('-')]
    sc.frame_start, sc.frame_end = a, b
    bpy.ops.render.render(animation=True)
print('P029_DONE')
