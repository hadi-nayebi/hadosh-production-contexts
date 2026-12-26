# Re-expose the Unit 3 (B033) / Unit 4 (B040) photograph after the map changed (C1 / C1b).
# Same method as unit5-ravi-v2/photos/expose3.py / expose4.py and opening/exposure.py:
# the photo is the last clear frame before the shutter (viewfinder last full frame - 4),
# fast renderer over the workshop backdrop cache. Image swap only: never touches the print transform.
# Env: UNIT=3|4, CACHE=<dir with u3/cam1385.png, u4/cam0097.png>, DEST=<png>, OUTBLEND=<new .blend>, TAG=<image name tag>
import sys, os, bpy, hashlib
from pathlib import Path
u = int(os.environ['UNIT']); assert u in (3, 4)
OP = Path('/home/hatch/workspace/projects/section-zero-blender') / ('unit3-ravi-v3' if u == 3 else 'unit4-ravi-v2') / 'work/project/opening'
sys.path.insert(0, str(OP))
import fast, focus
s = bpy.context.scene
assert s['unit'] == u, ('scene unit', s['unit'])
out = os.path.abspath(os.environ['OUTBLEND'])
assert out != os.path.abspath(bpy.data.filepath) and not os.path.exists(out), 'refuse to overwrite'
assert '/deliver/' not in out and 'v4c.blend' not in out and 'Picture-03-Ravi-v5.blend' not in out
cue = 'B033' if u == 3 else 'B040'
vf = bpy.data.objects[cue]
keys = [k.co for fc in vf.animation_data.action.fcurves if fc.data_path == 'scale' and fc.array_index == 0 for k in fc.keyframe_points]
peak = int(max(k[0] for k in keys if k[1] > 0.5)); frame = peak - 4
cache = Path(os.environ['CACHE']) / f'u{u}'
dest = Path(os.environ['DEST']); dest.parent.mkdir(parents=True, exist_ok=True)
s.frame_set(frame)
actors = [ob for ob in s.objects if ob.get('lesson') == u and not ob.get('background') and not ob.get('photo_surface')]
plate = focus.plate(cache / 'cam0097.png') if u == 4 else cache / 'cam1385.png'
r = fast.Renderer(s, actors, plate); r.render(str(dest)); r.close()
image = bpy.data.images.load(str(dest), check_existing=False); image.pack()
mat = bpy.data.materials[cue + ' | Photograph']
node = mat.node_tree.nodes['Exposure']; old = node.image
oldsha = hashlib.sha256(old.packed_file.data).hexdigest() if old.packed_file else None
tag = os.environ.get('TAG', 'v5')
image.name = f'{cue} | Full exposure {tag}'; image.filepath = f'//photos/{cue}-exposure-{tag}.png'
assert image.packed_file.data == dest.read_bytes()
node.image = image
if not old.users: bpy.data.images.remove(old)
mat['capture_frame'] = frame
mat['capture_sha256'] = hashlib.sha256(image.packed_file.data).hexdigest()
print('EXPOSED', u, 'peak', peak, 'frame', frame, 'old', oldsha, 'new', mat['capture_sha256'], 'actors', len(actors))
bpy.context.preferences.filepaths.save_version = 0
bpy.ops.wm.save_as_mainfile(filepath=out, compress=True, copy=True)
print('SAVED', out)
