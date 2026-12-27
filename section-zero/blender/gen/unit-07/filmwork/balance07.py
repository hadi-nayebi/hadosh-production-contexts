"""Test material symmetry from the real camera and the positions of the 12 heads.
Run against a reopened scene. Pass -- compare <report.json> on the previous cut.
"""
import bpy, json, math, sys
from pathlib import Path
from mathutils import Vector, Matrix
from itertools import combinations
from statistics import mean

base=Path(__file__).resolve().parent
def read(p):return json.loads(p.read_text())
D=base/'unit7-build'/'spec'
mapping=read(D/'map.json')
fan=read(D/'fans.json')
args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
compare=len(args)>0 and args[0]=='compare'
s=bpy.context.scene
ob=s.objects
names=fan['order']
assert set(names)=={'wood','brick','stone'}
assert sorted(sum(names.values(),[]))==list(range(12))
assert all(set(ids)==set(mapping['materials'][k]) and len(ids)==4 for k,ids in names.items())
assert s.frame_end==2560 and s.camera
def avg(vs):return sum(vs,vs[0]*0)/len(vs)
def xyz(n):return ob[n].matrix_world.translation.copy()
def pix(p):
 x,y,z,w=M@p.to_4d()
 assert w>0
 return Vector((640*x/w,360*y/w))
def angle(p):return math.degrees(math.atan2(p.y,p.x))%360
def around(bearings):
 a=sorted(bearings)
 return [y-x for x,y in zip(a,a[1:]+[a[0]+360])]
def visible(n):return not ob[n].hide_render and ob[n].color[3]>.5
def separation(d):
 return min((d[i]-d[j]).length for i,j in combinations(range(12),2))
def extent(v):return [round(min(v),5),round(max(v),5)]
def err(a,x):return max(abs(v-x) for v in a)
dwell=range(798,821)
radius=[];angles=[];spacing=[];gaps=[];distance=[];depth=[]
heads=[];centroid=[];inplane=[];locations={}
for frame in range(718,845):
 s.frame_set(frame)
 cam=s.camera
 M=cam.calc_matrix_camera(bpy.context.evaluated_depsgraph_get(),x=1280,y=720)@cam.matrix_world.normalized().inverted()
 o=xyz('Hub | house map')
 inv=ob['Hub | house map'].matrix_world.inverted()
 h=[xyz('House %02d • head'%j)for j in range(12)]
 q=[pix(p)-pix(o) for p in h]
 for j in range(12):
  assert visible('House %02d • head'%j)
  heads.append((h[j]-xyz('Bundle | Home %02d'%j)).length)
 for k,ids in names.items():
  for i in ids:
   inplane.append(abs((inv@h[i]).z-mapping['height']*fan['levels'][k]))
 if frame<=820:
  centroid.append((avg(h)-o).length)
  distance.append(separation(q))
 if frame not in dwell:continue
 means=[]
 for k,ids in names.items():
  points=[q[i] for i in ids]
  direction=avg(points)
  means.append(angle(direction))
  radius.extend(v.length for v in points)
  depth.append((avg([h[i] for i in ids])-o).length)
  spacing.extend(sorted(around([angle(v)for v in points]))[:3])
  gaps.extend((v-w).length for v,w in zip(points,points[1:]))
  word='Type | material '+k
  assert visible(word) and ob[word].data.body==k
  if frame==813:
   locations[k]={'center_degrees':round(angle(direction),4),
     'radius_px':[round(v.length,4)for v in points],
     'mean_spread_px':round(mean((v-direction).length for v in points),4),
     'tip_xy_px':[[round(v.x+640,3),round(360-v.y,3)]for v in points]}
 angles.extend(around(means))
per_frame=[max(radius[j:j+12])-min(radius[j:j+12]) for j in range(0,len(radius),12)]
d=dict(source='R2' if compare else s['unit_revision'],settled_frames=[dwell.start,dwell.stop-1],
       largest_same_frame_spread_px=max(per_frame),projected_radii_px=extent(radius),separation_degrees=extent(angles),
       slot_degrees=extent(spacing),adjacent_gaps_px=extent(gaps),
       min_distance_during_gather_px=round(min(distance),4),
       centroid_distance_3d=extent(depth),max_centroid_error=max(centroid),
       max_level_error=max(inplane),max_head_endpoint_error=max(heads),frame_813=locations)
tests={'radial_balance':max(per_frame)<.15, 'three_sectors':err(angles,120)<.02,
       'intra_group_angles':err(spacing,8)<.02,'tip_spacing':min(gaps)>32 and max(gaps)-min(gaps)<.15,
       'motion_clearance':min(distance)>30,'centered':max(centroid)<.000002,
       'same_plane':max(inplane)<.000003,'equal_physical_reach':max(depth)/min(depth)<1.02,
       'bound_heads':max(heads)<.000002}
d['checks']=tests
if compare:
 assert not tests['radial_balance'] and not tests['three_sectors']
 out=Path(args[1])
else:
 assert all(tests.values()),d
 out=base.parent/'checks'/'balance.json'
out.write_text(json.dumps(d,indent=2)+'\n')
print("MEASURED",d['projected_radii_px'],d['separation_degrees'],d['slot_degrees'],d['min_distance_during_gather_px'])
