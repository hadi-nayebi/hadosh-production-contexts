"""Render an edited Blender shot using its evaluated mesh, active camera and node geometry.

No labels, transforms, arrow positions or object silhouettes are authored here.
Raster mode resolves the emission-only scene at eight subpixel depths per pixel.
All curves, original font outlines and grid meshes follow the scene graph.
"""
import bpy,sys,pathlib,time,json,os,hashlib,ctypes as ct,subprocess as sp,math
import numpy as np
P=pathlib.Path(__file__).resolve().parent
sc=bpy.context.scene;r=sc.render
assert (r.resolution_x,r.resolution_y,r.fps)==(1280,720,30)
assert sc.view_settings.view_transform=='Standard'
assert not [x.name for x in bpy.data.libraries if x.is_missing]
assert not [x.name for x in sc.objects if x.is_missing]
r.resolution_percentage=100;r.use_sequencer=False
sc.render.use_persistent_data=True
r.threads_mode='FIXED';r.threads=int(os.environ.get('THREADS','2'))
r.dither_intensity=0
print('BLEND SHA256',hashlib.sha256(pathlib.Path(bpy.data.filepath).read_bytes()).hexdigest(),flush=True)
engine=ct.CDLL(str(P/'emission09.so'))
engine.mesh.argtypes=[ct.c_int,ct.c_void_p,ct.c_int,ct.c_void_p,ct.c_void_p,ct.c_void_p,ct.c_int]
engine.mesh.restype=None;engine.finish_frame.argtypes=[ct.c_void_p];engine.start_frame.restype=None;engine.finish_frame.restype=None
engine.set_glow.argtypes=[ct.c_float,ct.c_float];engine.set_glow.restype=None
glare=next((n for n in sc.node_tree.nodes if n.type=='GLARE' and n.glare_type=='FOG_GLOW'),None) if sc.use_nodes else None
if glare and os.getenv('GLOW','1')!='0' and sc.render.use_compositing:
 engine.set_glow(glare.threshold,glare.mix+1.)
else:engine.set_glow(.85,0.)
out=np.empty((720,1280,3),np.uint8)
def read(coll,name,dim,dtype=np.float32):
 a=np.empty(len(coll)*dim,dtype);coll.foreach_get(name,a)
 return a.reshape(-1,dim)
def shade_grid(o,m):
 def arr(key):
  a=m.attributes[key];return read(a.data,'color',4) if a.data_type=='FLOAT_COLOR' else read(a.data,'value',1)
 reveal=o['grid_reveal']
 t=min(1,max(0,(reveal-5./9.)*2.25))
 t=t*t*(3-2*t)
 color=arr('col')
 if t<1:color*=t;color+=(1-t)*arr('col_build')
 factor=o['grid_base_line']+(o['grid_base_principal']-o['grid_base_line'])*arr('principal')
 op=arr('fade')*factor*o['grid_alpha']
 if reveal<.999999:op*=np.clip(1+(reveal-arr('reveal'))*36,0.,1.)
 color[:,3:4]=op
 return color

