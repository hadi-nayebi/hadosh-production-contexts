"""Add 'Amber • CRT phosphor' to u4_props.blend B048 collection, reusing the
Unit 5 definition (append object from u5_props.blend: mesh 'ball', material
'Glass • object emission', object colour). Run inside Blender with
u4_props.blend loaded. Refuses if already present."""
import bpy, os, sys

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
U5 = os.path.join(ROOT, 'unit5-build/assets/u5_props.blend')
NAME = 'Amber • CRT phosphor'
COLL = 'U4 | B048  •  Inside the computer'

if NAME in bpy.data.objects:
    raise SystemExit('REFUSE: %r already in u4_props' % NAME)
if COLL not in bpy.data.collections:
    raise SystemExit('REFUSE: collection %r missing' % COLL)
before_objs = set(bpy.data.objects.keys())
with bpy.data.libraries.load(U5, link=False) as (src, dst):
    if NAME not in src.objects:
        raise SystemExit('REFUSE: %r not in u5_props' % NAME)
    dst.objects = [NAME]
new = [o for o in bpy.data.objects if o.name not in before_objs]
print('appended:', [o.name for o in new])
ob = bpy.data.objects.get(NAME)
if ob is None:
    raise SystemExit('REFUSE: append did not produce %r' % NAME)
# strip Unit 5 animation; Unit 4 spec anim channels drive scale
if ob.animation_data:
    ob.animation_data_clear()
for coll in list(ob.users_collection):
    coll.objects.unlink(ob)
bpy.data.collections[COLL].objects.link(ob)
glass = bpy.data.objects.get('CRT | glass')
if glass is None:
    raise SystemExit('REFUSE: CRT | glass missing in u4_props')
ob.parent = glass
ob.matrix_parent_inverse.identity()
ob.location = (0.0, 1.2719999551773071, 0.0)
ob.rotation_euler = (0.0, 0.0, 0.0)
ob.scale = (0.0105, 0.0105, 0.0105)
ob.color = (1.0, 0.630757153, 0.346704066, 1.0)
ob.hide_render = True
ob.hide_viewport = True
ob['background'] = 'True'
ob['lesson'] = '4'
ob['continuity'] = 'same amber point Unit 5 opens with (Amber - CRT phosphor)'
print('amber mesh', ob.data.name, 'verts', len(ob.data.vertices),
      'materials', [m.name if m else None for m in ob.data.materials],
      'color', list(ob.color), 'parent', ob.parent.name,
      'collections', [c.name for c in ob.users_collection])
bpy.ops.wm.save_mainfile()
print('AMBER ADDED OK')
