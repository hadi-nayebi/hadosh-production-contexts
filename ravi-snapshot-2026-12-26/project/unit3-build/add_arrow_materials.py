"""U3-ASSETS-ARROW-MATERIALS session: carry the 28 arrow-only v6
materials into unit3-build/assets/u3_props.blend and fade-prepare the
leader materials in-library.

Why: REV-KIT-BUILD-ARROWS-GRID-2 -- kit/arrow_layer resolves every
declared material by exact name in the shot and refuses missing by
name; 28 of the 41 names in work/arrow-layer-2/material-fill-v6.json
(galleon glow, canoe/hovercraft honey heads, speedboat sheen head +
24 sheen shaft bands) were absent from the props library because
their only v6 users were the excluded arrow rigs. Leader materials
(Map speedboat/houseboat/carrack line, Inlay | #9C3D23.001) were in
the library but not fade-prepared, so animate_leader's fade could not
act on the linked material (kit/fades.ensure_fade_material is an
asset-session operation).

Modes (SZ_MODE):
  sign  read-only: write the value signature of every material-fill
        name present in the opened file to SZ_SIGN_OUT (JSON). Run on
        v6 (never saved) and on the library after `add`; the two
        signatures must be equal -- that is "exactly as v6 had them".
        The signature normalises the two in-library preparations so
        they do not read as value changes: a look-exposed input
        reports its rest default(s), a fade-wrapped surface reports
        the original surface source.
  add   opened file must be u3_props.blend. Appends the 28 missing
        materials from v6 (link=False, exact names asserted, never
        saves v6), fake-user so they survive save (no kept object
        uses them; GEN builds the arrows), strips their animation
        data (library is rest materials, U3-ASSETS pattern),
        look-prepares every spec/look.json input they own
        (kit/build_unit.ensure_look_input, same as extraction did
        for kept-user owners), fade-prepares the 4 leader materials,
        asserts every fill name exactly once and the v6 SHA
        unchanged, saves the library, writes the proof JSON.

Run only in a Ravi-admitted session, e.g.:
  SZ_ADMITTED=U3-ASSETS-ARROW-MATERIALS SZ_MODE=add blender -b \
      unit3-build/assets/u3_props.blend --factory-startup -t 1 \
      --python-exit-code 1 -P unit3-build/add_arrow_materials.py
"""
import hashlib
import json
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LIB = os.path.join(ROOT, 'unit3-build/assets/u3_props.blend')
V6 = os.path.join(ROOT, 'unit3-ravi-v3/work/project/opening/'
                        'Picture-03-Ravi-v6.blend')
V6_SHA = 'a61a5be80de42cdcf7fe87afacce37402bce094fe0b8551ccb2f9c2fd44a3c7a'
FILL = os.path.join(ROOT, 'work/arrow-layer-2/material-fill-v6.json')
PROOF = os.path.join(ROOT, 'unit3-build/proof/u3-arrow-materials.json')
LEADERS = ['Map | speedboat | line', 'Map | houseboat | line',
           'Map | carrack | line', 'Inlay | #9C3D23.001']


def fill_names():
    fill = json.load(open(FILL))
    names = set()
    for sec in ('map_arrows', 'history_axis'):
        for v in fill[sec].values():
            for k in ('shaft', 'head'):
                x = v[k]
                names.update(x if isinstance(x, list) else [x])
    for v in fill['leaders'].values():
        names.update(v['material'])
    assert sorted({m for v in fill['leaders'].values()
                   for m in v['material']}) == sorted(LEADERS), \
        'leader list drifted from material-fill-v6.json'
    return sorted(names)


def sha(path):
    h = hashlib.sha256()
    with open(path, 'rb') as f:
        for chunk in iter(lambda: f.read(1 << 20), b''):
            h.update(chunk)
    return h.hexdigest()


def _val(v):
    if hasattr(v, '__len__') and not isinstance(v, str):
        return [round(float(x), 9) for x in v]
    if isinstance(v, float):
        return round(v, 9)
    return v


def _input_value(sock):
    """Socket value as authored: look-exposed inputs report rest."""
    if not sock.is_linked:
        return _val(sock.default_value)
    src = sock.links[0].from_node
    if src.name.startswith('Look colour | '):
        out = []
        for i in range(3):
            s = src.inputs[i]
            if s.is_linked and s.links[0].from_node.name.startswith(
                    'Look add | '):
                out.append(round(float(
                    s.links[0].from_node.inputs[1].default_value), 9))
            else:
                out.append(round(float(s.default_value), 9))
        return out + [1.0]
    if src.name.startswith('Look add | '):
        return round(float(src.inputs[1].default_value), 9)
    return 'linked:%s.%s' % (src.name,
                             sock.links[0].from_socket.name)


