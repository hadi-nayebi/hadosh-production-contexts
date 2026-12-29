"""Export Blender GEN emitters, geometry, and real action samples for the CPU renderer.
All point and colour data are read from the open Blender project. No screen captures.
"""
import bpy, numpy as np, sys, math, os, time, json, struct
from pathlib import Path
from mathutils import Vector as V
s=bpy.context.scene
N=s.frame_end
root=Path(sys.argv[sys.argv.index('--')+1]);root.mkdir(exist_ok=True,parents=True)
s.frame_set(1)
by=bpy.data.objects
assert s.camera.data.lens==35 and s.camera.data.sensor_width==36 and s.camera.data.shift_x==s.camera.data.shift_y==0
def chans(o):
 a=o.animation_data
 return a.action.fcurves if a and a.action else ()
def ev(c,a,b):
 x=np.empty(b-a,np.float32);start=max(a,min(b,math.floor(c.keyframe_points[0].co.x)-1));end=max(start,min(b,math.ceil(c.keyframe_points[-1].co.x)))
 if start>a:x[:start-a]=c.evaluate(a+1)
 if b>end:x[end-a:]=c.evaluate(b)
 if end>start:x[start-a:end-a]=np.fromiter(map(c.evaluate,range(start+1,end+1)),dtype=np.float32,count=end-start)
 return x
def vals(o,spec,a=0,b=N):
 z=np.empty((b-a,len(spec)),np.float32)
 for i,(path,k,seed) in enumerate(spec):
  c=next((q for q in chans(o) if q.data_path==path and q.array_index==k),None)
  z[:,i]=ev(c,a,b) if c else seed
 return z
def one(o,path,default=0,a=0,b=N):return vals(o,[(path,0,default)],a,b)[:,0]
def col(o,a=0,b=N):return vals(o,[('color',i,t) for i,t in enumerate(o.color)],a,b)
def matrix(o,a,b):
 f=['location','scale','rotation_quaternion']
 if not any(q.data_path in f for q in chans(o)):
  return np.array(o.matrix_basis,dtype=np.float64)
 assert o.rotation_mode=='QUATERNION' or not any(c.data_path.startswith('rotation') for c in chans(o))
 v=vals(o,[(path,i,t) for path in f for i,t in enumerate(getattr(o,path))],a,b).astype(float)
 h=np.zeros((b-a,4,4))
 h[:,3,3]=1;h[:,:3,3]=v[:,:3]
 q=v[:,6:10];q/=np.linalg.norm(q,axis=1)[:,None];w,x,y,z=q.T
 h[:,0,0]=1-2*(y*y+z*z);h[:,0,1]=2*(x*y-z*w);h[:,0,2]=2*(x*z+y*w)
 h[:,1,0]=2*(x*y+z*w);h[:,1,1]=1-2*(x*x+z*z);h[:,1,2]=2*(y*z-x*w)
 h[:,2,0]=2*(x*z-y*w);h[:,2,1]=2*(y*z+x*w);h[:,2,2]=1-2*(x*x+y*y)
 h[:,:3,:3]*=v[:,None,3:6]
 return h
eye=np.linalg.inv(matrix(s.camera,0,N))
cache={}
def calc(o,a=0,b=N):
 p=by[o.name].parent
 if p:
  if p.name not in cache:
   value=calc(p)
   if len(cache)>=15:del cache[next(iter(cache))]
   cache[p.name]=value
  base=cache[p.name][a:b]
 else:base=eye[a:b]
 m=base@matrix(o,a,b)
 if o.constraints:
  assert o.constraints[0].type=='COPY_ROTATION' and o.constraints[0].target==s.camera,o.name
  m[:,:3,:3]=np.eye(3)
 if o.name.startswith(('Optical size |','Wire scale |')):
  m[:,:3,:3]=np.eye(3)*((np.maximum(1e-5,-m[:,2,3])*p.get('pixel_size',1)*36/(1280*35))[:,None,None])
 return m
def attr(mesh,key,size=1):
 o=mesh.attributes[key]
 ar=np.empty((len(o.data),size),np.float32)
 o.data.foreach_get({1:'value',3:'vector',4:'color'}[size],ar.ravel())
 return ar
def gridmesh():
 m=bpy.data.meshes['GridAsset | lines']
 pts=np.column_stack((attr(m,'position',3),attr(m,'fade'),attr(m,'principal'),attr(m,'reveal'),attr(m,'wtarget')*attr(m,'taper'),attr(m,'col',4)[:,:3],attr(m,'col_build',4)[:,:3]))
 edges=np.empty((len(m.edges),2),np.int32);m.edges.foreach_get('vertices',edges.ravel())
 return pts[edges].reshape(-1,26)
def fontmesh(o):
 m=o.to_mesh()
 try:
  assert len(m.vertices),o.name
  xy=np.empty((len(m.vertices),3),np.float32);m.vertices.foreach_get('co',xy.ravel())
  m.calc_loop_triangles();ids=np.empty((len(m.loop_triangles),3),np.int32);m.loop_triangles.foreach_get('vertices',ids.ravel())
  return xy[ids,:2].reshape(-1,6)
 finally:o.to_mesh_clear()
def curves(o):
 rows=[]
 for spl in o.data.splines:
  assert spl.type=='POLY'
  pts=[(*p.co[:3],p.radius) for p in spl.points]
  if spl.use_cyclic_u:pts.append(pts[0])
  rows.extend([(*x,*y) for x,y in zip(pts,pts[1:])])
 return rows
def core(o):
 rings={}
 for i,v in enumerate(o.data.shape_keys.key_blocks[0].data):
  rings.setdefault(round(v.co.z,6),[]).append(i)
 out=[]
 for k,r in sorted(rings.items()):
  pts=np.array([o.data.shape_keys.key_blocks[1].data[i].co[:] for i in r])
  out.append([k,*pts.mean(0)])
 return out
