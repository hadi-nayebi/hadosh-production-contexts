"""OPTIONAL FIX2 patch session step (the main route is kit/build_unit.py reading spec/*.json).
Run inside the ONE Unit 1 Blender session, on the file that will be saved as unit1-final/Atelier-Ravi-FIX2.blend
(never FINAL/FIX1):  exec(open('unit1-fix2/apply_arc_specs_blender.py').read())
Guards: snapshot EVERY F-curve of every action at frames 1..1356 before; apply the 4 specs (each asserts its own
channels every frame); after, assert every other F-curve is unchanged at every frame; any failure raises before
saving. Not executed yet (code-only job; Blender not opened)."""
import bpy, json, os, sys
ROOT = os.path.expanduser('~/workspace/projects/section-zero-blender')
sys.path.insert(0, os.path.join(ROOT, 'kit'))
import sparse_keys as S
JOBS = ['U1-ARC-WORDS', 'U1-ARC-NUMBERS', 'U1-ARC-ENGLISH', 'U1-ARC-123']
sc = bpy.context.scene
# saving is the runner's job (save_as FIX2 only); this script never saves
FR = range(sc.frame_start, sc.frame_end + 1)
specs = [json.load(open(os.path.join(ROOT, 'unit1-fix2', 'spec', j + '.json'))) for j in JOBS]
touched = {(s['action'], c['path'], c['index']) for s in specs for c in s['channels']}
before = {}
for a in bpy.data.actions:
    for fc in a.fcurves:
        if (a.name, fc.data_path, fc.array_index) not in touched:
            before[(a.name, fc.data_path, fc.array_index)] = [fc.evaluate(f) for f in FR]
for s in specs:
    S.apply_spec_channels(bpy.data.objects[s['object']], s)
    print('APPLIED', s['job'], s['object'])
bad = []
for a in bpy.data.actions:
    for fc in a.fcurves:
        k = (a.name, fc.data_path, fc.array_index)
        if k in before and max(abs(fc.evaluate(f) - v) for f, v in zip(FR, before[k])) > 1e-7:
            bad.append(k)
assert not bad, 'other curves changed: %s' % bad[:5]
print('ARC SPECS OK: 4 objects, %d other curves unchanged over %d frames' % (len(before), len(FR)))
