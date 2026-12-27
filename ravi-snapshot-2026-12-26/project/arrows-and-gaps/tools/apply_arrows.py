# blender -b <unit blend COPY> -P apply_arrows.py -- <mode> <out.blend> [perspective]
# mode: tray (Units 3/4: rod+cone map arrows + flat heads) | baked (Units 5/6 light renderer)
# Works on a COPY; never on a unit's delivered/working scene.
import bpy, sys, os, json
sys.path.insert(0, os.path.expanduser('~/workspace/projects/section-zero-blender/kit'))
import importlib, arrows
importlib.reload(arrows)
a = sys.argv[sys.argv.index('--') + 1:]
mode, out = a[0], a[1]
persp = float(a[2]) if len(a) > 2 else arrows.PERSPECTIVE
log = {'mode': mode, 'src': bpy.data.filepath, 'upgraded': [], 'skipped': []}
if mode == 'tray':
    from mathutils import Vector
    def tri_axis(o, tip):
        co = [v.co for v in o.data.vertices]
        rest = [c for i, c in enumerate(co) if i != tip]
        return co[tip] - sum(rest, Vector()) / len(rest)
    for o in bpy.data.objects:
        if o.type != 'MESH':
            continue
        mat = o.material_slots[0].material.name if o.material_slots and o.material_slots[0].material else ''
        if o.name.startswith('Arrowhead'):                      # K1 plane.cone (all users)
            arrows.upgrade_rodcone_head(o); log['upgraded'].append([o.name, 'K1 rodcone x2, 32 sides', mat])
        elif o.name.startswith('B016 | arrowhead'):             # K2 2D, already at standard
            if arrows.needs_upgrade(0.262 * 1.12, 0.031):
                arrows.upgrade_flat_head(o, axis=(1, 0, 0)); log['upgraded'].append([o.name, 'K2 flat'])
            else:
                log['skipped'].append([o.name, 'K2 B016 head already 9.4x shaft (standard 8.5x) - leave'])
        elif o.name.split('.')[0] in ('Size | Arrow', 'History | Arrow', 'Speed | Arrow'):
            arrows.head_to_cone(o, tri_axis(o, 2)); log['upgraded'].append([o.name, 'K2-3D flat->cone x2'])
        elif o.name.split('.')[0] == 'Trial | Point':           # K8 dashed arrow head
            co = [v.co for v in o.data.vertices]
            tip = max(range(len(co)), key=lambda i: (co[i] - sum((c for j, c in enumerate(co) if j != i), Vector()) / (len(co) - 1)).length)
            arrows.head_to_cone(o, tri_axis(o, tip)); log['upgraded'].append([o.name, 'K8 flat->cone x2'])
    # overlapping heads (review Dec 23, proof a): true screen triangles over sampled frames; the
    # smaller (or both, when equal) gives way about its tip until 1 phone px apart, >= 11 px base
    cones = [o for o in bpy.data.objects if o.type == 'MESH' and o.name.startswith('Arrowhead')]
    log['separated'] = arrows.separate_tray_heads(cones, bpy.context.scene)
elif mode == 'baked':
    # One copy of the Units 5/6 grouping (which parts form one arrow, which arrows share a
    # thickness reference) lives in the generator hook; import it, never duplicate it.
    sys.path.insert(0, os.path.expanduser(
        '~/workspace/projects/section-zero-blender/arrows-and-gaps/work/generators/unit-05'))
    import arrow_hook
    importlib.reload(arrow_hook)
    res = arrow_hook.apply(bpy.context.scene, perspective=persp, separate=True)
    log['separated'] = res.pop('_separated', {})
    for k, r in sorted(res.items()):
        log['upgraded'].append([k, r])
else:
    raise SystemExit('mode?')
bpy.ops.wm.save_as_mainfile(filepath=out, copy=True, compress=False)
json.dump(log, open(out + '.arrows.json', 'w'), indent=1, default=str)
print('APPLIED', mode, len(log['upgraded']), 'skipped', len(log['skipped']))
