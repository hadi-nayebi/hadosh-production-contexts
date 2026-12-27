"""U3-ASSETS extraction session: v6 -> unit3-build/assets/u3_props.blend.

Run ONLY in a Ravi-admitted Blender session (slot order), e.g.:
  SZ_ADMITTED=U3-ASSETS blender -b <Picture-03-Ravi-v6.blend> \
      --factory-startup -t 1 --python-exit-code 1 \
      -P unit3-build/extract_u3_props.py
Refuses without SZ_ADMITTED=U3-ASSETS. Never saves over v6 (asserts the
output path differs and the v6 SHA-256 is unchanged before/after).

Pattern: unit2-build/extract_u2_props.py (U2-ASSETS, reviewed) and
unit1-build/session1_extract.py. spec/assets.json is the contract for
group membership; the GEN builder (kit/build_unit.py L2) links the
animated_root collection once as one override hierarchy
(U2-BUILDER-DUP-OWNER) and links the other group collections plain.

Exclusions (PATH-WALK gap 1; kit/arrow_layer builds these in the GEN
and refuses them carried in by name):
- the 12 boat arrow rigs Vector/Length/Head/Shaft | <boat> and their
  Arrowhead.002-.013 cones (arrow_layer.arrow_names reuses the rig
  names so anim.json draw-on keys bind to the built rig);
- the v6 grid: 'Grid • size and history', 'Grid • divisions' and the
  division meshes under it, the Major axis bars and the Origin pins
  (kit master grid instance at the hub replaces them; their v6 offsets
  above the old grid origin would cut the boat shafts at the new hub).
  The story props that hung under the grid root (History axis, Size
  axis, Origin empties with EARLIER/RECENT/SIZE tags and notches) are
  KEPT, re-parented onto the 03.02 origin with world matrix preserved:
  the kit grid carries no tags, so dropping them would drop picture.
- leaders/tethers: 'Leader | carrack/houseboat' + thread meshes,
  'Leader | galleon', 'B035 | Tether' + copper line (kit/leader_rig
  builds them from leaders.json; ends Word/Head bind by name);
- the B023 history arrow rigs 'B023 | Read history[.001]' with their
  Arrowhead/History cue meshes (history_axis built by arrow_layer).
  'B023 | Earlier/Recent' + Wash are story props and are kept.

Also, following U2-ASSETS:
- strips all animation data (objects, object data, shape keys,
  material node trees): the library is rest geometry/materials;
- props parented to set copies re-parented onto the linked workshop
  set (kit/asset_place.reparent_props_to_linked_set), set stays linked;
- 'Shimmer bead | speedboat | rim' (parented to the excluded Vector
  rig) re-parented onto the 03.04 origin. U3-BEAD-ON-ARROW: at frame 1
  the Vector rig sits at its 1e-5 pop scale (absence by scale), so
  preserving world exactly absorbed that pop into the bead's
  matrix_parent_inverse basis (norm 1e-5, the only mpi outlier in
  layout.json) and the bead could never grow or sweep in GEN. A
  uniform pop-scale parent basis (< 1e-3) is absence, not geometry:
  only its orientation and translation carry into the new mpi;
- 'B033'/'Flash' were parented to the v6 camera (viewfinder/flash in
  front of the lens). The camera is not a prop: parent cleared, stored
  loc/scale kept exactly as layout.json records them. The GEN must
  re-parent them to the built camera (layout parent names it) or
  composition verify will fail by name -- flagged in the proof, not
  silently world-placed here;
- font paths repointed to kit/fonts ABSOLUTE (save remaps relative
  from OUT); no kept FONT uses Fraunces, so the overlap-removed
  desk-word font is not carried (desk_words decision is omit);
- fade materials + sz_fade properties prepared in-library
  (kit/fades; L5b refuses linked-unprepared library materials);
- look materials prepared (kit/build_unit.ensure_look_input) for every
  look owner with a kept user; arrow-only look materials (sheen/glow
  on the excluded shafts/heads) have no kept user, are NOT prepared
  and are listed in the proof: spec/arrow-layer must drop or re-home
  those look channels, they cannot ride this library;
- every anim/look material owner with a kept user is asserted present
  with users > 0 before save (U2-BUILDER-STATIC-OWNER: an orphan is
  purged on save and GEN dies asserting exactly one);
- the packed B033 exposure image rides its material; asserted packed.
Writes unit3-build/proof/u3-assets-extract.json.
"""
import hashlib
import json
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SPEC = os.path.join(ROOT, 'unit3-build/spec')
OUT = os.path.join(ROOT, 'unit3-build/assets/u3_props.blend')
PROOF = os.path.join(ROOT, 'unit3-build/proof/u3-assets-extract.json')
SRC_SHA = 'a61a5be80de42cdcf7fe87afacce37402bce094fe0b8551ccb2f9c2fd44a3c7a'

