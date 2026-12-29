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
def angle(a,b):return math.degrees(directions[a].angle(directions[b]))
sizes={}
for k,ks in layout['families'].items():
 if len(ks)<2:continue
 inside=max(angle(a,b) for a in ks for b in ks)
 outside=min(angle(a,b) for a in ks for b in names.difference(ks))
 assert inside<outside,(k,inside,outside)
 sizes[k]={'largest_angle_inside':inside,'closest_other_group':outside}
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
 assert cone.constraints[0].type=='DAMPED_TRACK' and cone.constraints[0].target==s.objects['Mean | '+k]
 assert sum(o['words'] for o in heads if o.parent==cone)==layout['atlas']['regions'][k]['words'],k
for a,b,w in layout['atlas']['shared']:
 t=pos('Shared word | '+w)-O
 assert (t.normalized()-(directions[a]+directions[b]).normalized()).length<.00002
 assert s.objects['Text | Between | '+w].data.body==w
# Real fitted aperture of each word population. A disjoint cap bound
# handles overlap conservatively, including the unoccupied rear side.
apertures={c['axis_target']:max(math.acos(min(1.,r[2])) for o in heads if o.parent==c for r in json.loads(o['directions'])) for c in cones}
occupied=sum(.5*(1-math.cos(x)) for x in apertures.values())
assert 0.<occupied<.18,apertures
print('FIELD09 occupied cap bound',occupied,flush=True)
atlas_gaps=[]
page_gaps=[]
trials=[o for o in s.objects if o.name.startswith('Possible | ')]
assert len(trials)==24
trial_gaps=[]
recall=[o for o in s.objects if o.name.startswith('Recall | ')]
assert len(recall)==6
recall_gaps=[]
name_clearance=[]
# Evaluate the word arrows as real mesh vertices. Merely comparing label
# boxes misses the edge of a word when one of the animated tips crosses it.
import numpy as np
head_points={}
for mesh in heads:
 vertices=np.empty(len(mesh.data.vertices)*3,dtype='f')
 mesh.data.vertices.foreach_get('co',vertices)
 head_points[mesh.name]=vertices.reshape((-1,3))
closest_tip=(1.e8,)
def word_clearance(vp,f,boxes):
 global closest_tip
 labels=[b for b in boxes if b[0][7:] in ('English','Spanish','boat','barco','Home') or
         b[0].startswith(('Text | Study | ','Text | Language | ','Text | Local | ','Text | Between | '))]
 if not labels:return
 points=[]
 for mesh in heads:
  if mesh.hide_render or mesh.color[3]<.10:continue
  transform=np.asarray(vp@mesh.matrix_world)
  points.append(head_points[mesh.name]@transform[:3,:3].T+transform[:3,3])
 if not points:return
 xyz=np.concatenate(points)
 x=640-(1280*35/36)*xyz[:,0]/xyz[:,2]
 y=360+(1280*35/36)*xyz[:,1]/xyz[:,2]
 for name,a,b,c,d in labels:
  gap=float(np.maximum(np.maximum(a-x,x-c),np.maximum(b-y,y-d)).min())
  closest_tip=min(closest_tip,(gap,f,name))

