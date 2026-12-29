import bpy,pathlib,sys,time,os
s=bpy.context.scene; r=s.render
if s.sequence_editor:s.sequence_editor_clear()
for take in list(bpy.data.sounds):bpy.data.sounds.remove(take,do_unlink=True)
r.resolution_percentage=100;r.threads_mode='FIXED';r.threads=2
s.cycles.samples=4;s.cycles.use_denoising=False
r.use_persistent_data=True;r.use_sequencer=False
r.use_compositing=bool(int(os.getenv('GLOW','1')))
r.image_settings.file_format='PNG';r.image_settings.color_mode='RGB';r.image_settings.color_depth='8';r.image_settings.compression=12
assert r.engine=='CYCLES' and not any(l.is_missing for l in bpy.data.libraries)
t=time.monotonic()
for f in map(int,sys.argv[sys.argv.index('--')+1:]):
 assert s.frame_start<=f<=s.frame_end
 s.frame_set(f)
 r.filepath=str(pathlib.Path(__file__).parent/(os.getenv('PREFIX','native')+str(f)+'.png'))
 pathlib.Path(r.filepath).parent.mkdir(exist_ok=True,parents=True)
 bpy.ops.render.render(write_still=True)
 print('POSE',f,time.monotonic()-t,flush=True)
