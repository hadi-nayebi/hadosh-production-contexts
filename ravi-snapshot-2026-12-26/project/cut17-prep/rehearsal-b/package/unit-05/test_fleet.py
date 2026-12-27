"""Inspect the saved Unit 5 fleet at every frame of its passage."""
import bpy,sys, json
import numpy as np
from pathlib import Path
from bpy_extras.object_utils import world_to_camera_view
scene=bpy.context.scene
camera=scene.camera
groups={}
for ob in scene.objects:
 if ob.name.startswith('Wire boat | '):
  _,name,role=ob.name.split(' | ')
  groups.setdefault(name,{})[role]=ob
assert len(groups)==13 and all(len(g)==4 for g in groups.values())
for group in groups.values():
 assert set(group)=={'rim','line','detail','gold'}
probes={name:[] for name in groups}
stroke={name:np.array([(*p.co[:3],1.) for ob in group.values() for spline in ob.data.splines for p in spline.points]).T for name,group in groups.items()}
margin=[]
clearance=[]
gaps=[]
for f in range(1981,2431):
 scene.frame_set(f)
 view=np.array(camera.matrix_world.inverted())
 rows={0:[],1:[]}
 for name,group in groups.items():
  active=[o for o in group.values() if o.color[3]>.001]
  if not active:continue
  ob=active[0]
  assert all(o.matrix_world==ob.matrix_world for o in active[1:])
  p=world_to_camera_view(scene,camera,ob.matrix_world.translation)
  m=view@np.array(ob.matrix_world)
  v=m@stroke[name]
  px=640.-(1280*35/36)*v[0]/v[2]
  py=360.+(1280*35/36)*v[1]/v[2]
  l=min(px)-2;r=max(px)+2;u=min(py)-2;d=max(py)+2
  margin.append(float(min(l,1280-r,u,720-d)))
  clearance.append(float(max(361-d,u-465)))
  rows[int(u>400)].append((l,r))
  probes[name].append((f,p.x*1280,(1-p.y)*720,min(o.color[3]for o in group.values())))
 for row in rows.values():
  gaps.extend(float(l-r)for (_,r),(l,_) in zip(sorted(row),sorted(row)[1:]))
assert min(margin)>39 and min(clearance)>80 and min(gaps)>34
report={}
headings=set()
for name,poses in probes.items():
 f,x,y,a=np.array(poses).T
 velocity=np.diff(x)
 print(name,np.ptp(y), np.diff(f).max(),np.min(abs(velocity)),np.max(abs(velocity)));assert np.all(np.diff(f)==1) and np.ptp(y)<.05
 assert min(abs(velocity))>1.8 and max(abs(velocity))<3.45
 assert min(np.sign(velocity))==max(np.sign(velocity))
 headings.add(int(np.sign(velocity[0])))
 assert len(f)>=120 and np.sum(a>=.4)>=98
 report[name]=dict(first=int(f[0]),last=int(f[-1]),visibility_s=round(len(f)/30,4),all_layers_at_40_percent_s=round(np.sum(a>=.4)/30,4),travel_px=round(float(x[-1]-x[0]),4))
assert headings=={1}
output=dict(boats=report,minimum_frame_margin_px=min(margin),minimum_arrow_clearance_px=min(clearance),minimum_between_hulls_px=min(gaps))
print(json.dumps(output,indent=2))
if '--' in sys.argv:Path(sys.argv[-1]).write_text(json.dumps(output,indent=2)+'\n')
