"""Test the staged argument in the live scene, independently of the encoded movie."""
import bpy, json, sys, pathlib, hashlib, math
from mathutils import Vector as V
from bpy_extras.object_utils import world_to_camera_view
P=pathlib.Path(__file__).resolve().parent
sys.path.insert(0,str(P/'kit'))
import render_preset
s=bpy.context.scene;obs=s.objects
assert s.camera and s.frame_end==3340 and s.frame_start==1 and not s.render.use_sequencer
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

assert s.get('unit_revision')=='R5' and audio['frames']==s.frame_end==cfg['frames']
assert audio['samples_per_channel']==5344000 and audio['fps']==s.render.fps==30
assert len(audio['beats'])==len(s.timeline_markers)==22
strip,=s.sequence_editor.sequences
assert strip.frame_start==1 and strip.frame_final_duration==s.frame_end
assert hashlib.sha256(strip.sound.packed_file.data).hexdigest()==audio['sha256']==sha(P.parent/'audio-work/Unit-07.wav')
assert {b['id']:b['start'] for b in audio['beats']}==cfg['cues']
assert spec('render')['markers']==[[a['id']+'  '+b['text'][:38],a['start_frame']] for a,b in zip(audio['beats'],speech['beats'],strict=True)]
assert json.loads(s['cue_clock'])==spec('revision')['design_seconds']
assert [b['id'] for b in audio['beats'][11:16]]==['B070','B076','B071','B071.1','B073']
assert [b['start_frame'] for b in audio['beats'][11:16]]==[1800,1936,2100,2225,2375]
for n in ('Hub | house map','Hub | common','Tip | Home 00','Tip | Home 02','House 00 • head','House 02 • head'):
 assert n in obs
assert not [o.name for o in obs if o.name.startswith('Bundle |')]
# Test each changed question and answer in the live graph at greater than half opacity.
vocab=[r['word'] for r in spec('homes')['rows']]
assert len(set(vocab))==12
assert vocab==[r['word'] for r in spec('entrance')['next_entrance']['homes']]
assert cfg['word_links']=={'wood':'cabin','stone':'castle','brick':'townhouse'}
axes=['ERA','SIZE'];pair=axes+['castle','palace']
third=axes+['DEFENSE','0','5','10']
scored=third+['castle  9','palace  3']
targets={
 124:['canoe','kayak'],199:['boatness'],285:['boatness','houseboat'],430:['boatness','houseness'],
 538:['houseness'],571:['cabin','houseness'],619:['cabin','cottage','mansion','houseness'],
 777:['cabin','cottage','mansion','cave','houseness'],929:vocab,990:vocab+['SIZE','large','small'],
 1150:axes+['cave','high-rise','long ago','today'],1320:pair+['same size','same century'],
 1390:pair,1499:pair,1627:third+['castle','palace'],1670:scored,1748:scored+['fortress  10'],
 1878:['MATERIAL'],1941:['cabin'],1969:['cabin','wood'],
 1997:['cabin','wood','castle'],2013:['cabin','wood','castle','stone'],
 2044:['cabin','wood','castle','stone','townhouse'],
 2064:['cabin','wood','castle','stone','townhouse','brick'],
 2074:['cabin','wood','castle','stone','townhouse','brick'],
 2093:['cabin','wood','castle','stone','townhouse','brick'],
 2140:['houseness'],2182:['houseness'],2200:['houseness'],
 2283:['wood'],2302:['wood','stone'],2325:['wood','stone','brick'],
 2465:['boatness','cutter'],2570:['patrol'],2610:['patrol','sport','transport'],2660:['brick'],
 2790:['What can we build with?','brick'],2840:['What can we build with?','wood','brick','stone'],
 2910:['What do we make?','brick'],2974:['What do we make?','house','brick','boats'],
 3131:['What do we do?','patrol','sport','transport']}
captured={}
for f,need in targets.items():
 s.frame_set(f);seen=words();captured[f]=seen
 assert all(seen.count(k)==need.count(k) for k in need),(f,seen,need)
 if 1941<=f<=2093:assert seen==sorted(need),(f,seen,need)
 if 2140<=f<=2326:assert not set(seen).intersection(['cabin','castle','townhouse'])
 if f>=2790:assert seen==sorted(need),(f,seen,need)
 if f==1390:assert (pos('Tip | Home 00')-pos('Tip | Home 02')).length<.000002
 if f==1748:assert (pos('Tip | Home 00')-pos('Tip | Home 02')).length>.03
