"""Measure the twelve *rendered* arrowheads directly from an opened R4 scene.
Comparisons retain the measured spread. An exact radial fan would fail this test.
"""
import bpy,json,math,itertools,statistics
from mathutils import Vector as V, Matrix
from pathlib import Path
from bpy_extras.object_utils import world_to_camera_view
p=Path(__file__).resolve().parent
S=p/'unit7-build/spec'
s=bpy.context.scene;c=s.camera;obs=s.objects
def read(k):return json.loads((S/(k+'.json')).read_text())
d=read('homes'); frame=read('fans')
inv=Matrix(read('entrance')['next_entrance']['world']).inverted()
table=d['rows'];groups=read('map')['materials']
assert len(table)==12 and sorted(sum(groups.values(),[]))==list(range(12))
def projected(v):
 r=world_to_camera_view(s,c,v)
 return V((r.x*1280,720-r.y*720))
def where(o):return o.matrix_world.translation
def tip(i):return obs['House %02d • head'%i]
def expected(r):
 return V([(r[k]-statistics.mean(item[k]for item in table))*u for k,u in zip(frame['coordinates'],d['scale'])])
pred=[expected(r)for r in table]
assert max((a-V(b)).length for a,b in zip(pred,d['xyz'],strict=True))<2.e-7
assert not any(x.name.startswith('Bundle |') for x in obs)
rules=frame['bounds']
s.frame_set(1)
assert all((where(tip(i))-where(obs['Tip | Home %02d'%i])).length<1e-7 for i in range(12))
s.frame_set(frame['measure_at'])
points=[];fields=[]
center=projected(where(obs['Hub | house map']))
for i,val in enumerate(pred):
 h=tip(i)
 assert not h.hide_render and h.color[3]>.5 and h.parent.name=='Tip | Home %02d'%i
 q=where(h).copy();xy=projected(q)
 assert (inv@q-val).length<2.e-6,(i,inv@q,val)
 assert (projected(where(obs['Neck | '+h.name]))-xy).length>3
 assert 24<xy.x<1256 and 35<xy.y<685
 fields.append(dict(home=table[i]['home'],cone=h.name,x_y_z=list(inv@q),screen=list(xy)))
 points.append(xy)
pairs=list(itertools.combinations(range(12),2))
left,right=sorted(pairs,key=lambda z:(points[z[0]]-points[z[1]]).length)[0]
near=(points[left]-points[right]).length
radii=[(a-center).length for a in points]
outer=[max(a[j]for a in points)-min(a[j]for a in points)for j in (0,1)]
colors={k:len({tuple(round(t,3)for t in tip(i).color[:3])for i in idx})for k,idx in groups.items()}
assert all(len(v)==4 and all(table[i]['material']==k for i in v)for k,v in groups.items())
assert near>=rules['min_gap'] and min(radii)>rules['min_radius']
assert all(v>lo for v,lo in zip(outer,rules['min_span']))
assert (sum((inv@where(tip(i)) for i in range(12)),V())/12).length<2e-6
assert len(set(round(v.z,6)for v in pred))>3
# A height-only price sort and a fan of ten-degree steps are incompatible.
# Check a counterexample and verify that the two matching costs have distinct colors.
assert abs(pred[2].z-pred[5].z)<1e-7 and V(tip(2).color[:3])!=V(tip(5).color[:3])
poses=[]
for f in range(652,828):
 s.frame_set(f);poses.append(c.matrix_world.to_quaternion())
steps=[math.degrees(2*math.acos(min(1.,abs(sum(float(u)*float(v)for u,v in zip(a,b)))/math.sqrt(sum(float(v)**2 for v in a)*sum(float(v)**2 for v in b)))))for a,b in zip(poses,poses[1:])]
accel=max(abs(a-b)for a,b in zip(steps,steps[1:]))
assert max(steps)<.92 and accel<.1,(max(steps),accel)
out=dict(frame=frame['measure_at'],nearest_px=near,nearest_indices=[left,right],min_radius_px=min(radii),span_px=outer,colors_per_material=colors,peak_tilt_deg_per_frame=max(steps),peak_tilt_acceleration=accel,arrows=fields)
(p.parent/'checks/balance.json').write_text(json.dumps(out,indent=2)+'\n')
print('MEASURED',near,min(radii),outer,max(steps),accel)
