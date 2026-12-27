"""Blender 4.3. Geometry, keyframe and color helpers for the inside of the computer."""
import bpy, math, numpy as np, os, sys, json
from pathlib import Path
from math import pi,sin,cos,atan2,sqrt,exp,log,radians as rad
from mathutils import Vector as V, Quaternion as Q,Matrix
from functools import lru_cache
R=Path(__file__).resolve().parent
AS=R/'assets'
read=lambda path:json.loads(Path(path).read_text())
I=Q((1,0,0,0)); X=V((1,0,0)); Y=V((0,1,0)); Z=V((0,0,1)); O=V((0,0,0))
FPS=30; F=1280*35/36
plate3=read(R/'plate3.json');plate4=read(R/'plate4.json');exitcam=read(AS/'camera-handoff.json')
D3=(V(plate3['camera']['pos'])-V(plate3['Vector | yacht']['pos'])).length
D4=(V(plate4['camera']['pos'])-V(plate4['Vector | yacht']['pos'])).length
Q3=Q(plate3['camera']['rx']); Q4=Q(plate4['camera']['rx'])
up=Q4@Y;back=Q4@Z
E0=V(exitcam['origin_world']);E1=V(exitcam['suggested_next_position_if_constant_speed'])
S=.031
TURN=Q(exitcam['unit4_end'][-1]['rotation_wxyz']) @ Q3.inverted()
def clamp(x):return max(0.,min(1.,x))
def lerp(a,b,k):return a+(b-a)*k
def ease(x):x=clamp(x);return x*x*(3-2*x)
def ramp(t,a,b):return ease((t-a)/(b-a))
def band(t,a,b,c,d):return ramp(t,a,b)*(1-ramp(t,c,d))
def pulse(t,c,r):return ease(1-abs(t-c)/r)
def keys(t,*keys,geo=False):
 for ((a,x),(b,y)) in zip(keys,keys[1:]):
  if t<=b:
   k=ramp(t,a,b)
   return exp(lerp(log(x),log(y),k)) if geo else lerp(x,y,k)
 return keys[-1][1]
@lru_cache(None)
def rgb(s):
 s=s.strip('#')
 return tuple(((int(s[i:i+2],16)/255+.055)/1.055)**2.4 for i in (0,2,4))
def tint(c,a):return tuple(x*a for x in (rgb(c) if type(c)==str else c))
def mix(c,d,h):return tuple(lerp(x,y,h) for x,y in zip(rgb(c) if type(c)==str else c,rgb(d) if type(d)==str else d))
def decompose(p):return E0+TURN@(p*S)
bpy.ops.wm.read_factory_settings(use_empty=True)
sc=bpy.context.scene; sc.name="05  •  Inside the computer"
sc.unit_settings.system='METRIC'
sc.render.resolution_percentage=100;sc.render.resolution_x=1280;sc.render.resolution_y=720;sc.render.fps=30
sc.render.engine='CYCLES';sc.cycles.samples=6;sc.cycles.use_denoising=True;sc.view_settings.view_transform='Standard';sc.cycles.transparent_max_bounces=24
world=bpy.data.worlds.new('Interior • midnight');sc.world=world;world.color=rgb('071C28')
objs={};tracks={};forms={};texts={};mats={};f=0;overlay=[];rects=[];diag=[];parents={}
def collection(label):
 col=bpy.data.collections.get(label)
 if not col:col=bpy.data.collections.new(label);sc.collection.children.link(col)
 return col
def obj(n,form,section,flat=False,bloom=0):
 o=bpy.data.objects.new(n,form)
 collection(section).objects.link(o)
 o['flat']=bool(flat);o['bloom']=bloom
 objs[n]=o;tracks[n]=[]
 o.rotation_mode='QUATERNION'
 return o
cam=obj('Camera • continuous',bpy.data.cameras.new('35 mm • R4 CRT'),'00  /  Camera')
cam.data.lens=35;cam.data.sensor_width=36;cam.data.clip_start=.0003;cam.data.clip_end=50;sc.camera=cam
cam['interior']=0.
def material(p=None):
 if p in mats:return mats[p]
 m=bpy.data.materials.new(('Print / '+p if p else 'Glass • object emission'));m.use_nodes=True
 n=m.node_tree.nodes;n.clear(); link=m.node_tree.links.new
 out=n.new('ShaderNodeOutputMaterial');out.location=(600,0)
 info=n.new('ShaderNodeObjectInfo');info.location=(-400,0)
 e=n.new('ShaderNodeEmission');e.location=(160,-140)
 if p:
  tex=n.new('ShaderNodeTexImage');tex.name='Exposure';tex.image=bpy.data.images.load(str(AS/p));tex.image.pack();tex.location=(-210,-350)
  link(tex.outputs[0],e.inputs[0])
 else:link(info.outputs['Color'],e.inputs[0])
 a=n.new('ShaderNodeBsdfTransparent');a.location=(160,30)
 b=n.new('ShaderNodeMixShader');b.location=(380,0)
 link(a.outputs[0],b.inputs[1]);link(e.outputs[0],b.inputs[2]);link(info.outputs['Alpha'],b.inputs[0]);link(b.outputs[0],out.inputs[0])
 mats[p]=m;return m