if sc.sequence_editor:sc.sequence_editor_clear()
for take in list(bpy.data.sounds):bpy.data.sounds.remove(take,do_unlink=True)
assert len(sc.view_layers)==1
cache={};silhouette={}
ring_capacity=next((sum(v.co.z<1.e-4 for v in m.vertices) for m in bpy.data.meshes if m.name.endswith('Shared shaft')),0)
print('SHARED RIM',ring_capacity,flush=True)
def draw(o,M,dg):
 if o.hide_render or not o.visible_camera:return
 grid='grid_asset' in o
 mode=2 if grid else 0
 if not grid:
  matname=o.active_material.name
  hair=matname.endswith('Hairline • Emission')
  if not hair:
   if o.color[3]<1.e-6:return
   assert matname=='Glass • object emission',matname
  col=np.array(o.color,np.float32)
  if hair:
   alpha=col[3]
   col[:3]=col[:3]*alpha+np.array([.003,.017,.028],np.float32)*(1-alpha)
   col[3]=1
 elif 'z_weight' in o:
  col=np.array([1.,.6653873,.28744084,.8*o['grid_alpha']*o['z_weight']],np.float32)
  if col[3]<1.e-6:return
 else:mode|=1
 static=not o.modifiers and o.data.shape_keys is None and o.data.animation_data is None
 key=o.original.data.as_pointer()
 if static and key in cache:v,f=cache[key]
 else:
  m=o.data if o.type=='MESH' else o.to_mesh(preserve_all_data_layers=grid,depsgraph=dg)
  if not len(m.vertices) or not len(m.loop_triangles):
   if o.type!='MESH':o.to_mesh_clear()
   return
  v=read(m.vertices,'co',3);f=read(m.loop_triangles,'vertices',3,np.int32)
  if mode&1:col=shade_grid(o,m)
  if static and not grid and hair and o.name.endswith(' | shaft') and o.get('words'):
   count=int(o['words']);n=ring_capacity;steps=(len(v)//(n*count)) if n>2 and count>0 else 0
   if steps>=2 and n*count*steps==len(v):
    xyz=v.reshape(count,steps,n,3)
    d=xyz[:,-1]-xyz[:,0]
    # Restrict the optimization to convex, straight circular atlas cylinders.
    if np.ptp(d,axis=1).max()<.00005 and np.max(np.abs((xyz[:,steps//2]-xyz[:,0])-d*((steps//2)/(steps-1))))<.00005:
     v=np.ascontiguousarray(xyz[:,(0,-1),:,:]).reshape(-1,3)
     side=np.arange(n,dtype=np.int32);edge=(side+1)%n
     f=np.concatenate((np.column_stack((side,edge,edge+n)),np.column_stack((edge+n,side+n,side)),np.column_stack((side[1:-1]*0,side[1:-1],side[2:])),np.column_stack((side[1:-1]*0+n,side[1:-1]+n,side[2:]+n))))
     f=(f[None]+(2*n*np.arange(count,dtype=np.int32))[:,None,None]).reshape(-1,3)
     silhouette[key]=4|(n<<8)
  if static:cache[key]=(v,f)
  if o.type!='MESH':o.to_mesh_clear()
 mode|=silhouette.get(key,0)
 mat=np.asarray(M@o.matrix_world,dtype=np.float32,order='C')
 engine.mesh(len(v),v.ctypes.data,len(f),f.ctypes.data,mat.ctypes.data,col.ctypes.data,mode)
timing=[]
def raster(f):
 c0=time.process_time(); t0=time.perf_counter(); sc.frame_set(f);dg=bpy.context.evaluated_depsgraph_get()
 if not timing:
  invalid=[(obj.name,fc.data_path) for obj in sc.objects if obj.animation_data for fc in obj.animation_data.drivers if not fc.driver.is_valid]
  if invalid:raise ValueError(f'Invalid animation drivers {invalid[:8]}')
 cam=sc.camera.evaluated_get(dg)
 M=cam.calc_matrix_camera(dg,x=1280,y=720)@cam.matrix_world.inverted()
 t1=time.perf_counter();engine.start_frame()
 for o in dg.objects:
  if o.type in ('MESH','FONT','CURVE','SURFACE'):draw(o,M,dg)
 t2=time.perf_counter();engine.finish_frame(out.ctypes.data)
 t3=time.perf_counter();timing.append([f,t1-t0,t2-t1,t3-t2,t3-t0,time.process_time()-c0])
 return out
def encoder(path):
 return sp.Popen(['ffmpeg','-nostdin','-v','error','-filter_threads','1','-f','rawvideo','-pix_fmt','rgb24','-s','1280x720','-r','30','-i','-','-an','-vf','scale=1280:720:out_color_matrix=bt709:flags=lanczos,setsar=1,format=yuv420p,setparams=range=tv:color_primaries=bt709:color_trc=bt709:colorspace=bt709','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-c:v','libx264','-threads','1','-crf','14','-preset','fast','-video_track_timescale','90000','-movie_timescale','48000','-movflags','+faststart',str(path)],stdin=sp.PIPE)
a=sys.argv[sys.argv.index('--')+1:];start=time.time()
if a[0] in ('sample','stills'):
 for i in map(int,a[1:]):
  assert sc.frame_start<=i<=sc.frame_end
  rgb=raster(i)
  dest=(P/(os.getenv('PREFIX','fast')+str(i)+('.ppm' if a[0]=='sample' else '.png')))
  dest.parent.mkdir(exist_ok=True,parents=True)
  if a[0]=='sample':dest.write_bytes(b'P6\n1280 720\n255\n'+rgb.tobytes())
  else:sp.run(['ffmpeg','-nostdin','-loglevel','error','-y','-f','rawvideo','-s','1280x720','-pix_fmt','rgb24','-i','-','-threads','1','-frames:v','1',str(dest)],input=rgb.tobytes(),check=True)
  print('POSE',i,*[round(x,5) for x in timing[-1][1:]],flush=True)
elif a[0]=='proof':
 x,y=map(int,a[1:3]);path=pathlib.Path(a[3]).resolve()
 assert sc.frame_start<=x<=y<=sc.frame_end and not path.exists()
 path.parent.mkdir(exist_ok=True,parents=True)
 enc=encoder(path)
 for f in range(x,y+1,3):
  framebytes=raster(f).tobytes()
  for j in range(min(3,y+1-f)):enc.stdin.write(framebytes)
  if f==x or (f-x)%90==0:print('PROOF',f,'elapsed',round(time.time()-start,2),flush=True)
 enc.stdin.close();assert enc.wait()==0
elif a[0]=='film':
 x,y=map(int,a[1:3]);path=pathlib.Path(a[3]).resolve();assert sc.frame_start<=x<=y<=sc.frame_end
 path.parent.mkdir(exist_ok=True,parents=True)
 enc=encoder(path)
 for f in range(x,y+1):
  enc.stdin.write(raster(f))
  if f==x or f==y or f%60==0:print('FRAME',f,'elapsed',round(time.time()-start,2),flush=True)
 enc.stdin.close();assert enc.wait()==0
