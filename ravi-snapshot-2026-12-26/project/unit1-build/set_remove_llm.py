"""U1-LLM-TEXT apply: remove the Unit 1 beat word 'B001 | LLM' (and its material 'B001 | LLM | phosphor')
from kit/workshop_set.blend. Run ONLY in a Ravi-admitted Blender session, after a backup copy of the set.

Decision (unit1-build/LLM-TEXT-DECISION.md): 'LLM' is Unit 1 beat 1's screen word (types on f61-76,
wipes off f736-745 in FIX1). In the set it sits in its post-wipe shader state (Math 1.01 / Math.001 0.0),
so it renders nothing in any unit, the same 'present but hidden' pattern as the 1e-4-scale beat graphics
removed by set_clean.py. Sets hold the environment only; shot props live in the shot (Blender Studio
production pipeline; Blender manual Link & Append / Library Overrides). Unit 1 builds it locally like
'B007 | Google'.

Refuses unless: object is a FONT 'LLM' parented to 'CRT | glass', has no children, no object animation,
and its material is in the wiped state (Math.001 input 1 == 0, i.e. invisible at rest).
"""
import bpy

NAME, MAT = 'B001 | LLM', 'B001 | LLM | phosphor'
ob = bpy.data.objects.get(NAME)
assert ob is not None, 'missing ' + NAME
assert ob.type == 'FONT' and ob.data.body == 'LLM', (ob.type, getattr(ob.data, 'body', None))
assert ob.parent and ob.parent.name == 'CRT | glass', ob.parent
assert not ob.children, [c.name for c in ob.children]
assert not (ob.animation_data and ob.animation_data.action), 'LLM has object animation; refusing'
m = bpy.data.materials[MAT]
assert m.users == 1, ('material shared', m.users)
wipe = m.node_tree.nodes['Math.001'].inputs[1].default_value
assert abs(wipe) < 1e-6, ('LLM not in wiped (invisible) state in set; refusing', wipe)

n0 = len(bpy.data.objects)
curve = ob.data
bpy.data.objects.remove(ob, do_unlink=True)
if curve.users == 0:
    bpy.data.curves.remove(curve)
if m.users == 0:
    bpy.data.materials.remove(m)
bpy.data.orphans_purge(do_local_ids=True, do_linked_ids=False, do_recursive=True)
assert len(bpy.data.objects) == n0 - 1, (n0, len(bpy.data.objects))
assert NAME not in bpy.data.objects and MAT not in bpy.data.materials
assert not [o.name for o in bpy.data.objects if o.animation_data and o.animation_data.action]
bpy.ops.wm.save_mainfile(compress=True)
print('SET REMOVE LLM OK objects %d' % len(bpy.data.objects))