def lettering(f):
 boxes=[];overlap=[];clipped=[]
 vp=cam.matrix_world.inverted()
 for o in type_obs+wire:
  if o.hide_render or o.color[3]<(.10 if o.type=='CURVE' else .25):continue
  M=vp@o.matrix_world
  pts=[M@V(v) for v in o.bound_box]
  extent=1280*35/36
  xs=[640-extent*b.x/b.z for b in pts];ys=[360+extent*b.y/b.z for b in pts]
  box=(o.name,min(xs),min(ys),max(xs),max(ys))
  if box[1]<6 or box[2]<5 or box[3]>1274 or box[4]>715:clipped.append(box)
  boxes.append(box)
  if o.name=='Text | Language space':
   # Test the full deformed recall curves and their moving beads. The
   # text can clear all spheres and still touch a connecting stroke.
   for link in recall:
    if link.hide_render or link.color[3]<.04:continue
    evaluated=link.evaluated_get(bpy.context.evaluated_depsgraph_get())
    transform=vp@evaluated.matrix_world
    mesh=evaluated.to_mesh()
    try:
     if not mesh.vertices:continue
     points=[transform@v.co for v in mesh.vertices]
     # Conservative rule: even the highest ink on the uppermost link
     # must sit below the bottom of the title's whole projected box.
     gap=min(360+extent*p.y/p.z for p in points)-box[4]
     recall_gaps.append((gap,f,link.name))
    finally:
     evaluated.to_mesh_clear()
   for layer in heads:
    if layer.hide_render or layer.color[3]<.12:continue
    # Test projected vertices of the actual arrowheads, including the
    # far side. A projected box around a cone would fill the open space.
    M=vp@layer.matrix_world
    for vert in layer.data.vertices:
     p=M@vert.co
     if p.z>=0:continue
     x,y=640-extent*p.x/p.z,360+extent*p.y/p.z
     gap=math.hypot(max(0.,box[1]-x,x-box[3]),max(0.,box[2]-y,y-box[4]))
     if not atlas_gaps or gap<atlas_gaps[-1][0]:atlas_gaps.append((gap,f,layer.name))
 word_clearance(vp,f,boxes)
 # Check projected marker geometry even at low opacity. A pair of
 # labels can be separated and still have dots running through the type.
 for dot in trials:
  if dot.hide_render or dot.color[3]<.04:continue
  M=vp@dot.matrix_world
  pts=[M@V(v) for v in dot.bound_box]
  x=[640-extent*v.x/v.z for v in pts];y=[360+extent*v.y/v.z for v in pts]
  for name,x0,y0,x1,y1 in boxes:
   if name.startswith('Text | Study | '):
    gap=math.hypot(max(0.,x0-max(x),min(x)-x1),max(0.,y0-max(y),min(y)-y1))
    trial_gaps.append((gap,f,dot.name,name))
 # Source signs are aligned below this horizontal rule.
 rule=s.objects['Source rule']
 if not rule.hide_render and rule.color[3]>.07:
  mat=vp@rule.matrix_world
  edge=min(360+(1280*35/36)*p.y/p.z for p in (mat@V(v) for v in rule.bound_box))
  for name,x0,y0,x1,y1 in boxes:
   if name.startswith('Text | Study | '):page_gaps.append((edge-y1,f,name))
 for a,b in combinations(boxes,2):
  if a[0].startswith('Yacht | ') and b[0].startswith('Yacht | '):continue
  if min(a[3],b[3])-max(a[1],b[1])>1 and min(a[4],b[4])-max(a[2],b[2])>1:
   overlap.append([a[0],b[0]])
 # A brief crossfade below ordinary reading contrast can still put
 # two words in the same place. Include the faint edges of both fades.
 names=[]
 for o in type_obs:
  if o.hide_render or o.color[3]<.045 or not o.name.startswith(('Text | Language |','Text | Local |','Text | Between |')):continue
  M=vp@o.matrix_world
  v=[M@V(corner) for corner in o.bound_box]
  x,y=zip(*((640-1280*35/36*p.x/p.z,360+1280*35/36*p.y/p.z) for p in v))
  names.append((o.name,min(x),min(y),max(x),max(y)))
 for (k,a,b,c,d),(w,A,B,C,D) in combinations(names,2):
  gap=math.hypot(max(0,a-C,A-c),max(0,b-D,B-d))
  name_clearance.append((gap,f,k,w))
  if gap<12:overlap.append([k,w])
 if overlap or clipped:checks.append({'frame':f,'overlap':overlap,'outside':clipped})
sys.path.insert(0,str(P/'filmwork/kit'))
from clock09 import curve,points
knots=json.loads(s['staging_clock'])
assert knots==[list(row) for row in points()]
output=curve(knots)
def seek(f):
 t=output(f)
 s.frame_set(math.floor(t),subframe=t-math.floor(t))
