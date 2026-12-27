"""Test the staged argument in the live scene, independently of the encoded movie."""
import bpy, json, sys, pathlib, hashlib, math
from mathutils import Vector as V
from bpy_extras.object_utils import world_to_camera_view
P=pathlib.Path(__file__).resolve().parent
sys.path.insert(0,str(P/'kit'))
import render_preset
s=bpy.context.scene;obs=s.objects
assert s.camera and s.frame_end==2560 and s.frame_start==1 and not s.render.use_sequencer
checks=render_preset.check(s)
assert all(ok for key,ok,value in checks),checks
assert len([o for o in obs if o.type=='CAMERA'])==1
def pos(n):return obs[n].matrix_world.translation.copy()
def xy(n):
 v=world_to_camera_view(s,s.camera,pos(n));return V([1280*v.x,720*(1-v.y)])
def lit(o):return not o.hide_render and o.color[3]>.5
def words():return sorted(o.data.body for o in obs if o.type=='FONT' and lit(o))
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def spec(f):return json.loads((P/'unit7-build/spec'/(f+'.json')).read_text())
pins=spec('pins');cfg=spec('map')
for k,v in {**pins['filmwork'],**{k:pins['rig'][k]for k in ['fleet.py','sources/fleet06.blend','hubgrid.py']}}.items():assert sha(P/k)==v,k
assert not any(o.name.startswith(('Home pin ','Home tie '))for o in obs)
assert all(l.filepath.startswith('//') and not l.is_missing for l in bpy.data.libraries)
# House labels at their spoken cues. The two readings describe one real position.
audio=json.loads((P.parent/'audio-work/cues07.json').read_text())
speech=json.loads((P.parent/'audio-work/speech.json').read_text())
assert {b['id']:b['start_frame'] for b in audio['beats']}=={b.name:b.frame for b in s.timeline_markers}
assert list(cfg['cues'])==[b['id']for b in speech['beats']]
assert [b['text'] for b in speech['beats']]==(P.parent/'audio-work/Unit-07.txt').read_text().strip().split('\n\n')
for n in ('Local average','Tip | Home 00','Tip | Home 02','House 00 • head','House 02 • head'):
 assert n in obs
assert not [o.name for o in obs if o.name.startswith('Bundle |')]
# Frame-level cue tests. Check the words actually above half opacity.
targets={390:['75 years','48 m²','FLOOR AREA','AGE'],649:['timber cabin','stone cottage','FLOOR AREA','AGE'],
 849:['ESTIMATED MATERIAL COST  ($/m²)','wood','brick','stone','AGE','FLOOR AREA'],
 1030:['$240','$680','wood','brick','stone','AGE','FLOOR AREA'],
 1285:['house','boats'],1346:['wood','stone','$680/m²','$680/m²'],
 1448:['wood','brick','stone'],1605:['boatness','houseboat'],1657:['house','houseboat'],
 1711:['cutter'],1795:['patrol'],1877:['patrol','sport','transport'],2000:['size','age','speed'],
 2137:['building materials','wood','stone','brick'],2255:['things we make','house','boats','brick'],
 2370:['things we do','patrol','sport','transport']}
captured={}
for f,need in targets.items():
 s.frame_set(f);seen=words();captured[f]=seen
 assert all(seen.count(k)==need.count(k)for k in need),(f,seen,need)
 if f==1346:assert 'boats' not in seen and 'house' not in seen
# The same font and em size are used for related labels, including descenders.
for prefix in [('key wood','key brick','key stone'),('Material in 0','Material in 2'),('reading 0','reading 1'),('step wood','step brick','step stone'),('houseboat hull','cutter hull')]:
 group=[obs['Type | '+n] for n in prefix]
 assert len({round(o.scale.x,3) for o in group})==1 and len({o.data.font.name for o in group})==1
assert len({round(o.scale.x,3)for o in obs if o.type=='FONT'and o.data.body in ('patrol','sport','transport','size','age','speed') and not o.name.startswith('Type | end ')})==1
# Receding tails and the moving tangent meet the actual neck.
err=[0.,0.]
for f in range(1110,1431):
 s.frame_set(f)
 for j in range(12):
  name='Home %02d'%j
  curve=obs[name+' | approach']
  if curve.hide_render or curve.color[3]<.15: continue
  a,b=curve.data.splines[0].bezier_points
  u,v=pos('House spread | tail'),pos('Neck | House %02d • head'%j)
  for k,(xyz,w)in enumerate(((a.co,u),(b.co,v))):
   p,q=[world_to_camera_view(s,s.camera,z)for z in (xyz,w)]
   if min(p.z,q.z)>0:
    err[k]=max(err[k], math.hypot(1280*(p.x-q.x),720*(p.y-q.y)))
assert max(err)<1.1,err
# The same red arrow joins two different neighborhoods under the same camera.
def close(group):
 vec=[(xy(k)-xy('Hub | common')).normalized()for k in group]
 return [round(math.degrees(u.angle(v)),2)for u,v in zip(vec,vec[1:])]
groups={}
for f,n,parts in [(2137,'building materials',['Copy • stone','Copy • brick','Copy • wood']),
                  (2255,'things we make',['Boats','Copy • brick','House mean']),
                  (2370,'things we do',['Copy • patrol','Copy • sport','Copy • transport'])]:
 s.frame_set(f)
 if f==2137:locked=s.camera.matrix_world.copy()
 if f==2255:assert s.camera.matrix_world==locked
 members=[p+' • head'for p in parts]
 gap=close(members)
 assert all(lit(obs[p])for p in members) and all(9<a<49 for a in gap),(members,gap)
 assert lit(obs['Family bracket | '+n]),(n,f)
 groups[n]=dict(frame=f,names=members,angular_gaps_deg=gap)
origin=pos('Hub | common');r=obs['Hub | common']['shared_radius']
seeds=['Seed end %02d'%i for i in range(28)]
last=None;first={};land={};moving=[]
for f in range(2420,2561):
 s.frame_set(f);now=[(pos(k)-origin).length/r for k in seeds]
 if last:
  assert min(a-b for a,b in zip(now,last))>-.000003
  if max(a-b for a,b in zip(now,last))>.00001:moving.append(f)
 for i,d in enumerate(now):
  if d>.002:first.setdefault(i,f)
  if d>.99999:land.setdefault(i,f)
 last=now
assert len(first)==len(land)==28 and max(land.values())==2560
assert max(moving)==2560 and len(moving)==max(moving)-min(moving)+1
assert len(words())==11
out=dict(preset={k:v for k,ok,v in checks},objects=len(obs),camera=s.camera.name,drawings=12,
         readouts=captured,curve_connection_error_px=err,groups=groups,
         launch=first,arrival=land,continuous_growth_window=[min(moving),max(moving)],
         visible_names_last=words())
(P.parent/'checks'/'story.json').write_text(json.dumps(out,indent=2,ensure_ascii=False)+'\n')
print('STORY',err,len(moving),min(moving),max(moving))
