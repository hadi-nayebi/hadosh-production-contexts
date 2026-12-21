import bpy,itertools
from mathutils import Vector
s=bpy.context.scene
def project(objects):
 corners=[]
 for o in objects:
  if o.type not in ('MESH','CURVE','FONT') or o.hide_render or o.matrix_world.to_scale().length_squared <1e-6:continue
  T=M@o.matrix_world
  for p in o.bound_box:
   q=T@Vector((*p,1))
   corners.append((640*(1+q.x/q.w),360*(1-q.y/q.w)))
 if not corners:return
 x,y=zip(*corners)
 return (min(x),max(x),min(y),max(y))
def gap(a,b):
 return max(a[0]-b[1],b[0]-a[1],a[2]-b[3],b[2]-a[3])
obs={}
for name in ('canoe','yacht','galleon'):
 for part in ('print','plaque'):
  o=bpy.data.objects['Trade | '+('print '+name if part=='print' else name+' plaque')]
  obs[name+' '+part]=[o,*o.children_recursive]
mins={};limit=[]
for f in range(812,885):
 s.frame_set(f)
 M=s.camera.calc_matrix_camera(bpy.context.evaluated_depsgraph_get(),x=1280,y=720)@s.camera.matrix_world.normalized().inverted()
 rec={n:project(obs[n]) for n in obs}
 for a,b in itertools.combinations(obs,2):
  assert rec[a] and rec[b], (f,a,b)
  d=gap(rec[a],rec[b]);mins[(a,b)]=min((d,f),mins.get((a,b),(900,0)))
 for k,v in rec.items():
  if v:limit.append((v[2],f,k))
print('clearance',mins,'min Y',min(limit))
assert min(v[0] for v in mins.values()) >= 5
assert min(v[0] for (a,b),v in mins.items() if a.split()[0]!=b.split()[0])>=9
assert min(limit)[0]>50

def obs(what):
 p=bpy.data.objects[what]
 return [p,*p.children_recursive]
targets=['Printed number | 4','Registration | 4','ID | yacht plaque','ID | galleon plaque','Printed number | 8','Registration | 8']
disks=obs('B010 | Carry the four')
rules={t:obs(t) for t in targets}
clearance={t:(5000,0) for t in targets}
for f in range(312,375):
 s.frame_set(f)
 M=s.camera.calc_matrix_camera(bpy.context.evaluated_depsgraph_get(),x=1280,y=720)@s.camera.matrix_world.normalized().inverted()
 contour=project(disks)
 for k,o in rules.items():
  clearance[k]=min(clearance[k],(gap(contour,project(o)),f))
print('Disc minima',clearance)
assert min(v[0] for v in clearance.values())>25
def pos(ob):
 return tuple(round(x,6) for row in ob.matrix_world for x in row)
for first,last,group in [(419,455,'B009 | Transparent carrier'),(1037,1063,'B013 | Card canoe'),(1228,1260,'B013 | Interchangeable cards'),(1434,1469,'B013 | Folding rule'),(2269,2281,'B019 | Recall the tag'),(2464,2481,'B016 | Qualitative size')]:
 s.frame_set(first)
 active=[a for a in obs(group) if a.type in ('MESH','FONT','CURVE') and not a.hide_render]
 start={a:pos(a) for a in active}
 changed=set()
 for f in range(first+1,last+1):
  s.frame_set(f)
  for a in active:
   if pos(a)!=start[a]:changed.add(a.name)
 print(first,last,len(active),'active members. Moved',sorted(changed),'visible at finish',sum(not a.hide_render for a in active))
 assert active and not changed and all(a.hide_render for a in active)

# The plaque, artwork, ticket clip and slider must follow the same course.
for f in range(1951,2153):
 s.frame_set(f)
 def xpos(n):
  return bpy.data.objects[n].matrix_world.translation.x
 xs=[xpos(n) for n in ('Rank | print galleon','Ordinal | galleon plaque','B016 | Stop 3')]
 xs.append(xpos('B017 | Era ticket')-.036)
 assert max(xs)-min(xs)<1e-5,(f,xs)
print('Galleon carriage registered for 202 frames.')
