"""Generate the R5 working scene from the immutable, linked R4 scene."""
import bpy,sys,os,json,math,runpy
from pathlib import Path
root=Path(__file__).resolve().parent
sys.path.insert(0,str(root));sys.dont_write_bytecode=True
import gen5 as g
from gen5 import scene as s, by
from mathutils import Matrix, Vector as V
arg=sys.argv[sys.argv.index('--')+1:]
s.frame_set(1)
def stage(label):
 import resource
 print(label,resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,flush=True)
stage('Load')
initial=set(o.name for o in s.objects)
def disable(o):
 for k in ('hide_render','hide_viewport'):
  g.clear(o,k);setattr(o,k,True)
def gateway():
 names=json.loads((root/'opening-objects.json').read_text())
 for n in initial:
  o=by[n]
  if o.type not in ('CAMERA','EMPTY') and not n in names:disable(o)
def preview():
 import prologue
 gateway();g.collection('R5 • The first calculation')
 prologue.apply()
 s.frame_end=1081
def bake(folder):
 sys.argv=['blender','--',str(folder)]
 runpy.run_path(str(root/'fast/bake.py'),run_name='__main__')
if arg[0]=='opening':
 preview();bake(arg[1])
def interior():
 import course
 gateway()
 for n in json.loads((root/'opening-objects.json').read_text()):disable(by[n])
 road=by['Boat • One bearing']
 s.frame_set(1);o=road.matrix_world.copy()
 course.build(road,o.translation,o.to_3x3())
 s.frame_end=4351;s.frame_set(1)
if arg[0]=='inside':
 interior();bake(arg[1])

from gen5 import series,vec,fc,frame,alpha,fade
import numpy as np,hashlib
def old_visible(o,windows):
 c=fc(o,'hide_render')
 def val(f):return round(c.evaluate(f)) if c else int(o.hide_render)
 fkeys=[(p.co.x,int(round(p.co.y))) for p in c.keyframe_points] if c else []
 pts=[(-20,1)]
 for a,b in windows:
  pts.append((a,val(frame(a))))
  pts.extend(((f-1)/30,v) for f,v in fkeys if frame(a)<f<=frame(b))
  pts.append((b+1/30,1))
 for k in ('hide_render','hide_viewport'):series(o,k,pts,mode='CONSTANT')
def bridge():
 import prologue
 atlas=by['ATLAS • English']
 for path in ('location','scale','rotation_quaternion'):
  for i in range(len(getattr(atlas,path))):
   c=fc(atlas,path,i);v=c.evaluate(frame(36))
   series(atlas,path,[(36,v),(54,v)],i,keep=True)
 shell=by['English • fixed shell'];prologue.set_weight(shell,[(36,.36),(42,.39),(45,.33),(47.4,.14),(50.2,0)])
 for o in [shell,by['Map of English | lines'],by['Map of English | wash']]:
  for k in ['hide_render','hide_viewport']:
   series(o,k,[(36,0),(50.2,1),(54,1)],mode='CONSTANT',keep=True)
  if o!=shell:
   tree=o.active_material.node_tree
   c=next(c for c in tree.animation_data.action.fcurves if 'exposure' in c.data_path)
   series(tree,c.data_path,[(36,.075),(43,.071),(46,.034),(48.8,0),(54,0)],mode='BEZIER',keep=True)
 for obj in by['Prologue • boat family'].children:
  if obj.type=='EMPTY' or obj.name.startswith(('Prologue • trace','Prologue • return')):continue
  main='canoe' in obj.name
  if obj.name.endswith('grid'):
   series(obj,'["grid_alpha"]',[(36,.43),(40,.58),(45.4,.49),(48.2,0)],mode='BEZIER',keep=True)
  else:
   c=fc(obj,'color',3)
   v=c.evaluate(frame(36))
   series(obj,'color',[(36,v),(37.8,1 if main else min(v*1.42,1)),(39.72,.99 if main else v*1.3),(41.05,.97 if main else 0 if ('longship' in obj.name or 'speedboat' in obj.name) else v*.95),(44,.85 if main else 0 if any(tag in obj.name for tag in ('longship','speedboat','houseboat','yacht','kayak')) else v*.38),(45.9,.31 if main else 0),(47.3,0)],3,mode='BEZIER',keep=True)
  for k in ['hide_render','hide_viewport']:
   series(obj,k,[(36,0),(48.3,1)],mode='CONSTANT',keep=True)
 g.label('Definition canoe',by['Prologue • tip | canoe'],'canoe',46,(-58,38),g.white,fade(36.65,37.84,43.6,44.6))
 g.label('Definition kayak',by['Prologue • tip | kayak'],'kayak',40,(-49,34),g.verb,fade(39.6,40.7,42.6,43.45))
