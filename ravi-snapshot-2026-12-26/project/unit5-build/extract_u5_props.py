"""U5-PROPS-LIB extraction: u5-v7-build-ref.blend -> unit5-build/assets/u5_props.blend.

Run ONLY in an admitted Blender session (blender.lock held):
  SZ_ADMITTED=U5-PROPS-LIB flock -w 900 render-slot/blender.lock \
    ~/workspace/tools/blender-4.3.2/blender -b unit5-build/ref/u5-v7-build-ref.blend \
    --factory-startup -t 1 --python-exit-code 1 -P unit5-build/extract_u5_props.py
Refuses without SZ_ADMITTED=U5-PROPS-LIB; source SHA asserted before/after,
never saved over.

Port of unit4-build/extract_u4_props.py (reviewed pattern). Unit 5 deltas:
- Membership is spec/assets.json groups (27 groups, 145 members = 143 library
  objects + 2 tags); layout.json objects must equal the member set exactly.
- No workshop set (computer space, sets.library null): nothing linked in.
- Rest transforms + colour + hide flags come from spec/layout.json (GEN film
  frame, F1-rotated), parents cleared (layout parent is null for every member);
  geometry/materials from the v7 reference. No actions carried.
- Fade preparation (F13 exits fade): sz_fade=0 on every kept object and
  kit/fades.ensure_fade_material on every kept material (Fac 0 = solid).
- Materials used only by excluded (kit-built arrow) objects ride with a fake
  user, U4 precedent, so U5-ARROW-3D can link them by name.
- Fonts: kit/fonts basename repoint (asset_place.repoint_fonts_to_kit) where
  the kit holds the file; a font the kit does not hold (WorkshopSerif-Bold)
  is copied byte-exact from its resolved source path into assets/fonts/ and
  pointed there -- never substituted with a different font file. A packed
  font needs no path. Anything else refuses by name.
- F7: hearth/pill sizes are world-unit scale keys already in spec anim/layout
  (no camera input); pill facing constraint has no consumer in the loaded
  spec (constraints [] in layout, no labels layer) and a library constraint
  cannot target the shot camera -- named in the proof, owner U5-CAM-RIG.
Writes unit5-build/proof/u5-props-extract.json.
"""
import hashlib
import json
import os
import shutil
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ADIR = os.path.join(ROOT, 'unit5-build/assets')
OUT = os.path.join(ADIR, 'u5_props.blend')
PROOF = os.path.join(ROOT, 'unit5-build/proof/u5-props-extract.json')
SRC_SHA = 'a7a5befe96f026cbc679d2b15d8162eaad75a566bf7f56b7c10139fecc625a7b'


def sha(path):
    h = hashlib.sha256()
    with open(path, 'rb') as f:
        for chunk in iter(lambda: f.read(1 << 20), b''):
            h.update(chunk)
    return h.hexdigest()


