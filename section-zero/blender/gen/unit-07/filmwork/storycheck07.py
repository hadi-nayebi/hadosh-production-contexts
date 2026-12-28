"""Test the staged argument in the live scene, independently of the encoded movie."""
import bpy, json, sys, pathlib, hashlib, math
from mathutils import Vector as V
from bpy_extras.object_utils import world_to_camera_view
P=pathlib.Path(__file__).resolve().parent
sys.path.insert(0,str(P/'kit'))
sys.path.insert(0,str(P))
from persistent07 import identified, material_data
import render_preset
s=bpy.context.scene;obs=s.objects
assert s.camera and s.frame_end==3160 and s.frame_start==1 and not s.render.use_sequencer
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
# Verify the packed mix, text and each marker against the same 48 kHz clock.
audio=json.loads((P.parent/'audio-work/cues07.json').read_text())
speech=json.loads((P.parent/'audio-work/speech.json').read_text())
assert {b['id']:b['start_frame'] for b in audio['beats']}=={b.name:b.frame for b in s.timeline_markers}
assert list(cfg['cues'])==[b['id']for b in speech['beats']]
assert [b['text'] for b in speech['beats']]==(P.parent/'audio-work/Unit-07.txt').read_text().strip().split('\n\n')

assert s.get('unit_revision')=='R8-candidate' and audio['frames']==s.frame_end==cfg['frames']
if s['purpose_pickup']:
 assert speech['beats'][15]['text'].endswith('Patrol. Other boats point toward sport and transport.')
 assert speech['beats'][16]['text'].lower().startswith('size, age')
else:
 assert audio['sha256']=='e530997f73c19a2e9d98f25cf850f1855b8078eb7d014371d92d0f38e54ba32e'
assert audio['samples_per_channel']==5056000 and audio['fps']==s.render.fps==30
assert len(audio['beats'])==len(s.timeline_markers)==24
strip,=s.sequence_editor.sequences
assert strip.frame_start==1 and strip.frame_final_duration==s.frame_end
assert hashlib.sha256(strip.sound.packed_file.data).hexdigest()==audio['sha256']==sha(P.parent/'audio-work/Unit-07.wav')
assert {b['id']:b['start'] for b in audio['beats']}==cfg['cues']
assert spec('render')['markers']==[[a['id']+'  '+b['text'][:38],a['start_frame']] for a,b in zip(audio['beats'],speech['beats'],strict=True)]
assert json.loads(s['cue_clock'])==spec('revision')['design_seconds']
assert [b['id'] for b in audio['beats'][10:15]]==['B070','B076','B071','B071.1','B073']
assert [b['start_frame'] for b in audio['beats'][10:15]]==[1320,1456,1620,1745,1895]
for n in ('Hub | house map','Hub | common','Tip | Home 00','Tip | Home 02','House 00 • head','House 02 • head'):
 assert n in obs
assert not [o.name for o in obs if o.name.startswith('Bundle |')]
# Test each changed question and answer in the live graph at greater than half opacity.
vocab=[r['word'] for r in spec('homes')['rows']]
assert len(set(vocab))==12
assert vocab==[r['word'] for r in spec('entrance')['next_entrance']['homes']]
assert cfg['word_links']=={'wood':'cabin','stone':'castle','brick':'townhouse'}
axes=['ERA','SIZE']
third=axes+['WOOD','0','5','10']
scored=third+vocab+[str(r['wood'])for r in spec('homes')['rows']]+['cabin  9','high-rise  1']
material_names=[obs['Type | local '+k].data.body for k in ('wood','stone','brick')]
assert [k.lower()for k in material_names]==['wood','stone','brick']
assert not any(t in o.name.lower() for t in ('recall ','word ray | ','defense') for o in obs)
assert all(o.data.body.upper() not in ('DEFENSE','PRICE','FLOOR AREA') for o in obs if o.type=='FONT')
# Test the original local view first. These frames share the camera of the
# entrance. Neighborhood accents are local changes of visibility and emphasis.
targets={
 1:[],150:['cabin','cottage','mansion'],320:['cave'],495:vocab+['SIZE','large','small'],
 745:axes+['cave','high-rise','long ago','today'],
 1137:third,1281:scored,
 1469:material_names+vocab,1498:material_names+vocab,
 1517:material_names+vocab,1564:material_names+vocab,
 1584:material_names+vocab,
 1660:['houseness'],1702:['houseness'],1720:['houseness'],
 1803:['wood'],1822:['wood','stone'],1845:['wood','stone','brick'],
 1985:['boatness','cutter'],2090:['patrol'],2130:['patrol','sport','transport'],
 2241:['patrol','sport','transport','size','age','speed'],2389:['water','glass'],2426:[],
 2588:['FROM NATURE','stone','wood','water'],
 2700:['THINGS WE MAKE','boats','house','brick','glass'],
 2850:['HOW WE DESCRIBE','size','age','speed'],
 2929:['THINGS WE DO','transport','sport','patrol']}
