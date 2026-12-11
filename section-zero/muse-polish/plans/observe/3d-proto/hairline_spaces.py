# P029 prototype v2 — style C (Ryoji Ikeda-like hairlines). REFERENCE / PROTOTYPE ONLY, not a final asset.
# Own script; boat models are only *appended as mesh data* from our atlas .blend files via
# bpy.data.libraries.load (no scripts run; Blender started with --disable-autoexec).
#   blender -b --factory-startup --disable-autoexec -P hairline_spaces.py
# Env: P029_RES=540x960  P029_FPS=24  P029_SAMPLES=12  P029_OUT=prefix  P029_LIST=1,2,3 | P029_FRAMES=a-b
#
# Story of the clip (Hadi 00:40 + 00:42):
#  1. most zoomed-in: the local 3D space of boats. 3 axes = 3 properties picked by a slot machine.
#  2. the reels spin -> new properties -> the axes swing and the boats re-cluster (twice).
#  3. pull back: the arrows' tails were never at the local origin; they run back and merge like a
#     highway into one bundle that thins to a single line ("things people make").
#  The whole token space is a sphere growing outward in all directions (lightning-like arms,
#  ~a dozen local origins per arm); only the visited spaces are lit (amber), the rest is thin context.
import bpy, bmesh, math, os, random
from mathutils import Vector, Matrix, Quaternion

E = os.environ.get
RX, RY = [int(v) for v in E('P029_RES', '540x960').split('x')]
FPS = int(E('P029_FPS', '24'))
SECONDS = 11.0
NF = int(round(FPS * SECONDS))
OUT = E('P029_OUT', '/tmp/p029_')

def lin(h):
    h = h.lstrip('#'); c = [int(h[i:i+2], 16) / 255 for i in (0, 2, 4)]
    return tuple([(x / 12.92) if x <= 0.04045 else ((x + 0.055) / 1.055) ** 2.4 for x in c] + [1.0])

# palette C (ART_void-space.md): black void, hairline grey, mark, white, one amber accent
VOID, HAIR, MARK, WHITE, AMBER = '#000000', '#8A8A8A', '#E8E8E8', '#FFFFFF', '#FFB000'

bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
sc.frame_start, sc.frame_end = 1, NF
sc.render.fps = FPS
sc.render.resolution_x, sc.render.resolution_y = RX, RY
sc.render.resolution_percentage = 100
sc.render.image_settings.file_format = 'JPEG'; sc.render.image_settings.quality = 93
sc.render.filepath = OUT
sc.view_settings.view_transform = 'Standard'   # exact palette, no AgX desaturation
sc.render.engine = 'CYCLES'
cy = sc.cycles
cy.device = 'CPU'; cy.samples = int(E('P029_SAMPLES', '12'))
cy.use_denoising = True; cy.denoiser = 'OPENIMAGEDENOISE'
cy.use_adaptive_sampling = True; cy.adaptive_threshold = 0.02
cy.max_bounces = 1; cy.diffuse_bounces = 0; cy.glossy_bounces = 0; cy.transmission_bounces = 0
cy.transparent_max_bounces = 8
sc.render.filter_size = 1.2

# ------------------------------------------------ world: near-black, a little lifted toward the centre
w = bpy.data.worlds.new('void'); sc.world = w; w.use_nodes = True
nt = w.node_tree; nt.nodes.clear()
tc = nt.nodes.new('ShaderNodeTexCoord'); mp = nt.nodes.new('ShaderNodeMapping')
mp.inputs['Location'].default_value = (-0.5, -0.45, 0); mp.inputs['Scale'].default_value = (1.3, 0.85, 1)
gr = nt.nodes.new('ShaderNodeTexGradient'); gr.gradient_type = 'SPHERICAL'
rp = nt.nodes.new('ShaderNodeValToRGB')
rp.color_ramp.elements[0].color = lin('#030405'); rp.color_ramp.elements[1].color = lin('#15181C')
bgn = nt.nodes.new('ShaderNodeBackground'); ow = nt.nodes.new('ShaderNodeOutputWorld')
L = nt.links
L.new(tc.outputs['Window'], mp.inputs['Vector']); L.new(mp.outputs['Vector'], gr.inputs['Vector'])
L.new(gr.outputs['Fac'], rp.inputs['Fac']); L.new(rp.outputs['Color'], bgn.inputs['Color'])
L.new(bgn.outputs['Background'], ow.inputs['Surface'])