def main():
    assert os.environ.get('SZ_ADMITTED') == 'U5-PROPS-LIB', \
        'refusing: extraction runs only in an admitted session (SZ_ADMITTED=U5-PROPS-LIB)'
    import bpy
    sys.path.insert(0, os.path.join(ROOT, 'kit'))
    import asset_place
    import fades as kit_fades

    src = bpy.data.filepath
    assert src and os.path.abspath(src) != os.path.abspath(OUT), 'output must differ from source'
    assert sha(src) == SRC_SHA, 'source is not the accepted v7 build reference'
    A = json.load(open(os.path.join(ROOT, 'unit5-build/spec/assets.json')))
    lay = json.load(open(os.path.join(ROOT, 'unit5-build/spec/layout.json')))['objects']
    groups = A['groups']
    keep = [n for v in groups.values() for n in v['members']]
    assert len(keep) == len(set(keep)), 'member in two groups'
    keep = set(keep)
    assert keep == set(lay), ('assets members != layout objects',
                              sorted(keep ^ set(lay))[:8])
    live = {o.name: o for o in bpy.data.objects}
    missing = sorted(keep - set(live))
    assert not missing, ('spec member missing from reference', missing)
    for n in sorted(keep):
        o, r = live[n], lay[n]
        assert o.type == r['type'], (n, o.type, r['type'])
        assert not o.constraints, ('kept object carries constraints, layout declares none', n)
        assert not o.modifiers, ('kept object carries modifiers, layout declares none', n)
        assert r['parent'] is None, ('layout parent not null', n, r['parent'])

    scene = bpy.context.scene
    scene.frame_set(1)
    bpy.context.view_layer.update()
    parents_before = {n: (live[n].parent.name if live[n].parent else None) for n in sorted(keep)}

    # materials used only by excluded objects ride with a fake user (arrow builder)
    kept_mats = {sl.material.name for n in keep for sl in live[n].material_slots if sl.material}
    excl_mats = sorted({sl.material.name for n, o in live.items() if n not in keep
                        for sl in o.material_slots if sl.material})
    excl_only = [m for m in excl_mats if m not in kept_mats]
    for m in excl_only:
        bpy.data.materials[m].use_fake_user = True

    # strip animation everywhere local, delete non-kept, regroup
    stripped = 0
    for ob in bpy.data.objects:
        if ob.library is not None:
            continue
        for idb in (ob, ob.data, getattr(ob.data, 'shape_keys', None)):
            if idb is not None and getattr(idb, 'library', None) is None and idb.animation_data:
                idb.animation_data_clear()
                stripped += 1
    for mat in bpy.data.materials:
        if mat.library is None and mat.node_tree and mat.node_tree.animation_data:
            mat.node_tree.animation_data_clear()
        if mat.library is None and mat.animation_data:
            mat.animation_data_clear()
    for ob in list(bpy.data.objects):
        if ob.library is None and ob.name not in keep:
            bpy.data.objects.remove(ob, do_unlink=True)
    for coll in list(bpy.data.collections):
        if coll.library is None:
            bpy.data.collections.remove(coll)
    if scene.sequence_editor:
        scene.sequence_editor_clear()
    root_spec = A['animated_root']
    root_groups = root_spec['groups']
    assert sorted(root_groups) == sorted(g for g, v in groups.items() if v['animated'])
    root_coll = bpy.data.collections.new(root_spec['collection'])
    scene.collection.children.link(root_coll)
    for g, v in sorted(groups.items()):
        coll = bpy.data.collections.new(v['collection'])
        (root_coll if g in root_groups else scene.collection).children.link(coll)
        for n in v['members']:
            coll.objects.link(bpy.data.objects[n])
    assert {o.name for o in bpy.data.objects if o.library is None} == keep
    root_members = {n for g in root_groups for n in groups[g]['members']}
    assert {o.name for o in root_coll.all_objects} == root_members
    assert len(root_coll.all_objects) == len(root_members)

    # rest state from spec layout (GEN film frame); parents cleared
    for n in sorted(keep):
        ob, r = bpy.data.objects[n], lay[n]
        ob.parent = None
        ob.matrix_parent_inverse.identity()
        ob.rotation_mode = r['rot_mode']
        ob.location = r['loc']
        if r['rot_mode'] == 'QUATERNION':
            ob.rotation_quaternion = r['rot_quaternion']
        ob.scale = r['scale']
        ob.color = r['color']
        ob.hide_render = bool(r['hide_render'])
        ob.hide_viewport = bool(r['hide_viewport'])

    # fonts: kit repoint where held, else byte-exact copy beside the library
    fonts_out, fonts_copied = [], []
    os.makedirs(os.path.join(ADIR, 'fonts'), exist_ok=True)
    for f in [f for f in bpy.data.fonts if f.library is None]:
        if f.filepath == '<builtin>' or f.packed_file:
            fonts_out.append([f.name, f.filepath, 'packed' if f.packed_file else 'builtin'])
            continue
        base = os.path.basename(f.filepath)
        kit_path = os.path.join(ROOT, 'kit/fonts', base)
        if base and os.path.isfile(kit_path):
            f.filepath = kit_path
            fonts_out.append([f.name, base, 'kit'])
            continue
        resolved = os.path.normpath(bpy.path.abspath(f.filepath))
        if not os.path.isfile(resolved):
            # layout font_path is relative to the original v7 blend; try the
            # same tail under the project (exact basename, named in proof)
            tail = f.filepath.replace('//', '').split('/')
            cands = []
            for dp, _dn, fn in os.walk(os.path.join(ROOT, 'unit5-ravi-v1')):
                if base in fn:
                    cands.append(os.path.join(dp, base))
            assert len(cands) == 1, ('font source not resolvable', f.name, f.filepath, cands)
            resolved = cands[0]
        dst = os.path.join(ADIR, 'fonts', base)
        shutil.copyfile(resolved, dst)
        assert sha(dst) == sha(resolved)
        f.filepath = dst
        fonts_copied.append([f.name, base, resolved, sha(dst)])
        fonts_out.append([f.name, base, 'copied-beside-library'])

    # fade preparation
    fade_props, fade_mats = {}, {}
    for n in sorted(keep):
        ob = bpy.data.objects[n]
        fade_props[n] = kit_fades.ensure_fade_property(ob)
        for slot in ob.material_slots:
            m = slot.material
            if m and m.library is None and m.name not in fade_mats:
                fade_mats[m.name] = kit_fades.ensure_fade_material(m) if m.node_tree else 'no-node-tree'
    assert all(v in ('added', 'present') or v.startswith('repaired:') for v in fade_props.values())
    fade_unprepared = sorted(k for k, v in fade_mats.items() if v not in ('added', 'present'))

    labels = [dict(object=n, body=bpy.data.objects[n].data.body,
                   font=bpy.data.objects[n].data.font.name if bpy.data.objects[n].data.font else None)
              for n in sorted(keep) if bpy.data.objects[n].type == 'FONT']
    images = [dict(name=im.name, filepath=im.filepath, packed=bool(im.packed_file), users=im.users)
              for im in bpy.data.images if im.library is None]
    for im in images:
        if im['users'] > 0 and im['filepath']:
            assert im['packed'] or os.path.isfile(bpy.path.abspath(im['filepath'])), \
                ('image neither packed nor resolvable', im)

    bpy.data.orphans_purge(do_local_ids=True, do_linked_ids=False, do_recursive=True)
    assert {o.name for o in bpy.data.objects if o.library is None} == keep, 'orphan purge removed a kept prop'
    for m in excl_mats:
        assert bpy.data.materials.get(m) is not None, ('excluded-object material purged', m)
    actions_left = [a.name for a in bpy.data.actions if a.library is None]
    assert not actions_left, ('actions carried into library', actions_left[:8])
    os.makedirs(ADIR, exist_ok=True)
    bpy.ops.wm.save_as_mainfile(filepath=OUT, compress=True, relative_remap=True)
    assert sha(src) == SRC_SHA, 'source changed during extraction'
    proof = dict(
        job='U5-PROPS-LIB', source=src, source_sha256=SRC_SHA, source_sha256_after=sha(src),
        output=OUT, output_sha256=sha(OUT), kept=len(keep),
        collections={g: dict(collection=groups[g]['collection'], kept=len(groups[g]['members']))
                     for g in sorted(groups)},
        animated_root=dict(collection=root_spec['collection'], groups=sorted(root_groups),
                           objects=len(root_members)),
        parents_before={n: p for n, p in parents_before.items() if p},
        stripped_animdata=stripped, fonts=fonts_out, fonts_copied=fonts_copied,
        images=images, labels=labels,
        fade_properties=len(fade_props), fade_materials=fade_mats,
        fade_unprepared=fade_unprepared,
        excluded_materials=excl_mats, excluded_only_fake_user=excl_only,
        actions_left=actions_left,
        f7='hearth/pill sizes are world-unit scale keys in spec layout/anim; '
           'pill facing constraint has no consumer in the loaded spec '
           '(layout constraints []), owner U5-CAM-RIG')
    os.makedirs(os.path.dirname(PROOF), exist_ok=True)
    json.dump(proof, open(PROOF, 'w'), indent=1, ensure_ascii=False)
    print('U5-PROPS-LIB EXTRACT OK kept', len(keep), 'groups', len(groups),
          'labels', len(labels), 'fade_mats', len(fade_mats),
          'fade_unprepared', len(fade_unprepared), 'fonts_copied', len(fonts_copied),
          'excl_only_mats', len(excl_only))


if __name__ == '__main__':
    main()
