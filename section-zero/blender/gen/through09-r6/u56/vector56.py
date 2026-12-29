"""Render an edited Blender shot using its evaluated mesh, active camera and node geometry.

No labels, transforms, arrow positions or object silhouettes are authored here.
Raster mode resolves the emission-only scene at eight subpixel depths per pixel.
Photographs use Blender’s packed, UV-mapped print textures.
"""
import bpy,sys,pathlib,time,json,os,hashlib,ctypes as ct,subprocess as sp,math
import numpy as np
P=pathlib.Path(__file__).resolve().parent
sc=bpy.context.scene;unit=sc['unit'];r=sc.render
assert (r.resolution_x,r.resolution_y,r.fps)==(1280,720,30)
assert sc.view_settings.view_transform=='Standard'
assert not [x.name for x in bpy.data.libraries if x.is_missing]
assert not [x.name for x in sc.objects if x.is_missing]
r.resolution_percentage=100;r.use_sequencer=False
sc.render.use_persistent_data=True
r.threads_mode='FIXED';r.threads=int(os.environ.get('THREADS','3'))
r.dither_intensity=0
engine=ct.CDLL(str(P/'emission56.so'))
engine.mesh.argtypes=[ct.c_int,ct.c_void_p,ct.c_int,ct.c_void_p,ct.c_void_p,ct.c_void_p,ct.c_int]
engine.mesh.restype=None;engine.finish_frame.argtypes=[ct.c_void_p];engine.start_frame.restype=None;engine.finish_frame.restype=None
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
engine.plate.argtypes=[ct.c_void_p];engine.plate.restype=None
engine.air.argtypes=[ct.c_float];engine.air.restype=None
cache={};films={}
def print_material(o,key):
 if key not in films:
  image=next(n.image for n in o.active_material.node_tree.nodes if n.type=='TEX_IMAGE')
  assert image.packed_file and tuple(image.size)==(1280,720)
  assert [tuple(a.uv) for a in o.data.uv_layers.active.data]==[(0,0),(1,0),(1,1),(0,1)]
  pix=np.empty(720*1280*4,np.float32);image.pixels.foreach_get(pix)
  films[key]=np.where(pix<=.04045,pix/12.92,((pix+.055)/1.055)**2.4).astype(np.float32)
 engine.plate(films[key].ctypes.data)
def draw(o,M,dg,fore):
 if o.type not in ('FONT','MESH','CURVE') or o.hide_render:return
 if o.color[3]<1e-6 or o.hide_viewport:return
 if o.name.startswith(('Pin | ','Average | glint')):return
 key=o.name
 if key in cache:v,f=cache[key]
 else:
  m=o.to_mesh(preserve_all_data_layers=not fore,depsgraph=dg)
  if not len(m.vertices) or not len(m.loop_triangles):o.to_mesh_clear();return
  v=read(m.vertices,'co',3);f=read(m.loop_triangles,'vertices',3,np.int32)
  if not o.modifiers and o.type in ('FONT','MESH') and o.data.shape_keys is None and o.data.animation_data is None:cache[key]=(v,f)
  if not fore and o.get('world_size') is not None:per_point=shade_grid(o,m)
  o.to_mesh_clear()
 mode=4 if fore else 2
 if not fore and o.get('world_size') is not None:col=per_point;mode|=1
 elif not fore and 'ruler' in o.name:col=np.array([1.,.6653873,.28744084,.8*o['grid_alpha']*o['z_weight']],np.float32)
 else:
  col=np.array(o.color,np.float32)
  if key.startswith('Memory') and o.active_material.name.startswith('Print / '):print_material(o,key);mode|=8
 mat=np.asarray(M@o.matrix_world,dtype=np.float32,order='C')
 engine.mesh(len(v),v.ctypes.data,len(f),f.ctypes.data,mat.ctypes.data,col.ctypes.data,mode)
def raster(f):
 sc.frame_set(f);engine.start_frame()
 if unit==5 and (f<=26 or getattr(raster,'warm',False)):
  gain=next(n for n in sc.world.node_tree.nodes if n.type=='MIX_RGB').inputs[0].default_value
  engine.air(gain);raster.warm=gain>0
 for layer in sc.view_layers:
  with bpy.context.temp_override(view_layer=layer):
   dg=bpy.context.evaluated_depsgraph_get()
   cam=sc.camera.evaluated_get(dg)
   M=cam.calc_matrix_camera(dg,x=1280,y=720)@cam.matrix_world.inverted()
   for obj in layer.objects:
    if obj.type not in ('FONT','MESH','CURVE'):continue
    draw(obj.evaluated_get(dg),M,dg,layer.name=='foreground')
 engine.finish_frame(out.ctypes.data);return out
def encoder(path):
 return sp.Popen(['ffmpeg','-nostdin','-v','error','-filter_threads','1','-f','rawvideo','-pix_fmt','rgb24','-s','1280x720','-r','30','-i','-','-an','-vf','scale=1280:720:out_color_matrix=bt709:flags=lanczos,format=yuv420p','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-c:v','libx264','-threads','1','-crf','14','-preset','fast','-video_track_timescale','15360','-movie_timescale','48000','-movflags','+faststart',str(path)],stdin=sp.PIPE)
a=sys.argv[sys.argv.index('--')+1:];start=time.time()
if a[0]=='sample':
 for i in map(int,a[1:]):
  rgb=raster(i);(P/('pose%d-%d.ppm'%(unit,i))).write_bytes(b'P6\n1280 720\n255\n'+rgb.tobytes())
  print('POSE',i,time.time()-start,flush=True)
elif a[0]=='film':
 assert not [o for o in sc.objects if o.name.startswith(('Pin | ','Average | glint'))]
 x,y=map(int,a[1:3]);path=pathlib.Path(a[3]).resolve();assert 1<=x<=y<=sc.frame_end
 enc=encoder(path)
 for f in range(x,y+1):
  enc.stdin.write(raster(f))
  if f==x or f==y or f%60==0:print('FRAME',f,'elapsed',round(time.time()-start,2),flush=True)
 enc.stdin.close();assert enc.wait()==0
