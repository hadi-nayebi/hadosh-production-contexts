"""Mock bpy run of arrow_world_baked.main() (U5 path): two baked arrows + a moving camera, keyed
the old pixel-constant way. Checks the script's own asserts pass, it 'saves', and written keys
hold constant sizes with the tip fixed. Reuses the fcurve mock from test_mock_a04_a06_a07."""
import sys, os, types, json, numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
src = open(os.path.join(HERE, 'test_mock_a04_a06_a07.py')).read()
head = src.split("fr = np.arange(1, 121)")[0]          # FC/KP/FCS/Act/AD/Obj/key + bpy/mathutils stubs
g = {'__file__': os.path.join(HERE, 'x.py')}; exec(head, g)
bpy = sys.modules['bpy']; Obj, key = g['Obj'], g['key']
import arrow_world_core as C
n = 150; fr = np.arange(1, n + 1); F = 1280 * 35 / 36
ang = np.radians(np.linspace(0, 45, n))
cpos = np.stack([4 * np.sin(ang), 0.4 + 0 * ang, 4 * np.cos(ang)], 1)
cq = np.stack([np.cos(ang / 2), 0 * ang, np.sin(ang / 2), 0 * ang], 1)
cam = Obj('Camera', 'CAMERA'); cam.data = types.SimpleNamespace(lens=35, sensor_width=36, sensor_fit='AUTO')
key(cam, 'location', fr, cpos); key(cam, 'rotation_quaternion', fr, cq)
saved = {}
sc = {'frame_start': 1, 'frame_end': n}
class Scene(dict):
    frame_start = 1; frame_end = n; camera = cam
    render = types.SimpleNamespace(resolution_x=1280, resolution_y=720)
scene = Scene()
objs = {}
class Objs(dict):
    def get(s, k, d=None): return dict.get(s, k, d)
    def __iter__(s): return iter(list(s.values()))
objs = Objs()
bpy.context = types.SimpleNamespace(scene=scene)
bpy.data = types.SimpleNamespace(objects=objs, filepath='/tmp/in.blend')
bpy.ops = types.SimpleNamespace(wm=types.SimpleNamespace(save_as_mainfile=lambda **k: saved.update(k)))
class MObj(Obj):
    def __init__(s, *a, **k): super().__init__(*a, **k); s._p = {}
    def get(s, k, d=None): return s._p.get(k, d)
    def __setitem__(s, k, v): s._p[k] = v
def tq(d):
    d = C.unit(d); z = np.array([0, 0, 1.0]); a = np.cross(z, d); s = np.linalg.norm(a); c = z @ d
    a /= s; h = np.arctan2(s, c) / 2; return np.r_[np.cos(h), a * np.sin(h)]
for nm, root, tip in (('a', [-1, 0, 0], [0.6, 0.2, 0.1]), ('b', [-1, -0.5, 0], [0.3, -0.6, 0.2])):
    root = np.array(root, float); tip = np.array(tip, float); d = C.unit(tip - root)
    dep = C.depth(cpos, cq, np.tile(tip, (n, 1))); r = 6 * dep / F; ln = 5 * r
    h = MObj('Head | ' + nm); s = MObj('Shaft | ' + nm); objs[h.name] = h; objs[s.name] = s
    key(h, 'location', fr, tip - d * ln[:, None]); key(h, 'rotation_quaternion', fr, np.tile(tq(d), (n, 1)))
    key(h, 'scale', fr, np.stack([r, r, ln], 1)); a = np.clip((fr - 2) / 8, 0, 1)
    key(h, 'color', fr, np.stack([a * 0 + 1, a * 0 + 1, a * 0 + 1, a], 1))
    rs = 1.2 * C.depth(cpos, cq, np.tile(root, (n, 1))) / F
    key(s, 'location', fr, np.tile(root, (n, 1))); key(s, 'rotation_quaternion', fr, np.tile(tq(d), (n, 1)))
    key(s, 'scale', fr, np.stack([rs, rs, np.full(n, np.linalg.norm(tip - root))], 1))
    key(s, 'color', fr, np.stack([a * 0 + 1, a * 0 + 1, a * 0 + 1, a], 1))
objs['Camera'] = cam
os.environ['A_SAVE'] = '/tmp/mock-out-a05.blend'
sys.argv = ['blender', '--', '--unit', 'u5']
import arrow_world_baked
arrow_world_baked.main()
rep = json.load(open(os.path.join(HERE, 'reports', 'A05.json')))
print('saved', saved.get('filepath'), 'PASS', rep['PASS'], 'changed', rep['changed_frames'])
for k, v in rep['arrows'].items(): print(k, 'R %.4f Lh %.4f Rs %.4f k %.3f' % (v['R'], v['Lh'], v['Rs'], v['k']), v['flags']['min_head_px'], v['flags']['max_base_px'])
assert saved.get('filepath') == '/tmp/mock-out-a05.blend' and rep['PASS']
os.remove(os.path.join(HERE, 'reports', 'A05.json'))
print('MOCK BPY PASS')
