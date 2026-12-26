"""U1-SCENE-FROM-CODE session 1, step A: extract the Unit 1 prop library from FIX1 (admitted session only).

  blender -b unit1-final/Atelier-Ravi-FIX1.blend --factory-startup -t 1 --python-exit-code 1 -P unit1-build/session1_extract.py

FIX1 is opened read-only in memory; nothing is saved over it (save_as with copy=True to a NEW path, and the script
refuses any output named FINAL/FIX1). Method (DESIGN.md; Blender Studio shot builder: sets / props / shots in
separate files, props linked into shots; Blender 4.3 manual Link & Append, Library Overrides, Attribute node):
  1. exact layout of every object (raw stored values, full float) -> unit1-build/spec/layout-exact.json
  2. the workshop set is LINKED (kit/workshop_set.blend 'Workshop set'); the 4 props parented to local set copies are
     re-parented to the linked set objects (same world matrix, asserted), so the library holds no set copy
  3. keep only Unit 1 props (assets.json groups u1_props:* / unit_local:*); remove set copies, camera, lights,
     rigid movers, the dictionary, desk words (kit/assets/desk_words.blend) and the 12 dash curves (kit/ink_dash)
  4. strip every action (objects, object data, shape keys, material node trees): motion lives in the shot spec
  5. animated inputs of PROP materials are exposed: input = rest + Attribute(View Layer, prop) via Math ADD
     (set materials are the set worker's job; listed in the report)
  6. one collection per group 'U1 | <name>' under 'Unit 1 props'; save unit1-build/assets/u1_props.blend (relative)
"""
import bpy, json, os, sys, hashlib
from mathutils import Matrix

ROOT = os.path.expanduser('~/workspace/projects/section-zero-blender')
SPEC = os.path.join(ROOT, 'unit1-build', 'spec')
OUT = os.path.join(ROOT, 'unit1-build', 'assets', 'u1_props.blend')
REPORT = os.path.join(ROOT, 'unit1-build', 'proof', 'session1-extract.json')
J = lambda n: json.load(open(os.path.join(SPEC, n + '.json')))

src = bpy.data.filepath
assert src.endswith('unit1-final/Atelier-Ravi-FIX1.blend'), src
assert not os.path.basename(OUT).startswith(('Atelier-Ravi-FINAL', 'Atelier-Ravi-FIX1'))
assets, layout, look, sets = J('assets'), J('layout'), J('look'), J('sets')
rep = dict(source=src, frame_current=bpy.context.scene.frame_current)
sc = bpy.context.scene

# ---------------------------------------------------------------- 1 exact layout (before anything changes)
M = lambda m: [list(map(float, r)) for r in m]
ex = {}
for ob in bpy.data.objects:
    if ob.library:
        continue
    ex[ob.name] = dict(type=ob.type, parent=ob.parent.name if ob.parent else None, parent_type=ob.parent_type,
                       parent_bone=ob.parent_bone, mpi=M(ob.matrix_parent_inverse), loc=list(ob.location),
                       rot_mode=ob.rotation_mode, rot_euler=list(ob.rotation_euler), scale=list(ob.scale),
                       delta_loc=list(ob.delta_location), delta_rot=list(ob.delta_rotation_euler),
                       delta_scale=list(ob.delta_scale), hide_render=ob.hide_render, hide_viewport=ob.hide_viewport,
                       visible_camera=ob.visible_camera, visible_shadow=ob.visible_shadow,
                       is_holdout=ob.is_holdout, is_shadow_catcher=ob.is_shadow_catcher, color=list(ob.color),
                       animated=bool(ob.animation_data and ob.animation_data.action),
                       collections=[c.name for c in ob.users_collection])
json.dump(dict(source='FIX1 raw stored values (session 1)', frame_current=rep['frame_current'], objects=ex),
          open(os.path.join(SPEC, 'layout-exact.json'), 'w'), indent=0)
rep['layout_exact'] = len(ex)
# agreement with the decomposed layout (6-decimal basis) on un-animated objects
diffs = []
for n, o in layout['objects'].items():
    if n in ex and not ex[n]['animated'] and 'fix1_parent' not in o:
        diffs.append((max(abs(a - b) for a, b in zip(o['loc'] + o['scale'], ex[n]['loc'] + ex[n]['scale'])), n))
diffs.sort(reverse=True)
rep['layout_vs_exact_static_worst'] = diffs[:10]   # reported, not fatal: layout-exact.json supersedes the decomposition

