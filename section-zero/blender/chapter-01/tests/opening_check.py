"""Run with blender -b --factory-startup --disable-autoexec -t 2 --python-exit-code 1 -P tests/opening_check.py

Use an unedited build. This compares ephemeral control changes against the generated
scenes without saving either change. No historical scene, PNG or movie is required.
"""
from pathlib import Path
import json
import sys

import bpy

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
import opening


def matrix(obj):
    return tuple(x for row in obj.matrix_world for x in row)


def snapshot(scene, unit):
    strip, = scene.sequence_editor.sequences
    assert (strip.frame_final_start, strip.frame_final_end) == (1, scene.frame_end + 1)
    assert strip.frame_offset_start == (0 if unit == 1 else 1356)
    assert strip.sound.channels == 'STEREO' and strip.sound.samplerate == 48000
    assert all(not lib.is_missing for lib in bpy.data.libraries)
    frames = list(range(980, 1021)) + [1356] if unit == 1 else list(range(1, 62)) + [1575, 1576, 1594, 1933, 2016, 2455, 2456, 2748]
    result = {}
    for frame in frames:
        scene.frame_set(frame)
        if unit == 1:
            item = scene.objects['Instance | B007 | On the back bench']
        else:
            item = scene.objects['Ink | SIZE']
        result[frame] = (matrix(scene.camera), None if item.hide_render else matrix(item))
    return result


def test_controls(unit, controls):
    manifest = json.loads((ROOT / 'chapter.json').read_bytes())
    row, = [u for u in manifest['units'] if u['number'] == unit]
    path = ROOT / row['scene']
    original = Path(ROOT, row['controls']).read_bytes()
    bpy.ops.wm.open_mainfile(filepath=str(path), load_ui=False, use_scripts=False)
    baseline = snapshot(bpy.context.scene, unit)
    candidate = snapshot(opening.generate(unit, controls=controls), unit)
    assert Path(ROOT, row['controls']).read_bytes() == original
    cam = [f for f in baseline if baseline[f][0] != candidate[f][0]]
    item = [f for f in baseline if baseline[f][1] != candidate[f][1]]
    if unit == 1:
        assert not cam and item == list(range(986, 1006)), (cam, item)
    else:
        assert cam == list(range(22, 29)), cam
        assert item == [1576, 1594, 1933, 2016, 2455], item
    print('OPENING CONTROL TEST', unit, 'camera', cam, 'item', item, flush=True)


if __name__ == '__main__':
    test_controls(1, {'sign_lift': .05})
    test_controls(2, {'size': 1.75, 'dolly': .535})
