"""Extract the original arrow profiles from the Unit 5 working library."""
import bpy, pathlib
P=pathlib.Path(__file__).resolve().parent
bpy.ops.wm.read_factory_settings(use_empty=True)
profiles={'Boat shaft':'Shaft | canoe','Boat head':'Head | canoe','Boat pin':'Pin | canoe','Shared shaft':'Mean • shaft','Shared head':'Mean • head','Origin':'Distant | hearth'}
with bpy.data.libraries.load(str(P/'sources/fleet05.blend')) as (a,d):d.objects=list(profiles.values())
output=set()
for name,ob in zip(profiles,d.objects):
 mesh=ob.data.copy();mesh.name='Concept | '+name
 print(name,ob.type,len(mesh.vertices),len(mesh.materials))
 output.add(mesh)
bpy.data.libraries.write(str(P/'sources/Concepts.blend'),output,compress=True,fake_user=True)
