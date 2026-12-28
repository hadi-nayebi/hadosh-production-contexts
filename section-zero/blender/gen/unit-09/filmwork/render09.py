"""Render individual, range, or cue frames from the saved editable scene."""
import bpy,os,sys,time,pathlib,hashlib,json
argv=sys.argv[sys.argv.index('--')+1:]
dst=pathlib.Path(argv[0]);dst.mkdir(parents=True,exist_ok=True)
s=bpy.context.scene;r=s.render;c=s.cycles
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parents[1]))
import render_stamp09 as stamp
stamp.verify(dst,create=True)
inputs=stamp.digest(dst/'render-inputs.json')
# A new cache must also reject an old scene left beside updated sources.
work=pathlib.Path(__file__).resolve().parent
saved=json.loads(s['build'])
for key,expected in saved.items():
 if key.endswith(('.py','.blend','.ttf')) or key.startswith('unit9-build/spec/') or key=='audio/Unit-09.wav':
  src=work/key
  with src.open('rb') as fh:
   if hashlib.file_digest(fh,'sha256').hexdigest()!=expected:
    raise RuntimeError('Rebuild the scene after changing '+key)
# Release the embedded monitor mix only in this picture-only process.
# The saved scene and the PCM file used for delivery remain intact.
if s.sequence_editor:s.sequence_editor_clear()
for take in list(bpy.data.sounds):bpy.data.sounds.remove(take,do_unlink=True)
r.resolution_percentage=int(os.getenv('SIZE','100'))
r.threads_mode='FIXED';r.threads=int(os.getenv('THREADS','8'))
c.samples=int(os.getenv('SAMPLES','4'));c.use_denoising=False
r.use_persistent_data=True;r.use_sequencer=False
r.use_compositing=bool(int(os.getenv('GLOW','1')))
r.image_settings.file_format='PNG';r.image_settings.color_mode='RGB';r.image_settings.color_depth='8';r.image_settings.compression=12
assert r.engine=='CYCLES' and not any(l.is_missing for l in bpy.data.libraries)
fns=[]
for item in argv[1:]:
 if ':' in item:
  a,b,*h=item.split(':');fns+=list(range(int(a) if a else 1,(int(b) if b else s.frame_end)+1,int(h[0]) if h else 1))
 elif item.startswith('t'):fns.append(min(s.frame_end,1+round(30*float(item[1:]))))
 else:fns.append(int(item))
cl=time.time()
c0=c.samples
if not fns or min(fns)<s.frame_start or max(fns)>s.frame_end:
 raise ValueError('Render within the current film only')
for f in fns:
 s.frame_set(f)
 c.samples=8 if f<=8 else c0
 r.filepath=str(dst/('%05d.png'%f))
 if 'FINISHED' not in bpy.ops.render.render(write_still=True):
  raise RuntimeError('Render interrupted')
 stamp.record_frame(pathlib.Path(r.filepath),f,inputs)
 print('POSE',f,round(time.time()-cl,3),flush=True)

