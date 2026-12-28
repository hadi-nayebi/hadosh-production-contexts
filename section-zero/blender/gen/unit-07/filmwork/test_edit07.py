"""Verify label isolation and reuse of the same cabin strokes. No scene is saved."""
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
obj = scene.objects['Type | word cabin']
label = obj.data
assert label.users == 1
original = label.body
assert original == 'cabin' and scene.get('unit_revision') == 'R8-candidate'
cue = json.loads((folder.parent/'audio-work/cues07.json').read_text())
assert scene.frame_end == cue['frames']
opening = cue['beats'][0]
assert opening['id']=='B066'
sample = next(w['frame'] for w in opening['words'] if w['word'].lower().strip('.,?')=='cabin') + 12
scene.frame_set(sample)
assert not obj.hide_render and obj.color[3]>.5
scene.render.resolution_percentage = 100
scene.render.use_sequencer = False
scene.render.dither_intensity = 0
scene.render.image_settings.file_format = "PNG"
scene.render.image_settings.color_mode = "RGB"
scene.cycles.samples = 3
scene.cycles.use_denoising = False
with TemporaryDirectory(dir=out.parent.resolve()) as wd:
    png = Path(wd) / 'edit.png'
    scene.render.filepath = str(png)
    def take(f):
        scene.frame_set(f)
        bpy.ops.render.render(write_still=True)
        rgb = subprocess.check_output(['ffmpeg','-v','error','-threads','1','-i',str(png),'-pix_fmt','rgb24','-threads','1','-f','rawvideo','-'])
        return hashlib.sha256(rgb).hexdigest()
    wood=1281
    grouped=next(b['start_frame'] for b in cue['beats'] if b['id']=='B076') + 60
    frames = [1, sample, wood, grouped, scene.frame_end]
    expected=[]
    for f in frames:
        scene.frame_set(f)
        if not obj.hide_render and obj.color[3]>.01:
            expected.append(f)
    assert sample in expected and 1 not in expected and scene.frame_end not in expected
    before = {f:take(f) for f in frames}
    try:
        label.body = 'edit test'
        after = {f:take(f) for f in frames}
    finally:
        label.body = original
    print('RGB',before,after,flush=True)
    assert [f for f in frames if before[f]!=after[f]] == expected
    assert take(sample)==before[sample]
    # Modify the incoming cabin rim itself. A detached insert would keep
    # its rendered pixels while the real drawing changed earlier in the cut.
    art = scene.objects['Home 07 | rim']
    assert art['headword']=='cabin' and art.data.users==1 and not art.data.animation_data
    original_end=art.data.bevel_factor_end
    probes=[1,wood,grouped,scene.frame_end]
    try:
        art.data.bevel_factor_end=0.
        changed={f:take(f) for f in probes}
    finally:
        art.data.bevel_factor_end=original_end
    assert [f for f in probes if changed[f]!=before[f]]==[1,wood,grouped],(before,changed)
    assert take(grouped)==before[grouped]
    receipt = dict(drawing=dict(name=art.name,after=changed,restored=True,
                   changed_frames_in_test=[1,wood,grouped]),object=obj.name, original=original, before=before, after=after,
                   restored=True, changed_frames_in_test=expected)
    out.write_text(json.dumps(receipt, indent=2)+'\n')
    print('EDIT OK', original, frames, expected, flush=True)
