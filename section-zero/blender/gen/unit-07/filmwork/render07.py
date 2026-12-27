"""Render a selected list of frames in Blender Cycles."""
import bpy,sys,os,pathlib,time
s=bpy.context.scene;r=s.render
args=sys.argv[sys.argv.index('--')+1:];out=pathlib.Path(args[0]).resolve();out.mkdir(exist_ok=True,parents=True)
r.image_settings.file_format='PNG';r.image_settings.color_mode='RGB';r.image_settings.color_depth='8';r.image_settings.compression=33
r.resolution_percentage=int(os.environ.get('SIZE','75'));s.cycles.samples=int(os.environ.get('SAMPLES','4'))
s.cycles.use_denoising=False;r.use_persistent_data=True;r.use_sequencer=False;r.threads_mode='FIXED';r.threads=int(os.getenv('THREADS','8'));r.dither_intensity=0
assert not any(z.is_missing for z in bpy.data.libraries)
seq=[int(f) for f in args[1:]]
if len(seq)==1 and seq[0]<0:seq=list(range(1,s.frame_end+1,-seq[0]))
start=time.time()
for n,f in enumerate(seq):
 s.cycles.samples=int(os.environ.get("SAMPLES","4" if f<878 else "3"))
 if f>952 or os.getenv('QUICK'):
  r.use_compositing=False;r.film_transparent=False;s.use_nodes=False;s.view_layers[1].use=False
  s.view_layers[0].layer_collection.children['Origin grid'].exclude=False
 s.frame_set(f);dst=out/('%05d.png'%f)
 r.filepath=str(out/('tmp-%05d.png'%f));bpy.ops.render.render(write_still=True);os.replace(r.filepath,dst)
 print('DONE7',f,n+1,round(time.time()-start,2),flush=True)