def mesh(n,verts,faces,p=None):
 m=bpy.data.meshes.new(n);m.from_pydata(verts,[],faces);m.update()
 m.materials.append(material(p));forms[n]=m;return m
def lathe(key,seq,N=20):
 v=[(r*cos(i*2*pi/N),r*sin(i*2*pi/N),z) for z,r in seq for i in range(N)]
 faces=[(i*N+j,i*N+(j+1)%N,(i+1)*N+(j+1)%N,(i+1)*N+j) for i in range(len(seq)-1) for j in range(N)]
 faces.extend([tuple(reversed(range(N))),tuple(range(len(v)-N,len(v)))])
 return mesh(key,v,faces)
lathe('rod',[(0,1),(1,1)],12);lathe('tip',[(0,.94),(.035,1),(1,.002)],24)
lathe('ball',[(sin(pi*i/12),cos(pi*i/12)) for i in range(-6,7)],20)
def panel(w,h,r):
 key='Tag %.2f %.2f %.2f'%(w,h,r)
 if key in forms:return key
 v=[]
 for i,(x,y) in enumerate(((1,1),(-1,1),(-1,-1),(1,-1))):
  for j in range(7):
   a=(i+j/6)*pi/2;v.append(((w*.5-r)*x+r*cos(a),(h*.5-r)*y+r*sin(a),0))
 mesh(key,v,[tuple(range(len(v)))])
 return key
def ring(key='ring',radius=1,width=.025,N=96,start=0,extent=2*pi):
 if key in forms:return key
 v=[(cos(start+extent*i/N)*r,sin(start+extent*i/N)*r,0) for i in range(N+1) for r in (radius-width/2,radius+width/2)]
 mesh(key,v,[(2*i,2*i+1,2*i+3,2*i+2) for i in range(N)])
 return key
def plate(name):
 m=mesh(name,[(-640,-360,0),(640,-360,0),(640,360,0),(-640,360,0)],[(0,1,2,3)],name)
 u=m.uv_layers.new()
 for i,uv in enumerate(((0,0),(1,0),(1,1),(0,1))):u.data[i].uv=uv
for name in ['B033-exposure.png','B040-exposure.png']:plate(name)
fonts={}
for n,path in [('label','oswald/Oswald_700Bold'),('script','caveat/Caveat_700Bold'),('roman','fraunces/WorkshopSerif-Bold'),('ital','fraunces/Fraunces_400Regular_Italic'),('digits','dm-mono/DMMono_400Regular')]:
 font=bpy.data.fonts.load(str(AS/'fonts'/(path+'.ttf')));font.pack();fonts[n]=font
def fontshape(word,face):
 key=(word,face)
 if key in texts:return texts[key]
 t=bpy.data.curves.new(face+' / '+word,'FONT');t.body=word;t.font=fonts[face];t.align_x='CENTER';t.align_y='CENTER';t.resolution_u=7
 t.space_character=1.045 if face=='label' else 1.0
 t.materials.append(material())
 temp=bpy.data.objects.new('Measure',t);sc.collection.objects.link(temp)
 bpy.context.view_layer.update()
 b=temp.bound_box;lo=V(b[0]);hi=V(b[6]);center=(lo+hi)/2
 d=hi-lo;w=d.x/max(d.y,.0001);t.offset_x=-center.x;t.offset_y=-center.y
 bpy.data.objects.remove(temp,do_unlink=True)
 forms[key]=t;texts[key]=(key,w,1/max(.0001,d.y))
 return texts[key]
def record(n,p,q,s,c,a):
 if a<.001:return
 if type(c)==str:c=rgb(c)
 if isinstance(s,(int,float)):s=(s,s,s)
 tracks[n].append((f,*decompose(p),*(TURN@q),*(k*S for k in s),*c,clamp(a)))
def put(n,shape,p,q,s,c,a=1,bloom=0,flat=False,section=None):
 if a<.001:return
 if n not in objs:
  o=obj(n,forms[shape],section or layer,flat,bloom)
  if isinstance(shape,str) and shape.endswith('png'):o['plate']=True
 record(n,p,q,s,c,a)
def sphere(n,p,r,c,a=1,bloom=0,flat=False):
 put(n,'ball',p,I,r,c,a,bloom,flat)
def line(n,p,end,r,c,a=1,bloom=0,shape='rod',flat=False):
 if a<.001:return
 v=end-p;l=v.length
 if l>1e-6 and r>1e-7:put(n,shape,p,v.to_track_quat('Z','Y'),(r,r,l),c,a,bloom,flat)
def camera(p,q,interior):
 global C,L,U,B,A
 C=p;L=q@X;U=q@Y;B=q@Z;A=q
 record(cam.name,p,q,1,'ffffff',1)
 cam['interior']=interior;cam.keyframe_insert('["interior"]',frame=f)
