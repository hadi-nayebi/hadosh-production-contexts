"""Unit 8 R7 to Direction R6. Native keyed geometry on the approved 30 fps clock.

Use Blender 4.3.2 in the extracted R7 source tree. The R7 scene remains untouched.
The incoming narration recording is supplied by the cumulative editor.
The mute picture build never needs the new recording.
"""
from pathlib import Path
import hashlib, json, sys, os, math, subprocess, argparse
import bpy
from mathutils import Vector as V
s=bpy.context.scene
obs=s.objects
master=obs["ATLAS • Concept sphere"]
names=sorted(o.name[6:] for o in obs if o.name.startswith("Tip | ") and 'concept_id' in o)
assert len(names)==13 and s.frame_end==3294 and s.render.fps==30
assert s.render.resolution_x==1280 and s.render.resolution_y==720
assert all(not lib.is_missing for lib in bpy.data.libraries)
segments=[(179,315),(821,914),(2396,2470),(2982,3086)]
Z=V((0,0,1))
def sha(p):
 with open(p,'rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def keys(o,path,pairs):
 for f,x in pairs:
  setattr(o,path,x)
  o.keyframe_insert(data_path=path,frame=f)
def prop(o,name,pairs):
 for f,x in pairs:
  o[name]=float(x)
  o.keyframe_insert(data_path='["'+name+'"]',frame=f)
 o.id_properties_ui(name).update(min=0.,max=1.,description="Unit 8, Direction R6")
def add_variable(d,n,o,property_name):
 v=d.variables.new();v.name=n;v.targets[0].id=o;v.targets[0].data_path='["'+property_name+'"]'
def shift(o,path,a,b):
 f=o.animation_data.action.fcurves.find(path)
 k=next(v for v in f.keyframe_points if round(v.co.x)==a)
 assert k.interpolation=='CONSTANT'
 k.co.x=b
 f.update()
def switch(o,a,b):
 for k in ('hide_render','hide_viewport'):shift(o,k,a,b)
def hide_all(o):
 for k in ('hide_render','hide_viewport'):
  if o.animation_data and o.animation_data.action:
   f=o.animation_data.action.fcurves.find(k)
   if f:o.animation_data.action.fcurves.remove(f)
  setattr(o,k,True)
def equal_radii():
 # All 12 waves finish before the first emphasis. The new control changes
 # ray thickness only. The existing head apices, 13 concept axes and camera
 # keep their original world transforms throughout this view.
 name='Trace the sphere'
 prop(master,name,[(178,0),(185,.035),(219,.74),(233,.76),(253,.65),(277,.24),(305,.035),(316,0)])
 for i in range(1,13):
  bundle=obs[f'Rays • wave {i:02d}']
  d=bundle.data.shape_keys.animation_data.drivers[0].driver
  assert d.expression=='u'
  add_variable(d,'focus',master,name)
  d.expression='u+(1-u)*focus'
def coordinates(n):
 opal=obs['Opal | '+n]
 return opal, obs['Concept | '+n+' · head'],obs['Concept | '+n+' · shaft'],obs['Bearing | '+n],obs['Tip | '+n]
def melt(n,opening,closing):
 opal,head,shaft,rig,tip=coordinates(n)
 # The 13 original dots are independent of the 11,520 printed bearings.
 # Only one mesh can occupy a concept address at a time. The surface dot
 # itself changes profile between a tapered cone and a point, in 3D.
 # Changing an existing UV mesh into a cone keeps every vertex trackable.
 # The cone has a closed cap and a single terminal vertex at the address.
 # Its axial basis is taken from the inherited solved bearing, including roll.
 axis,prior_h,ratio,prior_color,own_color=opening
 axial=axis.to_quaternion()
 c=opal.data.copy();c.name='Point and cone • '+n
 opal.data=c
 opal.shape_key_add(name='Surface point')
 def tapered(label,h):
  key=opal.shape_key_add(name=label,from_mix=False)
  for v in key.data:
   x,y,z=v.co
   # Map the lowest 1/4-turn of latitude into a closed base disk.
   t=max(0., min(1.,(1.-z)/1.5))
   r=t if z>=-.5001 else max(0.,min(1.,math.hypot(x,y)/math.sqrt(.75)))
   theta=math.atan2(y,x)
   v.co=axial@V((h*ratio*r*math.cos(theta),h*ratio*r*math.sin(theta),-h*t))
  return key
 arriving=tapered('Cone to address',prior_h)
 returning=tapered('Address to cone',closing)
 keys(arriving,'value',[(821,1.),(835,.956),(863,.376),(899,0.)])
 keys(returning,'value',[(2396,0.),(2403,.148),(2416,.974),(2419,1.)])
 # Keep the original scale channels completely intact. A separate scale
 # multiplier becomes exactly one before the end of this shot.
 fc=opal.animation_data.action.fcurves.find('scale',index=0)
 assert fc and tuple(opal.delta_scale)==(1.,1.,1.)
 pairs=[(820,(1.,1.,1.))]
 for f in range(821,899):
  base=fc.evaluate(f)
  x=(f-821)/77
  ease=x*x*(3.-2.*x)
  h=.021 if n=='boat' else .014
  delta=(h+(base-h)*ease)/base
  pairs.append((f,(delta,)*3))
 keys(opal,'delta_scale',pairs)
 for q in opal.animation_data.action.fcurves:
  if q.data_path=='delta_scale':
   for k in q.keyframe_points:k.interpolation='LINEAR'
 # The key above is in units of the dot radius. Do not allow duplicate
 # geometry before or after the morph. The inherited late brightness and
 # the full atlas and lift timing remain unmodified.
 switch(head,915,821)
 switch(head,2396,2420)
 switch(shaft,2401,2420)
 for k in ('hide_render','hide_viewport'):keys(opal,k,[(2420,True)])
 # Keep a tapered tip on every shaft from its first visible frame. Remove
 # a transient zero-height key in the original by a bounded local driver.
 for o in [head,shaft]:
  for fc in o.animation_data.drivers:
   d=fc.driver
   if o==head:
    assert d.expression in ['-u','u'] or d.expression.startswith('u*')
    add_variable(d,'minh',master,'Emerging cone')
    d.expression=d.expression.replace('u','max(u,minh)')
   elif fc.data_path=='scale' and fc.array_index==2:
    assert '-ht' in d.expression
    add_variable(d,'minh',master,'Emerging cone')
    d.expression=d.expression.replace('-ht','-max(ht,minh)')
 for i in range(3):
  for f,x in ((821,prior_color[i]),(894,own_color[i]),(2396,own_color[i]),(2419,prior_color[i])):
   opal.color[i]=x
   opal.keyframe_insert(data_path='color',index=i,frame=f)
def convert_tips():
 opening={};closing={}
 s.frame_set(821)
 for n in names:
  opal,head,shaft,rig,tip=coordinates(n)
  axis=tip.matrix_world.inverted() @ rig.matrix_world
  opening[n]=(axis,head.scale.z/(.021 if n=='boat' else .014),head.scale.x/head.scale.z,tuple(head.color),tuple(opal.color))
 s.frame_set(2419)
 for n in names:closing[n]=.059/coordinates(n)[0].scale.x
 prop(master,'Emerging cone',[(2395,0.),(2419,.059),(2445,.062),(2459,.062),(2471,0.)])
 for n in names:melt(n,opening[n],closing[n])
def recall():
 # Replace all spherical spotlights with an emphasis on the original
 # triangular profile. The shaft and shared head already animate in hue.
 for n,first in [('boat',2982),('house',3000),('sport',3018)]:
  opal,head,shaft,rig,tip=coordinates(n)
  lamp=obs['Recall highlight | '+n]
  hide_all(lamp)
  prop(rig,'Recall intensity',[(first,0.),(first+9,1.),(first+29,.73),(3068,.71),(3087,0.)])
  for fc in head.animation_data.drivers:
   if fc.data_path=='scale' and fc.array_index<2:
    d=fc.driver
    add_variable(d,'focus',rig,'Recall intensity')
    d.expression='('+d.expression+')*(1+.47*focus)'
def revise():
 assert 'Direction R6' not in s
 equal_radii();convert_tips();recall()
 s['Direction R6']='B079.2 • One radius, many concepts. Arrowheads are the only terminal mesh on visible shafts.'
 s['R6 picture intervals']=json.dumps(segments)
 s['R6 code SHA-256']=sha(__file__)
 s.frame_set(1)
def setup():
 s.render.threads_mode='FIXED';s.render.threads=int(os.environ.get('THREADS','2'))
 s.render.resolution_percentage=100
 s.render.use_sequencer=False;s.render.use_compositing=True
 s.render.use_persistent_data=True
 s.render.image_settings.file_format='PNG';s.render.image_settings.color_mode='RGB';s.render.image_settings.color_depth='8';s.render.image_settings.compression=12
 s.cycles.use_denoising=False;s.cycles.samples=4
 assert s.render.engine=='CYCLES'
def render(dst,frames,serial=False):
 setup()
 dst.mkdir(exist_ok=True,parents=True)
 for f in frames:
  s.frame_set(f)
  s.render.filepath=str(dst/('%05d.png'%f))
  bpy.ops.render.render(write_still=True)
  print('FRAME',f,flush=True)
