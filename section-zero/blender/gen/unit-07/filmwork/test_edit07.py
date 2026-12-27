"""Render an isolated, reversible castle label change in memory. Does not save the scene."""
import bpy, sys
from pathlib import Path
from tempfile import TemporaryDirectory
import json
import hashlib
import subprocess

folder = Path(__file__).resolve().parent.parent / 'checks'
out = Path(sys.argv[sys.argv.index('--') + 1]) if '--' in sys.argv else folder / 'edit.json'
out.parent.mkdir(parents=True, exist_ok=True)
scene = bpy.context.scene
obj = scene.objects['Type | word compare castle']
label = obj.data
assert label.users == 1
original = label.body
assert original == 'castle' and scene.get('unit_revision') == 'R5'
assert scene.frame_end == 3340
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
    frames = [1, 1390, 1748]
    before = {f:take(f) for f in frames}
    try:
        label.body = 'edit test'
        after = {f:take(f) for f in frames}
    finally:
        label.body = original
    print('RGB',before,after,flush=True)
    assert [f for f in frames if before[f]!=after[f]] == [1390]
    assert take(1390)==before[1390]
    receipt = dict(object=obj.name, original=original, before=before, after=after,
                   restored=True, changed_frames_in_test=[1390])
    out.write_text(json.dumps(receipt, indent=2)+'\n')
    print('EDIT OK', original, frames, [1390], flush=True)
