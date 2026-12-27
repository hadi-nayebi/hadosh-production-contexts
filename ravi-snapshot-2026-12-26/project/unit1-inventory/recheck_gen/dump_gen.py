"""INV-U1-RECHECK: read-only build-method dump of the GENERATED Unit 1 file (no save, no render).

Run (Ravi admits; see run_recheck.sh):
  blender -b unit1-final/Atelier-Ravi-GEN.blend --factory-startup -t 1 --python-exit-code 1 \
      -P unit1-inventory/recheck_gen/dump_gen.py -- unit1-inventory/recheck_gen/dump-GEN.json

Same record as INV-U1's dump (unit1-inventory/inv_method/dump_build.py, reused unchanged via runpy so the old and
new lists are measured by one dumper), plus what a generated shot adds:
  - override details per object (reference name, system/editable),
  - view-layer custom properties (Attribute(View Layer) look values),
  - evaluated instances per instancer empty at frame 1356 (proves linked collections are really instanced),
  - the builder's own stamp scene['build'] (spec/kit hashes + verify result).
Method: Blender 4.3 Python API (bpy.types.ID.override_library, Depsgraph.object_instances,
DepsgraphObjectInstance.parent/is_instance), the same API INV-U1 used for the FIX1 list.
"""
import bpy, sys, os, json, runpy, collections

out = sys.argv[sys.argv.index('--') + 1]
here = os.path.dirname(os.path.abspath(__file__))
base = os.path.join(here, '..', 'inv_method', 'dump_build.py')

# 1. the INV-U1 dumper, unchanged (writes `out`)
g = runpy.run_path(base, run_name='__inv_dump__')
res = g['res']
sc = bpy.context.scene
assert res['file'] == bpy.data.filepath

# 2. override details
ov = {}
for o in bpy.data.objects:
    ol = o.override_library
    if ol is not None and o.library is None:
        ov[o.name] = dict(reference=ol.reference.name if ol.reference else None,
                          reference_lib=(ol.reference.library.filepath if ol.reference and ol.reference.library else None),
                          system=bool(ol.is_system_override),
                          data_override=bool(o.data is not None and getattr(o.data, 'override_library', None) is not None
                                             and o.data.library is None))
res['overrides'] = ov

# 3. view-layer custom props
res['view_layers'] = {vl.name: {k: (float(vl[k]) if isinstance(vl[k], (int, float)) else str(vl[k])[:80])
                                for k in vl.keys() if not k.startswith('_')} for vl in sc.view_layers}

# 4. evaluated instances at the last frame (and the first)
inst = {}
for f in (sc.frame_start, sc.frame_end):
    sc.frame_set(f)
    dg = bpy.context.evaluated_depsgraph_get()
    cnt = collections.Counter()
    for di in dg.object_instances:
        if di.is_instance and di.parent is not None:
            cnt[di.parent.original.name] += 1
    inst[str(f)] = dict(cnt)
res['instances_by_instancer'] = inst

# 5. builder stamp
try:
    res['build_stamp'] = json.loads(sc.get('build', '{}'))
except Exception as e:
    res['build_stamp'] = {'error': repr(e)}

json.dump(res, open(out, 'w'), indent=1, default=str)
print('GEN DUMP OK objects', len(res['objects']), 'overrides', len(ov),
      'instancers', len(inst[str(sc.frame_end)]), 'stamp', 'verify' in res['build_stamp'])
