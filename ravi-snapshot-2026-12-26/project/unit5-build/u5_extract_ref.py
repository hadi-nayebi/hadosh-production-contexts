"""U5-C1-DRAFT reference extract (Blender, never touches the source).
Opening v7-land whole is OOM-killed on this VM (rc 137 twice, 14:07-14:08 EST Dec 26: 1.5 GB file, >4 GB RSS).
So: factory-empty file, append ONLY the 754 build objects (unit5-build/build-objects.json = objs.json census
minus the replace:* families of work/u5-gen-inputs/inventory.py lines 16-17) and their dependencies (meshes,
materials, actions, drivers, constraint targets come with them), link them to one scene with the source frame
range / fps / camera, and save as unit5-build/ref/u5-v7-build-ref.blend. The dump then reads that file.
Run: blender -b --factory-startup -t 2 --python-exit-code 1 -P unit5-build/u5_extract_ref.py
"""
import bpy, json, os, hashlib
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(ROOT, 'unit5-ravi-v2/project/Direction-05-Ravi-v7-land.blend')
OUT = os.path.join(ROOT, 'unit5-build/ref/u5-v7-build-ref.blend')
keep = json.load(open(os.path.join(ROOT, 'unit5-build/build-objects.json')))
bpy.ops.wm.read_factory_settings(use_empty=True)
with bpy.data.libraries.load(SRC, link=False) as (src, dst):
    miss = sorted(set(keep) - set(src.objects))
    assert not miss, ('missing', miss[:10])
    dst.objects = list(keep)
    dst.worlds = list(src.worlds)
sc = bpy.context.scene
got = [o for o in dst.objects if o is not None]
assert len(got) == 754, len(got)
extra = [o for o in bpy.data.objects if o.name not in set(keep)]
print('U5EXTRACT objects', len(bpy.data.objects), 'extra deps', [o.name for o in extra][:20], len(extra))
for o in bpy.data.objects:
    if not o.users_collection:
        sc.collection.objects.link(o)
sc.frame_start, sc.frame_end = 1, 3236
sc.render.fps = 30; sc.render.resolution_x, sc.render.resolution_y = 1280, 720
cams = [o for o in bpy.data.objects if o.type == 'CAMERA']
assert len(cams) == 1, [c.name for c in cams]
sc.camera = cams[0]
if dst.worlds: sc.world = dst.worlds[0]
os.makedirs(os.path.dirname(OUT), exist_ok=True)
bpy.ops.wm.save_as_mainfile(filepath=OUT, compress=False)
print('U5EXTRACT SAVED', OUT, 'camera', cams[0].name, 'worlds', [w.name for w in dst.worlds])
