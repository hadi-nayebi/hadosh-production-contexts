"""U1-SET-EXPOSE: prepare kit/workshop_set.blend for the scene-from-code builder (kit/build_unit.py).
Run ONLY in a Ravi-admitted Blender session, after the backup step in run_set_expose_session.sh:

  blender -b kit/workshop_set.blend --factory-startup -t 1 --python-exit-code 1 -P unit1-build/set_expose.py

What it changes (nothing else):
 1. Rigid-mover asset collections (Blender 4.3 manual, Scene Layout > Collections: Collection Instancing,
    "Instance Offset"; Object > Instancing > Collection). The 10 sign objects move from '06 • B007 / The idea'
    into a new collection 'Back bench sign', the 2 tray objects from '10 • B008 / Ceramic tray' into
    'Ceramic tray'. instance_offset = the root's rest location (build_unit L1 contract). The old sub-collections
    keep one local empty each that instances the new collection at rest (matrix = Translation(offset)), so any
    unit that links 'Workshop set' still sees the sign and tray exactly where they were (Hadi: the sign never
    disappears).
 2. 'Workshop environment' = the static environment (00 camera & light, 01 atelier, 02 workbench,
    03 brush jar, 05 terminal & keyboard). 'Workshop set' = environment + 06 + 10
    sign/tray rest instances. The '04 • English dictionary' collection (exactly the 39 dictionary objects)
    is REMOVED from the set (Ravi 00:42): the book is its own library kit/assets/dictionary.blend, linked per
    unit, so it is never drawn twice. Unit 1 links 'Workshop environment' + keyed sign/tray instances.
 3. Animated material inputs listed in spec/look.json whose material lives in this set are exposed:
    input = Math ADD(Attribute[type View Layer, name = look prop], rest). Blender 4.3 manual, Shader nodes >
    Input > Attribute, View Layer type: looked up in the View Layer, then Scene, then World; zero when not
    found (4.2 manual wording). So in every unit that does not set the property the input is rest + 0 = rest.
    Rest is the set's own current value; nothing in the set's look changes.
Refuses (assert) on any surprise; saves only kit/workshop_set.blend; writes proof JSON.
"""
import bpy, json, os
from mathutils import Matrix

ROOT = os.path.expanduser('~/workspace/projects/section-zero-blender')
SPEC = os.path.join(ROOT, 'unit1-build', 'spec')
PROOF = os.path.join(ROOT, 'unit1-build', 'proof', 'set-expose-apply.json')
assert bpy.data.filepath.endswith('kit/workshop_set.blend'), bpy.data.filepath
sets = json.load(open(os.path.join(SPEC, 'sets.json')))
look = json.load(open(os.path.join(SPEC, 'look.json')))
C, O = bpy.data.collections, bpy.data.objects
rep = dict(objects_before=len(O), movers={}, exposed=[])

assert 'B001 | LLM' not in O, 'LLM word must already be removed (U1-LLM-TEXT)'
for n in ('Back bench sign', 'Ceramic tray', 'Workshop environment'):
    assert n not in C, n + ' already exists: set already prepared?'
ws = C['Workshop set']
OLD = {'bench_sign': ('06  •  B007   /   The idea', 'Back bench sign'),
       'tray': ('10  •  B008   /   Ceramic tray', 'Ceramic tray')}
ENV = ['00  •  Camera & light', '01  •  Atelier', '02  •  Cherry workbench', '03  •  Brush jar',
       '05  •  Terminal & keyboard']
DICT = '04  •  B001–02   /   English dictionary'
assert sorted(c.name for c in ws.children) == sorted(ENV + [DICT] + [v[0] for v in OLD.values()]), \
    [c.name for c in ws.children]

