"""Produce the reduced asset library. The old grid geometry never enters the new scene."""
import bpy,pathlib,json,sys,hashlib
p=pathlib.Path(__file__).resolve().parent
src=pathlib.Path(sys.argv[sys.argv.index('--')+1]).resolve()
assert hashlib.sha256(src.read_bytes()).hexdigest()=='ada437de23756525bf7408b801a1c824f65282f78598c2708f6c0da9eff17723'
bpy.ops.wm.read_factory_settings(use_empty=True)
sc=bpy.context.scene
with bpy.data.libraries.load(str(src)) as (a,d):
 d.objects=[n for n in a.objects if not n.startswith(('Origin grid','Common grid','Dash | ','Landed axis '))]
 assert len(a.objects)-len(d.objects)==21774
 d.worlds=list(a.worlds)
sc.world=d.worlds[0]
for ob in d.objects:sc.collection.objects.link(ob)
sc.camera=sc.objects['Camera • continuous'];sc.frame_end=3236
for i in bpy.data.images:i.filepath=str(p/'prints'/pathlib.Path(i.filepath).name)
for i in bpy.data.fonts:
 if i.packed_file:
  dest=p/'kit/fonts'/pathlib.Path(i.filepath).name
  if not dest.exists():dest.write_bytes(i.packed_file.data)
  i.filepath=str(dest)
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(p/'sources/fleet05.blend'),compress=True,relative_remap=True)
print('SAVED',len(sc.objects),flush=True)
from mathutils import Vector
for f in (1,100,440,501,601,830,1000,1400,1780,1900,2350,2520,2750,3040,3236):
 sc.frame_set(f);K=sc.camera.matrix_world.inverted()
 def v(x):return ' '.join('%.4g'%i for i in x)
 print(f, v(sc.camera.matrix_world.translation),v(sc.camera.matrix_world.to_quaternion()))
 for o in sc.objects:
  if o.name in ['Shaft | canoe','Pin | canoe','Head | canoe','Mean • shaft','Distant | hearth','Axis word size','Arc | canoe 0','Glow run | canoe','Wire boat | canoe | rim','Memory 02 • speed','Memory 01 • the tray','Tag | houseboat • lettering','Name • boatness','Amber • CRT phosphor','Axis word speed','Common run','Nucleus | canoe','Print example | boatness','Hub | local','Hub | distant'] and (o.color[3]>.001 and o.matrix_world.to_scale().length>.0001):
   print(o.name,v(K@o.matrix_world.translation),v(o.matrix_world.to_scale()),'alpha',round(o.color[3],2),o.active_material and o.active_material.name)
 if f==3236:
  for o in sc.objects:
   if o.name.startswith('Head | '):print(o.name, v(o.matrix_world@Vector((0,0,1))-Vector((3.7927,2.2242,1.027))))
