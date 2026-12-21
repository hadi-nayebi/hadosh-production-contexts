import bpy, math, numpy as np, itertools, csv
import mathutils
s=bpy.context.scene
obs={}
for o in s.objects:
 if o.name.startswith(('Fleet |','Caption |','Word |','B017 | Era ticket','B021 | Galleon pair','Ink | smaller','Tag | SIZE','Tag | EARLIER','Tag | RECENT')):
  verts={}
  for ob in (o,*o.children_recursive):
   if ob.type=='MESH':
    vv=np.empty(len(ob.data.vertices)*3,np.float32)
    ob.data.vertices.foreach_get("co",vv)
    v=vv.reshape((-1,3))
   elif ob.type=='FONT':v=np.array(ob.bound_box)
   else:continue
   verts[ob]=np.vstack([v.T,np.ones((1,len(v)))])
  obs[o]=verts
print([o.name for o in obs])
angles=np.linspace(0,2*np.pi,24,endpoint=False)
directions=np.stack([np.cos(angles),np.sin(angles)],1)
minima={}
def project(M,group):
 arrays=[]
 for ob,vs in group.items():
  if ob.matrix_world.to_scale().length_squared<1.e-6:continue
  xyz=(M@np.asarray(ob.matrix_world))@vs
  xy=xyz[:2]/xyz[3:4]
  arrays.append(directions@(xy*np.array([[640],[-360]])))
 if arrays:
  bbox=np.concatenate(arrays,axis=1)
  return bbox.min(axis=1),bbox.max(axis=1)
for f in [*range(115,250),*range(250,500,5),*range(500,626),*range(660,825),*range(890,1100,2),*range(1140,1170),*range(1220,1255),*range(1314,1395),*range(1675,1746),*range(2460,2515)]:
 s.frame_set(f)
 if f in [169,194,195,930,1160,1314,1385]:
  print('Pitch',f,90-math.degrees(s.camera.rotation_euler[0]))
 M=np.asarray(s.camera.calc_matrix_camera(bpy.context.evaluated_depsgraph_get(),x=1280,y=720)@s.camera.matrix_world.normalized().inverted())
 spans={o.name:project(M,vs) for o,vs in obs.items() if o.matrix_world.to_scale().length_squared>1.e-6}
 for ((one,P),(other,Q)) in itertools.combinations(spans.items(),2):
  if P is None or Q is None:continue
  gap=np.max(P[0]-Q[1])
  if gap<minima.get((one,other),(21,0))[0]:
   minima[(one,other)]=(gap,f)
for k,t in sorted(minima.items(),key=lambda x:x[1]):
 print(k,'gap %.1f px at f%d'%t)
for frame in (169,395,945,1160,1314):
 s.frame_set(frame)
 assert abs(90-math.degrees(s.camera.rotation_euler[0])-30)<0.001,frame
assert minima and min(v[0] for v in minima.values())>=3.9

# Both representations must be present in their respective views for every
# transition frame, with the same projected keel, a common clock and no pop.
paper=s.view_layers['Paper profile']
hull=s.view_layers['Solid hull']
mix=s.node_tree.nodes['Crossfade']
assert paper.use and hull.use
assert [mix.inputs[i].links[0].from_node.layer for i in (1,2)]==[paper.name,hull.name]
for obj in s.objects:
 role=obj.get('crossfade_view')
 if not role:continue
 assert (obj.name in paper.objects)==(role=='paper'),obj.name
 assert (obj.name in hull.objects)==(role=='hull'),obj.name
samples=[]
for frame in range(125,148):
 s.frame_set(frame)
 u=max(0,min(1,(frame-126)/20))
 weight=mix.inputs[0].default_value
 samples.append(weight)
 assert abs(weight-u*u*(3-2*u))<.00001,(frame,weight)
 if not 126<=frame<=146:continue
 for k in ('canoe','yacht','galleon'):
  mark=s.objects['Rank | print '+k]
  model=s.objects['Model | '+k]
  assert mark.matrix_world.to_scale().x>.94 and model.matrix_world.to_scale().x>.94
  ink=mark.matrix_world @ mathutils.Vector((0,0,.018))
  keel=model.matrix_world @ mathutils.Vector((0,0,.006))
  assert (ink-keel).length<1.e-4,(frame,k,ink,keel)
assert all(0.<d<.075 for d in np.diff(samples[1:-1]))
print('Crossfade f126–146: all 63 paired keels registered. Max per-frame change',max(np.diff(samples)))
