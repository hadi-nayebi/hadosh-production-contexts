"""Check kit/workshop_set.blend the way a unit scene uses it: LINK the collection
into an empty scene, render one frame, and compare with the same set rendered from
the Unit 3 source scene (only set collections visible, sign restored, same camera).
Also asserts the environment contract: sign at rest scale, sun unchanged, no animation.
Run: blender -b --factory-startup -t 1 --python-exit-code 1 -P kit/check_set.py
Writes kit/workshop-set-link.png and kit/workshop-set-source.png.

Intended-change mask (U1-SET-LOOKMASK, 2026-12-25): SET-TRUTH-U1 gave the set Unit 1's sign
(text matrix + 'Sign | brushed lettering' colour), so the set's sign now differs from the Unit 3
source on purpose. The look match leaves out the sign's screen box, computed from the linked
sign's evaluated bound box through the check camera (+PAD px), and asserts: (a) everything
outside the box passes the normal kit limits, (b) the box is <= MASK_MAX_PCT of the frame.
Evidence of the first run: unit1-build/proof/set-lookmask.json.

U1-SET-EXPOSE (2026-12-25): the dictionary ('04 • English dictionary', 39 objects) left the set; it is its own
library kit/assets/dictionary.blend (checked by unit1-build/check_dictionary.py), so the Unit 3 source render
keeps only the set's collections and leaves the dictionary out too. Sign and tray now come through collection
instances inside 'Workshop set'; their linked objects keep the same matrix_world, so the sign box is unchanged.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy
from mathutils import Vector
import render_preset
import json
from bpy_extras.object_utils import world_to_camera_view

HERE = os.path.dirname(os.path.abspath(__file__))
SET_BLEND = os.path.join(HERE, 'workshop_set.blend')
SOURCE = os.path.join(os.path.dirname(HERE),  # project root from this file (SYS-CI-SNAPSHOT-2)
    'unit3-ravi-v2/work/project/opening/', 'Picture-03-Ravi-v2d-RETIMED.blend')
KEEP = ['00  •  Camera & light', '01  •  Atelier', '02  •  Cherry workbench',
        '03  •  Brush jar',
        '05  •  Terminal & keyboard', '06  •  B007   /   The idea',
        '10  •  B008   /   Ceramic tray']
ok = True
INTENDED_CHANGED = ['B007 | LANGUAGE MODELS']   # SET-TRUTH-U1 (sets.json truth)
PAD = 8            # px, covers anti-aliasing / filter width 1.5 and contact shading
MASK_MAX_PCT = 3.0


def chk(name, cond, detail=''):
    global ok
    ok &= bool(cond)
    print(('PASS ' if cond else 'FAIL ') + name, detail, flush=True)


def wide_camera(scene):
    cam = bpy.data.objects['Camera | Wide → Tray']
    if cam.animation_data:
        cam.animation_data_clear()
    cam.location = (0, -11, 8.3)
    cam.rotation_euler = (Vector((0, 0, 1.2)) - cam.location).to_track_quat('-Z', 'Y').to_euler()
    scene.camera = cam
    return cam


def render(scene, path):
    render_preset.apply(scene, threads=1)
    scene.render.filepath = path
    bpy.ops.render.render(write_still=True)
    return path


# ---- 1. link the set into an empty scene (the Unit 7 way)
bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
scene.world = bpy.data.worlds.new('Atelier')
scene.world.color = (0, 0, 0)
with bpy.data.libraries.load(SET_BLEND, link=True) as (src, dst):
    dst.collections = ['Workshop set']
for c in dst.collections:
    scene.collection.children.link(c)
bpy.context.view_layer.update()
sign = bpy.data.objects.get('B007 | LANGUAGE MODELS')
chk('linked set brings the LANGUAGE MODELS sign', sign is not None)
if sign:
    scale = sign.matrix_world.to_scale()
    chk('sign at rest scale (not the 0.0001 backdrop-plate scale)',
        min(scale) > 0.5, [round(v, 3) for v in scale])
sun = bpy.data.objects.get('Window wash')
chk('sun is the shared Window wash (2.87, warm, same rotation)',
    sun is not None and abs(sun.data.energy - 2.87) < 1e-6
    and abs(sun.rotation_euler.x - 0.6879456) < 1e-5
    and abs(sun.rotation_euler.z + 1.1324596) < 1e-5,
    'energy %.2f rot %s' % (sun.data.energy, [round(v, 4) for v in sun.rotation_euler]) if sun else 'missing')
animated = [o.name for o in bpy.data.objects if o.animation_data and o.animation_data.action]
chk('set is static (no animation)', not animated, animated[:5])
wide_camera(scene)  # linked camera, same wide framing the set file carries


def screen_box(scene, cam, names, pad):
    W = scene.render.resolution_x * scene.render.resolution_percentage // 100
    H = scene.render.resolution_y * scene.render.resolution_percentage // 100
    dg = bpy.context.evaluated_depsgraph_get()
    xs, ys = [], []
    for n in names:
        o = bpy.data.objects[n].evaluated_get(dg)
        for c in o.bound_box:
            v = world_to_camera_view(scene, cam, o.matrix_world @ Vector(c))
            xs.append(v.x * W); ys.append((1 - v.y) * H)
    return [int(min(xs)) - pad, int(min(ys)) - pad, int(max(xs)) + 1 + pad, int(max(ys)) + 1 + pad], W, H


render_preset.apply(scene, threads=1)
mask_box, MW, MH = screen_box(scene, scene.camera, INTENDED_CHANGED, PAD)
link_png = render(scene, os.path.join(HERE, 'workshop-set-link.png'))

# ---- 2. same set from the Unit 3 source scene, same camera
bpy.ops.wm.open_mainfile(filepath=SOURCE)
scene = bpy.context.scene
scene.frame_set(2700)
for name in ('B007 | Lamp', 'B007 | Amber spill', 'B007 | Google'):
    o = bpy.data.objects.get(name)
    if o:
        o.hide_render = True
        for child in o.children_recursive:
            child.hide_render = True
keep = set()
for name in KEEP:
    keep.update(bpy.data.collections[name].objects)
for o in bpy.data.objects:
    if o not in keep:
        o.hide_render = True
bench = bpy.data.objects['B007 | On the back bench']
bench.animation_data_clear()
bench.scale = (1, 1, 1)
bench.location = (0.0, 4.22, 0.552)
wide_camera(scene)
source_png = render(scene, os.path.join(HERE, 'workshop-set-source.png'))

# ---- 3. look match (kit thresholds) + brightness/histogram summary
full = render_preset.look_match(link_png, source_png)
print('INFO unmasked look_match mean %.2f, p99 %.0f, big %.3f%% (sign intentionally differs)'
      % (full['mean'], full['p99'], full['big_pct']), flush=True)
area = (mask_box[2] - mask_box[0]) * (mask_box[3] - mask_box[1]) * 100.0 / (MW * MH)
chk('intended-change mask is small (sign box %s, %.2f%% <= %.1f%%)' % (mask_box, area, MASK_MAX_PCT),
    area <= MASK_MAX_PCT)
res = render_preset.look_match(link_png, source_png, exclude=[mask_box])
chk('linked set renders like the Unit 3 workshop outside the sign box (look_match)', res['ok'],
    'mean %.2f levels, p99 %.0f, big %.3f%%' % (res['mean'], res['p99'], res['big_pct']))
try:
    import numpy as np
    from PIL import Image
    for label, path in (('linked', link_png), ('source', source_png)):
        a = np.asarray(Image.open(path).convert('RGB'), dtype=float)
        hist = np.histogram(a.mean(axis=2), bins=8, range=(0, 255))[0]
        print('%s mean brightness %.2f, histogram %s' % (label, a.mean(), hist.tolist()), flush=True)
except ImportError:
    print('PIL unavailable; histogram skipped', flush=True)

print('CHECK SET', 'ALL OK' if ok else 'FAILED')
sys.exit(0 if ok else 1)