for f in (919,1390,1748):
 s.frame_set(f)
 for i,word in enumerate(vocab):
  assert obs['Tip | Home %02d'%i]['word']==word
# Compare type within each family across shots. Scale is independent of glyph bounds.
for keys in [('echo canoe','echo kayak','echo compound','echo neighbor cabin','echo neighbor cottage','echo neighbor mansion','echo neighbor cave'),
 ('keyidea mean','keyidea neighborhood','keyidea shared again'),('word compare castle','word compare palace'),
 ('cue larger','cue smaller','cue earlier','cue later','cue same size','cue same era'),
 ('level 0','level 5','level 10'),('association score castle','association score palace','association score fortress'),
 ('association wood','association brick','association stone'),('local wood','local stone','local brick'),('step wood','step brick','step stone'),
 ('ask build with','ask we make','ask we do'),('cutter hull','brick changes family')]:
 group=[obs['Type | '+n] for n in keys]
 assert len({round(o.scale.x,3) for o in group})==1 and len({o.data.font.name for o in group})==1,keys
group=[o for o in obs if o.type=='FONT' and o.data.body in ('patrol','sport','transport') and not o.name.startswith('Type | end ')]
assert len(group)==6 and len({round(o.scale.x,3)for o in group})==1
# A different question selects nine words for an example material. Validate
# the actual tips and their means against the larger copied directions.
materials=spec('material-examples')['words']
active_ids={i for i,w in enumerate(vocab) if w in materials}
assert len(active_ids)==9 and set(vocab)-set(materials)=={'cave','cottage','high-rise'}
assert len(materials)==9
material_error=0.;mean_error=0.;center_error=0.
for f in [1927,1941,1997,2044,2074,2093]:
 s.frame_set(f)
 z=pos('Hub | house map')
 points=[pos('Tip | Home %02d'%i)-z for i in range(12)]
 center_error=max(center_error,(sum(points,V())/12).length)
 for i,m in enumerate(vocab):
  tip=obs['Tip | Home %02d'%i]
  head=obs['House %02d • head'%i]
  if i in active_ids:
   assert tip['material_example']==materials[m]['example']
   assert not head.hide_render and head.color[3]>.40
   material_error=max(material_error,(points[i]-V(materials[m]['delta'])).length)
  else:
   assert not tip['material_example'] and (head.hide_render or head.color[3]<.001)
 for key,word in cfg['word_links'].items():
  members=[i for i in active_ids if materials[vocab[i]]['example']==key]
  assert len(members)==3 and vocab.index(word) in members
  mean=sum((points[i]for i in members),V())/3
  mean_error=max(mean_error,(mean-V(cfg['illustration'][key])).length)
assert max(material_error,mean_error,center_error)<.000002,(material_error,mean_error,center_error)
# The three art examples sit beside their own names from the spoken noun.
art={7:1941,0:1997,10:2044}
for i,first_frame in art.items():
 for f in (first_frame,2074,2093,2105):
  s.frame_set(f)
  for part in ('rim','line','detail','gold'):
   drawing=obs['Associated | Home %02d | %s'%(i,part)]
   assert lit(drawing)==(f<2105),(i,part,f)
# Receding tails and the moving tangent meet the actual neck.
err=[0.,0.];active_curves=set()
boats=[obs['Boats • '+kind] for kind in ('head','shaft')]
boat_return=[]
for f in range(1790,2413):
 s.frame_set(f)
 # In the pullback the bright boat ray would otherwise point straight at cabin.
 # Check both segments on every frame until the boat comparison returns.
 alpha=[0. if ob.hide_render else ob.color[3] for ob in boats]
 if 2325<=f<=2365:
  assert lit(obs['Type | step brick']) and words().count('brick')==1,('Brick label lost in transfer',f,words())
 if f<2356:
  assert max(alpha)<.0001,('Boat ray overlaps the dwelling examples',f,alpha)
 else:
  assert max(alpha)-min(alpha)<.0001,(f,alpha)
  boat_return.append(min(alpha))
 if f>2340:continue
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
boat_entry=dict(hidden_frames=[1790,2355],
 first_visible_frame=2356+next(i for i,v in enumerate(boat_return) if v>.0001),
 full_frame=2356+next(i for i,v in enumerate(boat_return) if v>.99))