# ---- 1 rigid movers
for g, (old_name, new_name) in OLD.items():
    members = sets['groups']['rigid_movers'][g]['members']
    old = C[old_name]
    assert sorted(o.name for o in old.objects) == sorted(members), (g, [o.name for o in old.objects])
    root = O[members[0]]
    assert root.parent is None and root.animation_data is None
    assert root.matrix_world.to_3x3().is_identity, '%s rest must have no rotation/scale' % root.name
    for n in members:
        ob = O[n]
        assert len(ob.users_collection) == 1, (n, [c.name for c in ob.users_collection])
        assert not (ob.animation_data and ob.animation_data.action), n
        assert ob.parent is None or ob.parent.name in members, (n, ob.parent)
        for s in ob.material_slots:  # instances get new per-instance Object Info values: must not be used
            if s.material and s.material.node_tree:
                bad = [x.name for x in s.material.node_tree.nodes
                       if x.bl_idname in ('ShaderNodeObjectInfo', 'ShaderNodeParticleInfo')]
                assert not bad, ('material reads per-object info; instancing could change it', n, bad)
    mw_before = {n: [list(r) for r in O[n].matrix_world] for n in members}
    new = C.new(new_name)
    offset = root.matrix_world.translation.copy()
    new.instance_offset = offset
    for n in members:
        new.objects.link(O[n])
        old.objects.unlink(O[n])
    emp = O.new('Set rest | ' + new_name, None)
    emp.instance_type = 'COLLECTION'
    emp.instance_collection = new
    emp.matrix_world = Matrix.Translation(offset)
    old.objects.link(emp)
    rep['movers'][g] = dict(collection=new_name, instance_offset=list(offset), rest_empty=emp.name,
                            in_old_collection=old_name, members=members, matrix_world=mw_before)

# ---- 2 environment collection; dictionary collection leaves the set (own library kit/assets/dictionary.blend)
env = C.new('Workshop environment')
for n in ENV:
    env.children.link(C[n])
    ws.children.unlink(C[n])
dmem = sets['groups']['rigged_assets']['dictionary']['members']
dc = C[DICT]
assert sorted(o.name for o in dc.all_objects) == sorted(dmem) and len(dmem) == 39 and not dc.children, \
    ('dictionary collection is not exactly the 39 dictionary objects', len(dc.all_objects))
for n in dmem:
    ob = O[n]
    assert list(ob.users_collection) == [dc], (n, [c.name for c in ob.users_collection])
    assert all(ch.name in dmem for ch in ob.children), (n, [ch.name for ch in ob.children])
dmats = sorted({s.material.name for n in dmem for s in O[n].material_slots if s.material})
ws.children.unlink(dc)
for n in dmem:
    O.remove(O[n], do_unlink=True)
C.remove(dc)
rep['dictionary_removed'] = dict(collection=DICT, objects=dmem, materials_used=dmats)
ws.children.unlink(C[OLD['bench_sign'][0]]); ws.children.unlink(C[OLD['tray'][0]])
ws.children.link(env); ws.children.link(C[OLD['bench_sign'][0]]); ws.children.link(C[OLD['tray'][0]])

# ---- 3 expose animated material inputs (set materials only)
for p in look['params']:
    if p.get('replaced_by') or p['owner'] not in bpy.data.materials:
        continue
    m = bpy.data.materials[p['owner']]
    assert m.library is None and m.users > 0, p['owner']
    node, inp, idx = p['prop'].rsplit('|', 3)[1:]
    assert int(idx) == 0
    nt = m.node_tree
    sock = nt.nodes[node].inputs[int(inp)]
    assert not sock.is_linked, ('already linked', p['prop'])
    rest = float(sock.default_value)
    att = nt.nodes.new('ShaderNodeAttribute')
    att.attribute_type = 'VIEW_LAYER'
    att.attribute_name = p['prop']
    att.name = att.label = 'Expose | %s | %s' % (node, inp)
    add = nt.nodes.new('ShaderNodeMath')
    add.operation = 'ADD'
    add.use_clamp = False
    add.name = add.label = 'Expose ADD | %s | %s' % (node, inp)
    add.inputs[1].default_value = rest
    nt.links.new(att.outputs['Fac'], add.inputs[0])
    nt.links.new(add.outputs['Value'], sock)
    loc = nt.nodes[node].location
    att.location = (loc.x - 420, loc.y - 60 * int(inp)); add.location = (loc.x - 200, loc.y - 60 * int(inp))
    assert sock.is_linked and sock.links[0].from_node == add
    rep['exposed'].append(dict(material=m.name, node=node, input=int(inp), socket=sock.name,
                               prop=p['prop'], rest=rest))
assert len(rep['exposed']) == 11, len(rep['exposed'])   # CRT: Phosphor Glow + 5 x (Map Range, Map Range.001)

rep['objects_after'] = len(O)
assert rep['objects_after'] == rep['objects_before'] + 2 - 39, rep['objects_after']
bpy.ops.wm.save_mainfile()
json.dump(rep, open(PROOF, 'w'), indent=1)
print('SET EXPOSE OK movers', list(rep['movers']), 'exposed', len(rep['exposed']), 'objects', rep['objects_after'])