# ------------------------------------------------ materials (emission only -> fast, crisp)
def m_emit(name, col, strength, fade=True):
    m = bpy.data.materials.new(name); m.use_nodes = True
    n = m.node_tree.nodes; n.clear(); Lk = m.node_tree.links
    o = n.new('ShaderNodeOutputMaterial'); em = n.new('ShaderNodeEmission'); em.name = 'EM'
    em.inputs['Color'].default_value = lin(col); em.inputs['Strength'].default_value = strength
    if fade:
        tr = n.new('ShaderNodeBsdfTransparent'); mx = n.new('ShaderNodeMixShader'); mx.name = 'MIX'
        mx.inputs['Fac'].default_value = 1.0
        Lk.new(tr.outputs[0], mx.inputs[1]); Lk.new(em.outputs[0], mx.inputs[2]); Lk.new(mx.outputs[0], o.inputs['Surface'])
    else:
        Lk.new(em.outputs[0], o.inputs['Surface'])
    return m

def m_rim(name, col=WHITE, strength=1.6):
    # black body + white rim: reads as a clean hairline silhouette of a real 3D model
    m = bpy.data.materials.new(name); m.use_nodes = True
    n = m.node_tree.nodes; n.clear(); Lk = m.node_tree.links
    o = n.new('ShaderNodeOutputMaterial')
    lw = n.new('ShaderNodeLayerWeight'); lw.inputs['Blend'].default_value = 0.12
    pw = n.new('ShaderNodeMath'); pw.operation = 'POWER'; pw.inputs[1].default_value = 2.2
    mul = n.new('ShaderNodeMath'); mul.operation = 'MULTIPLY'; mul.inputs[1].default_value = strength; mul.name = 'STR'
    base = n.new('ShaderNodeMath'); base.operation = 'ADD'; base.inputs[1].default_value = 0.05
    em = n.new('ShaderNodeEmission'); em.inputs['Color'].default_value = lin(col)
    Lk.new(lw.outputs['Facing'], pw.inputs[0]); Lk.new(pw.outputs[0], mul.inputs[0])
    Lk.new(mul.outputs[0], base.inputs[0]); Lk.new(base.outputs[0], em.inputs['Strength'])
    Lk.new(em.outputs[0], o.inputs['Surface'])
    return m

M_CTX = m_emit('context', '#9AA0A6', 0.8, fade=False)       # thin context arms
M_CTX_O = m_emit('context_origin', '#C8CCD0', 0.9, fade=False)
M_HAIR = m_emit('hair', MARK, 1.25)                            # unlabelled arrows
M_HAIR_DIM = m_emit('hair_dim', HAIR, 0.8)
M_LAB = m_emit('arrow_lab', WHITE, 2.0)                        # labelled arrows
M_AMB = m_emit('amber', AMBER, 2.4)                            # the lit path / selected
M_AX = m_emit('axes', AMBER, 2.2)

coll = sc.collection
def link(ob): coll.objects.link(ob); return ob

def poly(pts, radius, mat, name='ln', taper=None):
    cu = bpy.data.curves.new(name, 'CURVE'); cu.dimensions = '3D'
    cu.bevel_depth = radius; cu.bevel_resolution = 1; cu.use_fill_caps = False
    cu.bevel_factor_mapping_start = 'SPLINE'; cu.bevel_factor_mapping_end = 'SPLINE'
    sp = cu.splines.new('POLY'); sp.points.add(len(pts) - 1)
    for i, p in enumerate(pts):
        sp.points[i].co = (p.x, p.y, p.z, 1.0)
        if taper: sp.points[i].radius = taper[0] + (taper[1] - taper[0]) * i / (len(pts) - 1)
    ob = link(bpy.data.objects.new(name, cu)); cu.materials.append(mat)
    return ob

def catmull(ctrl, n=24):
    out = []
    for k in range(n + 1):
        s = k / n * (len(ctrl) - 1); i = min(int(s), len(ctrl) - 2); u = s - i
        p0 = ctrl[max(i - 1, 0)]; p1 = ctrl[i]; p2 = ctrl[i + 1]; p3 = ctrl[min(i + 2, len(ctrl) - 1)]
        out.append(0.5 * ((2 * p1) + (-p0 + p2) * u + (2 * p0 - 5 * p1 + 4 * p2 - p3) * u * u + (-p0 + 3 * p1 - 3 * p2 + p3) * u ** 3))
    return out

