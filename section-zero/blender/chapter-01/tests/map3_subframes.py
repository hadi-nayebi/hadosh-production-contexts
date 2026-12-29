"""Compare the unedited Unit 3 scene with the independent R5 picture, without rendering.

From the chapter folder, run
    blender -b --factory-startup --disable-autoexec -t 2 --python-exit-code 1 \
      -P tests/map3_subframes.py -- out/03.blend --reference /path/to/Picture-03-R5.blend \
      --json /path/to/new-report.json

The nine historically different visibility curves receive the dense subframe
test. All other common channels must have identical definitions under the same
comparison as map3_check.py. Check the two new spindle tracks separately.
Neither scene is saved.
"""
import argparse
import hashlib
import json
from pathlib import Path
import sys

import bpy

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
from map3_check import OPENING, channels, check_opening, definition, read_scene

R5_PICTURE = '9b30d6a7be800ad00246f97f42fb87fa716e07043351a95d666a41b339da308c'
# Local key frame and the incoming handle X position in the original picture.
TARGETS = {
    **{name: (1666, 1663) for name in (
        'CANOE | enamel', 'Caption | canoe', 'Ink | CANOE', 'PillRim | canoe', 'Tag | CANOE')},
    **{name: (2503, 2477) for name in (
        'Glaze | coracle', 'Ink | CORACLE', 'Rim | coracle', 'Word | coracle')},
}
STEP = 16
TICKS = range(1 * STEP, 4084 * STEP + 1)
# The surrounding samples are closer to the discontinuity than one grid tick.
OFFSETS = (-.5, -1/256, 0, 1/256, .5)


def read(path, *, generated=False):
    scene = read_scene(path)
    assert not scene.render.use_motion_blur and scene.render.engine == 'CYCLES'
    opening = check_opening(scene) if generated else None
    defs, samples, states = {}, {}, {}
    for key, curve in channels(scene):
        assert key not in defs, key
        defs[key] = definition(curve)
        name, data, index = key
        if name not in TARGETS or (data, index) != ('hide_render', 0):
            continue
        assert not curve.mute and not curve.modifiers and not curve.sampled_points
        assert curve.extrapolation == 'CONSTANT'
        assert all(p.interpolation == 'CONSTANT' for p in curve.keyframe_points)
        # Only the exact 0 and 1 values can be packed as bytes. Reject any other value.
        values = (curve.evaluate(t / STEP) for t in TICKS)
        samples[name] = bytes({0.0: 0, 1.0: 1}[v] for v in values)
    assert len(defs) == (2406 if generated else 2404) and samples.keys() == TARGETS.keys()
    for f in sorted({frame for frame, _ in TARGETS.values()}):
        group = [n for n, (k, _) in TARGETS.items() if k == f]
        states[f] = []
        for delta in OFFSETS:
            time = f + delta
            scene.frame_set(int(time), subframe=time-int(time))
            # Inspect the property after dependency graph evaluation, not just the action.
            flags = {scene.objects[name].hide_render for name in group}
            assert flags == {delta < 0}, (f, delta, flags)
            states[f].append(flags.pop())
    return defs, samples, states, opening


def compare(reference, candidate):
    assert not reference.samefile(candidate)
    source_sha256 = hashlib.sha256(reference.read_bytes()).hexdigest()
    assert source_sha256 == R5_PICTURE, 'Reference differs from the approved R5 manifest'
    generated_sha256 = hashlib.sha256(candidate.read_bytes()).hexdigest()
    assert generated_sha256 != source_sha256, 'Expected an independently generated picture'
    old, a, before, _ = read(reference)
    new, b, after, opening = read(candidate, generated=True)
    assert old.keys() <= new.keys() and new.keys()-old.keys() == OPENING
    differences = []
    for key in sorted(old):
        if old[key] == new[key]:
            continue
        name, data, index = key
        assert (data, index) == ('hide_render', 0) and name in TARGETS, key
        frame, x = TARGETS[name]
        # Ignore exactly one known handle coordinate, and only after confirming
        # both sides are constant steps. No key time or value may change.
        mute, extrapolation, points = old[key]
        expected = list(points)
        co, left, right, interp = points[1]
        assert co == (frame, 0) and left == (x, 0)
        expected[1] = co, (frame, 0), right, interp
        assert new[key] == (mute, extrapolation, tuple(expected)), key
        differences.append(dict(name=name, frame=frame, left_handle_x=[x, frame]))
    assert a == b and before == after
    return dict(
        blender=bpy.app.version_string,
        reference_sha256=source_sha256, candidate_sha256=generated_sha256,
        channels=len(old), candidate_channels=len(new), added_spindle_tracks=opening,
        constant_hide_render_differences=differences,
        compared_visibility_curves=len(a), first_frame=1, last_frame=4084,
        subdivisions=STEP, paired_samples=len(TICKS)*len(a),
        fractional_pairs=(len(TICKS)-4084)*len(a), sample_mismatches=0,
        scene_offsets=OFFSETS, hidden_after_frame_set=after,
        scene_property_pairs=len(OFFSETS)*len(TARGETS), motion_blur=False,
        passed=True)


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Checks require Python assertions enabled')
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('scene', type=Path)
    parser.add_argument('--reference', type=Path, required=True)
    parser.add_argument('--json', type=Path)
    args = parser.parse_args(sys.argv[sys.argv.index('--')+1:])
    report = json.dumps(compare(args.reference, args.scene), indent=2, ensure_ascii=False)
    if args.json:
        with args.json.open('x') as stream:
            stream.write(report+'\n')
    print(report)
