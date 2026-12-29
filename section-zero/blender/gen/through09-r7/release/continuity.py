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
assert len(bpy.data.scenes)==1 and s.frame_end==json.loads((spec/'timing.json').read_text())['frames'] and s.render.fps==30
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
S=pos('Mean | Spanish').copy()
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
assert s.sequence_editor.sequences[0].frame_duration==s.frame_end
assert len([o for o in s.objects if o.get('concept_id')])==13
# Walk every live pose. This covers keyframes, interpolated frames, and
# the score-only discovery. The render clock starts at frame one.
samples=[];err=[];deltas=[];last=[];steps=[];boat=[];words=[];prefix=[]
def pose(f):
 p=cam.matrix_world.copy()
 return {'frame':frame_number(f),'optical_world':rows(p),'position':list(p.translation),'lens':cam.data.lens,'boat_pixel':list(project(E+offset))}
proof=json.loads((spec/'examples.json').read_text())
def ftime(t):return 1+round(t*30)
calc={k:ftime(v) for k,v in proof['calculation'].items()}
names=set(layout['language'])
shift=[];excursion=[];paper=[];paired=[];deviation=[];measurements={}
def point(k):return pos('Mean | '+k)
R=Matrix(e['camera']['optical_world']).to_quaternion().to_matrix()
base={k:point(k).copy() for k in names}
directions={k:(b-O).normalized() for k,b in base.items()}
depths=[(R.transposed()@(point(k)-O)).z for k in names]
assert min(depths)<-10 and max(depths)>20
type_obs=[o for o in s.objects if o.type=='FONT' and not o.name.startswith('Shade')]
def shown():
 return {o.data.body for o in type_obs if not o.hide_render and o.color[3]>.51}
def diffvec(a,b):
 return (a-b).length
checks=[]
from itertools import combinations
# A wire yacht and its own word share an anchor. Test projected ink against
# lettering through both fades as well as during the stable holds.
wire=[o for o in s.objects if o.type=='CURVE' and o.name.startswith('Yacht | ')]
assert len(wire)==4,len(wire)
assert not any(o.name.startswith('Concept atlas | ') for o in s.objects)
cones=[o for o in s.objects if o.name.startswith('Cone | ')]
assert {o['axis_target'] for o in cones}==names
heads=[o for o in s.objects if o.name.startswith('Words | ') and o.name.endswith(' | head')]
for cone in cones:
 k=cone['axis_target']
 assert ((cone.matrix_world.to_3x3()@V((0,0,1))).normalized()-directions[k]).length<.0001,k
 assert sum(o['words'] for o in heads if o.parent==cone)==layout['atlas']['regions'][k]['words'],k
for a,b,w in layout['atlas']['shared']:
 t=pos('Shared word | '+w)-O
 assert (t.normalized()-(directions[a]+directions[b]).normalized()).length<.00002
 assert s.objects['Text | Between | '+w].data.body==w
sys.path.insert(0,str(P/'filmwork/kit'))
from clock09 import curve,points
knots=json.loads(s['staging_clock'])
assert knots==[list(row) for row in points()]
output=curve(knots)

orbit=json.loads((spec/'orbit.json').read_text())
assert len(names)==len(set(l[2] for l in layout['language'].values()))==27
assert len(heads)==27*4 and len(orbit['pairs'])==9
old=json.loads((P/'checks/R5-exit.json').read_text())
def active(o):return o.visible_camera and not o.hide_render and o.color[3]>.23
retired=json.loads(s['R6 clean endpoints'])
assert len(retired)==2 and all(not s.objects[k].visible_camera for k in retired)
def apex(n):return world(n+' · head')@V((0,0,1))
def align(pair,prefix):
 return [apex(prefix+' | '+k) for k in pair]
links=[o for o in s.objects if o.type=='CURVE' and o.name.startswith('Link ') and len(o.data.splines)==1 and o.data.splines[0].type=='BEZIER']
assert len(links)>25
samples={};readable={};pin_gap=[];margins=[];revol=[];deltas=[];spin=[];peak=0
examples=[]
for j,(a,b,k,x,l,y) in enumerate(orbit['pairs'],1):
 n=f'Example {j} • {k} / {l}'
 arc=s.objects[n]
 assert arc.type=='CURVE'
 examples.append((a,b,k,x,l,y,n,arc));samples[n]=[];readable[n]=0
def frame_number(f):return f
prev=None;prior=None
assert len(links)==58
reading=[o for o in type_obs if o.get('role') in ('phrase','name')]
assert len(reading)==36
bgmax=0.;curve_clearance=[];line_clearance=[];dominant=[];pins=[];centres=[]
fail=[]
from mathutils.geometry import interpolate_bezier
def edgegap(curve,rectangle):
 x1,y1,x2,y2,_=rectangle
 return min(max(x1-p.x,p.x-x2,y1-p.y,p.y-y2) for p in curve)

