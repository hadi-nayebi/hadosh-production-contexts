"""Opening controls for the shared GEN builder. No historical scene or baked picture input.

Within Blender import opening and call opening.generate(1), opening.generate(2)
or opening.generate(2, base=True) to make the pre-lettering pass.
"""
from pathlib import Path
import json
import math
import os
import sys

ROOT = Path(__file__).resolve().parent
sys.path[:0] = [str(ROOT / 'kit'), str(ROOT)]
import bpy
import build_unit as gen
import size_r5


def bind_sign(directory, lift):
    """The first crest lives on two handles, not on a sampled height track."""
    anim = gen.spec(directory, 'anim')
    channel, = [c for c in anim['channels']
                if c['owner'] == 'B007 | On the back bench'
                and c['path'] == 'location' and c['index'] == 2]
    a, b = channel['keys'][:2]
    if [a['co'][0], b['co'][0]] != [985, 1006]:
        raise ValueError('B007 sign interval was retimed. Update the edit bounds.')
    a['hr'][1] += lift
    b['hl'][1] += lift


def bind_dolly(directory, value):
    """Move one dolly knot and its tangents. All stored keys use normalized units."""
    keys = gen.spec(directory, 'camera')['rig']['dolly_keys']
    i, = [i for i, k in enumerate(keys) if k['co'][0] == 25]
    if keys[i-1]['co'][0] != 21 or keys[i+1]['co'][0] != 29:
        raise ValueError('Dolly interval was retimed. Update the edit bounds.')
    delta = value - keys[i]['co'][1]
    for name in ('co', 'hl', 'hr'):
        keys[i][name][1] += delta


def verify_size(sc, size):
    """Verify the final lettering independently, after verifying the original base."""
    row = sc.objects['B016 | Qualitative size']
    scales = (1., size, 2.28)
    assert tuple(sc['R5 | Size labels']) == scales
    for frame in (1575, 1576, 1594, 1933, 2016, 2455, 2456):
        sc.frame_set(frame)
        for name, factor in zip(size_r5.NAMES, scales):
            label = sc.objects[name]
            assert label.parent == row
            assert label.hide_render == (frame < size_r5.FIRST or frame > size_r5.LAST)
            assert all(abs(label.delta_scale[i] - factor) < 1e-5 for i in (0, 1))
            assert label.delta_scale.z == 1.0
    gen.log('B016 labels', scales, 'checked in context')


def generate(unit, base=False, controls=None):
    """Return a checked unsaved scene. Overrides are transient and never modify JSON."""
    if unit not in (1, 2) or (base and unit != 2):
        raise ValueError('Expected opening unit 1 or 2. Only unit 2 has a separate base pass.')
    source = ROOT / f'unit{unit}-build'
    params = json.loads((source / 'controls.json').read_bytes())
    if controls is not None:
        params.update(controls)
    required = {'sign_lift'} if unit == 1 else {'size', 'dolly'}
    if set(params) != required or not all(type(v) in (float, int) and math.isfinite(v) for v in params.values()):
        raise ValueError('Expected finite numeric values for ' + ', '.join(sorted(required)))
    if unit == 2 and not (1 < params['size'] < 2.28 and 0 <= params['dolly'] <= 1):
        raise ValueError('SIZE must lie between SMALLER and LARGER. Dolly uses normalized values.')
    def hooks(phase, sc, d):
        if phase == 'start':
            if unit == 1:
                bind_sign(d, params['sign_lift'])
            else:
                bind_dolly(d, params['dolly'])
        elif phase == 'verify':
            if unit == 2 and not base:
                # Scale only this second pass. All shared animation, layout and lighting
                # are already verified by GEN, including the camera on every frame.
                size_r5.apply(sc, unit, params['size'])
                verify_size(sc, params['size'])
            sc['Opening | pass'] = 'base' if base else 'picture'
            sc['Opening | controls'] = json.dumps(
                {'dolly': params['dolly']} if base else params, sort_keys=True)
    return gen.generate(source / 'spec', hooks=hooks)


def save_opening(unit, base=False, controls=None, target=None):
    scene = generate(unit, base=base, controls=controls)
    if target is None:
        target = ROOT / 'out' / ('02-base.blend' if base else f'{unit:02d}.blend')
    target = Path(target).resolve()
    target.parent.mkdir(parents=True, exist_ok=True)
    bpy.context.preferences.filepaths.save_version = 0
    for block in (*bpy.data.libraries, *bpy.data.sounds):
        path = Path(bpy.path.abspath(block.filepath)).resolve(strict=True)
        if not path.is_relative_to(ROOT):
            raise ValueError('External asset ' + block.name)
        block.filepath = '//' + os.path.relpath(path, target.parent)
    bpy.ops.wm.save_as_mainfile(filepath=str(target), compress=True, relative_remap=False)
    print('OPENING SAVED', scene.name, target, flush=True)


if __name__ == '__main__':
    import argparse
    parser = argparse.ArgumentParser()
    parser.add_argument('unit', type=int, choices=(1, 2))
    parser.add_argument('--base', action='store_true')
    parser.add_argument('--controls', type=json.loads)
    parser.add_argument('--target', type=Path)
    save_opening(**vars(parser.parse_args(sys.argv[sys.argv.index('--')+1:])))
