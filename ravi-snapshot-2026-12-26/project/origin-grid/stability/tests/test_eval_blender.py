"""GATE-EVAL Blender test (factory scene, no unit scene opened, nothing saved, nothing rendered).
Run: blender -b --factory-startup -t 1 --python tests/test_eval_blender.py
Proves the gate reader returns EVALUATED world state (constraints, drivers, parents, modifiers) per frame,
and that the old stored-key ('fcurve') reader gets the constrained/driven cases wrong."""
import sys, os, math
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.dirname(HERE))
import bpy, mathutils
import motion_audit as ma

for o in list(bpy.data.objects):
    bpy.data.objects.remove(o, do_unlink=True)
sc = bpy.context.scene; sc.frame_start, sc.frame_end = 1, 10
col = sc.collection
def empty(name):
    o = bpy.data.objects.new(name, None); col.objects.link(o); return o
def mesh(name, verts):
    me = bpy.data.meshes.new(name); me.from_pydata(verts, [(i, i + 1) for i in range(len(verts) - 1)], [])
    o = bpy.data.objects.new(name, me); col.objects.link(o); return o
def key_loc(o, f, v):
    o.location = v; o.keyframe_insert('location', frame=f)
    for fc in o.animation_data.action.fcurves:
        for k in fc.keyframe_points: k.interpolation = 'LINEAR'

cd = bpy.data.cameras.new('Cam'); cam = bpy.data.objects.new('Cam', cd); col.objects.link(cam); sc.camera = cam
cam.location = (0, -10, 0); cam.rotation_euler = (math.pi / 2, 0, 0)

# 1. Hub moves; shaft PARENTED to it (tail at hub by construction), head parented to shaft
hub = empty('Hub | test'); key_loc(hub, 1, (0, 0, 0)); key_loc(hub, 10, (2, 0, 1))
sh = mesh('Shaft | a', [(0, 0, 0), (0.5, 0, 0), (1, 0, 0)]); sh.parent = hub
hd = empty('Head | a'); hd.parent = sh; hd.location = (1, 0, 0)
# 2. constraint-placed card: Copy Location of a moving target; no keys of its own
tgt = empty('Target'); key_loc(tgt, 1, (-1, 0, 0)); key_loc(tgt, 10, (-1, 0, 1.5))
card = mesh('Card | c', [(-.1, 0, -.1), (.1, 0, .1)]); c = card.constraints.new('COPY_LOCATION'); c.target = tgt
# 3. driver-scaled object: scale.x = Hub.location.x + 1
drv = mesh('Driven', [(0, 0, 0), (1, 0, 0)])
fcd = drv.driver_add('scale', 0); d = fcd.driver; d.type = 'SUM'
v = d.variables.new(); v.name = 'x'; v.type = 'TRANSFORMS'
v.targets[0].id = hub; v.targets[0].transform_type = 'LOC_X'; v.targets[0].transform_space = 'WORLD_SPACE'
fcd.modifiers and [fcd.modifiers.remove(m) for m in list(fcd.modifiers)]
drv2 = drv.driver_add('scale', 1).driver; drv2.type = 'SUM'
# (scale y left at driver sum of no variables = 0 would collapse; remove it)
drv.driver_remove('scale', 1); drv.scale[1] = 1
# offset: SUM gives Hub.x; generator modifier adds +1
g = fcd.modifiers.new('GENERATOR'); g.coefficients = (1.0, 1.0)
# 4. modifier-shifted shaft: base mesh tail at 0, Displace-free: use an Array-like shift via a Simple Deform? use Weld-free: 'Shaft | m' with an ARRAY modifier relative offset doubles length
shm = mesh('Shaft | m', [(0, 0, 2), (1, 0, 2)]); hm = empty('Head | m'); hm.location = (0, 0, 2)
arr = shm.modifiers.new('arr', 'ARRAY'); arr.use_relative_offset = True; arr.relative_offset_displace = (1, 0, 0); arr.count = 2
# evaluated shaft spans x 0..2 (2 copies); farthest vertex from head tip (0,0,2) = (2,0,2); base mesh says (1,0,2)

