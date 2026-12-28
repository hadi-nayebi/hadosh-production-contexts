"""Direction 09. Shot builder extensions for the linked shared-space stage.
The Unit 8 shared stage, linked profiles and camera-aware lettering.
"""
import bpy, sys, os, json, hashlib, math, random, pathlib
from math import pi,sin,cos,atan2,sqrt,radians
from mathutils import Vector as V, Matrix, Quaternion
import build_unit as B, film_frame as FF
from bisect import bisect_right
P=pathlib.Path(__file__).resolve().parent.parent

S=P/'unit9-build/spec'
E=B.spec(str(S),'entrance')['shared_scene']
spec=B.spec(str(S),'map')
def frame(t):return round(t*30)+1
def digest(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def interp(a,b,x):return a+(b-a)*x
def clamp(v):return max(0.,min(1.,v))
def ease(t):t=clamp(t);return t*t*(3-2*t)
def ramp(t,a,b):return ease((t-a)/(b-a))
def sample(t,keys,smooth=True):
 if t<=keys[0][0]:return keys[0][1]
 if t>=keys[-1][0]:return keys[-1][1]
 i=bisect_right([r[0] for r in keys],t)-1
 a,b=keys[i:i+2]; u=(t-a[0])/(b[0]-a[0])
 return interp(a[1],b[1],ease(u) if smooth else u)
bpy.ops.wm.read_factory_settings(use_empty=True)
sc=bpy.context.scene;bpy.context.preferences.filepaths.save_version=0
bpy.context.preferences.edit.use_global_undo=False
B.L0_render(sc,str(S))
sc.cycles.transparent_max_bounces=24;sc.cycles.use_light_tree=False
sc.render.use_sequencer=False;sc.render.threads_mode='AUTO';sc.render.filepath='//exports/'
sc.render.use_persistent_data=True;sc.render.dither_intensity=0
sc.render.image_settings.file_format='PNG'
sc.world.use_nodes=True;sc.world.cycles.sampling_method='NONE'
nt=sc.world.node_tree;nt.nodes.clear();new=nt.nodes.new;link=nt.links.new
tc=new('ShaderNodeTexCoord');sub=new('ShaderNodeVectorMath');sub.operation='DISTANCE';link(tc.outputs['Window'],sub.inputs[0]);sub.inputs[1].default_value=(.5,.52,0)
gr=new('ShaderNodeValToRGB');r=gr.color_ramp;r.elements[0].color=(.004,.024,.036,1);r.elements[1].position=.68;r.elements[1].color=(.0012,.004,.009,1)
link(sub.outputs['Value'],gr.inputs[0]);bg=new('ShaderNodeBackground');link(gr.outputs[0],bg.inputs[0]);link(bg.outputs[0],new('ShaderNodeOutputWorld').inputs[0])
def glow():
 sc.use_nodes=True;t=sc.node_tree;t.nodes.clear()
 x=t.nodes.new('CompositorNodeRLayers');g=t.nodes.new('CompositorNodeGlare');g.glare_type='FOG_GLOW';g.quality='MEDIUM';g.threshold=.85;g.size=7;g.mix=-.28;g.location.x=250
 g.mix=-.87
 out=t.nodes.new('CompositorNodeComposite');out.location.x=510;t.links.new(x.outputs['Image'],g.inputs['Image']);t.links.new(g.outputs['Image'],out.inputs['Image'])
glow()
def color(h,power=1.):
 if not isinstance(h,str):return tuple(h)
 return tuple((int(h[i:i+2],16)/255)**2.2*power for i in (1,3,5))+(1.,)
def boost(c,b):return tuple(x*b for x in color(c)[:3])+(1.,)
def group(name):
 c=bpy.data.collections.get(name)
 if not c:
  c=bpy.data.collections.new(name);sc.collection.children.link(c)
 return c
def obj(name,data,grp,par=None,loc=(0,0,0)):
 o=bpy.data.objects.new(name,data);group(grp).objects.link(o);o.location=loc
 if par:o.parent=par
 o.rotation_mode='QUATERNION';o.visible_shadow=False
 if data is None:o.empty_display_size=.012
 return o
def key(o,k,t,v):
 setattr(o,k,v);o.keyframe_insert(data_path=k,frame=frame(t))
def keys(o,k,pts):
 for t,x in pts:key(o,k,t,x)
def props(o,k,pts):
 for t,x in pts:o[k]=float(x);o.keyframe_insert(data_path='["'+k+'"]',frame=frame(t))
 o.id_properties_ui(k).update(min=0.,max=1.,description='Unit 8 • '+k)
def drv(obj,path,owner,k,i=None,expr='u'):
 fc=obj.driver_add(path) if i is None else obj.driver_add(path,i)
 d=fc.driver;var=d.variables.new();var.name='u';var.targets[0].id=owner;var.targets[0].data_path='["'+k+'"]';d.expression=expr
def vis(o,windows):
 a=[(-12,True)]
 for i,j in windows:a.extend([(i,False),(j,True)])
 for k in ('hide_render','hide_viewport'):keys(o,k,a)
def opacity(o,pts):
 for t,x in pts:o.color[3]=x;o.keyframe_insert(data_path='color',index=3,frame=frame(t))
def size(o,pts):keys(o,'scale',[(t,(v,)*3) for t,v in pts])
def norm(x):return V(x).normalized()
def rot(axis,ang):return Matrix.Rotation(ang,3,axis)
def sphere(u,v):return V((sin(u)*cos(v),sin(v),cos(u)*cos(v)))
def quat(o,d):o.rotation_quaternion=norm(d).to_track_quat('Z','Y')
def quatkeys(o,angles):
 last=None
 for t,q in angles:
  q=q.copy()
  if last and last.dot(q)<0:q.negate()
  key(o,'rotation_quaternion',t,q);last=q

zero=V((0,0,0));X,Y,Z=V((1,0,0)),V((0,1,0)),V((0,0,1))
O=V(E['distant_origin'])
hub=FF.hub('common',O,group('00 • Coordinates'))
with bpy.data.libraries.load(str(P/'sources/Concepts.blend'),link=True,relative=True) as (a,d):d.meshes=list(a.meshes)
profiles={m.name.split(' | ')[1]:m for m in d.meshes}
assert {'Shared head','Shared shaft','Origin','Boat pin','Boat head','Boat shaft'}==set(profiles)
font=bpy.data.fonts.load(str(P/'kit/fonts/Lora_700Bold.ttf'))
def item(n,shape,g,par,loc,c):
 o=obj(n,profiles[shape],g,par,loc);o.color=color(c)
 return o
def dot(n,g,par,p,c,r):
 o=item(n,'Origin',g,par,p,c);o.scale=(r,)*3;return o
def stick(n,g,par,a,b,c,r):
 a=V(a);b=V(b);o=item(n,'Shared shaft',g,par,a,c);quat(o,b-a);o.scale=(r,r,(b-a).length);return o
def arrow(n,g,par,a,b,c,r=.003,h=.038,w=.013):
 a=V(a);b=V(b);d=norm(b-a)
 sh=stick(n+' · shaft',g,par,a,b-d*h*.92,c,r);hd=item(n+' · head','Shared head',g,par,b-d*h,c)
 quat(hd,d);hd.scale=(w,w,h)
 return sh,hd
def morph(pair,t,a,b,r,h,w):
 a=V(a);b=V(b);d=b-a;L=d.length;d.normalize()
 for i,o in enumerate(pair):
  key(o,'location',t,b-d*h if i else a);key(o,'scale',t,(w,w,h) if i else (r,r,max(1e-6,L-.92*h)))
  q=d.to_track_quat('Z','Y')
  if q.dot(o.rotation_quaternion)<0:q.negate()
  key(o,'rotation_quaternion',t,q)
def arc(n,g,par,ps,c,r,begin=None,finish=None):
 m=bpy.data.curves.new(n,'CURVE');m.dimensions='3D';m.bevel_depth=r;m.bevel_resolution=2;m.resolution_u=5
 spl=m.splines.new('POLY');spl.points.add(len(ps)-1);spl.points.foreach_set('co',[x for p in ps for x in (*p,1)])
 m.materials.append(profiles['Origin'].materials[0]);o=obj(n,m,g,par);o.color=color(c)
 if begin!=None:keys(m,'bevel_factor_end',[(begin,.0001),(finish,1.)])
 return o
def pchip(rows,t):
 if t<=rows[0][0]:return rows[0][1:]
 if t>=rows[-1][0]:return rows[-1][1:]
 i=bisect_right([r[0] for r in rows],t)-1
 def tangent(k,j):
  if k in (0,len(rows)-1):return 0.
  a,b,c=rows[k-1:k+2];l=b[0]-a[0];r=c[0]-b[0]
  s=(b[j]-a[j])/l;w=(c[j]-b[j])/r
  if s*w<=0:return 0.
  return 3*(l+r)/((2*r+l)/s+(2*l+r)/w)
 a,b=rows[i:i+2];dt=b[0]-a[0];f=(t-a[0])/dt
 return [a[j]+(b[j]-a[j])*ease(f)+dt*f*(1-f)*((1-f)*tangent(i,j)-f*tangent(i+1,j)) for j in range(1,len(a))]
def bill(o):
 c=o.constraints.new('COPY_ROTATION');c.target=cam;c.owner_space=c.target_space='WORLD'
def title(n,word,par,p,begin,show,fade,stop,offset=(0,0),g='07 • Names',tint=None,px=26,window2=None):
 # Sizes and offsets are in final frame pixels so far and near type have
 # the same optical weight. Empty remains anchored to its physical endpoint.
 o=obj('Tag | '+n,None,g,par,p);bill(o)
 o['pixel_size']=float(px);o['text']=word
 # World-space distance along the camera optical axis from a transform
 # variable, measured by a child with Copy Location in the camera basis.
 probe=obj('Range | '+n,None,'01 • Camera paths',cam)
 follow=probe.constraints.new('COPY_LOCATION');follow.target=o
 # A camera-space probe must not feed back to its own parent. The size
 # compensation is placed only on a sibling beneath the constrained anchor.
 scale=obj('Optical size | '+n,None,g,o)
 for i in range(3):
  dr=scale.driver_add('scale',i).driver
  d=dr.variables.new();d.name='z';d.type='TRANSFORMS';a=d.targets[0];a.id=probe;a.transform_type='LOC_Z';a.transform_space='LOCAL_SPACE'
  for keyname,name,idtype,owner in [('lens','lens','CAMERA',cam.data),('pt','["pixel_size"]','OBJECT',o)]:
   v=dr.variables.new();v.name=keyname;v.type='SINGLE_PROP';v.targets[0].id_type=idtype;v.targets[0].id=owner;v.targets[0].data_path=name
  dr.expression='max(0.00001,-z)*pt*36/(1280*lens)'
 d=bpy.data.curves.new('Lora | '+n,'FONT');d.body=word;d.font=font;d.size=1.;d.align_x=d.align_y='CENTER';d.resolution_u=10
 d.materials.append(profiles['Origin'].materials[0])
 for sh in (True,False):
  k=obj(('Shade' if sh else 'Text')+' | '+n,d,g,scale)
  # Put the origin wording a little in front of the real XY plane.
  # Z rulers and grid ribbons may otherwise occlude individual letters.
  if n.startswith('Read coordinate') and sh:
   under=d.copy();under.offset=.046;under.resolution_u=10;k.data=under
  if n=='common origin':
   if sh:
    under=d.copy();under.offset=.034;under.resolution_u=10;k.data=under
   k.location.z=4.5
  k.location=((offset[0]+(.7 if sh else 0))/px,(offset[1]-(1.4 if sh else 0))/px,k.location.z+(-.018 if sh else 0))
  k.color=(.002,.007,.014,1.) if sh else (tuple(tint) if tint else (1,.942,.793,1))
  windows=[(begin,show,fade,stop)]+([window2] if window2 else [])
  vis(k,[(a,z) for a,b,c,z in windows])
  opacity(k,[(t,v) for a,b,c,z in windows for t,v in ((a,0),(b,.84 if sh else 1),(c,.84 if sh else 1),(z,0))])
 return o
# All moving rigs below the common origin use the inherited optical survey.
# It is fixed once, independent of the animated camera.
R0=Matrix(E['camera']['optical_world']).to_quaternion().to_matrix()
map0=obj('R7 • Bearing reference',None,'00 • Coordinates',hub)
map0.rotation_quaternion=R0.to_quaternion()
def loc(p):return R0.transposed()@(V(p)-O)
en=loc(E['english_mean']); offset=R0.transposed()@V(E['transfer']['idea_offset_world'])
tips={k:V(r[0]) if r[0] else en for k,r in spec['language'].items()}
sp=tips['Spanish']
pale=(1.36,1.255,.944,1)
gold=tuple(E['languages']['English']['shaft']['rgba'])
tones={k:color('#'+r[2],1.21) for k,r in spec['language'].items()};tones['English']=gold
ink=profiles['Origin'].materials[0]
G='01 • Camera paths'
cam=obj('Camera • One journey',bpy.data.cameras.new('09 • 35 mm'),G);sc.camera=cam
cam.data.type='PERSP';cam.data.sensor_width=36;cam.data.sensor_fit='HORIZONTAL'
cam.data.clip_start=.0008;cam.data.clip_end=145.;cam.data.lens=35
cam.data.shift_x,cam.data.shift_y=E['camera']['shift'];F=1280*35/36.
rail=B.spec(str(S),'camera')['rail']
prior=loc(E['camera']['position'])
rail[0]=[0,640-F*prior.x/prior.z,360+F*prior.y/prior.z,prior.z,0,0]
def pose(t):
 x,y,z,a,b=pchip(rail,t);q=rot('Y',b)@rot('X',a)
 return q@V(((640-x)*z/F,(y-360)*z/F,z)),q
def optics(t,point):
 pos,q=pose(t);v=q.transposed()@(point-pos);return -v.z/F
def pixel(t,point):
 pos,q=pose(t);v=q.transposed()@(point-pos);return V((640-F*v.x/v.z,360+F*v.y/v.z))
# Compensate the final move for the changing distance to the English mean.
for i,r in enumerate(rail):
 if r[0]>=86.7:
  t,x,y,z,a,b=r; u,v,w=(rot('Y',b)@rot('X',a)).transposed()@en
  tx,ty={86.7:(812,386),88.9:(776,399),90.8:(758,420),93:(731,438)}[t]
  r[1]=640+((tx-640)*(z-w)-F*u)/z;r[2]=360+((ty-360)*(z-w)+F*v)/z
def kf(o,k,f,v):
 setattr(o,k,v);o.keyframe_insert(data_path=k,frame=f)
for f in range(1,sc.frame_end+4,2):
 p,q=pose((f-1)/30);kf(cam,'location',f,O+R0@p);kf(cam,'rotation_quaternion',f,(R0@q).to_quaternion())
for curve in cam.animation_data.action.fcurves:
 for k in curve.keyframe_points:k.interpolation='LINEAR'
cam['source']='R7 • frame 3294'
cam['rail']='camera.json'
cam['handoff']='Continue through B087 without a second landing'
from yacht09 import yacht
def exposed(o,env):
 opacity(o,env)
 windows=[];a=None
 for i,(t,v) in enumerate(env):
  if a is None and v>0:a=env[i-1][0] if i else -1
  if a is not None and v==0:windows.append((a,t));a=None
 if a is not None:windows.append((a,95))
 vis(o,windows)
 return o
def tint(c,v=.38):return tuple(min(1.,a*(1-v)+v*b) for a,b in zip(c,(1,.96,.84)))+(1.,)
def fade(a,b,c,d,h=1):return [(a,0),(b,h),(c,h),(d,0)]
def gain(o,pts):
 c=tuple(o.color)
 for t,v in pts:
  for i in range(3):
   o.color[i]=c[i]*v;o.keyframe_insert(data_path='color',index=i,frame=frame(t))
def allparts(arr,env):
 for o in arr:exposed(o,env)
def anchor(n,p,g,par=map0):return obj(n,None,g,par,p)
def label(n,txt,at,xy,px,env,c=pale,g='06 • Names'):
 a,b,z,d=[x for x,w in env[:4]]
 ans=title(n,txt,at,zero,a,b,z,d,xy,g,c,px)
 for typ in ['Text','Shade']:
  o=bpy.data.objects[typ+' | '+n]
  if len(env)>4 or env[1][1]!=1:exposed(o,[(t,v*(.84 if typ=='Shade' else 1)) for t,v in env])
 return ans
def vessel(n,at,w,up,env,g):
 # Evaluate perspective at the physical moving point through the same
 # camera probe as the labels. Screen offsets never change the step.
 rig=anchor('Sighting | '+n,zero,g,at);bill(rig)
 probe=anchor('Depth | '+n,zero,G,cam)
 probe.constraints.new('COPY_LOCATION').target=rig
 scale=anchor('Wire scale | '+n,zero,g,rig)
 for i in range(3):
  dr=scale.driver_add('scale',i).driver
  v=dr.variables.new();v.name='z';v.type='TRANSFORMS';q=v.targets[0];q.id=probe;q.transform_type='LOC_Z';q.transform_space='LOCAL_SPACE';dr.expression='max(0.00001,-z)*36/(1280*35)'
 body=yacht('Yacht | '+n,group(g),ink);body.parent=scale
 body.location=(0,up,3);body.scale=(w,)*3
 for o in body.children:exposed(o,env)
 return body
def beam(n,g,par,a,b,c,width,start,end,env,head=4.8):
 arr=arrow(n,g,par,a,b,c,width,head*width,2.8*width)
 if end>start:
  for i in range(19):
   u=i/18.;t=interp(start,end,u);v=max(.0001,ease(u));s=min(1,v*5)
   morph(arr,t,a,a+(b-a)*v,width*s,min(head*width*s,(b-a).length*v*.7),width*2.8*s)
 allparts(arr,env);return arr