def depth(p):return (C-p).dot(B)
def project(p):
 d=p-C;z=-d.dot(B);return (640+F*d.dot(L)/z,360-F*d.dot(U)/z)
def screen(x,y,z):return C+(L*((x-640)/F)+U*((360-y)/F)-B)*z
def face(n,shape,x,y,scale,c,a=1,bloom=0,z=.92,turn=0):
 if a<.001:return
 q=A if turn==0 else A@Q(Z,turn)
 put(n,shape,screen(x,y,z),q,scale*z/F,c,a,bloom,True)
def photo(n,idx,x,y,k,a,z=15):
 face(n,'B0%s-exposure.png'%idx,x,y,k,'ffffff',a,0,z)
def label(n,txt,faceid,x,y,h,c,a=1,bloom=0,z=.83,turn=0):
 if a<.001:return
 k,asp,size=fontshape(txt,faceid)
 face(n,k,x,y,h*size,c,a,bloom,z,turn)
def tw(word,h,face='label'):return fontshape(word,face)[1]*h
def inkline(n,x,y,x2,y2,w,c,a=1,bloom=0,z=1.10):
 line(n,screen(x,y,z),screen(x2,y2,z),w*.5*z/F,c,a,bloom,flat=True)
def card(n,x,y,w,h,r,c,a=1,bloom=0,z=.92,k=1):
 face(n,panel(w,h,r),x,y,k,c,a,bloom,z)
def trim(keys):
 # Linear interpolation with exact holds. Erase only runs of identical samples.
 keep=np.ones(len(keys),dtype=bool)
 if len(keys)>2:
  same=np.abs(np.diff(keys[:,1:],axis=0)).max(axis=1)==0
  keep[1:-1]=~(same[1:]&same[:-1])
 return keys[keep]
def bake(n):
 arr=np.asarray(tracks[n],dtype='f4')
 if not len(arr):return
 o=objs[n]
 if o.type!='CAMERA':
  # Keep every absence local to the object. Do not interpolate through hidden intervals.
  jumps=np.where(np.diff(arr[:,0])>1)[0]
  extra=[]
  def zero(row,fr):
   x=row.copy();x[0]=fr;x[11:14]=0;x[-1]=0;x[8:11]=1e-9;extra.append(x)
  if arr[0,0]>1:zero(arr[0],arr[0,0]-1)
  for i in jumps:
   zero(arr[i],arr[i,0]+1)
   if arr[i+1,0]>arr[i,0]+2:zero(arr[i+1],arr[i+1,0]-1)
  if arr[-1,0]<sc.frame_end:zero(arr[-1],arr[-1,0]+1)
  if extra:
   arr=np.vstack([arr,extra]);arr=arr[np.argsort(arr[:,0])]
 if len(arr)>1:
  assert np.all(np.diff(arr[:,0])>0),n
  flips=np.sum(arr[1:,4:8]*arr[:-1,4:8],axis=1)<0
  arr[1:,4:8]*=np.cumprod(np.where(flips,-1.,1.))[:,None]
 a=o.animation_data_create();act=a.action
 if not act:act=a.action=bpy.data.actions.new(n)
 for prop,j,count in [('location',1,3),('rotation_quaternion',4,4),('scale',8,3),('color',11,4)]:
  if o.type=='CAMERA' and j>4:break
  setattr(o,prop,arr[0,j:j+count])
  group=trim(np.column_stack([arr[:,0],arr[:,j:j+count]]))
  for i in range(count):
   if np.ptp(group[:,1+i])<1e-10:continue
   fc=act.fcurves.new(prop,index=i,action_group=prop)
   pts=fc.keyframe_points;pts.add(len(group));pts.foreach_set('co',np.ascontiguousarray(group[:,[0,1+i]]).ravel())
   # Equal values bound intentional holds. Constant interpolation prevents
   # floating-point evaluation from introducing drift in a static drawing.
   holding=group[:-1,i+1]==group[1:,i+1]
   modes=np.ones(len(group),dtype=np.int32)
   modes[:-1][holding]=0
   pts.foreach_set('interpolation',modes);fc.update()
 tracks[n]=None
def arrow_standard():
 # Film arrow standard (Hadi, Dec 23 2026): applied at the source, after baking, by the shared kit.
 if os.getenv('ARROW_STANDARD','1')=='0':return
 import arrow_hook;arrow_hook.apply(sc)
def save(out):
 for n in tracks:bake(n)
 arrow_standard()
 sc.frame_set(1)
 for area in bpy.context.screen.areas:
  if area.type=='VIEW_3D':
   area.spaces.active.region_3d.view_perspective='CAMERA';area.spaces.active.overlay.show_overlays=False;area.spaces.active.shading.color_type='OBJECT'
 bpy.context.preferences.filepaths.save_version=0
 import clean_scene
 clean_scene.clean(out)

