"""Render an isolated, reversible title change in memory. Does not save the scene."""
import bpy
from pathlib import Path
from tempfile import TemporaryDirectory
import json
import hashlib
import subprocess

folder = Path(__file__).resolve().parent.parent / 'checks'
folder.mkdir(exist_ok=True)
scene = bpy.context.scene
obj = scene.objects['Type | reading 0']
label = obj.data
assert label.users == 1
original = label.body
scene.render.resolution_percentage = 100
scene.render.use_sequencer = False
scene.render.dither_intensity = 0
scene.render.image_settings.file_format = "PNG"
scene.render.image_settings.color_mode = "RGB"
scene.cycles.samples = 3
scene.cycles.use_denoising = False
with TemporaryDirectory() as wd:
    png = Path(wd) / 'edit.png'
    scene.render.filepath = str(png)
    def take(f):
        scene.frame_set(f)
        bpy.ops.render.render(write_still=True)
        rgb = subprocess.check_output(['ffmpeg','-v','error','-threads','1','-i',str(png),'-pix_fmt','rgb24','-threads','1','-f','rawvideo','-'])
        return hashlib.sha256(rgb).hexdigest()
    frames = [1,387,731]
    before = {f:take(f) for f in frames}
    try:
        label.body = 'edit test'
        after = {f:take(f) for f in frames}
    finally:
        label.body = original
    print('RGB',before,after,flush=True)
    assert [f for f in frames if before[f]!=after[f]] == [387]
    assert take(387)==before[387]
    receipt = dict(object=obj.name, original=original, before=before, after=after,
                   restored=True, changed_frames_in_test=[387])
    (folder / 'edit.json').write_text(json.dumps(receipt, indent=2)+'\n')
    print('EDIT OK', original, frames, [387], flush=True)
