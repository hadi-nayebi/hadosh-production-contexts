"""Exercise one castle edit in memory, render before and after, then restore."""
from pathlib import Path
from tempfile import TemporaryDirectory
import bpy, hashlib, json, numpy as np, os
root=Path(__file__).resolve().parent.parent
scene=bpy.context.scene
render=scene.render
source=Path(bpy.data.filepath)
sha=hashlib.sha256(source.read_bytes()).hexdigest()
assert scene.frame_end==2346 and scene['unit']==6
assert (render.resolution_x,render.resolution_y)==(1280,720)
render.image_settings.file_format='PNG'
render.image_settings.color_mode='RGB'
render.image_settings.color_depth='8'
render.resolution_percentage=100
render.dither_intensity=0
render.threads_mode='FIXED'
render.threads=int(os.environ.get('THREADS','1'))
render.use_sequencer=False
scene.cycles.samples=3
scene.cycles.use_denoising=False
render.use_persistent_data=True
line=scene.objects['Home 00 | rim']
assert line['headword']=='castle' and line.data.users==1
original=line.delta_location.copy()
def draw(f):
    scene.frame_set(f)
    render.filepath=str(target)
    bpy.ops.render.render(write_still=True)
    data=bpy.data.images.load(str(target),check_existing=False)
    assert tuple(data.size)==(1280,720)
    v=np.empty(len(data.pixels),dtype=np.float32)
    data.pixels.foreach_get(v)
    bpy.data.images.remove(data)
    return v.reshape((720,1280,4))[::-1,:,:3].copy()
with TemporaryDirectory() as tmp:
    target=Path(tmp)/'proof.png'
    start=draw(2085); before=draw(2346)
    try:
        line.delta_location.x=original.x+9.
        early=draw(2085); moved=draw(2346)
    finally:
        line.delta_location=original
    restored=draw(2346)
    assert np.array_equal(start,early)
    assert np.array_equal(before,restored)
    y,x=np.nonzero(np.any(moved!=before,axis=-1))
    bounds=[int(x.min()),int(x.max()),int(y.min()),int(y.max())]
    assert len(x)>150 and x.min()>355 and x.max()<535 and y.min()>50 and y.max()<215
assert hashlib.sha256(source.read_bytes()).hexdigest()==sha
out=dict(scene_sha256=sha,edit=line.name,shift_local_x=9,pre_reveal_frame=2085,
    final_frame=2346,early_unchanged=True,restored=True,pixels_changed=len(x),
    changed_bounds_x0_x1_y0_y1=bounds,other_drawings_unchanged=True)
(root/'checks/word-edit.json').write_text(json.dumps(out,indent=2)+'\n')
print('WORD EDIT',out)