# The same red arrow joins two different neighborhoods under the same camera.
def close(group):
 vec=[(xy(k)-xy('Hub | common')).normalized()for k in group]
 return [round(math.degrees(u.angle(v)),2)for u,v in zip(vec,vec[1:])]

groups={}
for f,n,parts in [(2840,'build with',['Copy • stone','Copy • brick','Copy • wood']),
                  (2974,'we make',['Boats','Copy • brick','House mean']),
                  (3131,'we do',['Copy • patrol','Copy • sport','Copy • transport'])]:
 s.frame_set(f)
 if f==2840:locked=s.camera.matrix_world.copy()
 if f==2974:assert s.camera.matrix_world==locked
 members=[p+' • head'for p in parts]
 gap=close(members)
 assert all(lit(obs[p])for p in members) and all(9<a<49 for a in gap),(members,gap)
 arc=obs['Family bracket | '+n]
 assert lit(arc) and arc.data.bevel_factor_end>.99,(n,f)
 assert [o.name for o in obs if o.name.startswith('Family bracket | ') and lit(o)]==[arc.name]
 # The complete open arc must enclose all three angular bearings in screen space.
 center=xy('Hub | common')
 pts=arc.data.splines[0].points
 assert len(pts)==30 and not arc.data.splines[0].use_cyclic_u
 def bearing(v):return math.atan2(-v.y,v.x)
 def on_camera(v):
  c=world_to_camera_view(s,s.camera,v)
  return V([1280*c.x,720*(1-c.y)])-center
 rays=[on_camera(arc.matrix_world@p.co.xyz) for p in pts]
 a=bearing(rays[0])
 angles=[math.degrees(math.remainder(bearing(r)-a,math.tau)) for r in rays]
 offsets=[math.degrees(math.remainder(bearing(xy(k)-center)-a,math.tau)) for k in members]
 assert all(b>a for a,b in zip(angles,angles[1:])) and min(offsets)>0 and max(offsets)<angles[-1],(n,offsets,angles[-1])
 groups[n]=dict(frame=f,names=members,angular_gaps_deg=gap,arc_degrees=round(angles[-1],2),
                arc_member_degrees=[round(k,2)for k in offsets])
origin=pos('Hub | common');r=obs['Hub | common']['shared_radius']
seeds=['Seed end %02d'%i for i in range(28)]
last=None;first={};land={};moving=[]
for f in range(3179,3341):
 s.frame_set(f);now=[(pos(k)-origin).length/r for k in seeds]
 if last:
  assert min(a-b for a,b in zip(now,last))>-.000003
  if max(a-b for a,b in zip(now,last))>.00001:moving.append(f)
 for i,d in enumerate(now):
  if d>.002:first.setdefault(i,f)
  if d>.99999:land.setdefault(i,f)
 last=now
assert len(first)==len(land)==28 and max(land.values())==3340
assert max(moving)==3340 and len(moving)==max(moving)-min(moving)+1
assert words()==sorted(['age','boats','brick','house','patrol','size','speed','sport','stone','transport','wood'])
out=dict(preset={k:v for k,ok,v in checks},objects=len(obs),camera=s.camera.name,drawings=12,
         readouts=captured,curve_connection_error_px=err,groups=groups,
         launch=first,arrival=land,continuous_growth_window=[min(moving),max(moving)],
         visible_names_last=words())
out.update(material_examples=dict(visible_words=sorted(materials),peak_position_error=material_error,
 mean_error=mean_error,center_error=center_error,curve_count=len(active_curves)))
out.update(homes_sha256=sha(P/'unit7-build/spec/homes.json'),audio_sha256=audio['sha256'],frames=s.frame_end,boat_entry=boat_entry,curve_test_frames=[1790,2340],growth_test_frames=[3179,3340])
path=pathlib.Path(sys.argv[sys.argv.index('--')+1]) if '--' in sys.argv else P.parent/'checks/story.json'
path.write_text(json.dumps(out,indent=2,ensure_ascii=False)+'\n')
print('STORY',err,len(moving),min(moving),max(moving))
