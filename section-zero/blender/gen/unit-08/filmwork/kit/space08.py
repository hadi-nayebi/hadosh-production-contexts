"""Direction 08. Shot builder extensions for the linked shared-space stage.
All distances below the hub in units of its measured radius. Time on the
design clock is resolved to local beat frames only at key insertion.
"""
import bpy, sys, os, json, hashlib, math, random, pathlib
from math import pi,sin,cos,atan2,sqrt,radians
from mathutils import Vector as V, Matrix, Quaternion
import build_unit as B, film_frame as FF
from bisect import bisect_right
P=pathlib.Path(__file__).resolve().parent.parent
D=P/'unit8-build'; S=D/'spec'
spec=B.spec(str(S),'map'); E=B.spec(str(S),'entrance');guide=B.spec(str(S),'guide')
delivery=B.spec(str(S),'timing')
audio=B.spec(str(S),'source-clock')
edits=B.spec(str(S),'edit')['mapping']
def digest(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def projected(t):
 if t<0:return t
 if t>=edits[-1][0]:return t-edits[-1][0]+edits[-1][1]
 return sample(t,edits,False)
def source_time(t):
 if t>=edits[-1][1]:return t-edits[-1][1]+edits[-1][0]
 return sample(t,[(y,x)for x,y in edits],False)
# All earlier authored events stay in their own time domains. Only the final
# key insertion moves them onto the picture clock. Preserve exact frame ties
# on the constant-offset parts of the edit, including Python's even rounding.
timing5=B.spec(str(S),'edit')['r5_timing']
def remap(t,pairs):
 if t<=pairs[0][0]:return t
 if t>=pairs[-1][0]:return t+round(pairs[-1][1]-pairs[-1][0],8)
 a,b=pairs[bisect_right([r[0] for r in pairs],t)-1:][:2]
 return t+round(a[1]-a[0],8) if abs(a[1]-a[0]-b[1]+b[0])<1e-8 else sample(t,pairs,False)
def r5_time(t):return remap(t,timing5)
def undo_r5_time(t):return remap(t,[(y,x) for x,y in timing5])
def baseff(t):return round(t*30)+1
def r5ff(t):
 offset=(r5_time(t)-t)*30
 if abs(offset-round(offset))<1e-7:return baseff(t)+round(offset)
 return baseff(r5_time(t))
def secframe(t):return r5ff(projected(t))
def film(t):return at(source_time(t))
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
assert [c['id'] for c in audio['cues']]==[c['id'] for c in guide['cues']]
assert all(a.get('text')==b.get('text') for a,b in zip(guide['cues'],audio['cues']))
clock=[(0.,0.)]+[(a['start'],b['start']) for a,b in zip(guide['cues'],audio['cues'])]+[(guide['duration'],audio['duration'])]
for a,b in zip(guide['cues'],audio['cues']):
 if a['id'] in ('B080.1','B082.2','B082.1','B082.8','B079.3','B079.2','B082.6'):
  for w in ('man','brother','king','boat','house','plurality','gender','english','hypersphere','far'):
   def find(rec):return next((x['start'] for x in rec.get('words',[]) if x['word'].lower().strip('.,?!:')==w),None)
   z=find(a);j=find(b)
   if z and j and z-a['start']>.18 and j-b['start']>.15 and z<a['end']-.05 and j<b['end']-.05:clock.append((z,j))
clock.append((guide["cues"][-1]["end"],audio["cues"][-1]["end"]))
clock.sort()
assert all(v[1]<w[1] for v,w in zip(clock,clock[1:])),clock
def frame(t):
 if t<0:return secframe(t)
 if t>=guide['duration']:return secframe(audio['duration']+t-guide['duration'])
 return secframe(sample(t,clock,False))
def at(seconds):
 # Convert the measured spoken clock to the common cue-edit clock.
 if seconds>=audio['duration']:return guide['duration']+seconds-audio['duration']
 return sample(seconds,[(b,a) for a,b in clock],False)
def moment(t):return sample(t,clock,False)
def timing_path():
 r=B.spec(str(S),'render')
 r['frame_end']=delivery['frames']
 r['markers']=[[c['id'],1+round(30*c['start'])] for c in delivery['cues']]
 (S/'render.json').write_text(json.dumps(r,indent=2)+'\n')
timing_path()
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
 keys_glow=[(0,-1.),(1.33,-1.),(4.73,-.87)]
 for t0,v in keys_glow:g.mix=v;g.keyframe_insert(data_path='mix',frame=frame(t0))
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
 a=[(-1,True)]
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
O=V(E['origin']);R=E['radius']; X,Y,Z=V((1,0,0)),V((0,1,0)),V((0,0,1));zero=V((0,0,0))
A=Matrix(spec['map_basis']).to_quaternion().to_matrix()
W=A@rot('Y',spec['patch_angle'])
hub=FF.hub('common',O,group('00 • Coordinates'))
root=obj('ATLAS • Concept sphere',None,'00 • Coordinates',hub)
root.scale=(R,)*3;root['unit_radius']=R;root['origin_reference']='B079 • '+E['source']
root['point_seed']=spec['seed'];root['sequence']=' → '.join(spec['mode_cues'])
patch=obj('ATLAS • Local chart',None,'00 • Coordinates',root);patch.rotation_quaternion=W.to_quaternion()
for s,t in spec['mode_cues'].items():sc.timeline_markers.new('◇ '+s,frame=frame(t))
for filename,sha in json.loads((D/'dependencies.json').read_text()).items():assert digest(P/filename)==sha,filename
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
def draw(pair,start,finish):
 sh,hd=pair;size0=sh.scale.copy();w=hd.scale.copy();p=sh.location.copy();tip=hd.location.copy()
 for v in (sh,hd):vis(v,[(start,96)])
 for t,s in [(start,.0001),(finish,1)]:
  key(sh,'scale',t,(size0.x,size0.y,size0.z*s));key(hd,'scale',t,w*s);key(hd,'location',t,interp(p,tip,s))
def emission(name,c,alpha=False,shade=False):
 m=bpy.data.materials.new(name);m.use_nodes=True;m.diffuse_color=tuple(min(1,v) for v in color(c));n=m.node_tree;n.nodes.clear();new=n.nodes.new;link=n.links.new
 em=new('ShaderNodeEmission');em.inputs[0].default_value=color(c);out=new('ShaderNodeOutputMaterial')
 if shade:
  lw=new('ShaderNodeLayerWeight');lw.inputs[0].default_value=.35
  ramp=new('ShaderNodeValToRGB');r=ramp.color_ramp;r.elements[0].color=color(c);r.elements[1].color=(.018,.092,.122,1)
  r.elements[1].position=1;r.elements.new(.82).color=(.006,.030,.044,1)
  link(lw.outputs['Facing'],ramp.inputs[0]);link(ramp.outputs[0],em.inputs[0])
 if alpha:
  m1=new('ShaderNodeMixShader');link(new('ShaderNodeBsdfTransparent').outputs[0],m1.inputs[1]);link(em.outputs[0],m1.inputs[2]);link(m1.outputs[0],out.inputs[0])
  link(new('ShaderNodeObjectInfo').outputs['Alpha'],m1.inputs[0])
 else:link(em.outputs[0],out.inputs[0])
 return m
def mesh(n,verts,faces,mat=None):
 m=bpy.data.meshes.new(n);m.from_pydata(verts,[],faces);m.update()
 if mat:m.materials.append(mat)
 return m
def arc(n,g,par,ps,c,r,begin=None,finish=None):
 m=bpy.data.curves.new(n,'CURVE');m.dimensions='3D';m.bevel_depth=r;m.bevel_resolution=2;m.resolution_u=5
 spl=m.splines.new('POLY');spl.points.add(len(ps)-1);spl.points.foreach_set('co',[x for p in ps for x in (*p,1)])
 m.materials.append(profiles['Origin'].materials[0]);o=obj(n,m,g,par);o.color=color(c)
 if begin!=None:keys(m,'bevel_factor_end',[(begin,.0001),(finish,1.)])
 return o
def fade_window(o,a,b,c,d):
 vis(o,[(a,d)]);opacity(o,[(a,0),(b,1),(c,1),(d,0)])
def join_alpha(o,prop):
 drv(o,'color',root,prop,3)