for f in range(1,s.frame_end+2):
 s.frame_set(f)
 t=(f-1)/30
 M=cam.matrix_world.copy()
 if prev is not None:
  deltas.append(((M.translation-prev.translation).length,f))
  spin.append((math.degrees((M.to_3x3().transposed()@prev.to_3x3()).to_quaternion().angle),f))
 prev=M
 if f>=2392:last.append(pose(f))
 if f<=4:prefix.append(pose(f))
 shift=pos('Boat • continuous tip')-pos('Boat • continuous base')
 err.append((shift-offset).length)
 if 24.7<=t<=50.7:
  v=R.transposed()@(M.translation-O)
  a=math.degrees(math.atan2(v.x,v.z))
  if revol:a=revol[-1]+(a-revol[-1]+180)%360-180
  revol.append(a)
 if 25<=t<=51:
  visible_links=[link for link in links if not link.hide_render and link.visible_camera and link.color[3]>.02]
  peak=max(peak,len(visible_links))
  for link in visible_links:
   bgmax=max(bgmax,link.color[3])
   assert link.color[3]<.24 and link.data.bevel_depth<.05
 current=sorted(shown())
 if current!=prior or f>=2394:words.append([f,current]);prior=current
 vp=cam.calc_matrix_camera(bpy.context.evaluated_depsgraph_get(),x=1280,y=720)@M.inverted()
 def px(p):
  u=vp@p.to_4d()
  return V((640*(1+u.x/u.w),360*(1-u.y/u.w)))
 boxes=[]
 for o in type_obs+wire:
  if not active(o):continue
  m=o.matrix_world
  xs,ys=zip(*(px(m@V(v)) for v in o.bound_box))
  box=(min(xs),min(ys),max(xs),max(ys),o.name)
  margins.append((min(box[0],box[1],1280-box[2],720-box[3]),f,o.name))
  for x1,y1,x2,y2,name in boxes:
   if o.name.startswith('Yacht | ') and name.startswith('Yacht | '):continue
   if min(x2,box[2])-max(x1,box[0])>1 and min(y2,box[3])-max(y1,box[1])>1:checks.append((f,name,o.name))
  boxes.append(box)
 start=ftime(orbit['pairs'][0][0]);stop=ftime(orbit['pairs'][-1][1])
 visible=[o for o in reading if not o.hide_render and o.visible_camera and o.color[3]>.01]
 strands=[ex for ex in examples if active(ex[-1])]
 if not start<=f<stop:
  assert not visible and not strands,f
 else:
  assert len(strands)==1 and len(visible)==4 and len({ob['pair'] for ob in visible})==1,(f,[p.name for p in visible])
  aa,bb,kk,xx,ll,yy,nn,ob=strands[0]
  assert ftime(aa)<=f<ftime(bb) and ob['pair']==visible[0]['pair'] and ob.data.bevel_depth>.14
  assert {q.data.body for q in visible}=={kk,xx,ll,yy} and {kk,xx,ll,yy}.issubset(current)
  assert all(q.color[3]>.98 for q in visible) and ob.color[3]>.98
  pts=ob.data.splines[0].bezier_points
  assert len(pts)==4
  m=ob.matrix_world
  left,right=map(lambda v:px(m@v.co),pts[1:3])
  assert abs(left.y-right.y)<.08 and right.x>left.x+100
  runs=[]
  for i in (0,2):
   u,v=pts[i],pts[i+1]
   runs.extend(px(m@p) for p in interpolate_bezier(u.co,u.handle_right,v.handle_left,v.co,124))
  for tag in visible:
   bx=next(b for b in boxes if b[-1]==tag.name)
   assert left.x<bx[0]<bx[2]<right.x
   margin=left.y-bx[3] if tag['row']==0 else bx[1]-left.y
   line_clearance.append((margin,f,tag.name))
   close=edgegap(runs,bx)
   curve_clearance.append((close,f,tag.name))
   if close<5:fail.append((f,tag.name,close))
  dominant.append([f,ob['pair']])
  for index,tip in zip((0,-1),align([kk,ll],nn)):
   pins.append(((px(m@pts[index].co)-px(tip)).length,f,nn))
  centres.append((f,nn,(left.x+right.x)/2,left.y))
 for a,b,k,x,l,y,n,o in examples:
  if not a+.31<=t<=b-.32:continue
  pair=align([k,l],n)
  gap=(pair[0]-pair[1]).length
  screen=(px(pair[0])-px(pair[1])).length
  samples[n].append((f,gap,screen))
  readable[n]+=int({k,x,l,y}.issubset(current))
  for p,q in zip(pair,list(o.data.splines[0].bezier_points)[::3]):
   pin_gap.append(((px(p)-px(o.matrix_world@q.co)).length,f,n))
 if f%500==0:print('POSE',f,max(spin),min(margins),checks[:1],flush=True)
