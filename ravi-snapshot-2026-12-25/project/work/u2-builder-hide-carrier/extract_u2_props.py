"""U2-ASSETS extraction session: FIX1 -> unit2-build/assets/u2_props.blend.

Run ONLY in a Ravi-admitted Blender session (slot order), e.g.:
  SZ_ADMITTED=U2-ASSETS blender -b <FIX1.blend> --factory-startup -t 1 \
      --python-exit-code 1 -P unit2-build/extract_u2_props.py
Refuses without SZ_ADMITTED=U2-ASSETS. Never saves over FIX1 (asserts the
output path differs and FIX1 hash is unchanged before/after).

What it does (spec/assets.json is the contract):
- keeps exactly the u2_props group members (549 objects), deletes everything
  else (workshop set duplicate, dictionary copies, Clear plates, leftovers);
- one collection per group, named as assets.groups[].collection ('U2 | ...'),
  with the animated group collections as children of the asset root
  collection assets.animated_root.collection ('U2 | props'): the builder
  overrides that root once, because the animated collections are parented
  into each other and per-group overrides duplicate shared ancestors as
  second editable objects (U2-BUILDER-DUP-OWNER, GEN 08:02 Dec 25 2026);
- strips all actions/animation data (shot keys overrides; library is rest
  geometry, modifiers, materials, rest transforms);
- label geometry (U2-LABEL-SIZES, style B): boat names canoe/galleon/yacht
  20 px cap height, axis words SIZE/SMALLER/LARGER capitals 16 px in the axis
  colour material. Measured by projecting the evaluated text bbox through
  the FIX1 camera at the frame of maximum world scale, cap px derived with
  kit/labels CAP_RATIO; text object scaled uniformly to target, centre kept.
  smaller/larger also get body SMALLER/LARGER and Oswald Bold, but KEEP
  their own materials ('Size | smaller'/'Size | larger'): their rest
  colour already is the axis colour, and the smaller/larger glow
  (INVENTORY U2-77/U2-81) is keyed on those materials' Body/Bounce
  inputs in spec/look.json. Replacing them with SIZE's shared material
  orphaned them (purged on save), and GEN died in L4_anim on static
  material owner 'Size | smaller' found 0 times (U2-BUILDER-STATIC-OWNER,
  Dec 25 2026). Before saving, every spec look/static material owner is
  asserted present with a user, so an orphan can never ship again.
- font paths repointed to kit/fonts (relative), fade materials prepared on
  walnut-roll member materials (kit/fades.ensure_fade_material; L5b refuses
  linked-unprepared library materials);
- look materials prepared (U2-BUILDER-L5-LOOK-COLOUR): each animated colour
  input in spec/look.json gets Attribute(View Layer)+ADD(rest) per RGBA
  component into a Combine Color (kit/build_unit.ensure_look_input, the same
  setup the builder reads back), and material node-tree animation is stripped
  -- the library holds rest only, the shot keys one view-layer prop per
  component. Without this the library materials still carry their own 64
  colour curves and L5 refuses the linked-unprepared input by name.
Writes unit2-build/proof/u2-assets-extract.json with before/after label px.
"""
import hashlib
import json
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SPEC = os.path.join(ROOT, 'unit2-build/spec/assets.json')
OUT = os.path.join(ROOT, 'unit2-build/assets/u2_props.blend')
PROOF = os.path.join(ROOT, 'unit2-build/proof/u2-assets-extract.json')
LABEL_TARGETS = {'canoe': 20.0, 'galleon': 20.0, 'yacht': 20.0,
                 'SIZE': 16.0, 'smaller': 16.0, 'larger': 16.0}
CAP_RATIO = {'Lora': 0.479, 'Oswald': 0.484}  # kit/labels.py


def sha(path):
    h = hashlib.sha256()
    with open(path, 'rb') as f:
        for chunk in iter(lambda: f.read(1 << 20), b''):
            h.update(chunk)
    return h.hexdigest()