def frame_number(f):return round(output(f))
# Audit every delivered frame as well as exact animation landmarks.
visible_separation=1e6
leader_gap=1e6
lowest_signal=1.
carrier_error=0.
def alpha(ob):
 return 0. if ob.hide_render else ob.color[3]
pin=s.objects['Boat • idea pin']
tip=s.objects['Boat • continuous tip']
def follows(ob,target):
 while ob is not None:
  if ob==target:return True
  ob=ob.parent
 return False
assert pin.parent==tip and all(follows(o,tip) for o in wire)
prev=None
screen_step=0
story=['English','Spanish','French','German']
source_ranges={key:(frame_number(ftime(t)),frame_number(ftime(39.43))) for key,t in proof['sources']}
source_counts=dict.fromkeys(source_ranges,0)
full_local=dict.fromkeys(layout['local_words'],0)
source_words=set(source_counts)
source_full=0
first_ride=[]
seat_depth=[]
for fi in range(1,s.frame_end+1):
 s.frame_set(fi)
 lettering(fi)
 if frame_number(146)<=fi<=frame_number(217):
  first_ride.append(project(pos('Boat • continuous tip')))
 shaft=world('English • mean · shaft')
 head=world('English • mean · head')
 axis=head.to_3x3()@V((0,0,1))
 joint=shaft@V((0,0,1))-head.translation
 overlap=joint.dot(axis)/axis.length_squared
 seat_depth.append(overlap)
 assert .065<overlap<.095 and joint.cross(axis.normalized()).length<.00008,(fi,'English arrow joint',overlap)
 assert (head.translation+axis-pos('Arithmetic mean of 13')).length<.00008,(fi,'English tip drift')
 pose0=cam.matrix_world.copy()
 if prev is not None:
  distance=(pose0.translation-prev.translation).length
  screen_step=max(screen_step,distance)
  assert distance<1.5 and pose0.to_quaternion().rotation_difference(prev.to_quaternion()).angle<.02,(fi,distance)
 prev=pose0
 assert diffvec(pos('Boat • continuous tip')-pos('Boat • continuous base'),offset)<.00004
 if output(695)<=fi<=output(936):
  for lang in full_local:
   word=s.objects['Text | Local | '+lang]
   assert word.data.body==layout['language'][lang][1]
   full_local[lang]+=int(alpha(word)>.95)
 if fi<=output(490):
  assert sum(o.type=='FONT' and o.data.body=='English' and not o.hide_render and o.color[3]>.05 for o in type_obs)<=1,fi
 if min(v[0] for v in source_ranges.values())<=fi<=frame_number(ftime(39.43)):
  for name,(on,off) in source_ranges.items():
   if on<=fi<=off:
    header=s.objects['Source • '+name]
    assert header.data.body==name and alpha(header)>.95,(fi,'missing source',name)
    source_counts[name]+=1
  if source_words.issubset(shown()):source_full+=1
  assert set(proof['pairs'][0]['lines']).issubset(shown()),(fi,'source lost its translation')
 if output(1023)<=fi<=output(1712):
  for pair in proof['pairs'][1:]:
   if fi<=output(ftime(pair['start']-.4)):
    language=pair['languages'][1]
    assert alpha(s.objects['Text | Study | '+language])<.60,(fi,'premature highlight',language)
  distance=min((project(point(a))-project(point(b))).length for a,b in combinations(story,2))
  visible_separation=min(visible_separation,distance)
  assert distance>54,(fi,distance)
 # Check the object actually carrying the drawing and pin at every
 # delivered frame, including the paper reveal and the English return.
 if fi>=output(127):
  hull=min(alpha(o) for o in wire)
  signal=max(hull,alpha(pin))
  lowest_signal=min(lowest_signal,signal)
  assert signal>.15,(fi,'lost yacht and pin',signal)
  if output(1805)<=fi<=output(2159):assert hull>.90,(fi,'boat lost under paper')
 actual=tip.matrix_world.translation.copy()
 expected=None
 if output(146)<=fi<=output(305):expected=pos('Transfer • tip')
 elif output(391)<=fi<=output(1665):expected=point('Spanish')+offset
 elif output(1797)<=fi<=output(2018):expected=pos('Calculate • result')
 elif output(2021)<=fi<=output(2198):expected=pos('Reapply • result')
 elif output(2221)<=fi<=output(2408):expected=point('French')+offset
 elif fi>=output(2599):expected=point('English')+offset
 if expected is not None:
  distance=diffvec(actual,expected)
  carrier_error=max(carrier_error,distance)
  assert distance<.00004,(fi,'detached boat',distance)
 if output(calc['isolate']-8)<=fi<=output(calc['add']+10):
  leader=s.objects['Meaning leader']
  text=s.objects['Text | Remainder']
  if not leader.hide_render and leader.color[3]>.10:
   # Both the English mean and retained subtraction leg pass above the
   # leader and the text. Check the projected strokes and live font box.
   pts=[project(leader.matrix_world@v.co.to_3d()) for v in leader.data.splines[0].points]
   pts.extend(project(text.matrix_world@V(v)) for v in text.bound_box)
   for a,b in [(O,E),(O+offset,E+offset)]:
    u=project(a);d=project(b)-u
    margin=min((d.x*(v.y-u.y)-d.y*(v.x-u.x))/d.length for v in pts)
    leader_gap=min(leader_gap,margin)
    assert margin>3.,(fi,'meaning pointer touches English',margin)
 if frame_number(ftime(62.33))<=fi<=frame_number(calc['hold_until']):
  assert alpha(s.objects['Calculator • identity'])>.95,(fi,'late calculator title')
 if frame_number(calc['subtract'])<=fi<=frame_number(calc['resolve']):
  assert all(alpha(s.objects['Entry | '+k])>.94 for k in ('boat','English','Spanish')),(fi,'missing input key')
 if output(calc['add'])<=fi<=output(calc['resolve']):
  # The completed subtraction stays on screen until addition lands.
  leg=s.objects['Remove English · shaft']
  assert not leg.hide_render and leg.color[3]>.20,(fi,'missing subtraction')
  assert diffvec(world('Remove English · head')@V((0,0,1)),O+offset)<.00004
 if output(calc['sentence'])<=fi<=output(calc['hold_until']):
  assert {'Text calculator','barco','El barco navega.'}<=shown(),(fi,'answer obscured')
  assert s.objects['Display 1'].color[3]>.95,(fi,'faint translation')
