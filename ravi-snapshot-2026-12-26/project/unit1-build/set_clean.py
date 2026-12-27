"""U1-SET-CLEAN + SET-TRUTH-U1 apply: edit kit/workshop_set.blend (run only in an admitted session,
after run_u1_assets_session.sh has copied the backup).

1. Remove Unit 1 beat graphics the set carried hidden at scale 1e-4 (B006 Two possibilities, B006 next step,
   Echo fork, Echo fork.001, Echo junction, Echo opening) plus their orphaned data. They belong to Unit 1
   (Blender Studio production files: sets hold the environment only; shot props live in the shot/asset file).
2. Sign truth (SET-TRUTH-U1, unit1-build/spec/sets.json): the set takes locked Unit 1's sign text world matrix
   and 'Sign | brushed lettering' colour, the only version any locked unit shows.
Asserts before save; the before/after evaluated dumps are compared in plain Python by set_clean_compare.py.
"""
import bpy, json, os, sys
from mathutils import Matrix

ROOT = os.path.expanduser('~/workspace/projects/section-zero-blender')
S = json.load(open(os.path.join(ROOT, 'unit1-build/spec/sets.json')))
T = S['mismatch_pieces']['B007 | LANGUAGE MODELS']['truth']
REMOVE = ['B006 | next step', 'Echo | fork', 'Echo | fork.001', 'Echo | junction', 'Echo | opening',
          'B006 | Two possibilities']

n0 = len(bpy.data.objects)
for n in REMOVE:
    ob = bpy.data.objects.get(n)
    assert ob is not None, 'missing ' + n
    assert max(ob.matrix_world.to_scale()) < 1e-3 + 1e-9, (n, 'not hidden-scale; refusing')
    bpy.data.objects.remove(ob, do_unlink=True)
# orphaned meshes/curves/materials of the removed objects go with them (manual: Purge Unused Data)
bpy.data.orphans_purge(do_local_ids=True, do_linked_ids=False, do_recursive=True)
assert len(bpy.data.objects) == n0 - len(REMOVE), (n0, len(bpy.data.objects))

sign = bpy.data.objects['B007 | LANGUAGE MODELS']
assert sign.parent and sign.parent.name == T['text_parent']
bpy.context.view_layer.update()
want = Matrix(T['text_world_matrix_at_rest'])
sign.matrix_world = want
bpy.context.view_layer.update()
err = max(abs(a - b) for ra, rb in zip(sign.matrix_world, want) for a, b in zip(ra, rb))
assert err < 1e-5, err
mat = bpy.data.materials['Sign | brushed lettering']
c = tuple(T['lettering_body_and_bounce_colour'])
mat.node_tree.nodes['Body'].inputs['Color'].default_value = c
mat.node_tree.nodes['Bounce'].inputs['Color'].default_value = c
mat.diffuse_color = c
assert not [o.name for o in bpy.data.objects if o.animation_data and o.animation_data.action]
bpy.ops.wm.save_mainfile(compress=True)
print('SET CLEAN OK removed %d, sign err %.2e, objects %d' % (len(REMOVE), err, len(bpy.data.objects)))
