"""Check evaluated geometry and the timing contract. Does not execute the scene builder."""
from pathlib import Path
import bpy, json, sys, itertools, math, hashlib, statistics
from mathutils import Vector as V, Matrix
P=Path(__file__).resolve().parent
S=P/'unit10-build/spec'
scene=s=bpy.context.scene
cam=s.camera
def rd(f):return json.loads((S/(f+'.json')).read_text())
def fr(t):return round(t*30)+1
route=rd('route')
E=rd('exit09')
lines=rd('lines')
timing=rd('timing')
def digest(f):
 with f.open('rb') as h:return hashlib.file_digest(h,'sha256').hexdigest()
assert scene.frame_start==1 and scene.frame_end==4635 and scene.render.fps==30
assert cam.data.type=='PERSP' and cam.data.lens==35 and cam.data.sensor_width==36 and cam.data.shift_x==cam.data.shift_y==0
assert not any(m.camera for m in scene.timeline_markers)
assert [o for o in s.objects if o.type=='CAMERA']==[cam]
assert len(bpy.data.libraries)==3 and all(x.filepath.startswith('//') and not x.is_missing for x in bpy.data.libraries)
assert all(f.packed_file or f.filepath.startswith('//') or f.filepath=='<builtin>' for f in bpy.data.fonts)
assert sorted((m.frame,m.name)for m in s.timeline_markers)==[(fr(t),k) for t,k,w in lines]
assert [q['id'] for q in timing['cues']]==[k for t,k,w in lines]
assert [q['text'] or '' for q in timing['cues']]==[w for t,k,w in lines]
assert all(a<=q['start']<q['end']<=b for (a,k,w),q,b in zip(lines,timing['cues'],[x[0]for x in lines[1:]]+[154.5]))
assert timing['samples']==s.frame_end*1600
if '--require-audio' in sys.argv:
 strip=s.sequence_editor.sequences[0]
 assert strip.sound.packed_file and strip.frame_duration==s.frame_end and strip.frame_start==1
 soundtrack=digest(P/'audio/Unit-10.wav')
 assert hashlib.sha256(strip.sound.packed_file.data).hexdigest()==soundtrack
 if (P/'audio/mix10.json').exists():assert soundtrack==json.loads((P/'audio/mix10.json').read_text())['mix_sha256']
assert E['score_sample_next']==route['score_start']
def xy(pt):
 v=cc@pt
 return V((640-1280*35/36*v.x/v.z,360+1280*35/36*v.y/v.z))
def pos(name):return s.objects[name].matrix_world.translation
def tip(name):
 o=s.objects[name+' · head'];return o.matrix_world@V((0,0,1))
def need(o):return not o.hide_render and o.color[3]>=.2
def coords(o):return [a for r in o.matrix_world for a in r]+list(o.color)
def diff(a,b):
 return max(abs(x-y)for x,y in zip(a,b))
s.frame_set(1)
entry=rd('expected')
y={o.name:coords(o) for o in s.objects if not o.hide_render and o.type in ('CAMERA','MESH','CURVE','FONT')}
assert set(entry)==set(y),(set(entry)-set(y),set(y)-set(entry))
assert len(entry)==42 and cam.name in entry
err=max(diff(entry[k],y[k]) for k in entry)
assert err<.00002
assert len([o for o in s.objects if o.get('concept_id')])==13
assert diff(coords(cam)[:16],sum(E['camera']['next_sample']['optical_world'],[]))<.00002
def unit(v):return v.normalized()
world=s.objects['Boat • One bearing'].matrix_world.copy();inv=world.inverted()
z=V((0,0,1));up=V((0,1,0));origin=world.translation
family=[a for a in route['stations']]
assert [n for n,zv,t,k in family]==['boat','invention','idea','noun']
assert route['discovery']=='common origin'
for n,zv,t,k in family:
 a=s.objects['Junction | '+n]
 b=s.objects['Occurrence | '+('boats' if n=='boat' else n)]
 assert abs((inv@a.matrix_world.translation).z-zv)<.00002
 assert abs((inv@b.matrix_world.translation).z-zv)<.00002
 assert len([o for o in s.objects if o.name.startswith(n+' | ') and o.name.endswith(' arm')])==k
