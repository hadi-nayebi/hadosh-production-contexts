"""U6-DUMP reference extract (Blender, never touches the source).

Unit 5 pattern (unit5-build/u5_extract_ref.py): factory-empty file, append ONLY
the build objects (unit6-build/ref/build-objects.json, derived by
derive_build_objects.py from the reviewed inventory: 500 drawn scene items +
camera; the 10766 Origin grid pieces are replaced in GEN by one kit grid
asset, MF1/MF2, so they are not extracted) and their dependencies, link them
into recreated collections with the source names, set the source frame range /
fps / resolution / camera / view transform, save as
unit6-build/ref/u6-v5g-build-ref.blend. The dump then reads that file.

Named limits of the extract (recorded in work/u6-dump/README.md): collection
hide_render / view-layer exclude flags are not carried (scene-keys.json did
not record them; recreated collections are visible, one view layer);
scene look beyond view_transform (exposure/gamma/look) and other render
settings are factory defaults; timeline markers are not carried.
Run: blender -b --factory-startup -t 2 --python-exit-code 1 -P unit6-build/u6_extract_ref.py
"""
import bpy, json, os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(ROOT, 'unit6-ravi-v2/v5-prep/Direction-06-Ravi-v5g-baked.blend')
OUT = os.path.join(ROOT, 'unit6-build/ref/u6-v5g-build-ref.blend')
doc = json.load(open(os.path.join(ROOT, 'unit6-build/ref/build-objects.json')))
keep = doc['keep']
assert len(keep) == 501 and len(set(keep)) == 501, len(keep)

bpy.ops.wm.read_factory_settings(use_empty=True)
with bpy.data.libraries.load(SRC, link=False) as (src, dst):
    miss = sorted(set(keep) - set(src.objects))
    assert not miss, ('missing in source', miss[:10])
    dst.objects = list(keep)
    dst.worlds = list(src.worlds)
sc = bpy.context.scene
got = [o for o in dst.objects if o is not None]
assert len(got) == 501, len(got)
extra = [o for o in bpy.data.objects if o.name not in set(keep)]
print('U6EXTRACT objects', len(bpy.data.objects), 'extra deps', [o.name for o in extra][:20], len(extra))
assert not extra, ('dependency objects outside keep list', [o.name for o in extra][:20])

by_name = {o.name: o for o in bpy.data.objects}
for coll_name, members in sorted(doc['collections'].items()):
    coll = bpy.data.collections.new(coll_name)
    sc.collection.children.link(coll)
    for nm in members:
        coll.objects.link(by_name[nm])
cam_coll = bpy.data.collections.new(doc['camera_collection'])
sc.collection.children.link(cam_coll)
cam_coll.objects.link(by_name[doc['camera']])
unlinked = [o.name for o in bpy.data.objects if not o.users_collection]
assert not unlinked, unlinked[:10]

sc.frame_start, sc.frame_end = doc['frames']
sc.render.fps = 30
sc.render.resolution_x, sc.render.resolution_y = 1280, 720
sc.render.resolution_percentage = 100
sc.render.engine = 'CYCLES'
sc.view_settings.view_transform = 'Standard'
cams = [o for o in bpy.data.objects if o.type == 'CAMERA']
assert len(cams) == 1 and cams[0].name == doc['camera'], [c.name for c in cams]
sc.camera = cams[0]
if dst.worlds:
    sc.world = dst.worlds[0]
os.makedirs(os.path.dirname(OUT), exist_ok=True)
bpy.ops.wm.save_as_mainfile(filepath=OUT, compress=False)
print('U6EXTRACT SAVED', OUT, 'camera', cams[0].name,
      'worlds', [w.name for w in dst.worlds],
      'collections', len(bpy.data.collections),
      'actions', len(bpy.data.actions), 'materials', len(bpy.data.materials))
