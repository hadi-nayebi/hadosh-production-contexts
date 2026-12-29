"""Optional Unit 4 motion audit. Run from chapter/ with Blender 4.3.2.

blender -b -t 2 --factory-startup --disable-autoexec --python-exit-code 1 \
  -P tests/map4_curves.py -- --scene out/04.blend \
  --reference /path/to/approved.blend --edit /path/to/286/04.blend

The --reference and --edit controls are independent. Provide either or both.
The edit must be a disposable copy with only arc_top changed from 294 to 286.
No output is written unless --receipt is given.
"""
import argparse
import json
from pathlib import Path
import sys

import bpy
import numpy as np


def open_scene(path):
    bpy.ops.wm.open_mainfile(filepath=str(path), load_ui=False, use_scripts=False)
    return bpy.context.scene


def data(scene):
    """Inspect local object channels, optics and animated shader inputs."""
    owners = {obj.name: obj for obj in scene.objects}
    owners['OPTICS'] = scene.camera.data
    for obj in scene.objects:
        for slot in obj.material_slots:
            material = slot.material
            if material and material.node_tree:
                owners['shader/' + material.name] = material.node_tree
    grid = scene.objects['Origin grid | Size, history and speed']
    owners['shader/Teal ink to suspended grid'] = grid.modifiers[0]['Socket_8'].node_tree
    channels = {}
    for name, owner in owners.items():
        anim = owner.animation_data
        if not anim or not anim.action:
            continue
        for curve in anim.action.fcurves:
            if curve.mute:
                continue
            values = (curve.evaluate(i) for i in range(1, 1963))
            channels[name, curve.data_path, curve.array_index] = np.fromiter(values, dtype=np.float32)
    return channels


def sample(scene):
    snapshots = {}
    for frame in [1, 6, 21, 46, 97, 102, 128, 147, 182, 240, 373, 555, 610, 696, 697, 746,
                  952, 1186, 1322, 1346, 1411, 1576, 1603, 1842, 1850, 1861, 1916, 1949, 1950, 1962]:
        scene.frame_set(frame)
        snapshots[frame] = {
            obj.name: ([v for row in obj.matrix_world for v in row] + list(obj.color) +
                       [obj.hide_render, obj.visible_shadow, obj.visible_camera, obj.hide_viewport])
            for obj in scene.objects
        }
    return snapshots


def compare(a, b):
    assert set(a) == set(b), ('missing/extra channels', list(set(a)^set(b))[:4])
    changes = {}
    for key, array in a.items():
        indices = np.flatnonzero(array != b[key])
        if len(indices):
            changes[key] = (indices+1).tolist()
    return changes


p = argparse.ArgumentParser(description=__doc__)
p.add_argument('--scene', type=Path, default=Path('out/04.blend'))
p.add_argument('--reference', type=Path)
p.add_argument('--edit', type=Path)
p.add_argument('--receipt', type=Path)
opt = p.parse_args(sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else [])
if not opt.reference and not opt.edit:
    p.error('Provide --reference, --edit or both.')
b = open_scene(opt.scene.resolve())
assert b.frame_end == 1962 and json.loads(b['controls'])['arc_top'] == 294
bc = data(b)
receipt = {'baseline': {'evaluated_channels':len(bc), 'frames_per_channel':1962}}
if opt.reference:
    bw = sample(b)
    a = open_scene(opt.reference.resolve())
    ac, aw = data(a), sample(a)
    errors = compare(ac,bc)
    print('CURVE DELTAS',len(errors),len(ac),len(bc),'FIRST DIFFS',
          [(k,v[:3]) for k,v in list(errors.items())[:8]],flush=True)
    assert not errors
    for f in aw:
        different = [n for n in aw[f] if aw[f][n]!=bw[f].get(n)]
        assert aw[f]==bw[f],(f,different[:5])
    print('WORLD exact',len(aw),len(aw[1]),flush=True)
    receipt['reference'] = opt.reference.name
    receipt['baseline'].update(channel_values_compared=len(ac)*1962,
        channel_differences=0, world_object_count=len(aw[1]), world_frames=list(aw),
        world_fields=['matrix_world','color','hide_render','visible_shadow','visible_camera','hide_viewport'],
        world_differences=0)
if opt.edit:
    c=open_scene(opt.edit.resolve())
    assert json.loads(c['controls'])['arc_top']==286
    diff=compare(bc,data(c))
    affected=sorted(set(f for values in diff.values()for f in values))
    print('EDIT',[(k,min(v),max(v),len(v)) for k,v in diff.items()],affected,flush=True)
    assert affected==list(range(1569,1603))
    assert {k[:2] for k in diff}=={('CRT | ? · 1563 • face','location')}
    receipt['edit'] = dict(arc_top=286.,affected_frames=affected,changed_channels=[
        dict(name=k[0],path=k[1],axis=k[2],count=len(v)) for k,v in diff.items()])
if opt.receipt:
    opt.receipt.write_text(json.dumps(receipt,indent=2,ensure_ascii=False)+'\n')
print('MOTION PASS',flush=True)
