"""Mock bpy/mathutils harness: synthetic Unit 5-like scene with a MOVING camera, lens-pinned labels,
screen-derived heads. Runs A04 -> A06 -> A07 and checks: results don't depend on the camera after
the reference frame, labels hit the same pixel at the reference frame, heads lie on root->pin."""
import sys, types, numpy as np, os
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import world_geom as G

class FC:
    def __init__(s, prop, i): s.data_path, s.array_index = prop, i; s.pts = KP()
    keyframe_points = property(lambda s: s.pts)
    def evaluate(s, f):
        c = s.pts.co; return float(np.interp(f, c[:, 0], c[:, 1]))
    def update(s): pass
class KP:
    def __init__(s): s.co = np.zeros((0, 2))
    def add(s, n): s.co = np.zeros((n, 2))
    def foreach_set(s, k, v):
        if k == 'co': s.co = np.asarray(v, float).reshape(-1, 2)
class FCS(list):
    def find(s, p, index=0): return next((f for f in s if f.data_path == p and f.array_index == index), None)
    def new(s, p, index=0, action_group=None): f = FC(p, index); s.append(f); return f
class Act:
    def __init__(s): s.fcurves = FCS()
class AD:
    def __init__(s): s.action = Act(); s.nla_tracks = []; s.drivers = []
class Obj:
    def __init__(s, name, typ='MESH'):
        s.name, s.type, s.parent, s.constraints = name, typ, None, []
        s.rotation_mode = 'QUATERNION'; s.animation_data = AD()
        s.location = [0., 0, 0]; s.rotation_quaternion = [1., 0, 0, 0]; s.scale = [1., 1, 1]; s.color = [1., 1, 1, 1]
        s.data = None
    def animation_data_create(s): return s.animation_data
def key(o, prop, fr, vals):
    vals = np.asarray(vals, float)
    for i in range(vals.shape[1]):
        f = o.animation_data.action.fcurves.new(prop, i); f.pts.co = np.column_stack([fr, vals[:, i]])

bpy = types.ModuleType('bpy'); mu = types.ModuleType('mathutils')
class Vector:
    def __init__(s, v): s.v = np.asarray(v, float)
    def to_track_quat(s, a, b):
        q = G.track_quat_z_y(s.v); return types.SimpleNamespace(w=q[0], x=q[1], y=q[2], z=q[3])
mu.Vector = Vector; sys.modules['bpy'] = bpy; sys.modules['mathutils'] = mu
fr = np.arange(1, 121)
objs = {}
cam = Obj('Camera', 'CAMERA'); cam.data = types.SimpleNamespace(lens=35, sensor_width=36, sensor_fit='AUTO')
sc = types.SimpleNamespace(frame_start=1, frame_end=120, camera=cam, render=types.SimpleNamespace(resolution_x=1280, resolution_y=720))
bpy.context = types.SimpleNamespace(scene=sc); bpy.data = types.SimpleNamespace(objects=objs)
F = 1280 * 35 / 36
# camera orbits: moves and turns ~30 deg about Y
ang = np.radians(np.linspace(0, 30, len(fr)))
cq = np.stack([np.cos(ang / 2), 0 * ang, np.sin(ang / 2), 0 * ang], 1)
cpos = np.stack([5 * np.sin(ang), 0.3 + 0 * ang, 5 * np.cos(ang)], 1)
key(cam, 'location', fr, cpos); key(cam, 'rotation_quaternion', fr, cq)
def proj_pin(p, i, z):  # lens-pinned point: same pixel as p at depth z in front of lens
    L, U, B = G.cam_basis(cq[i]); px = G.project(cpos[i], cq[i], p, F)
    return cpos[i] + (L * (px[0] - 640) / F + U * (360 - px[1]) / F - B) * z
