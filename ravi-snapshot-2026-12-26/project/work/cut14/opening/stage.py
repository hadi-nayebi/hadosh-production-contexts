"""Carry the approved workshop poses forward without replaying the first unit."""
import bpy,sys,os
from pathlib import Path
from math import sin,cos,pi
from mathutils import Vector,Euler
from studio import *
BASE=Path(__file__).resolve().parent
def workshop():
 s=bpy.context.scene
 assert s.frame_end==1290 and s.render.fps==30
 s.frame_set(1291)
 for cg in [bpy.data.objects,bpy.data.materials,bpy.data.curves,bpy.data.shape_keys,bpy.data.cameras,bpy.data.lights,bpy.data.worlds]:
  for o in cg:
   if o.animation_data:o.animation_data_clear()
   if getattr(o,'node_tree',None) and o.node_tree.animation_data:o.node_tree.animation_data_clear()
 for a in list(bpy.data.actions):
  if not a.users:bpy.data.actions.remove(a)
 # Cut 14 (Hadi, Dec 22, 2026): the LANGUAGE MODELS sign lands on the back bench in Unit 1
 # and never leaves. Keep its Unit 1 resting pose in every later workshop view.
 sign=bpy.data.objects['B007 | On the back bench']
 sign.location=(0,4.22,.552);sign.rotation_euler=(0,0,0);sign.scale=(1,1,1)
 word=bpy.data.objects['B007 | LANGUAGE MODELS']
 word.location=(-.0076,.0295,.1324);word.scale=(.7675,1.0411,.7675)
 s.timeline_markers.clear()
 for t in list(bpy.data.texts):
  if t.name.startswith('START HERE'):bpy.data.texts.remove(t)
 s.frame_set(1)
 s.render.use_sequencer=False
 s.render.use_persistent_data=True
 s.render.image_settings.file_format='PNG'
 s.render.image_settings.compression=12
 s.render.image_settings.color_mode='RGB'
 s.cycles.samples=3
 return s
def camera(c,fr,loc,rot):
 c.location=loc;c.rotation_euler=rot
 for v in ('location','rotation_euler'):c.keyframe_insert(v,frame=fr)
def linear(c):
 for fc in c.animation_data.action.fcurves:
  for k in fc.keyframe_points:k.interpolation='LINEAR'
TOP=(.1,-.58,5.60)
def push(s):
 c=s.camera
 p=Vector((.1,-.74,5.05));q=Vector((.1,-.66,.08))
 for t in range(1,60):
  x=(56+t)/115
  u=x*x*(3-2*x)*.46+x*.54+.54*(1-x)*max(0,(t-2)/57)**3
  a=Vector((0,-11,8.30)).lerp(p,u)
  b=Vector((0,0,1.20)).lerp(q,u)
  # Record unit 1's exact post-cut key, then ease the path into a true overhead.
  r=(b-a).to_track_quat('-Z','Y').to_euler()
  v=(t-1)/58
  w=v**3*(10-15*v+6*v*v)
  a+=w*(Vector(TOP)-p)
  r.x-=w*0.01609519
  if t==59:a=Vector(TOP);r=Euler((0,0,0))
  camera(c,t,a,r)
 linear(c)
def render(s,n,path):
 s.frame_set(n);s.render.filepath=str(path);bpy.ops.render.render(write_still=True)
if __name__=='__main__':
 s=workshop();push(s)
 root=Path(os.environ.get("CACHE","/tmp/opening"))/"u2"
 root.mkdir(exist_ok=True,parents=True)
 for f in [1,59]+list(range(2,59)):
  render(s,f,root/f'cam{f:04}.png')
