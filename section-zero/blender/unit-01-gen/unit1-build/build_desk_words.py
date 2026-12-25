"""LIB-DESKWORDS: build kit/assets/desk_words.blend from Unit 1 FIX1 (run only in an admitted session).

Method (ASSET-METHOD.md split; sources: Blender Studio shot builder / Sprite Fright lib/ files; Blender manual
Link & Append, Collection Instance, Attribute node 'Instancer' type; Blender Studio 'Rigging Shaders'):
  * each desk word is a RIGID MOVER: its parts never move relative to its root, so the word is one asset
    collection 'Desk word | <NAME>' with the root at identity; a shot LINKS the collection and INSTANCES it with
    a local empty that carries the word's motion (sparse keys). No override, nothing appended.
  * the one animated material value (1, 2, 3 glint sweep, B007 | Numeral glint Math.inputs[1], -0.22 -> 1.22
    f919-939) is exposed: library value = rest (-0.22) + Attribute(Instancer, 'glint'); the shot keys the
    instancer's 'glint' property 0 -> 1.44 with the same curve shape. Default 0 = rest, so any unit that does
    not set it sees the rest look.
  * Glaze | seafoam keys never change value (dead channels, U1-CLEAN-CHANNELS): the library keeps the constant.
  * fonts/borders come from FIX1, where FA-J23 (merged Fraunces) and FA-J27 (bevel border) are applied.
FIX1 is opened read-only in memory and the library is written with save_as to a NEW path; FIX1 on disk is
never written. Asserts before save.
"""
import bpy, os, sys
from mathutils import Matrix

ROOT = os.path.expanduser('~/workspace/projects/section-zero-blender')
OUT = os.path.join(ROOT, 'kit/assets/desk_words.blend')
WORDS = {'B001 | Words': 'WORDS', 'B001 | Numbers': 'NUMBERS', 'B002 | English': 'ENGLISH',
         'B003 | First numbers': '1, 2, 3'}
GLINT_MAT, GLINT_REST = 'B007 | Numeral glint', -0.22

src = bpy.data.filepath
assert src.endswith('Atelier-Ravi-FIX1.blend'), src
keep = set()
for root in WORDS:
    ob = bpy.data.objects[root]
    keep.add(ob); keep.update(ob.children_recursive)
# remove everything else (objects, scene strips, other scenes' content)
for ob in list(bpy.data.objects):
    if ob not in keep:
        bpy.data.objects.remove(ob, do_unlink=True)
scene = bpy.context.scene
if scene.sequence_editor:
    scene.sequence_editor_clear()
for c in list(bpy.data.collections):
    bpy.data.collections.remove(c)
lib_parent = bpy.data.collections.new('Desk words')
scene.collection.children.link(lib_parent)
for root, name in WORDS.items():
    ob = bpy.data.objects[root]
    coll = bpy.data.collections.new('Desk word | %s' % name)
    lib_parent.children.link(coll)
    for o in [ob] + list(ob.children_recursive):
        for uc in list(o.users_collection):
            uc.objects.unlink(o)
        coll.objects.link(o)
        assert not (o.animation_data and o.animation_data.action) or o is ob, ('animated part', o.name)
    ob.animation_data_clear()
    ob.matrix_world = Matrix.Identity(4)   # motion lives on the shot's instancer empty
    coll.instance_offset = (0, 0, 0)
    coll.asset_mark()
# materials: drop dead/moved animation, expose the glint
for m in bpy.data.materials:
    if m.node_tree and m.node_tree.animation_data:
        m.node_tree.animation_data_clear()
gm = bpy.data.materials[GLINT_MAT]
nt = gm.node_tree
math_node = nt.nodes['Math']
assert not math_node.inputs[1].is_linked
attr = nt.nodes.new('ShaderNodeAttribute'); attr.name = attr.label = 'glint (instancer)'
attr.attribute_type = 'INSTANCER'; attr.attribute_name = 'glint'
add = nt.nodes.new('ShaderNodeMath'); add.name = add.label = 'glint rest + offset'
add.operation = 'ADD'; add.inputs[1].default_value = GLINT_REST
nt.links.new(attr.outputs['Fac'], add.inputs[0])
nt.links.new(add.outputs['Value'], math_node.inputs[1])
bpy.data.orphans_purge(do_local_ids=True, do_linked_ids=False, do_recursive=True)
n_obj = len(bpy.data.objects)
assert n_obj == len(keep), (n_obj, len(keep))
assert not [a.name for a in bpy.data.actions if a.users]
fonts = {f.name: f.filepath for f in bpy.data.fonts}
print('FONTS', fonts)
bpy.ops.wm.save_as_mainfile(filepath=OUT, compress=True, relative_remap=True, copy=True)
print('DESK WORDS LIB OK %s objects %d collections %s' % (OUT, n_obj, [c.name for c in lib_parent.children]))