assert source_full>=24,(source_counts,source_full)
travel_times=[frame_number(ftime(r['start']+.92))-frame_number(ftime(r['start'])) for r in proof['pairs']]
assert min(travel_times)>=13,('unreadable pair motion',travel_times)
backtrack=sum(max(0.,b.x-a.x) for a,b in zip(first_ride,first_ride[1:]))
print('RIDE09 reverse drift px',backtrack,'seat range',min(seat_depth),max(seat_depth),flush=True)
assert len(first_ride)>30 and backtrack<1.,('yacht backtrack',backtrack)
assert page_gaps and min(page_gaps)[0]>12., ('source page covers language', min(page_gaps,default=None))
print('PAGE09 minimum label clearance',min(page_gaps),flush=True)
print('TRIAL09 minimum dot clearance',min(trial_gaps,default=None),flush=True)
assert trial_gaps and min(trial_gaps)[0]>12.,('trial dots touch type',min(trial_gaps,default=None))
print('RECALL09 minimum heading clearance',min(recall_gaps,default=None),flush=True)
assert recall_gaps and min(recall_gaps)[0]>9.,('recall meets title',min(recall_gaps,default=None))
print('ATLAS09 nearest title clearance',min(atlas_gaps),flush=True)
assert min(atlas_gaps)[0]>2.,min(atlas_gaps)
print('WORDS09 frames at full contrast',full_local,flush=True)
if s['read_type']=='measured':
 assert min(full_local.values())>=24,full_local