def tick(center, size, mat, basis=None, radius=0.004):
    b = basis or [Vector((1, 0, 0)), Vector((0, 1, 0)), Vector((0, 0, 1))]
    for v in b: poly([center - v * size * 0.25, center + v * size], radius, mat, 'tick')

FONT = bpy.data.fonts.load('/usr/share/fonts/truetype/noto/NotoSansMono-Regular.ttf')
FONT_M = bpy.data.fonts.load('/usr/share/fonts/truetype/noto/NotoSansMono-Medium.ttf')
LABELS = []
def text(body, loc, size, col, strength, font=None, billboard=True, align='CENTER'):
    cu = bpy.data.curves.new('t_' + body, 'FONT'); cu.body = body; cu.font = font or FONT
    cu.size = size; cu.align_x = align; cu.align_y = 'CENTER'
    ob = link(bpy.data.objects.new('t_' + body, cu)); ob.location = loc
    cu.materials.append(m_emit('mt_' + body + str(len(LABELS)), col, strength))
    if billboard: LABELS.append(ob)
    return ob

def alpha_key(mat, v, f):
    nd = mat.node_tree.nodes['MIX'].inputs['Fac']; nd.default_value = max(0.0, min(1.0, v)); nd.keyframe_insert('default_value', frame=f)

def smooth01(x):
    x = min(max(x, 0.0), 1.0); return x * x * (3 - 2 * x)
def ease(x):
    x = min(max(x, 0.0), 1.0); return x * x * x * (x * (6 * x - 15) + 10)   # smootherstep
def env(t, a, b, c=1e9, d=1e9 + 1):
    return smooth01((t - a) / max(b - a, 1e-6)) * (1 - smooth01((t - c) / max(d - c, 1e-6)))

# ------------------------------------------------ layout
OB = Vector((0, 0, 0))                                   # boat local space (most zoomed-in)
BACK = Vector((0.30, 1.0, 0.16)).normalized()            # direction the arrows' tails run back along
T = OB + BACK * 9.0                                      # bundle becomes one line here ("things people make" space)
INV = OB + BACK * 14.5 + Vector((1.6, 0, 1.0))           # "inventions" space (next)
G = OB + BACK * 19.0 + Vector((0.6, 0, -0.8))            # centre of the whole sphere of growth
SIDE = BACK.cross(Vector((0, 0, 1))).normalized()
UP = SIDE.cross(BACK).normalized()

# ------------------------------------------------ the sphere of growth: lightning arms in all directions
rs = random.Random(29)
def lightning(a, b, kinks, jag, seed):
    r = random.Random(seed); d = b - a; pts = [a]
    for k in range(1, kinks):
        p = a + d * (k / kinks)
        off = Vector((r.gauss(0, 1), r.gauss(0, 1), r.gauss(0, 1)))
        off -= d.normalized() * off.dot(d.normalized())
        pts.append(p + off * jag * d.length / kinks)
    pts.append(b); return pts

def arm(start, direction, length, n_origins, seed, mat=M_CTX, omat=M_CTX_O, rad=0.018):
    r = random.Random(seed)
    pts = lightning(start, start + direction * length, n_origins, 0.55, seed)
    poly(pts, rad, mat, 'arm', (1.0, 0.45))
    origins = pts[1:]
    for k, p in enumerate(origins):
        b = Quaternion(Vector((r.random(), r.random(), r.random())).normalized(), r.random() * 3).to_matrix()
        tick(p, 0.35 + 0.25 * r.random(), omat, [b.col[0], b.col[1], b.col[2]], rad * 0.7)
        if r.random() < 0.55 and k < len(origins) - 1:     # side twig, lightning-like
            dd = (direction + Vector((r.gauss(0, .9), r.gauss(0, .9), r.gauss(0, .9)))).normalized()
            q = lightning(p, p + dd * length * (0.12 + 0.12 * r.random()), 3, 0.5, seed * 7 + k)
            poly(q, rad * 0.6, mat, 'twig', (1.0, 0.5))
            tick(q[-1], 0.25, omat, None, rad * 0.5)
    return pts