# ---------------------------------------------------------------- 2 link the set, re-parent props onto it
keep_groups = {g: v for g, v in assets['groups'].items()}
keep = {n for v in keep_groups.values() for n in v['members']}
assert all(n in bpy.data.objects for n in keep), [n for n in keep if n not in bpy.data.objects]
sys.path.insert(0, os.path.join(ROOT, 'kit'))
import asset_place  # noqa: E402
set_lib = os.path.join(ROOT, sets['library']['path'])
# U1-SESSION1-FIX (Dec 25 00:40): a collection only *loaded* with libraries.load(link=True) is in no view layer, so the
# depsgraph never evaluates its objects and their matrix_world reads identity (measured: session 1 failed with
# d = 3.530812 = CRT | glass world X exactly; identity explains all 4 parents, plain Python on dump-fix1).
# Professional method: instance the linked set in the scene the way a shot does (kit/asset_place.link_static_set,
# Blender manual Link & Append: linked collections are added to the scene to be used), call view_layer.update()
# (Blender Python API gotcha 'No updates after setting values'), and compare *evaluated* matrices
# (Depsgraph.evaluated_get). The set stays linked in the library's scene so the props' parent references to the
# linked set objects are kept (same library, deduplicated when the shot links the set).
set_coll = asset_place.link_static_set(bpy.context.scene, set_lib, sets['library']['collection'])
bpy.context.view_layer.update()
dg = bpy.context.evaluated_depsgraph_get()
EV = lambda o: o.evaluated_get(dg).matrix_world.copy()
MD = lambda A, B: max(abs(a - b) for ra, rb in zip(A, B) for a, b in zip(ra, rb))
linked = {o.name: o for o in set_coll.all_objects}
reparented, before = [], {}
for n in sorted(keep):
    ob = bpy.data.objects[n]
    p = ob.parent
    if p is not None and p.name not in keep:
        lp = linked.get(p.name)
        assert lp is not None, ('prop parent not in the linked set', n, p.name)
        d = MD(EV(p), EV(lp))
        assert d < 1e-5, ('linked set parent moved', p.name, d)
        before[n] = EV(ob); mpi = ob.matrix_parent_inverse.copy()
        ob.parent = lp; ob.matrix_parent_inverse = mpi
        reparented.append([n, p.name, d])
bpy.context.view_layer.update()
dg = bpy.context.evaluated_depsgraph_get()
for r in reparented:
    dw = MD(before[r[0]], EV(bpy.data.objects[r[0]]))
    assert dw < 1e-5, ('prop moved when re-parented', r[0], dw)
    r.append(dw)
rep['reparented'] = reparented   # [prop, parent, parent diff, prop world diff after re-parent]

# ---------------------------------------------------------------- 3 remove everything that is not a Unit 1 prop
removed = 0
for ob in list(bpy.data.objects):
    if ob.library is None and ob.name not in keep:
        bpy.data.objects.remove(ob, do_unlink=True); removed += 1
rep['removed_objects'] = removed
sc = bpy.context.scene
if sc.sequence_editor:
    sc.sequence_editor_clear()

# ---------------------------------------------------------------- 4 strip actions
stripped = 0
for ob in bpy.data.objects:
    if ob.library:
        continue
    for idb in (ob, ob.data, getattr(ob.data, 'shape_keys', None)):
        if idb is not None and getattr(idb, 'library', None) is None and idb.animation_data:
            idb.animation_data_clear(); stripped += 1
for m in bpy.data.materials:
    if m.library is None and m.node_tree and m.node_tree.animation_data:
        m.node_tree.animation_data_clear(); stripped += 1
rep['stripped_animdata'] = stripped

# ---------------------------------------------------------------- 4b rigs + object-data controls live IN the asset
# U1-SMOKE-CURVE (Dec 25 00:55): smoke S1 found the stroke's Curve NOT overridden in the shot. Cause: an override
# hierarchy only uses Collections/Objects as boundary IDs and overrides obdata only when it sits *between* two
# overridden IDs (Blender lib_override.cc: "We tag all intermediary data-blocks in-between two overridden ones (e.g.
# if a shape-key has a driver using an armature object's bone, we need to override the shape-key/obdata...)").
# A plain curve is a leaf -> stays linked -> drivers/keys put on it by the shot live only in memory and are lost.
# Professional fix (Blender Studio: the rig is part of the asset, the shot keys its controls; manual Library
# Overrides > Drivers / Animation & Overrides): build the drivers here, reading a property on the object. Then the
# curve depends on an overridden object, is overridden automatically, and its driver target is remapped.
import rigs  # noqa: E402
anim = J('anim')
pencil = json.load(open(os.path.join(ROOT, 'unit1-fix2', 'spec', 'u1-pencil-path.json')))
for k in ('stroke', 'pencil', 'tilt_child'):
    assert pencil[k] in keep, ('pencil rig object not in the prop library', pencil[k])
