"""Probe: SDNA Key/KeyBlock/AnimData fields on v6 + evaluated-diff census of existing geom/sdna dumps."""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
PROJ = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, os.path.join(PROJ, 'unit3-build'))
import sdna_u3  # noqa: E402

BLEND = os.path.join(PROJ, 'unit3-ravi-v3/work/project/opening/Picture-03-Ravi-v6.blend')
R = sdna_u3.Reader(sdna_u3.open_blend(BLEND, os.path.join(HERE, 'scratch')))
for struct, field in [('Mesh', 'key'), ('Key', 'block'), ('Key', 'refkey'), ('Key', 'adt'),
                      ('KeyBlock', 'name'), ('KeyBlock', 'curval'), ('KeyBlock', 'next'),
                      ('AnimData', 'action'), ('AnimData', 'drivers'), ('FCurve', 'rna_path'),
                      ('FCurve', 'next')]:
    try:
        print(struct, field, R.f(struct, field))
    except Exception as e:
        print(struct, field, 'MISSING', e)

# every mesh object whose Mesh.key is set: key name, refkey, blocks, adt action/drivers paths
objs = sdna_u3.objects(R)
nkey = 0
for nm, o in sorted(objs.items()):
    if o['data_code'] != 'ME':
        continue
    me = sdna_u3._mesh_at(R, nm)
    kp = R.ptr_at(me, 'Mesh', 'key')
    if not kp or R.data(kp) is None:
        continue
    nkey += 1
    key = R.data(kp)
    refp = R.ptr_at(key, 'Key', 'refkey')
    ref = R.B.cstr(R.data(refp) + R.f('KeyBlock', 'name')['off']) if refp and R.data(refp) else None
    blocks = [(R.B.cstr(kb + R.f('KeyBlock', 'name')['off']), R.scalar(kb, 'KeyBlock', 'curval', 'f'))
              for kb in R.listbase(key, 'Key', 'block', 'KeyBlock')]
    paths = []
    adt = R.data(R.ptr_at(key, 'Key', 'adt'))
    if adt is not None:
        act = R.data(R.B.ptr(adt + R.f('AnimData', 'action')['off']))
        if act is not None:
            for fc in R.listbase(act, 'bAction', 'curves', 'FCurve'):
                p = R.data(R.B.ptr(fc + R.f('FCurve', 'rna_path')['off']))
                paths.append(('action', R.B.cstr(p) if p else ''))
        for fc in R.listbase(adt, 'AnimData', 'drivers', 'FCurve'):
            p = R.data(R.B.ptr(fc + R.f('FCurve', 'rna_path')['off']))
            paths.append(('driver', R.B.cstr(p) if p else ''))
    print('KEY', nm, '| key', R.name(key), '| ref', ref, '| blocks', blocks, '| adt paths', paths)
print('meshes with Mesh.key:', nkey)

# census of existing dumps: evaluated != base classification under the OLD rule
g = json.load(open(os.path.join(PROJ, 'unit3-build/dump/geom-v6.json')))
s = json.load(open(os.path.join(PROJ, 'unit3-build/dump/sdna-v6.json')))
diff = []
for n, m in sorted(g['meshes'].items()):
    if m['base'] is None or m['evaluated'] is None:
        continue
    if m['base']['bbox_min'] != m['evaluated']['bbox_min'] or m['base']['bbox_max'] != m['evaluated']['bbox_max']:
        diff.append((n, [x[0] for x in g['objects'][n]['modifiers']], g['objects'][n]['animated_geometry']))
print('evaluated!=base meshes in geom-v6:', len(diff))
for d in diff:
    print('DIFF', d)
