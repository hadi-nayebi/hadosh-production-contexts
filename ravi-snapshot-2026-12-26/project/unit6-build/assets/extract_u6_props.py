"""U6-PROPS-LIB-2 extraction: u6-v5g-build-ref.blend -> unit6-build/assets/u6_props.blend.

Run ONLY in an admitted Blender session (blender.lock held):
  SZ_ADMITTED=U6-PROPS-LIB-2 flock -w 1800 render-slot/blender.lock \
    ~/workspace/tools/blender-4.3.2/blender -b unit6-build/ref/u6-v5g-build-ref.blend \
    --factory-startup -t 1 --python-exit-code 1 -P unit6-build/assets/extract_u6_props.py
Refuses without SZ_ADMITTED=U6-PROPS-LIB-2; source SHA asserted before/after, never saved over.

Port of unit5-build/extract_u5_props.py (reviewed pattern). Unit 6 deltas:
- Membership is spec/assets.json groups exactly (30 groups, 243 members = full
  scope GEN 1-2323; layout.json objects must equal the member set).
- No workshop set (computer space, sets.library null): nothing linked in.
- Rest transforms + colour + hide flags from spec/layout.json, parents cleared
  (layout parent null for every member); geometry/materials/fonts from the v5g
  reference. No actions carried (anim comes from spec).
- Material/data rest values are set from fcurve evaluate(1) before animation
  is stripped (stored defaults are last-key end state, unit_upgrade skill).
- No fades.json in Unit 6 (fade is Object.color alpha keyed in anim.json), so
  no sz_fade wrap: wrapping the one shared material would change its shader.
- Constraints on kept objects (MF10 facing) cannot target the shot camera from
  a library: recorded in the proof by object/type/target and removed; the GEN
  builder / U6-CAM-RIG owns re-adding facing. Modifiers are geometry: kept,
  recorded.
- Materials used only by excluded (kit-built arrow) objects ride with a fake
  user, U4/U5 precedent, so the arrow builder can link them by name.
- Fonts: kit/fonts basename repoint where the kit holds the file; otherwise
  byte-exact copy from the resolved source into assets/fonts/, pointed there.
  Packed/builtin needs no path. Anything else refuses by name.
Writes unit6-build/assets/u6-props-extract.json.
"""
import hashlib
import json
import os
import re
import shutil
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
ADIR = os.path.join(ROOT, 'unit6-build/assets')
OUT = os.path.join(ADIR, 'u6_props.blend')
PROOF = os.path.join(ADIR, 'u6-props-extract.json')
SRC_SHA = 'ba0ea40b57107945fb393d0e44c7dd88a253a76d6b8dc5490d1daff7dd7d0652'


def sha(path):
    h = hashlib.sha256()
    with open(path, 'rb') as f:
        for chunk in iter(lambda: f.read(1 << 20), b''):
            h.update(chunk)
    return h.hexdigest()


def set_fcurve_rest(idb):
    """Set every animated property on idb to its frame-1 fcurve value."""
    ad = getattr(idb, 'animation_data', None)
    if not ad or not ad.action:
        return 0
    n = 0
    for fc in ad.action.fcurves:
        val = fc.evaluate(1)
        path, idx = fc.data_path, fc.array_index
        # resolve parent chain: attr, attr["key"], attr[0] segments
        parts = re.findall(r'([A-Za-z_][A-Za-z0-9_]*)|\["([^"]+)"\]|\[(\d+)\]', path)
        target = idb
        try:
            for attr, key, num in parts[:-1]:
                target = getattr(target, attr) if attr else target[key if key else int(num)]
            attr, key, num = parts[-1]
            if attr:
                cur = getattr(target, attr)
                if idx and hasattr(cur, '__len__'):
                    cur = list(cur); cur[idx] = val; setattr(target, attr, cur)
                elif hasattr(cur, '__len__') and not isinstance(cur, str):
                    cur = list(cur); cur[idx] = val; setattr(target, attr, cur)
                else:
                    setattr(target, attr, val)
            else:
                k = key if key else int(num)
                cur = target[k]
                if hasattr(cur, '__len__') and not isinstance(cur, str):
                    cur = list(cur); cur[idx] = val; target[k] = cur
                else:
                    target[k] = val
            n += 1
        except Exception as e:  # named, never silent
            raise AssertionError(('cannot set frame-1 rest', idb.name, path, idx, repr(e)))
    return n