rigs.stroke_follower_rig(sc, pencil)
exposed_data = []
for ch in anim['channels'] + anim['static']:
    if ch['owner_kind'] != 'DATA' or ch['owner'] not in keep or ch.get('replaced_by'):
        continue
    ob = bpy.data.objects[ch['owner']]
    assert ob.library is None and ob.data.library is None, ch['owner']
    exposed_data.append([ch['owner'], ch['path'], ch['index'], rigs.expose_data_channel(ob, ch['path'], ch['index'])])
rep['pencil_rig'] = 'kit/rigs.stroke_follower_rig (library side)'
rep['exposed_data_channels'] = exposed_data
print('SESSION1 4b rigs: pencil rig + %d object-data controls' % len(exposed_data), flush=True)

# ---------------------------------------------------------------- 5 expose animated inputs of prop materials
prop_mats = {s.material.name for n in keep for s in bpy.data.objects[n].material_slots if s.material and s.material.library is None}
exposed, for_set = [], []
for ch in look['params']:
    if ch.get('replaced_by'):
        continue
    mname, node, inp, idx = ch['prop'].split('|', 1)[1].rsplit('|', 3)
    if mname not in prop_mats:
        for_set.append(ch['prop']); continue
    m = bpy.data.materials[mname]; nt = m.node_tree
    sock = nt.nodes[node].inputs[int(inp)]
    assert not sock.is_linked and int(idx) == 0, ('cannot expose', ch['prop'])
    rest = float(sock.default_value)
    at = nt.nodes.new('ShaderNodeAttribute'); at.attribute_type = 'VIEW_LAYER'; at.attribute_name = ch['prop']
    at.name = at.label = 'U1 look | %s %d' % (node, int(inp))
    add = nt.nodes.new('ShaderNodeMath'); add.operation = 'ADD'; add.name = add.label = 'U1 look | rest + offset'
    nt.links.new(at.outputs['Fac'], add.inputs[0]); add.inputs[1].default_value = rest
    nt.links.new(add.outputs['Value'], sock)
    exposed.append([ch['prop'], rest])
rep['exposed_prop_params'] = exposed
rep['set_params_for_set_worker'] = for_set

# ---------------------------------------------------------------- 6 collections, save
for c in list(bpy.data.collections):
    if c.library is None:
        bpy.data.collections.remove(c)
top = bpy.data.collections.new('Unit 1 props'); sc.collection.children.link(top)
for g, v in keep_groups.items():
    c = bpy.data.collections.new(v['collection']); top.children.link(c)
    for n in v['members']:
        ob = bpy.data.objects[n]
        for uc in list(ob.users_collection):
            uc.objects.unlink(ob)
        c.objects.link(ob)
    c.asset_mark()
bpy.data.orphans_purge(do_local_ids=True, do_linked_ids=False, do_recursive=True)
local = [o.name for o in bpy.data.objects if o.library is None]
assert sorted(local) == sorted(keep), (len(local), len(keep))
assert not [a.name for a in bpy.data.actions if a.users and a.library is None], 'actions left'
rep['collections'] = {v['collection']: len(v['members']) for v in keep_groups.values()}
# fonts absolute kit paths: a '//' path is relative to the open FIX1
# file and save remapped DM Mono to a missing unit1-ravi-v5 path
# (U2-BUILDER-STATIC-PLACE, Dec 25 2026); save's relative remap turns
# the absolute kit path into the correct relative path from OUT.
rep['fonts'] = asset_place.repoint_fonts_to_kit(
    [f for f in bpy.data.fonts if f.library is None],
    os.path.join(ROOT, 'kit', 'fonts'))
os.makedirs(os.path.dirname(OUT), exist_ok=True)
bpy.ops.wm.save_as_mainfile(filepath=OUT, compress=True, relative_remap=True, copy=True)
rep['out'] = OUT; rep['sha256'] = hashlib.sha256(open(OUT, 'rb').read()).hexdigest()
json.dump(rep, open(REPORT, 'w'), indent=1)
print('SESSION1 EXTRACT OK', json.dumps({k: rep[k] for k in ('removed_objects', 'stripped_animdata', 'collections')}))