ARM_DIRS = []
golden = math.pi * (3 - math.sqrt(5))
for k in range(14):                                     # roughly even directions over the sphere
    y = 1 - 2 * (k + 0.5) / 14; rr = math.sqrt(1 - y * y); th = golden * k
    d = Vector((math.cos(th) * rr, y, math.sin(th) * rr))
    if d.dot(-BACK) > 0.75: continue                     # the visited arm is built separately
    ARM_DIRS.append(d)
for k, d in enumerate(ARM_DIRS):
    arm(G, d, 10 + 5 * rs.random(), 12, 500 + k, rad=0.03)

# the visited arm: G -> INV -> T, drawn thin; lit amber from T onward later
path_pts = lightning(G, INV, 5, 0.35, 61)[:-1] + lightning(INV, T, 3, 0.25, 62)
poly(path_pts, 0.02, M_CTX, 'visited_arm', (1.0, 0.6))
for k, p in enumerate(path_pts[1:-1]):
    tick(p, 0.4, M_CTX_O, None, 0.012)
M_PATH_LIT = m_emit('path_lit', AMBER, 2.2)
lit_arm = poly(lightning(INV, T, 3, 0.25, 62), 0.024, M_PATH_LIT, 'lit_arm')
# T and INV are local spaces: bigger ticks; INV gets its label (a teaser at the very end)
tick(T, 0.9, M_CTX_O, None, 0.012)
tick(INV, 0.9, M_CTX_O, None, 0.012)
L_INV = text('inventions', INV + UP * 1.2, 0.55, MARK, 1.6, FONT)

# ------------------------------------------------ boats: real models (hull silhouettes in hairline)
ATLAS = '/home/hatch/workspace/section-zero/polish/src/ceramic-direction/assets/atlas/models/'
MOTOR = '/home/hatch/workspace/section-zero/assets-intake/spatial/yacht.blend'   # MOTOR yacht (Y6 trap: atlas yacht.blend is a sailing boat)
BOAT_FILES = [('canoe', ATLAS + 'canoe.blend'), ('kayak', ATLAS + 'kayak.blend'), ('speedboat', ATLAS + 'speedboat.blend'),
              ('houseboat', ATLAS + 'houseboat.blend'), ('galleon', ATLAS + 'galleon.blend'), ('yacht', MOTOR)]
M_BOAT = m_rim('boat_rim', WHITE, 2.4)

def load_boat(name, path, width):
    with bpy.data.libraries.load(path, link=False) as (src, dst):
        dst.meshes = list(src.meshes)
        dst.objects = [o for o in src.objects]
    meshes = [o for o in dst.objects if o is not None and o.type == 'MESH']
    root = bpy.data.objects.new('boat_' + name, None); link(root)
    if not meshes: return root
    # bounds in source world space (objects keep their own matrices)
    pts = [o.matrix_world @ Vector(c) for o in meshes for c in o.bound_box]
    lo = Vector((min(p.x for p in pts), min(p.y for p in pts), min(p.z for p in pts)))
    hi = Vector((max(p.x for p in pts), max(p.y for p in pts), max(p.z for p in pts)))
    ctr = (lo + hi) / 2; ext = max(hi.x - lo.x, hi.y - lo.y); s = width / max(ext, 1e-6)
    for o in meshes:
        o.data = o.data.copy(); o.data.materials.clear(); o.data.materials.append(M_BOAT)
        mw = o.matrix_world.copy()
        o.parent = None
        link(o)
        o.matrix_world = Matrix.Translation(-ctr * s) @ Matrix.Scale(s, 4) @ mw
        o.parent = root; o.matrix_parent_inverse = Matrix.Identity(4)
        for mod in list(o.modifiers):
            if getattr(mod, 'object', None) is not None: o.modifiers.remove(mod)
    return root