def listing(o):
 d=o.data
 if o.type=='FONT':return 6,fontmesh(o)
 if o.type=='CURVE':return 4,curves(o)
 if 'shaft' in d.name:
  if d.shape_keys:return 5,core(o)
  return 1,[]
 if 'head' in d.name:return 2,[]
 if ' | Origin' in d.name:return 3,[]
 if 'Surface tips' in o.name:
  arr=np.array([v.co[:] for v in d.vertices]).reshape(-1,6,3)
  return 7,np.column_stack((arr.mean(1),np.linalg.norm(arr[:,0,:]-arr.mean(1),axis=1)))
 if o.get('grid_asset'):
  if 'ruler' in o.name:return 9,[]
  return 8,[]
 if o.name.startswith(('Map of English','English • fixed shell')):return 0,[]
 raise ValueError(o.name)
def nodevalues(tree,part):
 return ev(next(c for c in chans(tree) if part in c.data_path),0,N)
wa=by['Map of English | wash'];li=by['Map of English | lines'];shell=by['English • fixed shell']
m=wa.data
chart=np.column_stack([*(attr(m,k) for k in ('Cartogram','Ink spacing','Type clearance')),attr(m,'Printing ink',4)[:,:3]])
chart.tofile(root/'chart.bin');gridmesh().tofile(root/'grid.bin')
atm=calc(by['ATLAS • English'])[:,:3,:].reshape(N,12)
header=np.column_stack((atm,col(shell)[:,3]*(1-one(shell,'hide_render')),nodevalues(wa.active_material.node_tree,'exposure')*(1-one(wa,'hide_render')),nodevalues(li.active_material.node_tree,'exposure')*(1-one(li,'hide_render')),nodevalues(s.world.node_tree,'Value'),nodevalues(s.world.node_tree,'Noise Texture'),nodevalues(by['Concept | boat · shaft'].active_material.node_tree,'Mix'),ev(chans(by['Concept | boat · shaft'].data.shape_keys)[0],0,N)))
header.astype('f').tofile(root/'sky.bin')
ns={};t=time.time();fout=open(os.devnull if '--compare-render' in sys.argv else root/'scene.bin','wb')
poses={}
import hashlib
digest_only='--compare-render' in sys.argv
binary=hashlib.sha256()
def emit(z):
 binary.update(z)
 if not digest_only:fout.write(z)
for j,o in enumerate(s.objects):
 if o.type in ('CAMERA','EMPTY'):continue
 mask=one(o,'hide_render',float(o.hide_render))<.5
 if not mask.any():continue
 k,gg=listing(o)
 if k==0:continue
 rg=np.flatnonzero(mask);a=int(rg[0]);b=int(rg[-1])+1
 m=calc(o,a,b);data=np.zeros((b-a,18),dtype='f');data[:,:12]=m[:,:3].reshape(-1,12)
 data[:,12:16]=col(o,a,b)
 if k==4:
  data[:,16]=one(o.data,'bevel_depth',o.data.bevel_depth,a,b)
  data[:,17]=one(o.data,'bevel_factor_end',o.data.bevel_factor_end,a,b)
 if k in (8,9):
  hub=o if k==8 else by['Origin grid | English map']
  data[:,15]=one(hub,'["grid_alpha"]',0,a,b);data[:,16]=one(hub,'["grid_reveal"]',0,a,b)
  if k==9:
   data[:,:12]=calc(hub,a,b)[:,:3].reshape(-1,12)
   data[:,17]=1 if 'z+' in o.name else -1
 data[:,15]*=mask[a:b]
 geom=np.float32(gg)
 emit(struct.pack('5i',j,k,a+1,b,geom.size));emit(geom.tobytes());emit(data.tobytes())
 ns[j]=[o.name,k,a+1,b]
 for f in (1,158,979,1409,1746,1942,2511,3211,3521,3892,4187,4494,4892,5208,5966,6483,7340,7415,7578):
  if a<f<=b and data[f-a-1,15]>.001 and k!=9:poses.setdefault(f,[]).append((o,data[f-a-1].copy()))
 if j%250==0:print('geom',j,o.name,round(time.time()-t,2),flush=True)
fout.close();(root/'names.json').write_text(json.dumps(ns,ensure_ascii=False));print('WRITTEN',len(ns),time.time()-t,flush=True)
cache.clear()
for f in sorted(poses) if not os.getenv("SEPARATE_NATIVE_CHECK") else []:
 items=poses.pop(f)
 s.frame_set(f);view=s.camera.matrix_world.inverted();res=[]
 for o,d in items:
  q=np.array(view@o.matrix_world)[:3].flatten()
  gap=np.max(np.abs(d[:12]-q))
  diff=np.max(np.abs(d[12:16]-np.array(o.color)))
  if gap>.0002 or diff>.001 or o.hide_render:res.append((o.name,round(float(gap),6),round(float(diff),5),o.hide_render))
 print('CHECK',f,len(items),len(res),res[:3],flush=True)

 assert not res, ('native mismatch',f,res[:3])
files={k:hashlib.sha256((root/k).read_bytes()).hexdigest() for k in ('grid.bin','chart.bin','sky.bin')}
files['scene.bin']=binary.hexdigest()
if digest_only:
 target=json.loads((Path(__file__).resolve().parent.parent/'checks/render.json').read_text())['inputs']
 assert all(target[k]==v for k,v in files.items()),files
 print('All emitted geometry and action bytes match the film',flush=True)
(root/'emission.json').write_text(json.dumps(files,indent=2)+'\n')