assert (pos('Occurrence | boat')-pos('Tip | boat')).length<.00002
assert (pos('Occurrence | origin')-origin).length<.00002
out=s.objects['Outside • shared origin']
ends=[o for o in s.objects if o.get('tip_id')]
assert len(ends)==len({o['tip_id']for o in ends})==50
tags=[o for o in s.objects if (o.name.startswith('Text | ') and o.type=='FONT') or o.name.startswith('Token | ')]
cross={k:[] for k,_,_,_ in family};labels={};margins={};maxdev=0.;last=None;lastz=None
exit=[];vel=[];opendepth=[];delta=[];tips=[];nums=[]
for f in range(1,4636):
 s.frame_set(f);cc=cam.matrix_world.inverted()
 if last is not None:
  vel.append((cam.matrix_world.translation-last.translation).length)
  delta.append(last.to_quaternion().rotation_difference(cam.matrix_world.to_quaternion()).angle)
 last=cam.matrix_world.copy()
 if f<=1050:
  opendepth.append(-(cc@pos('Tip | boat')).z)
 if f in [612,723,836]:
  a=pos('Calculation | boat');b=pos('Calculation | boatness')
  assert abs(unit(b-a).dot(unit(a-origin)))<1e-4
  assert (tip('Calculation | added ness')-b).length<.00002
  assert (tip('Calculation | boatness')-b).length<.00002
  assert (tip('Calculation | boat')-a).length<.00002
 if fr(35)<=f<=fr(97):
  point=inv@pos('Ness | carrier')
  head=inv@tip('Step | boat')
  assert need(s.objects['Step | boat · head'])
  maxdev=max(maxdev,(point-z*point.z).length,(head-point-.178*up).length)
  camera=inv@cam.matrix_world
  if f<fr(87.6):
   assert lastz is None or lastz>camera.translation.z,(f,lastz,camera.translation.z)
   assert (camera.to_3x3()@z-z).length<.00004
   for k,u,_,_ in family:
    if lastz is not None and lastz>=u>camera.translation.z:cross[k].append(f)
  lastz=camera.translation.z
  if f==fr(85):assert sum(o.name.startswith('Suffix | ') and o.name.endswith('head') and need(o) for o in s.objects)==4
  if f>=fr(87.6):assert point.length<.00002,(f,point)
  if f==fr(90.6):assert sum(o.name.startswith('Echo step | ') and o.name.endswith('head') and need(o) for o in s.objects)==4
 if f in [fr(t) for t in (134,134.6,135.4,138.6,147.1,154.4)]:
  assert all(need(o)for o in ends)
  uv=[xy(o.matrix_world@z) for o in ends]
  sep=min((a-b).length for a,b in itertools.combinations(uv,2));m=min(min(u,v,1280-u,720-v)for u,v in uv)
  assert sep>12 and m>10,(f,sep,m)
  tips.append((f,sep,m))
 if f<=fr(97):assert not need(s.objects['Boat • through every local frame'])
 if f>=fr(153.2):assert need(s.objects['Word • one arrow · head'])
 boxes=[]
 for o in tags:
  if not need(o):continue
  pts=[xy(o.matrix_world@V(t))for t in o.bound_box]
  x,y=zip(*pts)
  a,b,c,d=min(x),min(y),max(x),max(y)
  margin=min(a,b,1280-c,720-d)
  if margin<15:margins.setdefault(o.name,[]).append((f,round(margin,1)))
  boxes.append((o.name,a,b,c,d))
 for one,two in itertools.combinations(boxes,2):
  n,a,b,c,d=one;m,e,h,k,j=two
  if 'Token | boat' in(n,m) and 'Text | First part' in (n,m):continue
  if 'Token | ness' in(n,m) and 'Text | Second part' in (n,m):continue
  w=min(c,k)-max(a,e);ht=min(d,j)-max(b,h)
  if w>0 and ht>0:labels.setdefault(n+' / '+m,[]).append((f,round(w,2),round(ht,2)))
 if f>=4633:exit.append({'frame':f,'optical_world':[list(row)for row in cam.matrix_world]})
 if f%500==0:print('Evaluated',f,flush=True)
print('Plane passages',cross,'max deviation',maxdev,'tips',tips,flush=True)
print('Overlaps',[(k,len(x),x[0],x[-1])for k,x in labels.items()],'Margins',[(k,len(x),x[0],x[-1])for k,x in margins.items()],flush=True)
assert all(len(q)==1 for q in cross.values())
assert all(abs(fr(t)-cross[k][0])<=2 for k,_,t,_ in family)
assert maxdev<.00002
assert all(a>b for a,b in zip(opendepth,opendepth[1:]))
res={'frame_count':4635,'entry_object_count':len(entry),'entry_max_error':err,'plane_passages':cross,'maximum_axis_or_suffix_error':maxdev,'tip_checks_frame_separation_margin':tips,'max_position_step':max(vel),'max_rotation_step_deg':math.degrees(max(delta)),'worst_frames':[i+2 for i in sorted(range(len(vel)),key=lambda i:vel[i],reverse=True)[:4]],'label_overlaps':labels,'label_margin_alerts':margins}
if '--export' in sys.argv:
 (P.parent/'checks'/'geometry.json').write_text(json.dumps(res,indent=1)+'\n')
assert not labels and not margins
print('PASS',json.dumps(res))
