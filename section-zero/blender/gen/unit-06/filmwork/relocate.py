"""Inspect the relocated archive and exercise a small unsaved edit on the live rig."""
import bpy,pathlib,sys,json,hashlib
from mathutils import Vector
p=pathlib.Path(__file__).resolve().parent
sc=bpy.context.scene;n=sc['unit'];here=p/f'unit{n}-build';s=json.loads((here/'spec/map.json').read_text())
for b in bpy.data.libraries:
 assert not b.is_missing and b.filepath.startswith('//')
 f=pathlib.Path(bpy.path.abspath(b.filepath)).resolve()
 assert f.is_relative_to(p) and f.is_file(),f
for i in list(bpy.data.images)+list(bpy.data.fonts):
 if i.filepath=='<builtin>':continue
 if i.filepath:
  f=pathlib.Path(bpy.path.abspath(i.filepath)).resolve()
  if i.name.startswith(('B033','B040')):
   assert f.is_relative_to(p) and f.is_file() and i.packed_file and f.read_bytes()==i.packed_file.data
  assert i.packed_file or (f.is_relative_to(p) and f.is_file())
assert not [o.name for o in sc.objects if o.is_missing]
sc.frame_set(sc.frame_end if n==5 else 1)
tip=sc.objects['Tip | canoe'];head=sc.objects['Head | canoe'];shaft=sc.objects['Shaft | canoe']
a=head.matrix_world.translation.copy();tip.delta_location.x+=.001;bpy.context.view_layer.update()
assert abs((head.matrix_world.translation-a).length-.001)<1e-5
assert (shaft.matrix_world@Vector((0,0,1))-head.matrix_world@Vector((0,0,-1))).length<.000025
tip.delta_location.x-=.001;bpy.context.view_layer.update()
assert (head.matrix_world.translation-a).length<1e-5
print('RESTORED',n,sc.frame_end,len(sc.objects),[l.filepath for l in bpy.data.libraries],flush=True)