# Check all frames through the material transfer and cutter recall. Avoid
# mistaking an excluded layer or a compositor cutoff for a visible grid.
guide=obs[s['common_guide']]
layer=s.view_layers[0].layer_collection.children['Origin grid']
assert s.use_nodes and s.view_layers[1].use and s['grid_done']>=2264
excluded=layer.exclude
try:
 layer.exclude=False
 for f in range(1810,2265):
  s.frame_set(f)
  assert guide.parent==obs['Hub | common'] and not guide.hide_render
  assert guide['grid_reveal']>.99 and guide['grid_alpha']>.50,(f,'missing reference')
  assert (xy(guide.name)-xy('Hub | common')).length<.05
  if 2130<=f<=2241:
   for name in ('patrol','sport','transport'):
    assert lit(obs['Type | intro '+name]),(f,name,'lost purpose')
finally:
 layer.exclude=excluded
# The guide has no sport or transport words here. For the pickup, check
# the first frame of the actual word and the tint peak on its moving tip.
purpose_frames={}
if s['purpose_pickup']:
 for cue in audio['beats'][15]['words'][-8:]:
  name=cue['word'].lower().strip('.,')
  if name not in ('patrol','sport','transport'):continue
  label=obs['Type | intro '+name]
  head=obs['Copy • '+name+' • head']
  frames=[cue['frame'],round((cue['start']+.08)*30)+1]
  for f in frames:
   s.frame_set(f)
   assert lit(label) and label.color[3]>.90 and lit(head),(f,name,'purpose cue hidden')
   assert label.data.body==name
   assert all(0<q<1 for p in label.bound_box for q in
              world_to_camera_view(s,s.camera,label.matrix_world@V(p))[:2]),(f,name,'outside picture')
  assert max(abs(a-b)for a,b in zip(label.color[:3],(1,.91,.71)))<.045,(name,'missing word accent')
  purpose_frames[name]=frames
 assert list(purpose_frames)==['patrol','sport','transport']
captured={}
for f,need in targets.items():
 s.frame_set(f);seen=words();captured[f]=seen
 if 1137<=f<=1584:
  # Side scores can repeat the axis ticks. Two dwellings also have a
  # second, near-tip name while the narrator compares the wood group.
  assert all(seen.count(k)>=need.count(k) for k in need),(f,seen,need)
  if f>=1469:
   assert all(k in ('cabin','hut') for k in set(seen)-set(need)),(f,seen,need)
   assert all(lit(obs['Type | word '+word]) for word in vocab)
 else:
  assert all(seen.count(k)==need.count(k) for k in need),(f,seen,need)
 if f in (1,2241,2389,2426):assert seen==sorted(need),(f,seen,need)
 if 1660<=f<=1846:assert not set(seen).intersection(['cabin','castle','townhouse'])
 if f<1620:assert not set(seen).intersection(['canoe','kayak','boatness','houseness','houseboat'])
 if f==495:assert (pos('Tip | Home 00')-pos('Tip | Home 02')).length<.000002
 if f==1281:assert (pos('Tip | Home 00')-pos('Tip | Home 02')).length>.001
