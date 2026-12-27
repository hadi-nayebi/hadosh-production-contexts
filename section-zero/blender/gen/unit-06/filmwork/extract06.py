"""Make the local library from the verified v6 source without its obsolete control rig."""
import bpy,sys,hashlib,pathlib
root=pathlib.Path(__file__).resolve().parent
source=pathlib.Path(sys.argv[sys.argv.index('--')+1]).resolve()
assert hashlib.sha256(source.read_bytes()).hexdigest()=='a54f6d3ddbab93b9cd705ed99127025373ce13aa37660025a594bd2129e37adc'
bpy.ops.wm.read_factory_settings(use_empty=True)
sc=bpy.context.scene
bpy.context.preferences.filepaths.save_version=0
keep=('Drum ','ID ','Role ','Follow ','Use ','Home ','House ','Mean •','Shaft |','Head |','Pin |','Step •','houseboat |','cutter |','liner |','kayak |','carrack |')
exact=('Camera • continuous','Boatness','House','Common origin','Distant | hearth','Voyage','Destination','Registration 0')
with bpy.data.libraries.load(str(source)) as (a,b):
 b.objects=[k for k in a.objects if k.startswith(keep) or k in exact]
for o in b.objects:
 sc.collection.objects.link(o)
# Keep the source colour performances, fonts, silhouettes, and materials. New placement is local to the unit.
for o in list(sc.objects):
 if o.parent:o.parent=None
 o.constraints.clear()
 if o.animation_data:
  for d in list(o.animation_data.drivers):o.driver_remove(d.data_path,d.array_index)
for a in bpy.data.fonts:
 if a.filepath=='<builtin>':continue
 f=root/'kit/fonts'/pathlib.Path(a.filepath).name
 if not f.is_file() and a.packed_file:f.write_bytes(a.packed_file.data)
 assert f.is_file(),(a.name,f.name)
 a.filepath=str(f)
sc.camera=sc.objects['Camera • continuous'];sc.frame_end=2346
bpy.ops.outliner.orphans_purge(do_local_ids=True,do_linked_ids=True,do_recursive=True)
bpy.ops.wm.save_as_mainfile(filepath=str(root/'sources/fleet06.blend'),compress=True,relative_remap=True)
print('LIBRARY',len(sc.objects))