s.frame_set(s.frame_end)
def emit():
 rays={}
 for k,r in e['active'].items():
  ray={'tip':list(pos('Tip | '+k))}
  for part in ('shaft','head'):
   ob=s.objects['Concept | '+k+' · '+part]
   ray[part]={'world':rows(ob.matrix_world),'rgba':list(ob.color),'mesh':ob.data.name}
  rays[k]=ray
 return {'schema':'direction.language-exit.v1','state':'R7 • '+s['read_type'],'from_beat':'B086.6','to_beat':'B087','frames':s.frame_end,'fps':30,
 'camera':{'last_three':last[:3],'next_sample':last[-1],'sensor_width':36,'sensor_height':24,'sensor_fit':'HORIZONTAL','next_velocity':list(V(last[-1]['position'])-V(last[-2]['position']))},
 'world_origin':list(O),'english_mean':list(E),'boat_step_world':list(offset),'active':rays,
 'languages':{k:list(pos('Mean | '+k)) for k in layout['language']},
 'visible':[{'name':o.name,'world':rows(o.matrix_world),'rgba':list(o.color)} for o in s.objects if o.visible_camera and not o.hide_render and o.type in ['FONT','MESH','CURVE'] and o.color[3]>.001],
 'labels':words[-2][1],'score_sample_next':22107462+s.frame_end*1600,'audio_rate':48000,
 'boundary':'Continue the approach. The next unit owns the silent approach, boatness and the suffix lesson.'}
data=emit()

enderr=[diff(a['optical_world'],b['optical_world']) for a,b in zip(last,old['camera']['last_three']+[old['camera']['next_sample']])]
tips_err=max((V(a['tip'])-V(old['active'][k]['tip'])).length for k,a in data['active'].items())
metrics={k:{'before':rows[0],'minimum':min(rows,key=lambda v:v[1]),'after':rows[-1],'readable_frames':readable[k],'remaining_fraction':rows[-1][1]/rows[0][1]} for k,rows in samples.items()}
with Path(bpy.data.filepath).open('rb') as blend:scene_sha=hashlib.file_digest(blend,'sha256').hexdigest()
check=dict(scene_sha256=scene_sha,frames=s.frame_end,entry_max_object_error=max(errors.values()),entry_camera_error=errors['camera'],exit_camera_max_error=max(enderr),exit_tip_max_error=tips_err,carrier_step_error=max(err),max_camera_step=max(deltas),max_rotation_degrees=max(spin),orbit_degrees=revol[-1]-revol[0],orbit_time_seconds=[24.7,50.7],word_vectors=sum(o['words'] for o in heads),languages=len(names),links=len(links),max_simultaneous_links=peak,pairs=metrics,max_pair_gap_px=max(pin_gap),label_minimum_margin_px=min(margins),lettering_overlaps=checks[:20],exit_labels=data['labels'],visible=len(data['visible']))
assert len(dominant)==stop-start
counts=[sum(row[1]==i for row in dominant) for i in range(1,10)]
assert min(counts)>=60
check.update(featured_frames=len(dominant),continuous_range=[start,stop-1],frame_counts=counts,maximum_support_alpha=bgmax,minimum_rule_clearance=min(line_clearance),minimum_shoulder_clearance=min(curve_clearance),full_attachment_maximum=max(pins),frames_with_close_ink=fail[:10],max_reading_step=max((math.hypot(c[2]-d[2],c[3]-d[3]),c[0]) for c,d in zip(centres,centres[1:]) if c[1]==d[1]))
print('CHECK',json.dumps(check,ensure_ascii=False),flush=True)
if '--write' in sys.argv:(P/'checks'/'diagnostic.json').write_text(json.dumps(check,ensure_ascii=False,indent=2))
assert not fail and min(line_clearance)[0]>6 and max(pins)[0]<.25,(fail[:5],min(line_clearance),max(pins))
assert max(enderr)<.00003 and tips_err<.00003 and max(err)<.00004
assert max(spin)[0]<1.8 and abs(check['orbit_degrees'])>347
assert data['labels']==['boat'] and len(data['active'])==13
assert all(v['after'][2] < v['before'][2] and v['remaining_fraction']<.65 and v['readable_frames']>34 for v in metrics.values())
assert max(pin_gap)[0]<.25 and min(margins)[0]>4 and not checks
if '--write' in sys.argv:
 (P/'exit.json').write_text(json.dumps(data,indent=1,ensure_ascii=False)+'\n')
 (P/'checks/visual-story.json').write_text(json.dumps(check,indent=2,ensure_ascii=False)+'\n')
 (P/'checks/geometry.json').write_text(json.dumps({'entrance':prefix,'exit':last,'words':words,'camera_azimuth':revol},indent=1,ensure_ascii=False)+'\n')
if '--verify' in sys.argv:
 saved=json.loads((P/'exit.json').read_text())
 assert json.loads((P/'checks/visual-story.json').read_text())['scene_sha256']==scene_sha
 assert diff(data['camera']['next_sample']['optical_world'],saved['camera']['next_sample']['optical_world'])<.00002
 assert data['active']==saved['active'] and data['labels']==saved['labels']