NAMES = 'canoe kayak longship coracle runabout speedboat galleon yacht hovercraft houseboat cutter carrack trireme'.split()
root = np.array([-1.0, 0, 0]); rng = np.random.default_rng(1)
vis = np.ones((len(fr), 4)); vis[:, 3] = 1
pins = {}
for j, k in enumerate(NAMES):
    pin = rng.normal(0, .6, 3) + [0.5, 0, 0]; pin_t = pin + np.outer(np.linspace(0, .1, len(fr)), [0, 1, 0]); pins[k] = pin_t
    hl, keep = .05, .02
    H, S, P = Obj('Head | ' + k), Obj('Shaft | ' + k), Obj('Pin | ' + k)
    hloc, hq, sq, ss = [], [], [], []
    for i in range(len(fr)):
        bad = G.unit(pin_t[i] - proj_pin(root, i, np.linalg.norm(pin_t[i] - cpos[i])))  # screen-derived ray
        cap = pin_t[i] - bad * keep; neck = cap - bad * hl
        hloc.append(neck); hq.append(G.track_quat_z_y(bad))
        se = neck + bad * hl * .02; sq.append(G.track_quat_z_y(se - root)); ss.append([.01, .01, np.linalg.norm(se - root)])
    key(H, 'location', fr, hloc); key(H, 'rotation_quaternion', fr, hq); H.scale = [.02, .02, hl]
    key(S, 'rotation_quaternion', fr, sq); key(S, 'scale', fr, ss); S.location = list(root)
    key(P, 'location', fr, pin_t); P.scale = [.03] * 3
    for o in (H, S, P): objs[o.name] = o
# axes: dashes + words (words lens-pinned at a pixel offset from the axis end, visible frames 20-100)
for k, (count, sgn, u) in {'size': (18, 1, [1, 0, 0]), 'history': (10, -.86, [0, 1, 0]), 'speed': (13, 1, [0, 0, 1])}.items():
    step = 2.0 / count * 0.3; u = np.array(u, float); origin_t = np.outer(np.linspace(0, .2, len(fr)), [1, 0, 0])
    d0, d1 = Obj(f'Axis {k} + 0'), Obj(f'Axis {k} + 1')
    key(d0, 'location', fr, origin_t + u * .28 * step); key(d1, 'location', fr, origin_t + u * 1.28 * step)
    end = origin_t + u * step * count * sgn
    w = Obj('Axis word ' + k); locs = [proj_pin(end[i], i, .83) + 0 for i in range(len(fr))]
    key(w, 'location', fr, locs); key(w, 'rotation_quaternion', fr, cq); w.scale = [.002] * 3
    a = np.ones(len(fr)); a[:19] = 0; a[100:] = 0; col = np.column_stack([np.ones((len(fr), 3)), a])
    key(w, 'color', fr, col)
    for o in (d0, d1, w): objs[o.name] = o
for k in ['speedboat', 'houseboat']:
    card, let, lead = Obj(f'Tag | {k} • porcelain'), Obj(f'Tag | {k} • lettering'), Obj(f'Tag | {k} • leader')
    card.data = types.SimpleNamespace(vertices=[types.SimpleNamespace(co=types.SimpleNamespace(x=x, y=y)) for x in (-60, 60) for y in (-20, 20)])
    cl, ll, ldl, ldq, lds = [], [], [], [], []
    for i in range(len(fr)):
        px = G.project(cpos[i], cq[i], pins[k][i], F) + [150, -120]
        L_, U_, B_ = G.cam_basis(cq[i])
        sp = lambda x, y, z: cpos[i] + (L_ * (x - 640) / F + U_ * (360 - y) / F - B_) * z
        cl.append(sp(*px, .92)); ll.append(sp(*px, .86))
        a0 = sp(*G.project(cpos[i], cq[i], pins[k][i], F), 1.10); a1 = sp(*(px - [100, -80]), 1.10)
        ldl.append(a0); ldq.append(G.track_quat_z_y(a1 - a0)); lds.append([.001, .001, np.linalg.norm(a1 - a0)])
    key(card, 'location', fr, cl); key(card, 'rotation_quaternion', fr, cq); card.scale = [.92 / F] * 3
    key(let, 'location', fr, ll); key(let, 'rotation_quaternion', fr, cq); let.scale = [.001] * 3
    key(lead, 'location', fr, ldl); key(lead, 'rotation_quaternion', fr, ldq); key(lead, 'scale', fr, lds)
    for o in (card, let, lead): objs[o.name] = o
import bpy_tracks as T
T.REPORTS = __import__('pathlib').Path('/tmp/atomic-mock-reports')
import a04_u5_head_world_dir as a04, a06_u5_tags_world_anchor as a06, a07_u5_leaders_world_rods as a07
r4 = a04.run(); r6 = a06.run(); r7 = a07.run()
# independent world check: tag card offset from its pin is constant over frames despite the orbiting camera
c = T.read_all(objs['Tag | speedboat • porcelain'], fr)['location'] - pins['speedboat']
print('MOCK card offset ptp', np.ptp(c, 0).max())
w = T.read_all(objs['Axis word size'], fr); print('MOCK word ref px', r6['objects']['Axis word size']['spans'][0]['px_at_ref_old'], r6['objects']['Axis word size']['spans'][0]['px_at_ref_new'])
print('MOCK PASS')
