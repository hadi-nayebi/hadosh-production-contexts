"""U1-SET-EXPOSE proof in Blender (admitted session only, no save):

  blender -b --factory-startup -t 1 --python-exit-code 1 -P unit1-build/check_set_expose_render.py -- BEFORE.blend AFTER.blend

For each library: empty scene, LINK 'Workshop set' (the way every other unit uses the set), check camera
(same wide framing as kit/check_set.py), then
  BEFORE links the old sub-collections except '04 • English dictionary' (removed on purpose), AFTER links 'Workshop set'.
  a) every evaluated instance in the depsgraph (Blender API Depsgraph.object_instances): object name, world
     matrix, material names. BEFORE and AFTER must be the same multiset (the sign/tray now come through a
     collection instance, but must land on exactly the same matrices).
  b) one render each with the kit preset; AFTER must equal BEFORE (kit look_match limits; max diff reported).
  c) positive control: AFTER with the exposed view-layer props set to non-rest values must change the CRT
     pixels, proving the Attribute(View Layer) path is live; and the Workshop environment collection exists
     and holds no sign/tray/dictionary object.
Writes unit1-build/proof/set-expose-render.json and PNGs in unit1-build/proof/set-expose/.
"""
import bpy, sys, os, json
from mathutils import Vector
ROOT = os.path.expanduser('~/workspace/projects/section-zero-blender')
sys.path.insert(0, os.path.join(ROOT, 'kit'))
import render_preset

argv = sys.argv[sys.argv.index('--') + 1:]
BEFORE, AFTER = [os.path.abspath(a) for a in argv[:2]]
OUTD = os.path.join(ROOT, 'unit1-build', 'proof', 'set-expose'); os.makedirs(OUTD, exist_ok=True)
look = json.load(open(os.path.join(ROOT, 'unit1-build', 'spec', 'look.json')))
rep = dict(before=BEFORE, after=AFTER); ok = True


def chk(name, cond, detail=''):
    global ok
    ok &= bool(cond)
    rep.setdefault('checks', []).append([name, bool(cond), str(detail)])
    print(('PASS ' if cond else 'FAIL ') + name, detail, flush=True)


def scene_with(lib, colls=('Workshop set',)):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    sc.world = bpy.data.worlds.new('Atelier'); sc.world.color = (0, 0, 0)
    with bpy.data.libraries.load(lib, link=True) as (src, dst):
        dst.collections = list(colls)
    for c in dst.collections:
        sc.collection.children.link(c)
    cam = bpy.data.objects['Camera | Wide → Tray']
    cam.location = (0, -11, 8.3)
    cam.rotation_euler = (Vector((0, 0, 1.2)) - cam.location).to_track_quat('-Z', 'Y').to_euler()
    sc.camera = cam
    render_preset.apply(sc, threads=1)
    bpy.context.view_layer.update()
    return sc


def instances():
    dg = bpy.context.evaluated_depsgraph_get(); out = []
    for inst in dg.object_instances:
        ob = inst.object
        if ob.type not in ('MESH', 'CURVE', 'FONT', 'SURFACE', 'LIGHT'):
            continue
        out.append('%s|%s|%s' % (ob.name.split('.')[0] if ob.name.startswith('Set rest') else ob.name,
                                 ','.join('%.5f' % v for r in inst.matrix_world for v in r),
                                 ','.join(s.material.name if s.material else '-' for s in ob.material_slots)))
    return sorted(out)


def render(sc, name):
    p = os.path.join(OUTD, name); sc.render.filepath = p
    bpy.ops.render.render(write_still=True); return p


# BEFORE = the old set without its dictionary collection (04 leaves the set on purpose: own library)
OLDC = ['00  •  Camera & light', '01  •  Atelier', '02  •  Cherry workbench', '03  •  Brush jar',
        '05  •  Terminal & keyboard', '06  •  B007   /   The idea', '10  •  B008   /   Ceramic tray']
sc = scene_with(BEFORE, OLDC); ib = instances(); pb = render(sc, 'before.png')
sc = scene_with(AFTER); ia = instances(); pa = render(sc, 'after.png')
diff = sorted(set(ib) ^ set(ia))
chk('same evaluated instances (object, world matrix, materials)', ib == ia,
    '%d before, %d after, %d differ; first %s' % (len(ib), len(ia), len(diff), diff[:4]))
res = render_preset.look_match(pa, pb)
import numpy as np
def _rgb(path):  # Blender's own image loader (no PIL in Blender's Python), 0-255 ints like PIL
    im = bpy.data.images.load(path); w, h = im.size
    px = np.empty(w * h * 4, dtype=np.float32); im.pixels.foreach_get(px)
    bpy.data.images.remove(im)
    return np.rint(px.reshape(h, w, 4)[::-1, :, :3] * 255).astype(int)
a = _rgb(pa); b = _rgb(pb)
mx = int(np.abs(a - b).max())
chk('AFTER renders like BEFORE (kit look_match)', res['ok'],
    'mean %.3f p99 %.0f big %.4f%% max %d' % (res['mean'], res['p99'], res['big_pct'], mx))
rep['render'] = dict(res, max_abs=mx)

# positive control: set exposed props to Unit 1 peak values, CRT must change
vl = bpy.context.view_layer; n = 0
for p in look['params']:
    if p['owner'].startswith('CRT |'):
        vl[p['prop']] = 1.0 if 'Glow' in p['prop'] else 0.23; n += 1
vl.update()
pc = render(sc, 'after-props-on.png')
c = _rgb(pc)
changed = float((np.abs(c - a).max(axis=2) > 24).mean() * 100)
chk('exposed view-layer props are live (CRT changes when set)', n == 11 and changed > 0.05,
    '%d props set, %.3f%% pixels changed' % (n, changed))
rep['positive_control_pct'] = changed

# Unit 1 view: the environment collection carries no mover / dictionary objects
bpy.ops.wm.read_factory_settings(use_empty=True)
with bpy.data.libraries.load(AFTER, link=True) as (src, dst):
    print('AFTER collections:', sorted(src.collections))
    chk('dictionary collection no longer in the set', not any('English dictionary' in c for c in src.collections))
    dst.collections = ['Workshop environment', 'Back bench sign', 'Ceramic tray']
env, sign, tray = dst.collections
names = {o.name for o in env.all_objects}
sets = json.load(open(os.path.join(ROOT, 'unit1-build', 'spec', 'sets.json')))
G = sets['groups']
movers = set(sum((v['members'] for v in G['rigid_movers'].values()), [])) | set(G['rigged_assets']['dictionary']['members'])
bad = sorted(names & movers)
chk('Workshop environment has no sign / tray / dictionary objects', not bad, bad[:5])
exp = {'sign': (0.0, 4.22, 0.552), 'tray': (0.1, -0.58, 0.001)}
got = {'sign': tuple(sign.instance_offset), 'tray': tuple(tray.instance_offset)}
chk('mover collections: instance offset = root rest location',
    all(max(abs(x - y) for x, y in zip(got[k], exp[k])) < 1e-5 for k in exp), got)
chk('mover collections hold exactly their members',
    sorted(o.name for o in sign.objects) == sorted(G['rigid_movers']['bench_sign']['members']) and
    sorted(o.name for o in tray.objects) == sorted(G['rigid_movers']['tray']['members']))
rep['env_objects'] = len(names)
json.dump(rep, open(os.path.join(ROOT, 'unit1-build', 'proof', 'set-expose-render.json'), 'w'), indent=1)
print('SET EXPOSE RENDER', 'PASS' if ok else 'FAIL')
sys.exit(0 if ok else 1)