for f in (1,495,1281):
 s.frame_set(f)
 for i,word in enumerate(vocab):
  assert obs['Tip | Home %02d'%i]['word']==word
# Compare type within each family across shots. Scale is independent of glyph bounds.
for keys in [('word cabin','word cottage','word mansion','word cave'),
 ('cue larger','cue smaller','cue earlier','cue later'),
 ('level 0','level 5','level 10'),tuple('score '+word for word in vocab),
 ('reading cabin','reading high-rise'),
 ('local wood','local stone','local brick'),
 ('step wood','step brick','step stone')]:
 group=[obs['Type | '+n] for n in keys]
 assert len({round(o.scale.x,3) for o in group})==1 and len({o.data.font.name for o in group})==1,keys
# Use only the incoming twelve sets of meshes and painting strokes. Group
# membership and centers must be recoverable from all twelve numerical rows.
house_rays,drawings=identified()
numeric=material_data()
materials=spec('material-examples')['words']
active_ids=set(range(12))
assert len(materials)==len(vocab)==12 and set(vocab)==set(materials)
material_error=0.;mean_error=0.;center_error=0.
for f in [1455,1461,1517,1564,1594,1613,1620]:
 s.frame_set(f)
 z=pos('Hub | house map')
 points=[r.sample(.145)[1]-z for r in house_rays]
 center_error=max(center_error,(sum(points,V())/12).length)
 for i,m in enumerate(vocab):
  assert all(not o.hide_render and o.color[3]>.095 for o in drawings[i]),(f,m,'missing paint')
  tip=obs['Tip | Home %02d'%i]
  assert tip['word']==m and (points[i]-(pos(tip.name)-z)).length<.000002
  material_error=max(material_error,(points[i]-numeric['world'][i]).length)
 for key,word in cfg['word_links'].items():
  members=numeric['groups'][key]
  assert len(members)==4 and vocab.index(word) in members
  mean=sum((points[i]for i in members),V())/len(members)
  mean_error=max(mean_error,(mean-V(cfg['illustration'][key])).length)
assert max(material_error,mean_error,center_error)<.000002,(material_error,mean_error,center_error)
# Receding tails and the moving tangent meet the actual neck.
err=[0.,0.];active_curves=set()
boats=[obs['Boats • '+kind] for kind in ('head','shaft')]
boat_return=[]
for f in range(1310,1933):
 s.frame_set(f)
 # In the pullback the bright boat ray would otherwise point straight at cabin.
 # Check both segments on every frame until the boat comparison returns.
 alpha=[0. if ob.hide_render else ob.color[3] for ob in boats]
 if 1845<=f<=1885:
  assert lit(obs['Type | step brick']) and words().count('brick')==1,('Brick label lost in transfer',f,words())
 if f<1876:
  assert max(alpha)<.0001,('Boat ray overlaps the dwelling examples',f,alpha)
 else:
  assert max(alpha)-min(alpha)<.0001,(f,alpha)
  boat_return.append(min(alpha))
 if f>1860:continue
 for j in range(12):
  name='Home %02d'%j
  curve=obs[name+' | approach']
  if curve.hide_render or curve.color[3]<.15: continue
  active_curves.add(j)
  a,b=curve.data.splines[0].bezier_points
  u,v=pos('House spread | tail'),pos('Neck | House %02d • head'%j)
  for k,(xyz,w)in enumerate(((a.co,u),(b.co,v))):
   p,q=[world_to_camera_view(s,s.camera,z)for z in (xyz,w)]
   if min(p.z,q.z)>0:
    err[k]=max(err[k], math.hypot(1280*(p.x-q.x),720*(p.y-q.y)))
assert active_curves==active_ids and max(err)<1.1,(active_curves,err)
assert all(a<=b+.0001 for a,b in zip(boat_return,boat_return[1:]))
assert boat_return[-1]>.99 and 'boatness' in words() and 'cutter' not in words()
boat_entry=dict(hidden_frames=[1310,1875],
 first_visible_frame=1876+next(i for i,v in enumerate(boat_return) if v>.0001),
 full_frame=1876+next(i for i,v in enumerate(boat_return) if v>.99))
