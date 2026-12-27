"""KIT-WIRE-ARROW-LAYER probes: explicit link of fake-user arrow materials (dryrun fake, real censuses)."""
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', '..', 'kit'))
import dryrun_build as D
bpy = D.make_bpy(); bu = D._import_builder(bpy)
d = 'unit3-build/spec-chunk-0001-0842'
D.seed(bpy, d); sc = bpy._scene
fails = []
def check(name, cond, extra=''):
    print('%-64s %s %s' % (name, 'PASS' if cond else 'FAIL', extra))
    if not cond: fails.append(name)
fake_user = 'Map | speedboat | line | sheen head'   # one of the 28, proof/u3-arrow-materials.json
check('fake-user material not in shot before link', fake_user not in {m.name for m in bpy.data.materials})
plan = {'arrows': [{'material': {'shaft': [fake_user], 'head': fake_user}}], 'leaders': []}
linked = bu.L2c_link_arrow_materials(sc, d, plan)
check('missing fake-user material linked by name', linked == [fake_user], str(linked))
check('exactly one in shot after link (resolve_material shape)',
      len([m for m in bpy.data.materials if m.name == fake_user]) == 1)
linked2 = bu.L2c_link_arrow_materials(sc, d, plan)
check('second call links nothing, no duplicate', linked2 == [] and
      len([m for m in bpy.data.materials if m.name == fake_user]) == 1)
bad = {'arrows': [{'material': {'shaft': ['Map | nosuch | head'], 'head': 'Map | nosuch | head'}}], 'leaders': []}
try:
    bu.L2c_link_arrow_materials(sc, d, bad); check('absent material refuses by name', False, 'no error')
except AssertionError as e:
    check('absent material refuses by name', 'Map | nosuch | head' in str(e), str(e)[:120])
# Unit 2 shape: no arrows.json -> plan None -> L2c_arrows no-op, links nothing
before = {m.name for m in bpy.data.materials}
check('Unit 2 spec: L2c_arrows no-op', bu.L2c_arrows(sc, 'unit2-build/spec') is None and
      {m.name for m in bpy.data.materials} == before)
print('MATERIAL-LINK PROBES', 'ALL PASS' if not fails else 'FAIL %s' % fails)
sys.exit(1 if fails else 0)