def isolate():
 early=set(json.loads((root/'opening-objects.json').read_text()))
 prev=json.loads((root/'orig.json').read_text())
 for n in sorted(initial):
  o=by[n]
  if o.type in ('CAMERA','EMPTY') or o.library or n in ('English • fixed shell','Map of English | wash','Map of English | lines'):continue
  if n.startswith('The carried ending · ') or n.endswith(' | Suffix'):
   # Restore the outgoing connection explicitly because the opening hides these same objects.
   c=fc(o,'color',3)
   v=c.evaluate(frame(143)) if c else o.color[3]
   if n.endswith(' | Suffix'):
    series(o,'color',[(140.3,0),(141.59,0),(141.60,v)],3,mode='BEZIER',keep=True)
   else:
    series(o,'color',[(140.3,0),(142.68,v)],3,mode='BEZIER',keep=True)
   for path in ('hide_render','hide_viewport'):series(o,path,[(-10,1),(140.3,0),(161.95,1)],mode='CONSTANT')
   continue
  if n.startswith(('Core • verbs','Core • adjectives')):
   origin=131.7 if 'adjectives' in n else 130.56
   c=fc(o,'color',3)
   v=c.evaluate(frame(135))
   series(o,'color',[(90,0),(origin,0),(135,v)],3,mode='BEZIER',keep=True)
   g.sized(o,[(origin,.01),(origin+3.15,1)])
   continue
  if n.startswith('Core • '):continue
  a,b=prev.get(n,[0,0])
  wins=[]
  if n in early:wins.append((0,36))
  if b>=4200:
   begin=141 if n.endswith(' | Suffix') or n.startswith('The carried ending · ') else 137.5 if n.startswith('Concept | boat') else 135.3 if n.startswith('WS ') else 138.5
   if n.endswith((' | Home',' | Name house')):begin=150
   wins.append((begin,256))
   if a<frame(begin+1.67):
    path,idx=('["grid_alpha"]',0) if o.get('grid_asset') else ('color',3)
    c=fc(o,path,idx)
    end=begin+1.75
    v=c.evaluate(frame(end)) if c else o.color[3]
    series(o,path,[(begin,0),(end,v)],idx,mode='BEZIER',keep=True)
  if wins:old_visible(o,wins)
  else:disable(o)
def conform(speech):
 global knots
 knots=[(0,0),(30,30),(36,32.60),(41,37.52),(46.8,45.15),(49,47.46),(58,55.6),(62,59.09),(66.3,66.18),(73,72.27),(79.4,78),(83,82.6),(86,85.6),(92.6,89.86),(97,95),(101.42,101.8),(104.59,104.65),(108.65,108.44),(114,116.4),(116,119.14),(119.63,122.24),(122.17,125.27),(124.5,127.71),(130.8,134.51),(135.4,140.72),(139,146.935),(146,150.47),(155.4,154.22),(163.56,158.31),(184,176.95),(206.86,193.86),(220.81,211.55),(240.39,231.43),(255.1,252.5666667)]
 old,new=np.array(knots).T*30+1
 def change(x):return np.interp(x,old,new)+np.minimum(x-1,0)+np.maximum(x-old[-1],0)
 for a in bpy.data.actions:
  if a.library:continue
  for c in a.fcurves:
   pts=c.keyframe_points
   if not len(pts):continue
   z=np.empty((len(pts),2),'f');vs={}
   for k in ['co','handle_left','handle_right']:
    pts.foreach_get(k,z.ravel());z[:,0]=change(z[:,0]);vs[k]=z.copy()
   for k,v in vs.items():pts.foreach_set(k,v.ravel())
   c.update()
 s.frame_end=speech['totalFrames']
 s.timeline_markers.clear();s.timeline_markers.new('09 R5 + 1 frame',frame=1)
 for p in speech['paragraphs']:s.timeline_markers.new(p['id']+' • '+p['title'],frame=round(p['start']*30)+1)
 s.frame_set(1)
def attach(src,dest,speech):
 for strip in list(s.sequence_editor.sequences):
  prev=strip.sound;s.sequence_editor.sequences.remove(strip);bpy.data.sounds.remove(prev,do_unlink=True)
 st=s.sequence_editor.sequences.new_sound('10 • The definition of a canoe',str((src/'mix.wav').resolve()),1,1)
 st.sound.pack();st.sound.filepath='//../../sound/mix.wav'
 assert st.frame_final_duration==s.frame_end
 for k in ('alignment','clock','source_clock','clock_sha256','speech_sha256','mix_sha256','carriage_reference'):
  if k in s:del s[k]
 s['mix_sha256']=hashlib.sha256(st.sound.packed_file.data).hexdigest()
 s['speech_sha256']=hashlib.sha256((src/'speech.json').read_bytes()).hexdigest()
 s['source_clock']=json.dumps(knots)
 s['local_revision']='Unit 10 / R5 • A definition in directions'
 s['clock']='30 fps | 48000 Hz | 1600 samples per frame'
 s.name='10 • A definition in directions • R5'
 s.render.use_sequencer=False;s.render.filepath='//../../renders/Unit-10-';s.frame_set(1)
 bpy.context.preferences.filepaths.save_version=0
 bpy.ops.wm.save_as_mainfile(filepath=str(dest.resolve()),compress=True,relative_remap=False)
if arg[0] in ('film','probe'):
 import prologue,course
 g.collection('R5 • The first calculation')
 s.render.use_sequencer=False
 for item in list(s.sequence_editor.sequences):
  snd=item.sound;s.sequence_editor.sequences.remove(item);bpy.data.sounds.remove(snd,do_unlink=True)
 origin,basis=prologue.apply();stage('Prologue')
 bridge()
 course.build(by['Boat • One bearing'],origin,basis)
 isolate()
 expired=[]
 for name in initial:
  o=by[name]
  if o.type in ('EMPTY','CAMERA') or o.library or o.children or name.startswith('WS ') or name in ['Text | Meet verbs','Build · head']:continue
  if not fc(o,'hide_render') and o.hide_render:expired.append(o)
 bpy.data.batch_remove(ids=expired)
 bpy.data.orphans_purge(do_local_ids=True,do_linked_ids=False,do_recursive=True)
 stage('Interior')
 if (root/'coda.py').exists() and os.getenv('CODA','1')=='1':
  import coda
  coda.apply();stage("Coda")
 src=Path(arg[2])
 speech=json.loads((src/'speech.json').read_text())
 conform(speech)
 print('Conformed',s.frame_end,len(s.objects),flush=True)
 if arg[0]=='film':attach(src,Path(arg[1]),speech)
 else:
  s.frame_end=int(os.environ.get("LENGTH",4901));bake(arg[1])