def main():
    assert os.environ.get('SZ_ADMITTED') == 'U2-ASSETS', \
        'refusing: extraction runs only in a Ravi-admitted session (SZ_ADMITTED=U2-ASSETS)'
    import bpy
    from mathutils import Vector
    sys.path.insert(0, os.path.join(ROOT, 'kit'))
    import fades as kit_fades

    src = bpy.data.filepath
    assert src and os.path.abspath(src) != os.path.abspath(OUT), 'output must differ from FIX1'
    src_sha = sha(src)
    assets = json.load(open(SPEC))
    groups = assets['groups']
    members = {n for v in groups.values() for n in v['members']}
    assert len(members) == sum(len(v['members']) for v in groups.values()), 'member in two groups'
    missing = members - {o.name for o in bpy.data.objects}
    assert not missing, 'spec members missing in FIX1: %s' % sorted(missing)[:5]

    scene = bpy.context.scene
    cam = scene.camera
    assert cam is not None, 'FIX1 scene camera required for label measurement'

    def cap_px(ob, frame):
        """Projected cap height in px at frame, via evaluated bbox + CAP_RATIO."""
        scene.frame_set(frame)
        dg = bpy.context.evaluated_depsgraph_get()
        ev = ob.evaluated_get(dg)
        corners = [ev.matrix_world @ Vector(c) for c in ev.bound_box]
        # local y extent in em: bound_box y / (data.size) before object scale
        ys = [c[1] for c in ob.bound_box]
        em_extent = (max(ys) - min(ys)) / ob.data.size
        assert em_extent > 0, ob.name
        inv = cam.matrix_world.inverted()
        fpx = cam.data.lens / cam.data.sensor_width * scene.render.resolution_x
        pts = []
        for c in corners:
            rel = inv @ c
            assert rel.z < 0, '%s behind camera at f%d' % (ob.name, frame)
            pts.append(360.0 - fpx * rel.y / -rel.z)
        face = 'Oswald' if 'Oswald' in (ob.data.font.name if ob.data.font else '') else 'Lora'
        return (max(pts) - min(pts)) * CAP_RATIO[face] / em_extent

    def best_frame(ob):
        best, best_s = 1, -1.0
        for f in range(scene.frame_start, scene.frame_end + 1, 7):
            scene.frame_set(f)
            s = max(ob.matrix_world.to_scale())
            if s > best_s:
                best, best_s = f, s
        return best

    # --- label geometry first, while FIX1 animation/camera still exist
    labels = []
    for ob in sorted(bpy.data.objects, key=lambda o: o.name):
        if ob.type != 'FONT' or ob.name not in members:
            continue
        body = ob.data.body.strip()
        if body not in LABEL_TARGETS:
            continue
        frame = best_frame(ob)
        before = cap_px(ob, frame)
        if body in ('smaller', 'larger'):
            # Keep the word's own material: rest colour is already the axis
            # colour and the glow is keyed on it (see module docstring).
            assert ob.data.materials and ob.data.materials[0] is not None \
                and ob.data.materials[0].name == 'Size | ' + body, \
                (ob.name, [m.name if m else None for m in ob.data.materials])
            ob.data.body = body.upper()
            ob.data.font = bpy.data.fonts.load(
                os.path.join(ROOT, 'kit/fonts/Oswald_700Bold.ttf'), check_existing=True)
            before = cap_px(ob, frame)  # re-measure caps/Oswald before scaling
        target = LABEL_TARGETS[body]
        factor = target / before
        ob.scale = tuple(s * factor for s in ob.scale)
        after = cap_px(ob, frame)
        assert abs(after - target) < 0.5, (ob.name, before, after, target)
        labels.append(dict(object=ob.name, body=ob.data.body, frame=frame,
                           material=ob.data.materials[0].name
                           if ob.data.materials and ob.data.materials[0] else None,
                           cap_px_before=round(before, 2), cap_px_after=round(after, 2),
                           target_px=target, scale_factor=round(factor, 4)))
    assert len(labels) == 12, 'expected 9 boat + 3 axis labels, got %d' % len(labels)

    # --- strip animation, delete non-members, regroup
    for ob in bpy.data.objects:
        if ob.animation_data:
            ob.animation_data_clear()
        if ob.data and getattr(ob.data, 'animation_data', None):
            ob.data.animation_data_clear()
    for ob in list(bpy.data.objects):
        if ob.name not in members:
            bpy.data.objects.remove(ob, do_unlink=True)
    for coll in list(bpy.data.collections):
        bpy.data.collections.remove(coll)
    root_spec = assets.get('animated_root')
    assert isinstance(root_spec, dict) and root_spec.get('collection'), \
        'spec assets.animated_root missing: extraction must create the asset root collection'
    root_groups = root_spec['groups']
    assert sorted(root_groups) == sorted(g for g, v in groups.items() if v['animated']), \
        ('animated_root groups != animated groups', root_groups)
    root_coll = bpy.data.collections.new(root_spec['collection'])
    scene.collection.children.link(root_coll)
    for g, v in sorted(groups.items()):
        coll = bpy.data.collections.new(v['collection'])
        (root_coll if g in root_groups else scene.collection).children.link(coll)
        for n in v['members']:
            coll.objects.link(bpy.data.objects[n])
    assert {o.name for o in bpy.data.objects} == members
    root_members = {n for g in root_groups for n in groups[g]['members']}
    assert {o.name for o in root_coll.all_objects} == root_members, \
        'animated root collection objects != animated group members'
    assert len(root_coll.all_objects) == len(root_members), \
        'animated root collection holds an object twice'

    # --- fonts relative to kit, fade materials prepared (walnut roll)
    for font in bpy.data.fonts:
        base = os.path.basename(font.filepath)
        if os.path.exists(os.path.join(ROOT, 'kit/fonts', base)):
            font.filepath = '//../../kit/fonts/' + base
    fades_spec = json.load(open(os.path.join(ROOT, 'unit2-build/spec/fades.json')))
    fade_mats = {}
    for grp in fades_spec['groups']:
        for n in grp['members']:
            ob = bpy.data.objects.get(n)
            if ob is None:
                continue
            for slot in ob.material_slots:
                if slot.material and slot.material.name not in fade_mats:
                    fade_mats[slot.material.name] = kit_fades.ensure_fade_material(slot.material)
    assert all(v in ('added', 'present') for v in fade_mats.values()), fade_mats

    # --- look materials prepared, material animation stripped (rest only)
    import build_unit as kit_build
    look_spec = json.load(open(os.path.join(ROOT, 'unit2-build/spec/look.json')))
    look_mats = {}
    for (owner, node, inp), group in sorted(kit_build.look_groups(look_spec['params']).items()):
        mat = bpy.data.materials.get(owner)
        assert mat is not None, ('look material missing in FIX1', owner)
        got = kit_build.ensure_look_input(mat, node, inp, group)
        look_mats['%s|%s|%d' % (owner, node, inp)] = sorted(prop for prop, _rest in got.values())
    for mat in bpy.data.materials:
        if mat.node_tree and mat.node_tree.animation_data:
            mat.node_tree.animation_data_clear()

    # --- every channel owner that must come from this library survives save
    # (U2-BUILDER-STATIC-OWNER): a material with no user is purged on save
    # and linking the collections never brings it into the shot, so GEN
    # dies in L4_anim/L5_look asserting exactly one. Assert presence AND a
    # surviving user here, in the session that creates the library.
    anim_spec = json.load(open(os.path.join(ROOT, 'unit2-build/spec/anim.json')))
    mat_owners = sorted({c['owner'] for c in
                         anim_spec['channels'] + anim_spec['static']
                         + look_spec['params']
                         if c.get('owner_kind') == 'MATERIAL'})
    owner_users = {}
    for owner in mat_owners:
        mat = bpy.data.materials.get(owner)
        assert mat is not None, ('channel material owner missing before save', owner)
        assert mat.users > 0, ('channel material owner orphaned before save '
                               '(purged on save)', owner)
        owner_users[owner] = mat.users
    obj_owners = sorted({c['owner'] for c in
                         anim_spec['channels'] + anim_spec['static']
                         if c.get('owner_kind') != 'MATERIAL'} & members)
    for owner in obj_owners:
        assert bpy.data.objects.get(owner) is not None, \
            ('channel object owner missing before save', owner)

    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    bpy.ops.wm.save_as_mainfile(filepath=OUT)
    assert sha(src) == src_sha, 'FIX1 changed during extraction'
    proof = dict(job='U2-ASSETS', source=src, source_sha256=src_sha,
                 output=OUT, output_sha256=sha(OUT), objects=len(members),
                 collections={g: v['collection'] for g, v in sorted(groups.items())},
                 animated_root=dict(collection=root_spec['collection'],
                                    groups=sorted(root_groups),
                                    objects=len(root_members)),
                 labels=labels, fade_materials=fade_mats, look_materials=look_mats,
                 channel_material_owners=owner_users,
                 channel_object_owners=len(obj_owners))
    json.dump(proof, open(PROOF, 'w'), indent=1)
    print('U2-ASSETS EXTRACT OK objects', len(members), 'labels', len(labels),
          'fade_mats', fade_mats, 'look_inputs', len(look_mats))


if __name__ == '__main__':
    main()