# Check the thirteen concepts in their four families from the real arrow
# tips, labels and brackets. A visual group must cover all of its members
# without including any member from another group, even at the angle wrap.
families={'nature':['wood','water','stone'],'make':['boat','house','brick','glass'],
          'describe':['size','age','speed'],'do':['patrol','sport','transport']}
keys=[k for items in families.values() for k in items]
assert len(set(keys))==len(keys)==13 and set(s['current_concepts'].split(','))==set(keys)
main={o['concept_id']:o for o in obs if 'concept_id' in o and o.type=='EMPTY'}
assert len(main)==13
def base(k):
 if k=='boat':return 'Boats'
 if k=='house':return 'House mean'
 if k in ('size','age','speed','water','glass'):return 'Concept • '+k
 return 'Copy • '+k
def gap(x,y):return abs(math.remainder(x-y,math.tau))
def angle(v):return math.atan2(-v.y,v.x)
def glyph(name):return obs['Type | '+name]
def group_label(k):return glyph('group '+k)
def family_label(k):return glyph('family '+k)
def project(v):
 c=world_to_camera_view(s,s.camera,v)
 return V([1280*c.x,720*(1-c.y)])
def letter_center(o):
 points=[project(o.matrix_world@V(p)) for p in o.bound_box]
 return sum(points,V((0,0)))/len(points)
from purposecheck07 import inspect_purpose
inspect_purpose(s)
def display(k):return 'boats' if k=='boat' else k
assert len({round(family_label(k).scale.x,3) for k in keys})==1
assert len({family_label(k).data.font.name for k in keys})==1
assert len({group_label(k).data.font.name for k in families})==1
for k in keys:
 assert family_label(k).data.body==display(k),k
assert len({group_label(k).data.body for k in families})==4
groups={}; joint=[];word_gaps=[];head_offset=[];shaft_spread=[]
early_group={};camera_error=0.;arcs_together=[]
sys.path.insert(0,str(P))
from balance07 import Ray
rays13={k:Ray(base(k)) for k in keys}
origin=pos('Hub | common');r=obs['Hub | common']['shared_radius']
radial_error=0.
# Finish at 99.80 s. The camera starts easing out of the family view afterward.
for f in range(2426,2996):
 s.frame_set(f)
 for k in families:
  if lit(group_label(k)):early_group.setdefault(k,f)
 for k,ray in rays13.items():
  a,b=ray.sample(.5)
  assert (a-origin).length<.000002 and (b-main[k].matrix_world.translation).length<.000002,(f,k)
  radial_error=max(radial_error,abs((b-a).length-r))
 assert radial_error<.004,(f,radial_error)
 if not all(lit(family_label(k)) for k in keys):continue
 if not all(lit(group_label(k)) for k in families):continue
 center=xy('Hub | common')
 if not joint:locked=s.camera.matrix_world.copy()
 joint.append(f)
 camera_error=max(camera_error,max(abs(a-b) for v,w in zip(locked,s.camera.matrix_world) for a,b in zip(v,w)))
 joint_labels={k:letter_center(family_label(k)) for k in keys}
 screen={k:xy(base(k)+' • head') for k in keys}
 angles={k:angle(screen[k]-center) for k in keys}
 for k in keys:
  a,b=obs[base(k)+' • head'],obs[base(k)+' • shaft']
  assert lit(a) and lit(b),(k,f,a.color[3],b.color[3])
  assert (a.matrix_world.translation-main[k].matrix_world.translation).length<.000002
  assert (screen[k]-center).length>80
  assert (joint_labels[k]-center).length>80
  nearest=min(screen,key=lambda name:(joint_labels[k]-screen[name]).length)
  assert k==nearest,(f,k,nearest,'ambiguous label')
  head_offset.append((joint_labels[k]-screen[k]).length)
  word_gaps.append(math.degrees(gap(angle(joint_labels[k]-center),angles[k])))
  for j in keys:
   if k==j:continue
   shaft_spread.append(math.degrees(gap(angles[k],angles[j])))
 if not all(lit(obs['Family bracket | '+k]) and obs['Family bracket | '+k].data.bevel_factor_end>.99 for k in families):continue
 arcs_together.append(f)
 for name,members in families.items():
  arc=obs['Family bracket | '+name]
  pts=arc.data.splines[0].points
  assert len(pts)==30 and not arc.data.splines[0].use_cyclic_u
  rays=[project(arc.matrix_world@p.co.xyz)-center for p in pts]
  zero=angle(rays[0])
  offsets={k:math.degrees(math.remainder(v-zero,math.tau)) for k,v in angles.items()}
  turn=[math.degrees(math.remainder(angle(v)-zero,math.tau)) for v in rays]
  assert all(b>a for a,b in zip(turn,turn[1:])),(f,name,turn)
  assert {k for k,x in offsets.items() if 0<x<turn[-1]}==set(members),(f,name,offsets,turn[-1])
  groups[name]=dict(frame=f,names=members,heading=group_label(name).data.body,
      arc_degrees=round(turn[-1],2),arc_member_degrees=[round(offsets[k],2)for k in members])