def main():
    assert os.environ.get('SZ_ADMITTED') == 'U6-PROPS-LIB-2', \
        'refusing: extraction runs only in an admitted session (SZ_ADMITTED=U6-PROPS-LIB-2)'
    import bpy
    src = bpy.data.filepath
    assert src and os.path.abspath(src) != os.path.abspath(OUT), 'output must differ from source'
    assert sha(src) == SRC_SHA, 'source is not the accepted v5g build reference'
    A = json.load(open(os.path.join(ROOT, 'unit6-build/spec/assets.json')))
    lay = json.load(open(os.path.join(ROOT, 'unit6-build/spec/layout.json')))['objects']
    groups = A['groups']
    keep = [n for v in groups.values() for n in v['members']]
    assert len(keep) == len(set(keep)), 'member in two groups'
    keep = set(keep)
    assert keep == set(lay), ('assets members != layout objects', sorted(keep ^ set(lay))[:8])
    live = {o.name: o for o in bpy.data.objects}
    missing = sorted(keep - set(live))
    assert not missing, ('spec member missing from reference', missing)
    constraints, modifiers = {}, {}
    for n in sorted(keep):
        o, r = live[n], lay[n]
        assert o.type == r['type'], (n, o.type, r['type'])
        assert r['parent'] is None, ('layout parent not null', n, r['parent'])
        if o.constraints:
            constraints[n] = [dict(type=c.type, name=c.name,
                                   target=getattr(c, 'target', None).name
                                   if getattr(c, 'target', None) else None)
                              for c in o.constraints]
        if o.modifiers:
            modifiers[n] = [dict(type=m.type, name=m.name) for m in o.modifiers]

    scene = bpy.context.scene
    scene.frame_set(1)
    bpy.context.view_layer.update()
    parents_before = {n: (live[n].parent.name if live[n].parent else None) for n in sorted(keep)}

    kept_mats = {sl.material.name for n in keep for sl in live[n].material_slots if sl.material}
    excl_mats = sorted({sl.material.name for n, o in live.items() if n not in keep
                        for sl in o.material_slots if sl.material})
    excl_only = [m for m in excl_mats if m not in kept_mats]
    for m in excl_only:
        bpy.data.materials[m].use_fake_user = True

    # frame-1 rest for kept data + all surviving materials, then strip animation
    rest_set = 0
    for n in sorted(keep):
        if live[n].data is not None:
            rest_set += set_fcurve_rest(live[n].data)
    for mname in sorted(kept_mats | set(excl_only)):
        mat = bpy.data.materials[mname]
        rest_set += set_fcurve_rest(mat)
        if mat.node_tree:
            rest_set += set_fcurve_rest(mat.node_tree)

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
    for n in constraints:  # library cannot target the shot camera; proof names them
        live[n].constraints.clear()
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

    for n in sorted(keep):
        ob, r = bpy.data.objects[n], lay[n]
        ob.parent = None
        ob.matrix_parent_inverse.identity()
        ob.rotation_mode = r['rot_mode']
        ob.location = r['loc']
        if r['rot_mode'] == 'QUATERNION':
            ob.rotation_quaternion = r['rot_quaternion']
        elif 'rot_euler' in r:
            ob.rotation_euler = r['rot_euler']
        ob.scale = r['scale']
        ob.color = r['color']
        ob.hide_render = bool(r['hide_render'])
        ob.hide_viewport = bool(r['hide_viewport'])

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
            cands = []
            for sub in ('unit6-ravi-v2', 'work/cut16'):
                for dp, _dn, fn in os.walk(os.path.join(ROOT, sub)):
                    if base in fn:
                        cands.append(os.path.join(dp, base))
            assert cands, ('font source not resolvable', f.name, f.filepath)
            shas = {sha(c) for c in cands}
            assert len(shas) == 1, ('font candidates differ', f.name, cands)
            resolved = sorted(cands)[0]
        dst = os.path.join(ADIR, 'fonts', base)
        shutil.copyfile(resolved, dst)
        assert sha(dst) == sha(resolved)
        f.filepath = dst
        fonts_copied.append([f.name, base, resolved, sha(dst)])
        fonts_out.append([f.name, base, 'copied-beside-library'])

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
    libraries_left = [l.filepath for l in bpy.data.libraries]
    os.makedirs(ADIR, exist_ok=True)
    bpy.ops.wm.save_as_mainfile(filepath=OUT, compress=True, relative_remap=True)
    assert sha(src) == SRC_SHA, 'source changed during extraction'
    proof = dict(
        job='U6-PROPS-LIB-2', source=src, source_sha256=SRC_SHA, source_sha256_after=sha(src),
        output=OUT, output_sha256=sha(OUT), kept=len(keep),
        collections={g: dict(collection=groups[g]['collection'], kept=len(groups[g]['members']))
                     for g in sorted(groups)},
        animated_root=dict(collection=root_spec['collection'], groups=sorted(root_groups),
                           objects=len(root_members)),
        parents_before={n: p for n, p in parents_before.items() if p},
        stripped_animdata=stripped, rest_fcurves_set=rest_set,
        constraints_removed=constraints, modifiers_kept=modifiers,
        fonts=fonts_out, fonts_copied=fonts_copied, images=images, labels=labels,
        excluded_materials=excl_mats, excluded_only_fake_user=excl_only,
        actions_left=actions_left, libraries_left=libraries_left,
        scope='spec/assets.json declared %d (%d groups, full scope GEN 1-2323)'
              % (len(keep), len(groups)))
    json.dump(proof, open(PROOF, 'w'), indent=1, ensure_ascii=False)
    print('U6-PROPS-LIB-2 EXTRACT OK kept', len(keep), 'groups', len(groups),
          'labels', len(labels), 'fonts_copied', len(fonts_copied),
          'excl_only_mats', len(excl_only), 'constraints_removed', len(constraints),
          'modifiers_kept', len(modifiers), 'rest_fcurves_set', rest_set)


if __name__ == '__main__':
    main()
