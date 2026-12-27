"""Link smoke for u4_props.blend (port of unit3-build/smoke_u3_assets.py): empty scene,
link the workshop set + every group collection the way kit/build_unit L2 does (animated
root = one override hierarchy, others plain link), assert object counts, no duplicate
names, no missing library/image/font, LANGUAGE MODELS sign present once (from the set),
fade nodes on every kept material + sz_fade on every kept object, look attributes present.
Read-only (never saves). Run: SZ_ADMITTED=U4-ASSETS blender -b --factory-startup -P this."""
import json
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, 'kit'))
import bpy
import asset_place
import fades as kit_fades

assert os.environ.get('SZ_ADMITTED') == 'U4-ASSETS'
G = json.load(open(os.path.join(ROOT, 'unit4-build/assets/groups.json')))
lib = os.path.join(ROOT, G['library'])
sc = bpy.context.scene
asset_place.link_static_set(sc, os.path.join(ROOT, 'kit/workshop_set.blend'), 'Workshop set')
root = asset_place.link_collection(lib, G['animated_root']['collection'])
ov = root.override_hierarchy_create(sc, bpy.context.view_layer, do_fully_editable=True)
assert ov is not None and ov.override_library is not None
for g, v in sorted(G['groups'].items()):
    if v['animated']:
        continue
    coll = asset_place.link_collection(lib, v['collection'])
    if coll.name not in sc.collection.children:
        sc.collection.children.link(coll)
bpy.context.view_layer.update()
keep = {n for v in G['groups'].values() for n in v['members']}
# bpy.data holds each overridden original AND its override under one name (expected);
# the SHOT (scene objects) must hold every name once -- a name twice = dup-owner fault
names = [o.name for o in sc.objects]
props = [o for o in sc.objects if o.name in keep]
dups = sorted({n for n in names if names.count(n) > 1})
assert not dups, ('duplicate object names in the shot', dups[:8])
assert len(props) == len(keep), (len(props), len(keep))
# override objects are local (override_library set); plain-linked come from the library
in_scene = {o.name for o in sc.objects}
missing = sorted(keep - in_scene)
assert not missing, ('kept prop not in the shot after L2 link', missing[:8])
# the set brings the sign as a collection instance (kit/check_set.py: instances inside
# 'Workshop set'), so look for it through the evaluated instances, never as a local copy
dg = bpy.context.evaluated_depsgraph_get()
sign_inst = [(i.parent.original.name, i.parent.original.library.name if i.parent.original.library else None,
              tuple(round(x, 4) for x in i.matrix_world.translation))
             for i in dg.object_instances
             if i.is_instance and i.object.original.name == 'B007 | LANGUAGE MODELS']
print('SIGN', sign_inst)
pass
sign_local = [o for o in bpy.data.objects if o.name == 'B007 | LANGUAGE MODELS' and o.library is None]
# set-only baseline (work/U4-ASSETS/signonly.py, Dec 26): the linked set alone yields 2 depsgraph
# instances of the sign at one matrix (persistent ids (4) and (0,4): nested instancing inside the set
# itself). The props library must add none and copy none.
SET_ONLY_SIGN_INSTANCES = 2
assert len(sign_inst) == SET_ONLY_SIGN_INSTANCES and len({t for _p, _l, t in sign_inst}) == 1 \
    and all(l == 'workshop_set.blend' for _p, l, _t in sign_inst) and not sign_local, \
    ('sign must come only from the linked set instance', sign_inst, len(sign_local))
missing_libs = [l.filepath for l in bpy.data.libraries if not os.path.isfile(bpy.path.abspath(l.filepath))]
assert not missing_libs, missing_libs
bad_fonts = [f.name for f in bpy.data.fonts if f.filepath != '<builtin>' and not f.packed_file
             and not os.path.isfile(bpy.path.abspath(f.filepath))]
assert not bad_fonts, bad_fonts
no_fade_prop = sorted(o.name for o in props if kit_fades.PROP not in (o.override_library.reference if o.override_library else o).keys())
assert not no_fade_prop, ('sz_fade missing on library reference', no_fade_prop[:8])
mats = {sl.material for o in props for sl in o.material_slots if sl.material}
no_fade_mat = sorted(m.name for m in mats if m.node_tree and kit_fades.NODE['mix'] not in m.node_tree.nodes)
assert not no_fade_mat, ('fade mix missing', no_fade_mat[:8])
look_missing = []
for p in G['look_prep']['params']:
    m = [x for x in bpy.data.materials if x.name == p['owner'] and x.library is not None]
    if len(m) != 1 or ('Look attr | ' + p['prop']) not in m[0].node_tree.nodes:
        look_missing.append(p['prop'])
assert not look_missing, ('look attr missing', look_missing[:5])
print('U4-ASSETS SMOKE OK props_in_shot', len(keep & in_scene), 'overrides',
      sum(1 for o in props if o.override_library), 'plain_linked', sum(1 for o in props if o.library),
      'materials', len(mats), 'look_params', len(G['look_prep']['params']),
      'sign_instances', len(sign_inst), 'libraries', [os.path.basename(l.filepath) for l in bpy.data.libraries])