print('SOURCE09',source_counts,'frames together',source_full,'pair travel',travel_times,flush=True)
for f in range(1,2702):
 seek(f)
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
 if 661<=f<=942:
  assert {'English','Spanish'}<=shown(),(f,shown())
 if 896<=f<=932:assert 'Language space' in shown(),f
 if 1023<=f<=1705:
  assert set(story)<=shown(),(f,shown())
 if 1236<=f<=1705:
  for row in proof['pairs']:
   u,v=row['languages']
   if f>=ftime(row['lock']):
    paired.append(diffvec(point(u)-point(v),base[u]-base[v]))
    if v in ('French','German'):
     head=world('Bearing | '+v+' · head')@V((0,0,1))
     assert diffvec(head,point(v))<.0001,(f,'bearing detached',v,diffvec(head,point(v)))
  shift.append((f,diffvec(point('English'),E)))
 if 1797<=f<=2020:
  a=pos('Calculate • base');b=pos('Calculate • result')
  deviation.append(diffvec(b-a,offset))
  if f<=calc['subtract']:assert (a-E).length<.00003
  elif f<calc['isolate']:assert (a-O).cross((E-O).normalized()).length<.00003
  elif f<=calc['add']:assert (a-O).length<.00003,(f,(a-O).length)
  elif f<calc['resolve']:assert (a-O).cross((S-O).normalized()).length<.00003
  else:assert (b-S-offset).length<.00003
  if f<calc['resolve']:assert not {'barco','El barco navega.'}&shown(),(f,shown())
  if calc['subtract']+3<f<calc['isolate'] or calc['add']+3<f<calc['resolve']:
   term='Remove English' if f<calc['isolate'] else 'Add Spanish'
   src=E+offset if term=='Remove English' else O+offset
   assert (pos(term+' · shaft')-src).length<.00003
   assert ((world(term+' · head')@V((0,0,1)))-b).length<.00004,f
  if calc['resolve']+20<=f<=2015:
   assert {'boat','English','Spanish','barco','El barco navega.','Text calculator'}<=shown(),(f,shown())
   assert ((world('Result • barco · head')@V((0,0,1)))-b).length<.00004,f
 if 2110<=f<=2220:
  paper.append(diffvec(pos('Reapply • result')-pos('Return to the model'),offset))
  if f>=2188:assert diffvec(pos('Reapply • result'),point('French')+offset)<.00003
 if f in (661,783,855,900,1091,1432,1630,1850,1928,2007,2208,2420):
  measurements[frame_number(f)]=dict(labels=sorted(shown()),hub=list(project(O)),language_tips={k:list(project(point(k))) for k in sorted(names)})
 if f in [1,211,301,490,862,1218,1713,1958,2520,2650,2698,2699,2700,2701]:
  words.append([frame_number(f),sorted(set(o.data.body for o in s.objects if o.type=='FONT' and not o.hide_render and o.color[3]>.30))])
 if f>=2698:last.append(pose(f))
 if f in [1,2,3]:prefix.append(pose(f))
if s['read_type']=='measured':
 assert frame_number(calc['hold_until'])-frame_number(calc['sentence'])>=42
print('FAINT NAME minimum separation',min(name_clearance),flush=True)
print('WORD HEAD minimum separation',closest_tip,flush=True)
assert 4.<closest_tip[0]<1.e5,('Word tip crossed type',closest_tip)
print('LETTERING exceptions' ,len(checks),flush=True)
if '--write' in sys.argv:(P/'checks'/'lettering.json').write_text(json.dumps({'tested':s.frame_end,'exceptions':checks},indent=2)+'\n')
assert not checks,checks[:5]
assert max(err)<.00002
assert min(deltas[-30:])>.00001 and len(last)==4
assert max(deviation+paired+paper)<.00005
max_free=max(d for f,d in shift if 1300<=f<=1450)
min_free=max(d for f,d in shift if 1681<=f<=1705)
assert max_free>2.7 and min_free<.18,(max_free,min_free)
assert leader_gap<1e6
with Path(bpy.data.filepath).open('rb') as blend:
 scene_sha=hashlib.file_digest(blend,'sha256').hexdigest()
