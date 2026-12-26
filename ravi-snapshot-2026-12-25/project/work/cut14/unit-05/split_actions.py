"""Split the silent Direction-05.blend into a scene and two relative action libraries.

blender --factory-startup -b -t 2 -Y SOURCE.blend --python-exit-code 1 -P split_actions.py -- NEW_FOLDER

Keep the resulting actions/ directory beside Direction-05.blend.
"""
import bpy
import sys
from pathlib import Path

out = Path(sys.argv[sys.argv.index('--')+1]).resolve()
assert not bpy.data.sounds and not bpy.data.libraries and not bpy.data.movieclips
scene = bpy.context.scene
assert scene.get('unit') == 5 and scene.frame_start == 1 and scene.frame_end > 0 and scene.render.fps == 30
objects = {ob.name:ob for ob in scene.objects if ob.name.startswith('Arc | ')}
names = sorted({n.split(' | ')[1].split()[0] for n in objects})
assert len(objects)==429 and len(names)==13
(out/'actions').mkdir(parents=True, exist_ok=True)
target = out/'Direction-05.blend'
assert not target.exists()
for number, vessels in enumerate((names[:6], names[6:]),1):
    file = out/'actions'/f'Arcs-{number:02}.blend'
    assert not file.exists()
    group = {name:ob.animation_data.action for name,ob in objects.items() if name.split(' | ')[1].split()[0] in vessels}
    assert all(name==a.name and a.users==1 for name,a in group.items())
    bpy.data.libraries.write(str(file),set(group.values()),fake_user=True,compress=True)
    with bpy.data.libraries.load(str(file),link=True) as (src,dst):
        assert set(src.actions)==set(group)
        assert not src.sounds and not src.images and not src.scenes and not src.objects
        dst.actions=sorted(src.actions)
    for action in dst.actions:
        objects[action.name].animation_data.action=action
    bpy.data.batch_remove(ids=group.values())
    lib=dst.actions[0].library
    lib.filepath='x'*1023
    lib.filepath='//actions/'+file.name
    print('LIBRARY',file.name, len(dst.actions), file.stat().st_size, ', '.join(vessels), flush=True)
assert len(bpy.data.libraries)==2
assert all(ob.animation_data.action.library for ob in objects.values())
assert len(scene.objects)==len(bpy.data.actions)
bpy.context.preferences.filepaths.save_version=0
# Preserve packed fonts for editing even when they are unused in this cut.
for font in bpy.data.fonts:
    if font.packed_file and not font.users:
        font.use_fake_user=True
scene.frame_set(1)
bpy.ops.wm.save_as_mainfile(filepath=str(target),compress=True,relative_remap=False)
print('SCENE',target.name,target.stat().st_size,flush=True)