# property values 0..1 (illustrative, ordered so the clusters make sense)
PROPS = ['size', 'speed', 'cost', 'age', 'material', 'purpose', 'crew', 'range']
VAL = {
    'canoe':     dict(size=.08, speed=.22, cost=.05, age=.95, material=.08, purpose=.30, crew=.10, range=.15),
    'kayak':     dict(size=.05, speed=.32, cost=.08, age=.82, material=.30, purpose=.22, crew=.04, range=.12),
    'speedboat': dict(size=.25, speed=.95, cost=.45, age=.12, material=.72, purpose=.18, crew=.18, range=.40),
    'houseboat': dict(size=.55, speed=.08, cost=.55, age=.38, material=.60, purpose=.62, crew=.30, range=.10),
    'galleon':   dict(size=.92, speed=.40, cost=.85, age=1.0, material=.05, purpose=.92, crew=1.0, range=.95),
    'yacht':     dict(size=.75, speed=.70, cost=1.0, age=.08, material=.88, purpose=.12, crew=.55, range=.80),
}
rv = random.Random(41)
UNL = []                                                  # unlabelled arrows (other boats/words), clustered
for k in range(18):
    base = VAL[list(VAL)[k % 6]]
    UNL.append({p: min(1, max(0, base[p] + rv.gauss(0, 0.12))) for p in PROPS})

SPINS = [('size', 'speed', 'age'), ('cost', 'material', 'purpose'), ('speed', 'crew', 'range')]
def rot_basis(seed):
    r = random.Random(seed)
    q = Quaternion(Vector((r.gauss(0, 1), r.gauss(0, 1), r.gauss(0, 1))).normalized(), 0.5 + r.random() * 0.6)
    m = q.to_matrix(); return [m.col[0], m.col[1], m.col[2]]
BASES = [rot_basis(3), rot_basis(8), rot_basis(14)]
SPACE = 1.6

def pos(vals, combo, basis):
    return OB + sum(((vals[combo[k]] - 0.45) * SPACE * basis[k] for k in range(3)), Vector())

# timing (seconds)
SPIN_T = [(1.0, 2.0, 2.3, 2.6), (4.3, 5.3, 5.6, 5.9)]     # start, reel1 stop, reel2 stop, reel3 stop
RESHAPE = [(2.5, 3.9), (5.8, 7.2)]
PULL = (7.0, 10.2)

def state(t):
    # (combo blend) returns (idx_from, idx_to, u)
    for i, (a, b) in enumerate(RESHAPE):
        if t < a: return (i, i, 0.0)
        if t < b: return (i, i + 1, ease((t - a) / (b - a)))
    return (2, 2, 0.0)

def slerp_basis(b0, b1, u):
    m0 = Matrix((b0[0], b0[1], b0[2])).transposed().to_quaternion()
    m1 = Matrix((b1[0], b1[1], b1[2])).transposed().to_quaternion()
    m = m0.slerp(m1, u).to_matrix(); return [m.col[0], m.col[1], m.col[2]]

def point_at(vals, t):
    i, j, u = state(t)
    p0 = pos(vals, SPINS[i], BASES[i]); p1 = pos(vals, SPINS[j], BASES[j])
    # arc a little on the way so arrows visibly swing rather than slide
    mid = (p0 + p1) / 2 + UP * 0.25 * math.sin(math.pi * u) * (p1 - p0).length
    return (1 - u) ** 2 * p0 + 2 * (1 - u) * u * mid + u * u * p1

# ------------------------------------------------ arrows: tip at the boat, tail runs back and merges
N_STRAIGHT, N_RAMP, N_LINE = 6, 22, 8
def tail_anchor(k, n):
    r = random.Random(900 + k)
    ang = 2 * math.pi * k / n + r.uniform(-.15, .15)
    rad = 0.55 + 0.25 * r.random()
    ring = SIDE * math.cos(ang) + UP * math.sin(ang)
    return OB - BACK * (0.25 + 0.35 * r.random()) + ring * rad, ring
def bez(p0, p1, p2, p3, n):
    return [((1-u)**3)*p0 + 3*((1-u)**2)*u*p1 + 3*(1-u)*u*u*p2 + (u**3)*p3 for u in [i / n for i in range(n + 1)]]
def arrow_pts(tip, k, n):
    q, ring = tail_anchor(k, n)
    bk = OB + BACK * 6.2 + ring * 0.05
    back = (q - tip).normalized()
    line = [T + (bk - T) * (i / N_LINE) for i in range(N_LINE)]
    ramp = bez(bk, bk - BACK * 2.6, q + back * 1.6, q, N_RAMP)
    straight = [q + (tip - q) * (i / N_STRAIGHT) for i in range(1, N_STRAIGHT + 1)]
    return line + ramp + straight
NPTS = N_LINE + N_RAMP + 1 + N_STRAIGHT
STRAIGHT_FRAC = (N_LINE + N_RAMP) / (NPTS - 1)