check={'scene_sha256':scene_sha,'minimum_yacht_or_pin_alpha':lowest_signal,'carrier_position_error':carrier_error,
 'word_head_clearance':closest_tip,'word_count':sum(o['words'] for o in heads),'word_cap_fraction_bound':occupied,'minimum_fading_name_separation_px':min(name_clearance)[0],'title_clearance':min(atlas_gaps)[0],'meaning_clearance_px':leader_gap,'trial_clearance_px':min(trial_gaps)[0],'recall_clearance_px':min(recall_gaps)[0],'language_names':sorted(names),'depth_span':max(depths)-min(depths),'angular_separation':sizes,'preserved_relative_directions_error':max(paired),'one_pair_travel':max_free,'settled_travel':min_free,'calculator_error':max(deviation),'second_transfer_error':max(paper),'calculator_frames':{k:frame_number(v) for k,v in calc.items()},'min_tip_distance_px':visible_separation,'max_rendered_camera_step':screen_step,'sampled_views':measurements}
if '--write' in sys.argv:(P/'checks'/'visual-story.json').write_text(json.dumps(check,indent=2)+'\n')
print('STORY',json.dumps({k:v for k,v in check.items() if k!='sampled_views'}),flush=True)
s.frame_set(s.frame_end)
assert len([o for o in s.objects if o.name.startswith('Concept | ') and not o.hide_render])==26
def emit():
 rays={}
 for k,r in e['active'].items():
  ray={'tip':list(pos('Tip | '+k))}
  for part in ('shaft','head'):
   ob=s.objects['Concept | '+k+' · '+part]
   ray[part]={'world':rows(ob.matrix_world),'rgba':list(ob.color),'mesh':ob.data.name}
  rays[k]=ray
 return {'schema':'direction.language-exit.v1','state':'R5 candidate • '+s['read_type'],'from_beat':'B086.6','to_beat':'B087','frames':s.frame_end,'fps':30,
 'camera':{'last_three':last[:3],'next_sample':last[-1],'sensor_width':36,'sensor_height':24,'sensor_fit':'HORIZONTAL','next_velocity':list(V(last[-1]['position'])-V(last[-2]['position']))},
 'world_origin':list(O),'english_mean':list(E),'boat_step_world':list(offset),'active':rays,
 'languages':{k:list(pos('Mean | '+k)) for k in layout['language']},
 'visible':[{'name':o.name,'world':rows(o.matrix_world),'rgba':list(o.color)} for o in s.objects if not o.hide_render and o.type in ['FONT','MESH','CURVE'] and o.color[3]>.001],
 'labels':words[-2][1],'score_sample_next':22107462+s.frame_end*1600,'audio_rate':48000,
 'boundary':'Continue the approach. The next unit owns the silent approach, boatness and the suffix lesson.'}
data=emit()
audit={'frames_tested':s.frame_end,'entry_max_object_error':max(errors.values()),'entry_camera_error':errors['camera'],'entry_grid_error':errors['grid'],'entry_poses':prefix,'step_world_length':offset.length,'step_error_max':max(err),'smallest_projected_step_px':min(steps),'crossing_frame':frame_number(211),'arrival_frame':frame_number(301),'largest_transfer_shift_px':max((a-b).length for a,b in zip(boat,boat[1:])),'max_camera_step':max(deltas),'last_camera_step':deltas[-2],'next_camera_step':deltas[-1],'visible_words':words}
print('AUDIT',json.dumps({k:v for k,v in audit.items() if isinstance(v,(int,float))}),flush=True)
if '--write' in sys.argv:
 (P/'exit.json').write_text(json.dumps(data,indent=1,ensure_ascii=False)+'\n')
 (P/'checks'/'geometry.json').write_text(json.dumps(audit,indent=2,ensure_ascii=False)+'\n')
if '--verify' in sys.argv:
 assert not checks,checks[:2]
 assert json.loads((P/'checks/visual-story.json').read_text())['scene_sha256']==scene_sha,'Re-export the current scene'
 saved=json.loads((P/'exit.json').read_text())
 assert diff(data['camera']['next_sample']['optical_world'],saved['camera']['next_sample']['optical_world'])<.00002
 assert data['active']==saved['active'] and data['labels']==saved['labels']
