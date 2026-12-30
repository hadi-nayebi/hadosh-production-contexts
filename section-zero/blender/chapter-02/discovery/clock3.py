"""Retain the source camera, actions and topology. Move key times on a single chapter clock."""
from pathlib import Path
import bpy,sys,json,numpy as np
root=Path(__file__).resolve().parent
sys.path[:0]=[str(root),str(root/'r2')]
anchors=[(0,0),(183.8,183.8),(184.3,184.3),(197.4,192),(203.5,197.9),(210.3,204.5),(215.7,210.1),(220,214.2),(225.8,220.5),(230.2,224.8),(234.9,229),(237.5,233),(239.2,235.1),(241,237.7),(241.65,240),(242.8,246.5),(244.5,249.4),(249.8,253.6),(252.2,256.1),(256.3,259.1),(259.4,261.6),(262.7,264.3),(265.8,266.7),(269.62,269.65),(276.4,276.4),(386.933333333,386.933333333)]
x,y=np.array(anchors).T *30+1
def map_time(t):
 return np.where((t>x[2])&(t<x[-2]),np.interp(t,x,y),t)
def adapt(s):
 changed=0
 for action in bpy.data.actions:
  for c in action.fcurves:
   p=c.keyframe_points
   if not len(p) or p[0].co.x>=x[-2] or p[-1].co.x<=x[2]:continue
   a=np.empty((len(p),2),np.float32);p.foreach_get('co',a.ravel())
   moved=map_time(a[:,0])
   if np.allclose(moved,a[:,0],rtol=0,atol=0):continue
   for field in ('co','handle_left','handle_right'):
    p.foreach_get(field,a.ravel());a[:,0]=map_time(a[:,0]);p.foreach_set(field,a.ravel())
   c.update()
   changed+=1
 for m in s.timeline_markers:m.frame=round(float(map_time(m.frame)))
 print('Retimed curves',changed)
 s['timing_edition']='Chapter 2 • Discoveries'
 s.frame_set(1)
if __name__=='__main__':
 s=bpy.context.scene
 adapt(s)
 for o in s.objects:
  if o.type=='FONT' and o.data.body.lower() in ('boats','boat','cutter','patrol','sport','transport','house','houseboat','houseness','brick','glass','water'):print(o.name,o.data.body)
 bpy.context.preferences.filepaths.save_version=0
 bpy.ops.wm.save_as_mainfile(filepath=str(root/'r3base.blend'),compress=True,relative_remap=True)