_ARROW_RIG = re.compile(r'^(Vector|Length|Head|Shaft) \| ')
_ARROWHEAD = re.compile(r'^Arrowhead(\.\d+)?$')
_EXCLUDE_ROOTS = ('Grid • divisions', 'B023 | Read history',
                  'B023 | Read history.001', 'Leader | carrack',
                  'Leader | houseboat', 'B035 | Tether')
_EXCLUDE_SINGLES = {'Grid • size and history', 'Major axis',
                    'Major axis.001', 'Porcelain pin.032',
                    'Porcelain pin.033', 'Leader | galleon'}


def excluded_names(members, parents):
    """v6 objects the GEN builds itself; never in the prop library.

    members: spec/assets.json member names. parents: name -> parent
    name or None for every object in the source. Pure (plain Python)
    so check_u3_assets.py probes the same rule the extraction used.
    """
    kids = {}
    for n, p in parents.items():
        if p:
            kids.setdefault(p, []).append(n)

    def desc(n):
        out, stack = [], [n]
        while stack:
            x = stack.pop()
            out.append(x)
            stack.extend(kids.get(x, []))
        return out

    excl = set(_EXCLUDE_SINGLES)
    for r in _EXCLUDE_ROOTS:
        excl.update(desc(r))
    for n in members:
        if _ARROW_RIG.match(n) or _ARROWHEAD.match(n):
            excl.add(n)
    return excl & set(members)


def sha(path):
    h = hashlib.sha256()
    with open(path, 'rb') as f:
        for chunk in iter(lambda: f.read(1 << 20), b''):
            h.update(chunk)
    return h.hexdigest()


