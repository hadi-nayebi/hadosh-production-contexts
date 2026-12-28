"""Render native 720p Cycles film frames from the editable Blender scene."""
import bpy,sys,os,pathlib,time
s=bpy.context.scene;r=s.render
stamp=os.getenv('DIRECTION_07_INPUTS')
if stamp:
 import json
 root=pathlib.Path(__file__).resolve().parent
 sys.path.insert(0,str(root))
 import framecheck07 as check
 if bpy.app.version!=(4,3,2):
  raise RuntimeError('Use Blender 4.3.2')
 saved=json.loads(s.get('edit_identity','{}'))
 actual=check.edit(root)
 if saved!=actual:
  raise RuntimeError('Rebuild the edited Unit 7 scene. Changed files '+str([k for k,v in actual.items() if saved.get(k)!=v]))
args=sys.argv[sys.argv.index('--')+1:];out=pathlib.Path(args[0]).resolve();out.mkdir(exist_ok=True,parents=True)
r.image_settings.file_format='PNG';r.image_settings.color_mode='RGB';r.image_settings.color_depth='8';r.image_settings.compression=15
r.resolution_percentage=int(os.getenv('SIZE','100'));s.cycles.samples=int(os.getenv('SAMPLES','3'))
s.cycles.use_denoising=False;r.use_persistent_data=True;r.use_sequencer=False;r.threads_mode='FIXED';r.threads=int(os.getenv('THREADS','8'));r.dither_intensity=0
assert not any(z.is_missing for z in bpy.data.libraries)
if stamp and check.start(out,check.inputs(root,pathlib.Path(bpy.data.filepath)),False)!=stamp:
 raise ValueError('Changed Unit 7 source')
seq=[int(f) for f in args[1:]]
assert seq and seq==sorted(seq) and min(seq)>=1 and max(seq)<=s.frame_end
start=time.time()
for n,f in enumerate(seq):
 if f>s['grid_done'] and s.use_nodes:
  # After the grid has disappeared the normal world and foreground use one pass.
  r.use_compositing=False;r.film_transparent=False;s.use_nodes=False;s.view_layers[1].use=False
  s.view_layers[0].layer_collection.children['Origin grid'].exclude=False
 s.frame_set(f);dst=out/('%05d.png'%f)
 r.filepath=str(out/('tmp-%d-%05d.png'%(os.getpid(),f)));bpy.ops.render.render(write_still=True);os.replace(r.filepath,dst)
 if stamp:check.record(dst,f,stamp)
 print('DONE7',f,n+1,round(time.time()-start,2),flush=True)
