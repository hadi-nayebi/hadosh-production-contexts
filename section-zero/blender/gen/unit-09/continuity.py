"""Audit the actual saved camera and physical endpoints. Export the continuation."""
from pathlib import Path
import bpy,sys,math,json,hashlib
from mathutils import Vector as V,Matrix
from bpy_extras.object_utils import world_to_camera_view
P=Path(__file__).resolve().parent
spec=P/'filmwork/unit9-build/spec'
e=json.loads((spec/'entrance.json').read_text())['shared_scene']
layout=json.loads((spec/'map.json').read_text())
s=bpy.context.scene
cam=s.camera
assert [o for o in s.objects if o.type=='CAMERA']==[cam]
assert not any(m.camera for m in s.timeline_markers)
assert len(bpy.data.scenes)==1 and s.frame_end==2700 and s.render.fps==30
def pos(n):return s.objects[n].matrix_world.translation
def world(n):return s.objects[n].matrix_world.copy()
def rows(m):return [list(r) for r in m]
def project(p):
 q=world_to_camera_view(s,cam,p)
 return V((1280*q.x,720*(1-q.y)))
def diff(a,b):return max(abs(a[i][j]-b[i][j]) for i in range(4) for j in range(4))
s.frame_set(1)
assert cam.data.lens==35 and cam.data.sensor_width==36 and not cam.data.dof.use_dof
O=V(e['distant_origin']);E=V(e['english_mean']);offset=V(e['transfer']['idea_offset_world'])
S=pos('Mean | Spanish')
errors={'camera':diff(cam.matrix_world,Matrix(e['camera']['optical_world'])),'hub':(pos('Hub | common')-O).length,'mean':(pos('Arithmetic mean of 13')-E).length,'grid':diff(world(e['grid']['name']),Matrix(e['grid']['world']))}
for k,row in e['active'].items():
 errors['Tip '+k]=(pos('Tip | '+k)-V(row['tip'])).length
 for part in ['shaft','head']:
  errors[k+' '+part]=diff(world('Concept | '+k+' · '+part),Matrix(row['arrow'][part]['world']))
for k in ['English','common origin']:
 r=e['labels'][k]
 for part in ['Text','Shade']:errors[part+' '+k]=diff(world(part+' | '+k),Matrix(r[part]['world']))
assert max(errors.values())<.000045,errors
assert {o.data.body for o in s.objects if o.type=='FONT' and not o.hide_render}=={'English','common origin'}
assert len(bpy.data.libraries)==3 and not any(l.is_missing or not l.filepath.startswith('//') for l in bpy.data.libraries)
assert s.sequence_editor.sequences[0].sound.packed_file
assert s.sequence_editor.sequences[0].frame_duration==2700
assert len([o for o in s.objects if o.get('concept_id')])==13
# Walk every live pose. This covers keyframes, interpolated frames, and
# the score-only discovery. The render clock starts at frame one.
samples=[];err=[];deltas=[];last=[];steps=[];boat=[];words=[];prefix=[]
def pose(f):
 p=cam.matrix_world.copy()
 return {'frame':f,'optical_world':rows(p),'position':list(p.translation),'lens':cam.data.lens,'boat_pixel':list(project(E+offset))}
for f in range(1,2702):
 s.frame_set(f)
 p=cam.matrix_world.copy();pixel=project(E+offset)
 if samples:
  d=(p.translation-samples[-1].translation).length
  deltas.append(d)
  assert d<1.5,(f,d)
  assert p.to_quaternion().rotation_difference(samples[-1].to_quaternion()).angle<.02,(f,d)
 samples.append(p)
 if 146<=f<=305:
  a=pos('Transfer • base');b=pos('Transfer • tip')
  err.append((b-a-offset).length);steps.append((project(b)-project(a)).length)
  assert ((a-O).cross(((E if f<=211 else S)-O).normalized())).length<2.e-5
  if f in (146,211,301):assert (a-{146:E,211:O,301:S}[f]).length<.00002
  if 148<=f<=301:
   assert (world('Carry · head')@V((0,0,1))-b).length<2e-5
   boat.append(project(b))
 if 1219<=f<=1713:assert diff(p,samples[1218])<.00002
 if f in [1,211,301,490,862,1218,1713,1958,2520,2650,2698,2699,2700,2701]:
  words.append([f,sorted(set(o.data.body for o in s.objects if o.type=='FONT' and not o.hide_render and o.color[3]>.30))])
 if f>=2698:last.append(pose(f))
 if f in [1,2,3]:prefix.append(pose(f))
assert max(err)<.00002
assert min(deltas[-30:])>.00001 and len(last)==4
assert max(len(x) for f,x in words)<=6
s.frame_set(2700)
assert len([o for o in s.objects if o.name.startswith('Concept | ') and not o.hide_render])==26
def emit():
 rays={}
 for k,r in e['active'].items():
  ray={'tip':list(pos('Tip | '+k))}
  for part in ('shaft','head'):
   ob=s.objects['Concept | '+k+' · '+part]
   ray[part]={'world':rows(ob.matrix_world),'rgba':list(ob.color),'mesh':ob.data.name}
  rays[k]=ray
 return {'schema':'direction.language-exit.v1','state':'R1 review, provisional','from_beat':'B086.6','to_beat':'B087','frames':2700,'fps':30,
 'camera':{'last_three':last[:3],'next_sample':last[-1],'sensor_width':36,'sensor_height':24,'sensor_fit':'HORIZONTAL','next_velocity':list(V(last[-1]['position'])-V(last[-2]['position']))},
 'world_origin':list(O),'english_mean':list(E),'boat_step_world':list(offset),'active':rays,
 'languages':{k:list(pos('Mean | '+k)) for k in layout['language']},
 'visible':[{'name':o.name,'world':rows(o.matrix_world),'rgba':list(o.color)} for o in s.objects if not o.hide_render and o.type in ['FONT','MESH','CURVE'] and o.color[3]>.001],
 'labels':words[-2][1],'score_sample_next':26427462,'audio_rate':48000,
 'boundary':'Continue the approach. The next unit owns the silent approach, boatness and the suffix lesson.'}
data=emit()
audit={'frames_tested':len(samples)-1,'entry_max_object_error':max(errors.values()),'entry_camera_error':errors['camera'],'entry_grid_error':errors['grid'],'entry_poses':prefix,'step_world_length':offset.length,'step_error_max':max(err),'smallest_projected_step_px':min(steps),'crossing_frame':211,'arrival_frame':301,'largest_transfer_shift_px':max((a-b).length for a,b in zip(boat,boat[1:])),'max_camera_step':max(deltas),'last_camera_step':deltas[-2],'next_camera_step':deltas[-1],'visible_words':words}
print('AUDIT',json.dumps({k:v for k,v in audit.items() if isinstance(v,(int,float))}),flush=True)
if '--write' in sys.argv:
 (P/'exit.json').write_text(json.dumps(data,indent=1,ensure_ascii=False)+'\n')
 (P/'checks'/'geometry.json').write_text(json.dumps(audit,indent=2,ensure_ascii=False)+'\n')
if '--verify' in sys.argv:
 saved=json.loads((P/'exit.json').read_text())
 assert diff(data['camera']['next_sample']['optical_world'],saved['camera']['next_sample']['optical_world'])<.00002
 assert data['active']==saved['active'] and data['labels']==saved['labels']