fails = []
def close(a, b, tol=1e-5):
    return (mathutils.Vector(a) - mathutils.Vector(b)).length <= tol
R = ma.EvalReader(sc)
for f in (1, 4, 10):
    R.set(f)
    t = (f - 1) / 9
    hubp = mathutils.Vector((2 * t, 0, t))
    if not close(R.matrix(sh).translation, hubp): fails.append('parented shaft f%d %s vs %s' % (f, R.matrix(sh).translation, hubp))
    if not close(R.matrix(card).translation, (-1, 0, 1.5 * t)): fails.append('constraint card f%d %s' % (f, R.matrix(card).translation))
    if abs(R.matrix(drv).to_scale().x - (2 * t + 1)) > 1e-5: fails.append('driver scale f%d %.4f vs %.4f' % (f, R.matrix(drv).to_scale().x, 2 * t + 1))
    vs = R.mesh_verts(shm)
    if not vs or max(v.x for v in vs) < 2 - 1e-6: fails.append('modifier verts f%d %s' % (f, vs))
    if R.mesh_verts(sh) is not None: fails.append('plain mesh should use base verts')
    bb = R.bbox(shm)
    if max(c.x for c in bb) < 2 - 1e-6: fails.append('evaluated bbox ignores modifier')
print('INFO EvalReader direct checks:', 'PASS' if not fails else fails)

# end to end through frame_dump with a test spec: shaft tails, card rect source
ma.FRAME_SPECS['_ge_test'] = dict(grids=[], shaft=r'^Shaft \| (?P<k>[am])$', head='Head | {k}', windows=[], waivers={},
                                  covers=[dict(pat=r'^Card \| (?P<k>c)$')], points=[])
D = ma.frame_dump('_ge_test', (1, 10), 1, 'depsgraph')
for f in (1, 4, 10):
    t = (f - 1) / 9
    a = D['arrows']['a'][f]
    if not a or not close(a['tail'], (2 * t, 0, t)): fails.append('frame_dump parented tail f%d %s' % (f, a))
    m = D['arrows']['m'][f]
    if not m or not close(m['tail'], (2, 0, 2)): fails.append('frame_dump modifier tail f%d %s (base mesh would give x=1)' % (f, m))
if D.get('eval_mode') != 'depsgraph': fails.append('eval_mode %s' % D.get('eval_mode'))
# card rect must move with the constraint target: rect centre y (screen) changes f1 -> f10
r1, r10 = D['covers']['Card | c']['r'][1], D['covers']['Card | c']['r'][10]
if not (r1 and r10) or abs((r1[1] + r1[3]) / 2 - (r10[1] + r10[3]) / 2) < 50: fails.append('card rect did not follow constraint %s %s' % (r1, r10))

# control: the old stored-key reader is wrong on the constrained card (shows the original never-moving card)
Dk = ma.frame_dump('_ge_test', (1, 10), 1, 'fcurve')
k1, k10 = Dk['covers']['Card | c']['r'][1], Dk['covers']['Card | c']['r'][10]
old_wrong = bool(k1 and k10 and abs((k1[1] + k1[3]) / 2 - (k10[1] + k10[3]) / 2) < 1)
print('INFO control: fcurve reader card rect f1 %s f10 %s -> %s' % (k1, k10, 'WRONG (static) as expected' if old_wrong else 'unexpected'))
if not old_wrong: fails.append('control: fcurve reader expected to miss the constraint')

# not-in-depsgraph object is reported, not silently read
hv = mesh('Shaft | z', [(0, 0, 0), (1, 0, 0)]); hz = empty('Head | z'); hz.parent = hv; hz.location = (1, 0, 0)
hv.hide_viewport = True
R.set(5); R.matrix(hv)
print('INFO hide_viewport object not_evaluated:', sorted(R.not_evaluated))

print('GATE-EVAL BLENDER TEST', 'PASS' if not fails else 'FAIL', fails)
sys.exit(0 if not fails else 1)
