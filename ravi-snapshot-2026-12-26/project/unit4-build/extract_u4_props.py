"""U4-ASSETS extraction session: v3 -> unit4-build/assets/u4_props.blend.

Run ONLY in an admitted Blender session (blender.lock held), e.g.:
  SZ_ADMITTED=U4-ASSETS blender -b <Picture-04-Ravi-v3.blend> \
      --factory-startup -t 1 --python-exit-code 1 -P unit4-build/extract_u4_props.py
Refuses without SZ_ADMITTED=U4-ASSETS. Never saves over v3 (asserts output path
differs and the v3 SHA-256 is unchanged before/after).

Port of unit3-build/extract_u3_props.py (U3-ASSETS, reviewed). Differences:
- Group membership and exclusions come from unit4-build/assets/groups.json +
  u4-props-census.json written by classify_u4_props.py (plain Python on the
  accepted v3 dump); U4 spec files do not exist yet (U4-SPEC-FILL copies
  groups.json into spec/assets.json). This session asserts the census matches
  the open file exactly (names, types, parents) before touching anything.
- Exclusions (kit builds them; arrow_layer refuses them carried in by name):
  13 boat arrow rigs Vector/Length/Head/Shaft | <boat> + their Arrowhead.0NN;
  v3 grid root, divisions, Major axis bars, origin pins (v6_grid_carried);
  leaders/tethers ('Leader | *', 'B035 | Tether', 'B039 | Fine leader *' with
  their thread/filament meshes incl. Clear plate copies) for kit/leader_rig.
  Story arrowheads of the B036 speed axis / B045 size-speed are KEPT.
  History axis / Size axis / Origin (under the v3 grid root) are kept and
  re-parented onto the 03.02 origin, world preserved (U3 precedent).
- 'Dissolve | linked surfaces' Clear plate copies are not carried: they live
  only in view layer 'Under the prints', which the composite never shows
  (Mix Fac constant 0, no compositor fcurves) -- asserted live here too.
- Fade preparation: no U4 fades.json yet, so EVERY material of a kept prop
  gets kit/fades.ensure_fade_material (Fac 0 = solid, picture unchanged) and
  every kept object gets sz_fade=0.0 (ensure_fade_property), so any fade group
  U4-SPEC-FILL declares binds without re-extraction.
- Look preparation: groups.json look_prep (U3 look.json prop rule from
  keys-v3) -> kit build_unit.ensure_look_input on materials with a kept user.
- Camera-parented props (B040, B040 | Photograph, Flash): parent cleared,
  stored basis kept (U3 B033/Flash precedent); GEN re-parents to the built
  camera by layout parent name.
- Set-parented props re-parented onto the linked kit/workshop_set.blend
  (asset_place.reparent_props_to_linked_set); the set is linked, never copied;
  the LANGUAGE MODELS sign rides the linked set.
Writes unit4-build/proof/u4-assets-extract.json.
"""
import hashlib
import json
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ADIR = os.path.join(ROOT, 'unit4-build/assets')
OUT = os.path.join(ADIR, 'u4_props.blend')
PROOF = os.path.join(ROOT, 'unit4-build/proof/u4-assets-extract.json')
SRC_SHA = 'e6ecc3aafe98557c0d0aa69472a14cc98b487729cd687cd3354fb0f38dc24901'
SET_LIB, SET_COLL = 'kit/workshop_set.blend', 'Workshop set'   # unit3 spec/sets.json library
GRID_STORY_PARENT = '03.02   /   Size and history \u2022 origin'


def sha(path):
    h = hashlib.sha256()
    with open(path, 'rb') as f:
        for chunk in iter(lambda: f.read(1 << 20), b''):
            h.update(chunk)
    return h.hexdigest()