assert set(range(2923,2996)).issubset(joint) and joint==list(range(joint[0],joint[-1]+1)),joint
assert len(arcs_together)>=42 and arcs_together==list(range(arcs_together[0],arcs_together[-1]+1)),arcs_together
assert list(early_group)==list(families),early_group
assert max(head_offset)<180 and max(word_gaps)<22 and min(shaft_spread)>3,(max(head_offset),max(word_gaps),min(shaft_spread))
assert camera_error<.0001,camera_error
s.frame_set(joint[len(joint)//2])
captured[s.frame_current]=words()
assert sorted(captured[s.frame_current])==sorted([display(k)for k in keys]+[group_label(k).data.body for k in families])
origin=pos('Hub | common');r=obs['Hub | common']['shared_radius']
seeds=['Seed end %02d'%i for i in range(28)]
last=None;first={};land={};moving=[]
for f in range(2999,3161):
 s.frame_set(f);now=[(pos(k)-origin).length/r for k in seeds]
 if last:
  assert min(a-b for a,b in zip(now,last))>-.000003
  if max(a-b for a,b in zip(now,last))>.00001:moving.append(f)
 for i,d in enumerate(now):
  if d>.002:first.setdefault(i,f)
  if d>.99999:land.setdefault(i,f)
 last=now
assert len(first)==len(land)==28 and max(land.values())==3160
assert max(moving)==3160 and len(moving)==max(moving)-min(moving)+1
assert words()==sorted(['age','boats','brick','house','patrol','size','speed','sport','stone','transport','wood'])
out=dict(purpose_frames=purpose_frames,preset={k:v for k,ok,v in checks},objects=len(obs),camera=s.camera.name,drawings=12,
         readouts=captured,curve_connection_error_px=err,groups=groups,
         launch=first,arrival=land,continuous_growth_window=[min(moving),max(moving)],
         visible_names_last=words(),all_families_together=[joint[0],joint[-1]],heading_first_frame=early_group,
         label_tip_max_offset_px=max(head_offset),label_tip_max_angle_deg=max(word_gaps),min_tip_angle_deg=min(shaft_spread),
         max_group_camera_change=camera_error,max_concept_radius_error=radial_error,
         all_arcs_together=[arcs_together[0],arcs_together[-1]])
out.update(material_examples=dict(visible_words=sorted(materials),incoming_drawing_parts=sum(map(len,drawings)),peak_position_error=material_error,
 mean_error=mean_error,center_error=center_error,curve_count=len(active_curves)))
out.update(homes_sha256=sha(P/'unit7-build/spec/homes.json'),audio_sha256=audio['sha256'],frames=s.frame_end,boat_entry=boat_entry,curve_test_frames=[1310,1860],growth_test_frames=[2999,3160])
path=pathlib.Path(sys.argv[sys.argv.index('--')+1]) if '--' in sys.argv else P.parent/'checks/story.json'
path.write_text(json.dumps(out,indent=2,ensure_ascii=False)+'\n')
print('STORY',err,len(moving),min(moving),max(moving))
