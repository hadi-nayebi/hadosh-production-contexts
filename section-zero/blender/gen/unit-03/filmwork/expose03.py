import bpy,sys,os,pathlib,json,hashlib
base=pathlib.Path(__file__).resolve().parent
sys.path.insert(0,str(base/'kit'))
import u3_late as late
sc=bpy.context.scene
path=base/'unit3-build/B033-exposure.png'
assert not path.exists() and 'unit3_exposure' not in sc
f=2964
sc.frame_set(f)
print('Camera',sc.camera.name,tuple(sc.camera.location),flush=True)
nodes=[o for o in sc.objects if o.name.startswith('Viewfinder corner') or o.name in ('01 | enamel','Ink | 01','Tag | 01')]
print([(o.name,o.type,o.hide_render,o.visible_camera) for o in nodes],flush=True)
assert len(nodes)==7 and sc.objects['Shutter blade'].hide_render
vis=[o.visible_camera for o in nodes]
for o in nodes:o.visible_camera=False
r=sc.render;c=sc.cycles
orig=r.filepath,c.samples,r.image_settings.file_format,r.image_settings.color_mode,r.resolution_percentage,r.threads_mode,r.threads
r.threads_mode='FIXED';r.threads=8;r.resolution_percentage=100;c.samples=8
r.filepath=str(path.with_suffix('.part.png'));r.image_settings.file_format='PNG';r.image_settings.color_mode='RGB'
bpy.ops.render.render(write_still=True)
os.replace(r.filepath,path)
r.filepath,c.samples,r.image_settings.file_format,r.image_settings.color_mode,r.resolution_percentage,r.threads_mode,r.threads=orig
for o,old in zip(nodes,vis):o.visible_camera=old
im=late.replace_exposure(sc,path)
assert im.packed_file and bytes(im.packed_file.data)==path.read_bytes()
sc['B033 shutter frame']=f
sc.frame_set(1)
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(base/'unit3-build/Picture-03-GEN.blend'),compress=True,relative_remap=True)
print('EXPOSURE',f,hashlib.sha256(path.read_bytes()).hexdigest())
