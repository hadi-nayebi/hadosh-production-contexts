"""Export the evaluated camera, actual geometry, type and fading seed rays for Unit 8."""
import bpy, json, math, pathlib
from mathutils import Vector
s=bpy.context.scene;cam=s.camera;obj=s.objects
P=pathlib.Path(__file__).resolve().parent;D=P/'unit7-build'
def matrix(m):return [list(v) for v in m]
def at(o):return o.matrix_world.translation
def camera():
 return dict(world=matrix(cam.matrix_world),lens=cam.data.lens,sensor_width=cam.data.sensor_width,shift=[cam.data.shift_x,cam.data.shift_y],sensor_fit=cam.data.sensor_fit)
s.frame_set(s.frame_end)
hub=at(obj['Hub | common']);r=obj['Hub | common']['shared_radius']
project=cam.calc_matrix_camera(bpy.context.evaluated_depsgraph_get(),x=1280,y=720)@cam.matrix_world.inverted()
def pix(x):
 v=project@x.to_4d();return [640*(1+v.x/v.w),360*(1-v.y/v.w)]
def off(o):return o.hide_render or o.color[3]<.0001
act={};seeds=[];labels={}
for o in obj:
 if off(o):continue
 if o.type=='FONT':
  corners=[pix(o.matrix_world@Vector(v))for v in o.bound_box]
  x,y=zip(*corners)
  labels[o.name[11:]]=dict(text=o.data.body,world=matrix(o.matrix_world),color=list(o.color),bbox=[min(x),min(y),max(x),max(y)],font=pathlib.Path(o.data.font.filepath).name)
 if o.name.startswith('Seed '):
  end=o.matrix_world@Vector((0,0,1))
  seeds.append(dict(name=o.name,tip=list(end),color=list(o.color),radius=o.scale.x))
 if o.name.endswith('• head') and 'concept_id'in o:
  k=o['concept_id'];p=at(o);v=p-hub
  shaft=obj[o.name[:-4]+'shaft']
  assert (at(shaft)-hub).length<2.e-6,k
  assert abs(v.length-r)<.000005,(k,v.length,r)
  act[k]=dict(unit_vector=list(v.normalized()),tip=list(p),pixel=pix(p),color=list(o.color),label=None if k in ('glass','water') else ('boats' if k=='boat' else k),visible=True,shaft_radius=shaft.scale.x,head_radius=o.scale.x,head_length=o.scale.z)
assert len(act)==13 and len(seeds)==28 and len(labels)==11,(act.keys(),len(seeds),labels.keys())
assert set(labels)==set(act)-{'glass','water'},list(labels)
pose=dict(frame=s.frame_end,origin=list(hub),radius=r,camera=camera(),active=act,labels=labels,seeds=sorted(seeds,key=lambda i:i['name']),resolution=[1280,720],fps=30,sample_rate=48000,final_cue='B079',last_voice_end_s=json.loads((P.parent/'audio-work'/'cues07.json').read_text())['beats'][-1]['end'],hold_frames=12,world='Interior • midnight',glow=[dict(name=o.name,color=list(o.color),scale=list(o.scale))for o in obj if o.name.startswith(('One common origin','Origin light'))],motion='The bearing settles and the last fine rays grow into the opening of Unit 8.')
trail=[]
for f in [s.frame_end-i for i in (90,50,30,11,2,1,0)]:
 s.frame_set(f);trail.append(dict(frame=f,camera=camera()))
for a in trail[-4:]:
 assert a['camera']==pose['camera']
pose['last_cameras']=trail
(D/'continuity.json').write_text(json.dumps(dict(next_entrance=pose),indent=2,ensure_ascii=False)+'\n')
print('EXIT',s.frame_end, len(act),len(labels),len(seeds),cam.data.lens, list(labels),flush=True)