def main():
    assert os.environ.get('SZ_ADMITTED') == 'U3-ASSETS', \
        'refusing: extraction runs only in a Ravi-admitted session (SZ_ADMITTED=U3-ASSETS)'
    import bpy
    sys.path.insert(0, os.path.join(ROOT, 'kit'))
    import asset_place
    import fades as kit_fades

    src = bpy.data.filepath
    assert src and os.path.abspath(src) != os.path.abspath(OUT), 'output must differ from v6'
    assert sha(src) == SRC_SHA, 'source is not the accepted v6 blend'
    assets = json.load(open(os.path.join(SPEC, 'assets.json')))
    groups = assets['groups']
    members = {n for v in groups.values() for n in v['members']}
    assert len(members) == sum(len(v['members']) for v in groups.values()), 'member in two groups'
    missing = members - {o.name for o in bpy.data.objects}
    assert not missing, 'spec members missing in v6: %s' % sorted(missing)[:5]
    parents = {o.name: (o.parent.name if o.parent else None)
               for o in bpy.data.objects}
    excl = excluded_names(members, parents)
    keep = members - excl
    scene = bpy.context.scene
    scene.frame_set(1)
    bpy.context.view_layer.update()

    def ev(o):
        dg = bpy.context.evaluated_depsgraph_get()
        return o.evaluated_get(dg).matrix_world.copy()

    def md(a, b):
        return max(abs(x - y) for ra, rb in zip(a, b) for x, y in zip(ra, rb))

    # --- kept props whose parent is excluded: re-parent, world kept.
    # B033/Flash (camera-parented) keep their stored basis instead.
    reparented, camera_cleared = [], []
    for n in sorted(keep):
        ob = bpy.data.objects[n]
        p = ob.parent
        if p is None or p.name in keep:
            continue
        if p.type == 'CAMERA':
            assert ob.matrix_parent_inverse.is_identity, n
            ob.parent = None
            camera_cleared.append(n)
            continue
        if p.name in excl:
            new_parent_name = ('03.02   /   Size and history • origin'
                               if n in ('History axis', 'Size axis', 'Origin')
                               else '03.04   /   Direction and comparison • origin')
            np_ = bpy.data.objects[new_parent_name]
            assert new_parent_name in keep, new_parent_name
            before = ev(ob)
            # U3-BEAD-ON-ARROW: a uniform pop-scale parent basis is the
            # absence mechanism, not geometry. Carrying it into mpi
            # (world preserved at frame 1) left the bead's mpi basis at
            # norm 1e-5 forever. Normalise a pop basis to its rotation;
            # any other parent basis preserves world exactly as before.
            from mathutils import Matrix
            pbasis = p.matrix_world.to_3x3()
            norms = [pbasis.col[i].length for i in range(3)]
            pop = max(norms) < 1e-3 and max(norms) / max(min(norms), 1e-12) < 1.01
            if pop:
                rot = Matrix.Identity(3)
                for i in range(3):
                    rot.col[i] = pbasis.col[i] / norms[i]
                assert abs(rot.determinant() - 1.0) < 1e-4, \
                    ('pop parent basis is not a rotation', n, norms)
                pworld = Matrix.LocRotScale(p.matrix_world.translation,
                                            rot.to_quaternion(), (1, 1, 1))
            else:
                pworld = p.matrix_world
            mpi = np_.matrix_world.inverted() @ pworld @ ob.matrix_parent_inverse
            ob.parent = np_
            ob.matrix_parent_inverse = mpi
            bpy.context.view_layer.update()
            dw = md(before, ev(ob))
            if not pop:
                assert dw < 1e-5, ('prop moved when re-parented off excluded parent', n, dw)
            reparented.append([n, p.name, new_parent_name, dw,
                               'pop-basis-normalised' if pop else 'world-preserved'])

    # --- set-parented props onto the linked workshop set (U1/U2)
    sets_spec = json.load(open(os.path.join(SPEC, 'sets.json')))
    set_reparented = asset_place.reparent_props_to_linked_set(
        scene, keep, os.path.join(ROOT, sets_spec['library']['path']),
        sets_spec['library']['collection'])
    assert {r[0] for r in set_reparented} == {
        n for n in keep
        if bpy.data.objects[n].parent is not None
        and bpy.data.objects[n].parent.library is not None}, set_reparented

    # --- strip animation, delete non-kept, regroup
    stripped = 0
    for ob in bpy.data.objects:
        if ob.library is not None:
            continue
        for idb in (ob, ob.data, getattr(ob.data, 'shape_keys', None)):
            if idb is not None and getattr(idb, 'library', None) is None \
                    and idb.animation_data:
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
    root_spec = assets.get('animated_root')
    assert isinstance(root_spec, dict) and root_spec.get('collection'), \
        'spec assets.animated_root missing'
    root_groups = root_spec['groups']
    assert sorted(root_groups) == sorted(g for g, v in groups.items() if v['animated']), \
        ('animated_root groups != animated groups', root_groups)
    root_coll = bpy.data.collections.new(root_spec['collection'])
    scene.collection.children.link(root_coll)
    kept_by_group = {}
    for g, v in sorted(groups.items()):
        coll = bpy.data.collections.new(v['collection'])
        (root_coll if g in root_groups else scene.collection).children.link(coll)
        kept_here = [n for n in v['members'] if n in keep]
        kept_by_group[g] = kept_here
        for n in kept_here:
            coll.objects.link(bpy.data.objects[n])
    assert {o.name for o in bpy.data.objects if o.library is None} == keep
    root_members = {n for g in root_groups for n in kept_by_group[g]}
    assert {o.name for o in root_coll.all_objects} == root_members, \
        'animated root collection objects != kept animated group members'
    assert len(root_coll.all_objects) == len(root_members), \
        'animated root collection holds an object twice'

    # --- fonts absolute kit paths; fade preparation (U2 pattern)
    fonts = asset_place.repoint_fonts_to_kit(
        [f for f in bpy.data.fonts if f.library is None],
        os.path.join(ROOT, 'kit/fonts'))
    fades_spec = json.load(open(os.path.join(SPEC, 'fades.json')))
    fade_mats, fade_props = {}, {}
    for grp in fades_spec['groups']:
        ctl = bpy.data.objects.get(grp['control'])
        assert ctl is not None, ('fade control missing', grp['control'])
        mem = list(ctl.children_recursive) if grp['members'] == 'children_recursive' \
            else [bpy.data.objects.get(n) for n in grp['members']]
        assert all(m is not None for m in mem), ('fade member missing', grp['id'])
        for ob in [ctl] + mem:
            fade_props[ob.name] = kit_fades.ensure_fade_property(ob)
        for ob in mem:
            for slot in ob.material_slots:
                if slot.material and slot.material.name not in fade_mats:
                    fade_mats[slot.material.name] = \
                        kit_fades.ensure_fade_material(slot.material)
    assert all(v in ('added', 'present') for v in fade_mats.values()), fade_mats
    assert all(v in ('added', 'present') or v.startswith('repaired:')
               for v in fade_props.values()), fade_props

    # --- look preparation for owners with a kept user; arrow-only
    # look materials are named in the proof, never fake-carried
    import build_unit as kit_build
    look_spec = json.load(open(os.path.join(SPEC, 'look.json')))
    anim_spec = json.load(open(os.path.join(SPEC, 'anim.json')))
    mat_users = {}
    for n in keep:
        for slot in bpy.data.objects[n].material_slots:
            if slot.material:
                mat_users.setdefault(slot.material.name, set()).add(n)
    look_mats, look_skipped = {}, []
    for (owner, node, inp), group in sorted(
            kit_build.look_groups(look_spec['params']).items()):
        if owner not in mat_users:
            look_skipped.append(owner)
            continue
        mat = bpy.data.materials.get(owner)
        assert mat is not None, ('look material missing', owner)
        got = kit_build.ensure_look_input(mat, node, inp, group)
        look_mats['%s|%s|%d' % (owner, node, inp)] = \
            sorted(prop for prop, _rest in got.values())
    for mat in bpy.data.materials:
        if mat.library is None and mat.node_tree and mat.node_tree.animation_data:
            mat.node_tree.animation_data_clear()

    # --- channel owners that must come from this library survive save
    mat_owners = sorted({c['owner'] for c in
                         anim_spec['channels'] + anim_spec['static']
                         + look_spec['params']
                         if c.get('owner_kind') == 'MATERIAL'})
    owner_users, owner_no_kept_user = {}, []
    for owner in mat_owners:
        if owner not in mat_users:
            owner_no_kept_user.append(owner)
            continue
        mat = bpy.data.materials.get(owner)
        assert mat is not None, ('channel material owner missing before save', owner)
        assert mat.users > 0, ('channel material owner orphaned before save '
                               '(purged on save)', owner)
        owner_users[owner] = mat.users
    obj_owners = sorted({c['owner'] for c in
                         anim_spec['channels'] + anim_spec['static']
                         if c.get('owner_kind') == 'OBJECT'})
    for owner in obj_owners:
        if owner in keep:
            assert bpy.data.objects.get(owner) is not None, owner

    # --- label census for assets.label_rescale (census after U3-ASSETS)
    labels = []
    for n in sorted(keep):
        ob = bpy.data.objects[n]
        if ob.type == 'FONT':
            labels.append(dict(object=n, body=ob.data.body,
                               font=ob.data.font.name if ob.data.font else None,
                               size=ob.data.size,
                               scale=[float(s) for s in ob.scale],
                               parent=ob.parent.name if ob.parent else None))
    images = [dict(name=im.name, filepath=im.filepath,
                   packed=bool(im.packed_file), users=im.users)
              for im in bpy.data.images if im.library is None]
    for im in images:
        assert im['packed'] or os.path.isfile(bpy.path.abspath(im['filepath'])), \
            ('image neither packed nor resolvable', im)

    bpy.data.orphans_purge(do_local_ids=True, do_linked_ids=False,
                           do_recursive=True)
    assert {o.name for o in bpy.data.objects if o.library is None} == keep, \
        'orphan purge removed a kept prop'
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    bpy.ops.wm.save_as_mainfile(filepath=OUT, compress=True,
                                relative_remap=True)
    assert sha(src) == SRC_SHA, 'v6 changed during extraction'
    proof = dict(
        job='U3-ASSETS', source=src, source_sha256=SRC_SHA,
        output=OUT, output_sha256=sha(OUT),
        members=len(members), kept=len(keep), excluded=sorted(excl),
        collections={g: dict(collection=groups[g]['collection'],
                             kept=len(kept_by_group[g]),
                             members=len(groups[g]['members']))
                     for g in sorted(groups)},
        animated_root=dict(collection=root_spec['collection'],
                           groups=sorted(root_groups),
                           objects=len(root_members)),
        stripped_animdata=stripped,
        reparented_off_excluded=reparented,
        reparented_to_linked_set=set_reparented,
        camera_parent_cleared=camera_cleared,
        fonts=fonts, images=images, labels=labels,
        fade_materials=fade_mats, fade_properties=fade_props,
        look_inputs=len(look_mats),
        look_materials_no_kept_user=sorted(set(look_skipped)),
        channel_material_owners=owner_users,
        channel_material_owners_no_kept_user=owner_no_kept_user,
        channel_object_owners_excluded=sorted(set(obj_owners) & excl),
        channel_object_owners_kept=len(set(obj_owners) & keep))
    os.makedirs(os.path.dirname(PROOF), exist_ok=True)
    json.dump(proof, open(PROOF, 'w'), indent=1)
    print('U3-ASSETS EXTRACT OK kept', len(keep), 'excluded', len(excl),
          'labels', len(labels), 'fade_mats', len(fade_mats),
          'look_inputs', len(look_mats),
          'look_skipped', len(set(look_skipped)))


if __name__ == '__main__':
    main()