ARROWS = []
def make_arrow(name, vals, k, n, mat, rad):
    tip = point_at(vals, 0.0)
    pts = arrow_pts(tip, k, n)
    ob = poly(pts, rad, mat, 'arr_' + name)
    ob.data.bevel_factor_start = 0.0
    head = poly([Vector((-0.04, 0, -0.075)), Vector((0, 0, 0)), Vector((0.04, 0, -0.075))], rad, mat, 'head_' + name)
    ARROWS.append(dict(ob=ob, head=head, vals=vals, k=k, n=n))
    return ob

names = list(VAL)
N_ALL = len(names) + len(UNL)
for i, nm in enumerate(names):
    make_arrow(nm, VAL[nm], i * (N_ALL // 6), N_ALL, M_LAB, 0.0032)
for i, v in enumerate(UNL):
    make_arrow('u%d' % i, v, i + 3, N_ALL, M_HAIR if i % 3 else M_HAIR_DIM, 0.0022)

BOATS = {nm: load_boat(nm, path, 0.30 if nm not in ('galleon', 'houseboat', 'yacht') else 0.36) for nm, path in BOAT_FILES}
BLAB = {nm: text(nm, Vector(), 0.135, WHITE, 1.8, FONT) for nm in names}

# local axes (amber hairlines) + reel-matched labels
AX_LEN = 0.85
AXES = [poly([OB, OB + Vector((0, 0, 1)) * AX_LEN], 0.004, M_AX, 'axis%d' % k) for k in range(3)]
AX_LAB = {}
for s, combo in enumerate(SPINS):
    for k, p in enumerate(combo):
        AX_LAB[(s, k)] = text(p, Vector(), 0.16, AMBER, 2.2, FONT_M)
tick(OB, 0.12, M_AX, None, 0.004)

# ------------------------------------------------ slot machine: three reels (camera-space, top of frame)
cam_data = bpy.data.cameras.new('cam'); cam_data.lens = 30; cam_data.sensor_fit = 'VERTICAL'; cam_data.sensor_height = 24
cam_data.clip_start = 0.05; cam_data.clip_end = 300
CAM = link(bpy.data.objects.new('cam', cam_data)); sc.camera = CAM
REEL_Z = -1.6
fov_h = 2 * math.atan(12 / 30) ; half_h = math.tan(fov_h / 2) * -REEL_Z
REEL_Y = half_h * 0.78
REEL_X = [-0.235, 0.0, 0.235]
REEL_STEP = 0.068
REELS = []
for r_i in range(3):
    holder = link(bpy.data.objects.new('reel%d' % r_i, None)); holder.parent = CAM
    holder.location = (REEL_X[r_i], REEL_Y, REEL_Z)
    items = []
    for rep in range(3):
        for p_i, p in enumerate(PROPS):
            ob = text(p, Vector(), 0.046, WHITE, 1.8, FONT_M, billboard=False)
            ob.parent = holder
            items.append((ob, rep * len(PROPS) + p_i, p))
    REELS.append(dict(holder=holder, items=items))
    # window brackets (hairline) around the landing row
    for sgn in (-1, 1):
        br = poly([Vector((-0.11, sgn * 0.036, 0)), Vector((0.11, sgn * 0.036, 0))], 0.0005, M_HAIR_DIM, 'bracket')
        br.parent = holder
NP = len(PROPS)
def reel_pos(r_i, t):
    # continuous reel position (in rows); lands exactly on the chosen word for each spin
    land = [PROPS.index(SPINS[s][r_i]) for s in range(3)]
    pos_ = float(land[0])
    for s, (t0, s1, s2, s3) in enumerate(SPIN_T):
        stop = (s1, s2, s3)[r_i]
        target = land[s + 1] + NP * (2 + r_i)          # extra full turns, staggered
        start = land[s]
        if t <= t0: break
        u = min(1.0, (t - t0) / (stop - t0))
        # fast start, long decelerating tail with a tiny settle
        k = 1 - (1 - u) ** 3
        pos_ = start + (target - start) * k
        if t < stop: return pos_
        pos_ = float(land[s + 1])
    return pos_

# ------------------------------------------------ "things people make" riding the line + the four words
L_PHRASE = text('things people make', Vector(), 0.34, AMBER, 2.4, FONT_M)
L_WORDS = text('boat · house · boatness · houseness', Vector(), 0.15, MARK, 1.6, FONT)

# ------------------------------------------------ camera path (one continuous eased move)
def orbit(c, rad, az, el):
    az, el = math.radians(az), math.radians(el)
    return c + Vector((math.cos(el) * math.cos(az), math.cos(el) * math.sin(az), math.sin(el))) * rad
MID = (OB + T) / 2
KEYS = [  # t, cam, look
    (0.0, orbit(OB, 3.4, -62, 16), OB + Vector((0, 0, 0.05))),
    (3.6, orbit(OB, 3.6, -38, 20), OB + Vector((0, 0, 0.05))),
    (6.6, orbit(OB, 3.9, -12, 18), OB + BACK * 0.3),
    (8.8, OB + BACK * 0.8 + SIDE * 3.4 + UP * 1.2, OB + BACK * 4.5),
    (11.0, T - BACK * 3.2 + SIDE * 1.7 + UP * 0.9, INV),
]
def hermite(t, idx):
    ts = [k[0] for k in KEYS]; ps = [k[idx] for k in KEYS]
    if t <= ts[0]: return ps[0]
    if t >= ts[-1]: return ps[-1]
    i = max(j for j in range(len(ts) - 1) if ts[j] <= t)
    def tan(j):
        if j == 0 or j == len(ts) - 1: return Vector((0, 0, 0))
        return (ps[j + 1] - ps[j - 1]) / (ts[j + 1] - ts[j - 1])
    h = ts[i + 1] - ts[i]; u = (t - ts[i]) / h; m0 = tan(i) * h; m1 = tan(i + 1) * h
    return (2*u**3 - 3*u**2 + 1) * ps[i] + (u**3 - 2*u**2 + u) * m0 + (-2*u**3 + 3*u**2) * ps[i+1] + (u**3 - u**2) * m1

for lb in LABELS:
    c = lb.constraints.new('TRACK_TO'); c.target = CAM; c.track_axis = 'TRACK_Z'; c.up_axis = 'UP_Y'

# ------------------------------------------------ bake every frame (deterministic, smooth)
def key(ob, f, rot=False):
    ob.keyframe_insert('location', frame=f)
    if rot: ob.keyframe_insert('rotation_quaternion', frame=f)

PT_FRAMES = {1, NF} | {f for f in range(1, NF + 1) if any(a - 1.5 / FPS <= (f - 1) / FPS <= b + 1.5 / FPS for a, b in RESHAPE)}
for f in range(1, NF + 1):
    t = (f - 1) / FPS
    cp, lk = hermite(t, 1), hermite(t, 2)
    CAM.location = cp; CAM.rotation_mode = 'QUATERNION'; CAM.rotation_quaternion = (lk - cp).to_track_quat('-Z', 'Y')
    key(CAM, f, True)
    i, j, u = state(t)
    basis = slerp_basis(BASES[i], BASES[j], u)
    # axes swing
    for k, ax in enumerate(AXES):
        q = Vector((0, 0, 1)).rotation_difference(basis[k]); ax.rotation_mode = 'QUATERNION'
        ax.rotation_quaternion = q; ax.keyframe_insert('rotation_quaternion', frame=f)
    space_vis = 1 - env(t, PULL[0] + 0.6, PULL[0] + 2.2)
    alpha_key(M_AX, space_vis, f)
    for (s, k), lb in AX_LAB.items():
        lb.location = OB + basis[k] * (AX_LEN + 0.16); key(lb, f)
        if s == 0: v = 1 - smooth01((t - RESHAPE[0][0]) / 0.5)
        elif s == 1: v = smooth01((t - (RESHAPE[0][1] - 0.5)) / 0.5) * (1 - smooth01((t - RESHAPE[1][0]) / 0.5))
        else: v = smooth01((t - (RESHAPE[1][1] - 0.5)) / 0.5)
        alpha_key(lb.data.materials[0], v * space_vis, f)
    # arrows + boats
    reveal = ease((t - PULL[0]) / (PULL[1] - PULL[0]))
    for a in ARROWS:
        tip = point_at(a['vals'], t)
        pts = arrow_pts(tip, a['k'], a['n'])
        if f in PT_FRAMES:
            for n_, p in enumerate(pts):
                a['ob'].data.splines[0].points[n_].co = (p.x, p.y, p.z, 1.0)
                a['ob'].data.splines[0].points[n_].keyframe_insert('co', frame=f)
        # before the pull-back only the last stretch (near the boats) is drawn: the tails are out of view
        a['ob'].data.bevel_factor_start = (STRAIGHT_FRAC - 0.004) * (1 - reveal)
        a['ob'].data.keyframe_insert('bevel_factor_start', frame=f)
        d = (pts[-1] - pts[-3]).normalized()
        a['head'].location = tip; a['head'].rotation_mode = 'QUATERNION'
        a['head'].rotation_quaternion = d.to_track_quat('Z', 'Y'); key(a['head'], f, True)
    for nm in names:
        p = point_at(VAL[nm], t)
        BOATS[nm].location = p + UP * 0.07; key(BOATS[nm], f)
        BLAB[nm].location = p - UP * 0.16; key(BLAB[nm], f)
        alpha_key(BLAB[nm].data.materials[0], space_vis, f)
    # reels
    rv_ = env(t, -1, 0.0, PULL[0], PULL[0] + 0.8)
    for r_i, R in enumerate(REELS):
        rp_ = reel_pos(r_i, t)
        for ob, row, p in R['items']:
            dy = (row - (rp_ % NP) - NP) * REEL_STEP          # middle copy lands at y=0
            while dy < -REEL_STEP * NP * 1.5: dy += REEL_STEP * NP
            while dy > REEL_STEP * NP * 1.5: dy -= REEL_STEP * NP
            ob.location = (0, -dy, 0); key(ob, f)
            vis = max(0.0, 1 - abs(dy) / (REEL_STEP * 1.25))
            landed = 1.0 if abs(dy) < REEL_STEP * 0.5 else 0.0
            alpha_key(ob.data.materials[0], rv_ * (vis ** 1.5) * (1.0 if abs(dy) < REEL_STEP * 0.5 else 0.45), f)
    # lit path + labels riding the line
    lit = env(t, PULL[0] + 1.6, PULL[1])
    alpha_key(M_PATH_LIT, lit, f)
    ride = ease((t - (PULL[0] + 1.8)) / (SECONDS - PULL[0] - 1.8))
    lp = OB + BACK * (6.4 + 3.6 * ride); L_PHRASE.location = lp + UP * 0.42; key(L_PHRASE, f)
    L_WORDS.location = lp - UP * 0.36; key(L_WORDS, f)
    alpha_key(L_PHRASE.data.materials[0], env(t, PULL[0] + 2.0, PULL[0] + 3.0), f)
    alpha_key(L_WORDS.data.materials[0], 0.85 * env(t, PULL[0] + 2.4, PULL[0] + 3.4), f)
    alpha_key(L_INV.data.materials[0], env(t, 9.6, 10.8), f)

for ad in [o.animation_data for o in bpy.data.objects] + [c.animation_data for c in bpy.data.curves] + \
          [m.node_tree.animation_data for m in bpy.data.materials if m.node_tree]:
    if ad and ad.action:
        for fc in ad.action.fcurves:
            for kp in fc.keyframe_points: kp.interpolation = 'LINEAR'

# soft glow so amber/white hairlines bloom slightly (Ikeda prints are crisp: keep it small)
sc.use_nodes = True; ct = sc.node_tree; ct.nodes.clear()
rl = ct.nodes.new('CompositorNodeRLayers'); gl = ct.nodes.new('CompositorNodeGlare')
gl.glare_type = 'FOG_GLOW'; gl.quality = 'HIGH'; gl.threshold = 0.9; gl.size = 6; gl.mix = -0.7
cmp = ct.nodes.new('CompositorNodeComposite')
ct.links.new(rl.outputs['Image'], gl.inputs['Image']); ct.links.new(gl.outputs['Image'], cmp.inputs['Image'])

if E('P029_SAVE'): bpy.ops.wm.save_as_mainfile(filepath=E('P029_SAVE'))
lst = E('P029_LIST')
if lst:
    for fno in [int(x) for x in lst.split(',')]:
        sc.frame_set(fno); sc.render.filepath = OUT + '%04d' % fno
        bpy.ops.render.render(write_still=True)
fr = E('P029_FRAMES')
if fr:
    a, b = [int(x) for x in fr.split('-')]
    sc.frame_start, sc.frame_end = a, b; sc.render.filepath = OUT
    bpy.ops.render.render(animation=True)
print('P029_DONE')
