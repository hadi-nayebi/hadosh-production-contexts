"""Render actual Cycles pictures. Frame numbers or t=design seconds.
The cached poses belong to one scene fingerprint only.
"""
import bpy,sys,json,pathlib,os,time,hashlib,subprocess
args=sys.argv[sys.argv.index('--')+1:]
dst=pathlib.Path(args[0]).absolute();dst.mkdir(exist_ok=True,parents=True)
s=bpy.context.scene; r=s.render;c=s.cycles
bpy.context.preferences.edit.use_global_undo=False
r.resolution_percentage=int(os.getenv('SIZE','100'));r.threads_mode='FIXED';r.threads=int(os.getenv('THREADS','8'))
c.samples=int(os.getenv('SAMPLES','4'));c.use_denoising=False
r.use_persistent_data=bool(int(os.getenv('CACHE','1')));r.use_sequencer=False
r.use_compositing=bool(int(os.getenv('GLOW','1')))
r.image_settings.file_format='PNG';r.image_settings.color_mode='RGB';r.image_settings.color_depth='8';r.image_settings.compression=12
assert r.engine=='CYCLES' and not any(l.is_missing for l in bpy.data.libraries)
clock=json.loads(s['clock'])
def resolve(t):
 for (x,x1),(y,y1) in zip(clock,clock[1:]):
  if t<=y:return max(1,min(s.frame_end,round(30*(x1+(t-x)*(y1-x1)/(y-x)))+1))
 return s.frame_end
mark=dst/'profile'
standard=r.resolution_percentage
base_samples=c.samples
detail=int(os.getenv('INSERT_SCALE','2'))
assert detail in (1,2,3)
stamp=hashlib.sha256((s['build']+str(detail)+str((r.resolution_percentage,c.samples,r.use_compositing))).encode()).hexdigest()
if mark.exists():assert mark.read_text()==stamp,'Choose a new cache for the revised source or profile.'
else:mark.write_text(stamp)
cl=time.time();n=0;fns=[]
for item in args[1:]:
 if ':' in item:
  a,b,*h=item.split(':');fns+=list(range(int(a) if a else 1,(int(b) if b else s.frame_end)+1,int(h[0]) if h else 1))
 elif item.startswith('t'):fns.append(resolve(float(item[1:])))
 else:fns.append(int(item))
for f in fns:
 out=dst/('%05d.png'%f)
 if out.exists() and out.stat().st_size>512 and out.read_bytes()[-8:-4]==b'IEND':continue
 s.frame_set(f)
 # Both branches of the live magnifier come from this same camera frame.
 # Supersample the insert in Cycles, then reduce the whole frame only once.
 high=bool(s.node_tree.nodes['Live side glass'].check and r.use_compositing and detail>1)
 # A larger crop amplifies sampling noise. Spend extra samples on the glass
 # and on the grid crossing the many fine lines in the last hold.
 c.samples=base_samples*(3 if high else 2 if f>=round(s['score_start']*30)+1 else 1)
 r.resolution_percentage=standard*detail if high else standard
 r.filepath=str(dst/('tmp-%d.png'%os.getpid()));bpy.ops.render.render(write_still=True)
 if high:
  tmp=dst/('reduced-%d.png'%os.getpid())
  subprocess.run(['ffmpeg','-v','error','-y','-threads','2','-i',r.filepath,
    '-vf','scale=%d:%d:flags=lanczos,format=rgb24'%(r.resolution_x*standard//100,r.resolution_y*standard//100),
    '-frames:v','1','-threads','2','-compression_level','2',str(tmp)],check=True)
  os.replace(tmp,out);os.unlink(r.filepath)
 else:os.replace(r.filepath,out)
 n+=1;print('POSE',f,n,round(time.time()-cl,3),flush=True)