def main():
    assert os.environ.get('SZ_ADMITTED') == 'U4-ASSETS', \
        'refusing: extraction runs only in an admitted session (SZ_ADMITTED=U4-ASSETS)'
    import bpy
    from mathutils import Matrix
    sys.path.insert(0, os.path.join(ROOT, 'kit'))
    import asset_place
    import fades as kit_fades
    import build_unit as kit_build

    src = bpy.data.filepath
    assert src and os.path.abspath(src) != os.path.abspath(OUT), 'output must differ from v3'
    assert sha(src) == SRC_SHA, 'source is not the accepted v3 blend'
    G = json.load(open(os.path.join(ADIR, 'groups.json')))
    C = json.load(open(os.path.join(ADIR, 'u4-props-census.json')))
    assert G['source_sha256'] == C['source_sha256'] == SRC_SHA
    rows = C['rows']
    # --- census must describe exactly this file
    live = {o.name: o for o in bpy.data.objects}
    assert set(live) == set(rows), ('census != file objects', sorted(set(live) ^ set(rows))[:8])
    for n, r in rows.items():
        o = live[n]
        assert o.type == r['type'], (n, o.type, r['type'])
        assert (o.parent.name if o.parent else None) == r['parent'], (n, 'parent')
    groups = G['groups']
    keep = {n for v in groups.values() for n in v['members']}
    assert len(keep) == sum(len(v['members']) for v in groups.values()), 'member in two groups'
    assert keep == {n for n, r in rows.items() if r['group'].startswith('u4_props:')}

    # --- composite really never shows 'Under the prints' (classifier assumption, live)
    scene = bpy.context.scene
    nt = scene.node_tree
    assert nt is not None
    mix = [n for n in nt.nodes if n.bl_idname == 'CompositorNodeMixRGB']
    assert len(mix) == 1 and not mix[0].inputs[0].is_linked and mix[0].inputs[0].default_value == 0.0, \
        'compositor Mix Fac not constant 0'
    fcs = [fc for fc in (nt.animation_data.action.fcurves if nt.animation_data and nt.animation_data.action else [])]
    drv = list(nt.animation_data.drivers) if nt.animation_data else []
    assert not fcs and not drv, ('compositor animated/driven', len(fcs), len(drv))
    rl1 = mix[0].inputs[1].links[0].from_node
    assert rl1.bl_idname == 'CompositorNodeRLayers' and rl1.layer == 'ViewLayer', rl1.layer

    scene.frame_set(1)
    bpy.context.view_layer.update()

    def ev(o):
        dg = bpy.context.evaluated_depsgraph_get()
        return o.evaluated_get(dg).matrix_world.copy()

    def md(a, b):
        return max(abs(x - y) for ra, rb in zip(a, b) for x, y in zip(ra, rb))

    # --- kept props whose parent is not kept
    reparented, camera_cleared = [], []
    for n in sorted(keep):
        ob = live[n]
        p = ob.parent
        if p is None or p.name in keep:
            continue
        pg = rows[p.name]['group']
        if p.type == 'CAMERA':
            assert ob.matrix_parent_inverse.is_identity, ('camera child mpi not identity', n)
            ob.parent = None
            camera_cleared.append(n)
            continue
        if pg == 'excluded:kit_built':
            assert n in ('History axis', 'Size axis', 'Origin'), ('unplanned kept child of excluded', n, p.name)
            np_ = live[GRID_STORY_PARENT]
            assert GRID_STORY_PARENT in keep
            before = ev(ob)
            pbasis = p.matrix_world.to_3x3()
            norms = [pbasis.col[i].length for i in range(3)]
            assert min(norms) > 1e-3, ('grid root at pop scale on f1; U3 world-preserve rule does not apply', norms)
            mpi = np_.matrix_world.inverted() @ p.matrix_world @ ob.matrix_parent_inverse
            ob.parent = np_
            ob.matrix_parent_inverse = mpi
            bpy.context.view_layer.update()
            dw = md(before, ev(ob))
            assert dw < 1e-5, ('prop moved when re-parented off excluded parent', n, dw)
            reparented.append([n, p.name, GRID_STORY_PARENT, dw, 'world-preserved'])
            continue
        assert pg == 'static_set', ('kept prop parent neither camera, excluded nor set', n, p.name, pg)

    set_reparented = asset_place.reparent_props_to_linked_set(
        scene, keep, os.path.join(ROOT, SET_LIB), SET_COLL)
    assert {r[0] for r in set_reparented} == {
        n for n in keep if live[n].parent is not None and live[n].parent.library is not None}, set_reparented
    sign = [o for o in bpy.data.objects if o.name == 'B007 | LANGUAGE MODELS' and o.library is not None]
    assert len(sign) == 1, 'LANGUAGE MODELS sign not in the linked set'

    # --- arrow/leader materials ride the library with a fake user (U3-ASSETS-ARROW-MATERIALS:
    # kit/arrow_layer.resolve_material needs exactly one of each in the shot; the rigs are kit-built)
    arrow_mats = sorted({sl.material.name for n, r in rows.items()
                         if r['group'] == 'excluded:kit_built'
                         and (r['why'].startswith('boat arrow rig') or r['why'].startswith('leader/tether'))
                         for sl in live[n].material_slots if sl.material})
    kept_mats = {sl.material.name for n in keep for sl in live[n].material_slots if sl.material}
    arrow_only = [m for m in arrow_mats if m not in kept_mats]
    for m in arrow_only:
        bpy.data.materials[m].use_fake_user = True

    # --- strip animation, delete non-kept, regroup
    stripped = 0
    for ob in bpy.data.objects:
        if ob.library is not None:
            continue
        for idb in (ob, ob.data, getattr(ob.data, 'shape_keys', None)):
            if idb is not None and getattr(idb, 'library', None) is None and idb.animation_data:
                idb.animation_data_clear()
                stripped += 1
    for ob in list(bpy.data.objects):
        if ob.library is None and ob.name not in keep:
            bpy.data.objects.remove(ob, do_unlink=True)
    for coll in list(bpy.data.collections):
        if coll.library is None:
            bpy.data.collections.remove(coll)
    if scene.sequence_editor:
        scene.sequence_editor_clear()
    root_spec = G['animated_root']
    root_groups = root_spec['groups']
    assert sorted(root_groups) == sorted(g for g, v in groups.items() if v['animated'])
    root_coll = bpy.data.collections.new(root_spec['collection'])
    scene.collection.children.link(root_coll)
    kept_by_group = {}
    for g, v in sorted(groups.items()):
        coll = bpy.data.collections.new(v['collection'])
        (root_coll if g in root_groups else scene.collection).children.link(coll)
        kept_by_group[g] = list(v['members'])
        for n in v['members']:
            coll.objects.link(bpy.data.objects[n])
    assert {o.name for o in bpy.data.objects if o.library is None} == keep
    root_members = {n for g in root_groups for n in kept_by_group[g]}
    assert {o.name for o in root_coll.all_objects} == root_members
    assert len(root_coll.all_objects) == len(root_members)

    # --- fonts absolute kit paths
    fonts = asset_place.repoint_fonts_to_kit(
        [f for f in bpy.data.fonts if f.library is None], os.path.join(ROOT, 'kit/fonts'))

    # --- fade preparation: every kept object + every material of a kept object
    fade_props, fade_mats = {}, {}
    for n in sorted(keep):
        ob = bpy.data.objects[n]
        fade_props[n] = kit_fades.ensure_fade_property(ob)
        for slot in ob.material_slots:
            m = slot.material
            if m and m.library is None and m.name not in fade_mats:
                fade_mats[m.name] = kit_fades.ensure_fade_material(m) if m.node_tree else 'no-node-tree'
    assert all(v in ('added', 'present') or v.startswith('repaired:') for v in fade_props.values()), fade_props
    fade_unprepared = sorted(k for k, v in fade_mats.items() if v not in ('added', 'present'))

    # --- look preparation (groups.json look_prep)
    lp = G['look_prep']
    lg = {}
    for p in lp['params']:
        lg.setdefault((p['owner'], p['node'], p['input']), {})[p['index']] = dict(prop=p['prop'])
    look_done = {}
    for (owner, node, inp), group in sorted(lg.items()):
        mat = bpy.data.materials.get(owner)
        assert mat is not None and mat.library is None, ('look material missing', owner)
        assert mat.users > 0, ('look material orphaned before save', owner)
        got = kit_build.ensure_look_input(mat, node, inp, group)
        look_done['%s|%s|%d' % (owner, node, inp)] = sorted(prop for prop, _r in got.values())
    for mat in bpy.data.materials:
        if mat.library is None and mat.node_tree and mat.node_tree.animation_data:
            mat.node_tree.animation_data_clear()
        if mat.library is None and mat.animation_data:
            mat.animation_data_clear()

    labels = []
    for n in sorted(keep):
        ob = bpy.data.objects[n]
        if ob.type == 'FONT':
            labels.append(dict(object=n, body=ob.data.body,
                               font=ob.data.font.name if ob.data.font else None,
                               size=ob.data.size, scale=[float(s) for s in ob.scale],
                               parent=ob.parent.name if ob.parent else None))
    images = [dict(name=im.name, filepath=im.filepath, packed=bool(im.packed_file), users=im.users)
              for im in bpy.data.images if im.library is None]
    for im in images:
        if im['users'] > 0 and im['filepath']:
            assert im['packed'] or os.path.isfile(bpy.path.abspath(im['filepath'])), \
                ('image neither packed nor resolvable', im)

    bpy.data.orphans_purge(do_local_ids=True, do_linked_ids=False, do_recursive=True)
    assert {o.name for o in bpy.data.objects if o.library is None} == keep, 'orphan purge removed a kept prop'
    for m in arrow_mats:
        assert bpy.data.materials.get(m) is not None, ('arrow/leader material purged', m)
    for owner, _n, _i in lg:
        m = bpy.data.materials.get(owner)
        assert m is not None and m.users > 0, ('look owner purged', owner)
    os.makedirs(ADIR, exist_ok=True)
    bpy.ops.wm.save_as_mainfile(filepath=OUT, compress=True, relative_remap=True)
    assert sha(src) == SRC_SHA, 'v3 changed during extraction'
    proof = dict(
        job='U4-ASSETS', source=src, source_sha256=SRC_SHA, source_sha256_after=sha(src),
        output=OUT, output_sha256=sha(OUT), census_objects=len(rows), census_summary=C['summary'],
        kept=len(keep), excluded=G['excluded_kit_built'],
        collections={g: dict(collection=groups[g]['collection'], kept=len(kept_by_group[g]))
                     for g in sorted(groups)},
        animated_root=dict(collection=root_spec['collection'], groups=sorted(root_groups),
                           objects=len(root_members)),
        stripped_animdata=stripped, reparented_off_excluded=reparented,
        reparented_to_linked_set=set_reparented, camera_parent_cleared=camera_cleared,
        fonts=fonts, images=images, labels=len(labels), label_census=labels,
        fade_properties=len(fade_props), fade_materials=fade_mats, fade_unprepared=fade_unprepared,
        arrow_leader_materials=arrow_mats, arrow_only_fake_user=arrow_only,
        look_inputs=len(look_done), look_materials_no_kept_user=lp['materials_no_kept_user'],
        linked_set=dict(path=SET_LIB, collection=SET_COLL, sign='B007 | LANGUAGE MODELS (linked)'))
    os.makedirs(os.path.dirname(PROOF), exist_ok=True)
    json.dump(proof, open(PROOF, 'w'), indent=1, ensure_ascii=False)
    print('U4-ASSETS EXTRACT OK kept', len(keep), 'excluded', len(G['excluded_kit_built']),
          'labels', len(labels), 'fade_mats', len(fade_mats), 'fade_unprepared', len(fade_unprepared),
          'look_inputs', len(look_done), 'arrow_mats', len(arrow_mats), 'arrow_only', len(arrow_only), 'set_reparented', len(set_reparented))


if __name__ == '__main__':
    main()