def signature(mat):
    nt = mat.node_tree
    assert nt is not None, ('material has no node tree', mat.name)
    nodes = {}
    for n in nt.nodes:
        if n.name.startswith(('SZ fade | ', 'Look attr | ',
                              'Look add | ', 'Look colour | ')):
            continue
        nodes[n.name] = dict(
            type=n.bl_idname,
            inputs={s.name: _input_value(s) for s in n.inputs
                    if hasattr(s, 'default_value')},
            props={k: _val(getattr(n, k)) for k in
                   ('operation', 'attribute_name', 'attribute_type',
                    'blend_type', 'distribution', 'use_clamp')
                   if hasattr(n, k)})
    links = []
    for lk in nt.links:
        a, b = lk.from_node, lk.to_node
        if b.name == 'SZ fade | mix' and lk.to_socket.name == 'Surface':
            continue  # fade wrap: original surface link is the mix input
        if a.name == 'SZ fade | mix':
            # report the original surface source feeding the mix
            src = a.inputs[1].links[0]
            links.append([src.from_node.name, src.from_socket.name,
                          lk.to_node.name, lk.to_socket.name])
            continue
        if a.name.startswith(('SZ fade | ', 'Look attr | ',
                              'Look add | ', 'Look colour | ')):
            continue
        if b.name.startswith(('SZ fade | ', 'Look attr | ',
                              'Look add | ', 'Look colour | ')):
            continue
        links.append([a.name, lk.from_socket.name,
                      b.name, lk.to_socket.name])
    return dict(diffuse=_val(mat.diffuse_color),
                blend_method=getattr(mat, 'blend_method', None),
                nodes=nodes, links=sorted(links))


def fade_prepared(mat):
    return mat.node_tree is not None and \
        'SZ fade | mix' in mat.node_tree.nodes


