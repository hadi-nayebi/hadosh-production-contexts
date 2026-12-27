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
s.frame_set(355)
assert words()==['stone cottage','timber cabin']
dims=[round((xy('Bundle | Home 00')-xy('Bundle | Home 02')).length,3)]
for f in [600,710]:
 s.frame_set(f)
 assert all(k in words()for k in ('wood','stone','brick'))
 dims.append(round((xy('Bundle | Home 00')-xy('Bundle | Home 02')).length,3))
assert dims[2]>dims[1]*8,dims
right={}
for f in [710,813]:
 s.frame_set(f);o=xy('Hub | house map')
 for g,ids in cfg['materials'].items():
  items=[xy('Bundle | Home %02d'%j) for j in ids]
  spread=sum((v-sum(items,V((0,0)))/4).length for v in items)/4
  right.setdefault(g,[]).append(round(spread,3))
  if f==813:
   assert len(ids)==4 and min((x-o).length for x in items)>85,(g,items)
   assert all(30<v.x<1250 and 30<v.y<690 for v in items)
   assert spread<right[g][0]*.52,(g,right)
for f in [850,863,878,904,934,967,993]:
 s.frame_set(f)
 for j in range(12):
  name='Home %02d'%j
  curve=obs[name+' | approach']
  assert lit(curve) or (not curve.hide_render and curve.color[3]>.2)
  a,b=curve.data.splines[0].bezier_points
  assert (a.co-pos('House spread | tail')).length<2e-5
  assert (b.co-pos('Neck | House %02d • head'%j)).length<2e-5,(f,j)
thesis=['brick','patrol','sport','stone','transport','wood']
positions=None;steady=0
for f in range(1598,1711):
 s.frame_set(f);assert words()==thesis,(f,words())
 current=[xy(o.name)for o in obs if o.name.endswith('• head') and 'concept_id'in o and lit(o)]
 if positions:
  delta=max((x-y).length for x,y in zip(current,positions,strict=True))
  assert delta<.02,(f,delta)
  steady+=1
 positions=current
family=['from nature','how we describe them','things people do','things people make']
for f in range(2305,2341):
 s.frame_set(f)
 assert words()==family,(f,words())
 if 2314<=f<=2333:assert len([o for o in obs if o.name.startswith('Family bracket | ') and lit(o)])==4, (f,[(o.name,o.color[3]) for o in obs if o.name.startswith('Family bracket | ')])
s.frame_set(2402)
assert len(words())==6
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
         pair_distance_px=dims,material_mean_radius_px=right,bends_checked=[850,863,878,904,934,967,993],
         six_names=thesis,six_name_window=[1598,1710],stable_intervals=steady,
         four_families=family,four_family_window=[2305,2340],brackets_before_fade=[2314,2333],
         launch=first,arrival=land,continuous_growth_window=[min(moving),max(moving)],
         visible_names_last=words())
(P.parent/'checks'/'story.json').write_text(json.dumps(out,indent=2)+'\n')
print('STORY',dims,right,steady,len(moving),min(moving),max(moving))