def main():
    assert os.environ.get('SZ_ADMITTED') == 'U3-ASSETS-ARROW-MATERIALS', \
        'refusing: admitted session only (SZ_ADMITTED)'
    mode = os.environ.get('SZ_MODE')
    assert mode in ('sign', 'add'), ('SZ_MODE must be sign|add', mode)
    import bpy
    sys.path.insert(0, os.path.join(ROOT, 'kit'))
    names = fill_names()
    assert len(names) == 41, ('material-fill names != 41', len(names))

    if mode == 'sign':
        out = {}
        for n in names:
            hits = [m for m in bpy.data.materials if m.name == n]
            assert len(hits) <= 1, ('duplicate material', n, len(hits))
            if hits:
                out[n] = dict(signature=signature(hits[0]),
                              fade_prepared=fade_prepared(hits[0]),
                              fake_user=bool(hits[0].use_fake_user),
                              users=hits[0].users)
        path = os.environ['SZ_SIGN_OUT']
        json.dump(out, open(path, 'w'), indent=1, sort_keys=True)
        print('SIGN OK', len(out), 'of', len(names), '->', path)
        return

    # --- add
    assert os.path.abspath(bpy.data.filepath) == os.path.abspath(LIB), \
        ('add mode opens the library, got', bpy.data.filepath)
    assert sha(V6) == V6_SHA, 'v6 source is not the accepted blend'
    import build_unit as kit_build
    import fades as kit_fades
    present = {m.name for m in bpy.data.materials}
    missing = [n for n in names if n not in present]
    assert len(missing) == 28, ('expected 28 missing, got', missing)
    before_count = len(bpy.data.materials)
    with bpy.data.libraries.load(V6, link=False) as (src, dst):
        assert all(n in src.materials for n in missing), \
            ('missing material not in v6',
             [n for n in missing if n not in src.materials])
        dst.materials = list(missing)
    added = {}
    for n in missing:
        hits = [m for m in bpy.data.materials if m.name == n]
        assert len(hits) == 1, ('appended material not exactly once',
                                n, len(hits))
        mat = hits[0]
        assert mat.library is None, ('appended material is linked', n)
        mat.use_fake_user = True  # no kept object uses it; GEN arrows do
        if mat.animation_data:
            mat.animation_data_clear()
        if mat.node_tree and mat.node_tree.animation_data:
            mat.node_tree.animation_data_clear()
        added[n] = mat
    # node-group / image dependencies the append may have carried in
    carried = dict(
        node_groups=sorted(g.name for g in bpy.data.node_groups
                           if g.library is None),
        images=sorted(i.name for i in bpy.data.images
                      if i.library is None))

    # --- look preparation for the inputs these materials own
    look_spec = json.load(open(os.path.join(
        ROOT, 'unit3-build/spec/look.json')))
    look_done = {}
    for (owner, node, inp), group in sorted(
            kit_build.look_groups(look_spec['params']).items()):
        if owner not in added:
            continue
        # Rest = frame-1 value, like every material U3-ASSETS extracted
        # (it evaluated v6 at frame 1). An appended material carries
        # v6's stored defaults = last-key end state (measured: 175 of
        # 193 components); GEN keys value-rest so the picture would
        # still land, but the library rest must be the frame-1 colour.
        sock = added[owner].node_tree.nodes[node].inputs[inp]
        assert not sock.is_linked, (owner, node, inp, 'already linked')
        dv = sock.default_value
        if hasattr(dv, '__len__'):
            vals = [float(x) for x in dv]
            for idx, ch in group.items():
                first = sorted(ch['keys'], key=lambda k: k['co'][0])[0]
                assert ch.get('extend', 'CONSTANT') == 'CONSTANT', \
                    (owner, node, inp, idx, 'rest needs CONSTANT extend')
                vals[idx] = float(first['co'][1])
            sock.default_value = vals
        else:
            first = sorted(group[0]['keys'],
                           key=lambda k: k['co'][0])[0]
            assert group[0].get('extend', 'CONSTANT') == 'CONSTANT', \
                (owner, node, inp, 'rest needs CONSTANT extend')
            sock.default_value = float(first['co'][1])
        got = kit_build.ensure_look_input(added[owner], node, inp, group)
        look_done['%s|%s|%d' % (owner, node, inp)] = \
            sorted(prop for prop, _rest in got.values())
    look_owners = sorted({o for o, _n, _i in
                          kit_build.look_groups(look_spec['params'])
                          if o in added})
    assert look_owners == sorted(missing), \
        ('look owners != added materials', look_owners, missing)

    # --- fade preparation for leader materials (in-library)
    fade_done = {}
    for n in LEADERS:
        hits = [m for m in bpy.data.materials if m.name == n]
        assert len(hits) == 1, ('leader material not exactly once', n)
        fade_done[n] = kit_fades.ensure_fade_material(hits[0])
        assert fade_done[n] in ('added', 'present'), (n, fade_done[n])
        assert fade_prepared(hits[0]), ('leader not fade-prepared', n)

    # --- B021 paper group into the animated override root (C1 dry run
    # gap 9): all 7 members are fade members at f126-146 and carry
    # hide runs, but the collection sat outside 'U3 | props', so GEN
    # plain-linked it and fades/hide could not edit its objects.
    # Library side only: spec/assets.json must declare the group
    # animated + in animated_root.groups in the same merge (spec is
    # being rewritten by U3-SPEC-FILL-2; declared in the proof).
    paper_coll = bpy.data.collections['U3 | B021 | paper']
    root_coll = bpy.data.collections['U3 | props']
    scene_coll = bpy.context.scene.collection
    assert paper_coll.name in [c.name for c in scene_coll.children], \
        'paper collection not a scene child before move'
    assert paper_coll.name not in [c.name for c in root_coll.children]
    paper_members = sorted(o.name for o in paper_coll.objects)
    assert len(paper_members) == 7, paper_members
    scene_coll.children.unlink(paper_coll)
    root_coll.children.link(paper_coll)
    assert sorted(o.name for o in root_coll.all_objects) == \
        sorted(set(o.name for o in root_coll.all_objects)), \
        'root holds an object twice after paper move'
    paper_fade = {}
    for n in paper_members:
        ob = bpy.data.objects[n]
        assert ob.get('sz_fade') is not None, ('sz_fade missing', n)
        for slot in ob.material_slots:
            if slot.material and slot.material.name not in paper_fade:
                paper_fade[slot.material.name] = \
                    kit_fades.ensure_fade_material(slot.material)
    assert all(v in ('added', 'present') for v in paper_fade.values()), \
        paper_fade

    for n in names:
        hits = [m for m in bpy.data.materials if m.name == n]
        assert len(hits) == 1, ('fill name not exactly once', n, len(hits))
    assert sha(V6) == V6_SHA, 'v6 changed during append'
    bpy.ops.wm.save_as_mainfile(filepath=LIB, compress=True,
                                relative_remap=True)
    assert sha(V6) == V6_SHA, 'v6 changed during save'
    proof = dict(
        job='U3-ASSETS-ARROW-MATERIALS',
        source=V6, source_sha256=V6_SHA,
        library=LIB, library_sha256_after=sha(LIB),
        materials_before=before_count,
        materials_after=len(bpy.data.materials),
        fill_names=names, added=sorted(missing),
        fake_user=sorted(missing),
        look_inputs_prepared=len(look_done),
        look_prepared=look_done,
        leader_fade=fade_done,
        paper_group=dict(
            collection='U3 | B021 | paper', moved_under='U3 | props',
            members=paper_members, fade_materials=paper_fade,
            spec_declaration_needed='spec/assets.json: groups['
            '"u3_props:B021 | paper"].animated = its 7 members and '
            'animated_root.groups += "u3_props:B021 | paper" '
            '(merge must carry both or GEN plain-links the collection '
            'a second time)'),
        carried_local_ids=carried)
    os.makedirs(os.path.dirname(PROOF), exist_ok=True)
    json.dump(proof, open(PROOF, 'w'), indent=1)
    print('U3-ASSETS-ARROW-MATERIALS OK added', len(missing),
          'look_inputs', len(look_done), 'leader_fade', fade_done,
          'materials', before_count, '->', len(bpy.data.materials))


if __name__ == '__main__':
    main()
