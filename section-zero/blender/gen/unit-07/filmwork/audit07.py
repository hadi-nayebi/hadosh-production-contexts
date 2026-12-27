"""Inspect the live Blender scene, including both sides of every direction transfer."""
import bpy,hashlib,json,sys,math
from pathlib import Path
from mathutils import Matrix,Vector as V
from bpy_extras.object_utils import world_to_camera_view as project
P=Path(__file__).resolve().parent
D=P/'unit7-build'
def read(n):return json.loads((D/n).read_text())
a=read('spec/entrance.json');A=a['next_entrance'];B=a['shared_scene'];C=read('spec/orbit.json');M=read('spec/map.json')
s=bpy.context.scene;camera=s.camera;ob=s.objects
def loc(n):return ob[n].matrix_world.translation.copy()
def delta(a,b):
 if isinstance(a,(int,float)):return abs(a-b)
 return max(delta(x,y)for x,y in zip(a,b,strict=True))
def compare(x,y,maxval=2.0e-6):
 v=delta(x,y);assert v<=maxval,v;return v
def project2(v):
 p=project(s,camera,v)
 return V([1280*p.x,720*(1-p.y)])
assert s.render.fps==30 and s.frame_end==2560 and s.frame_start==1
assert not [o.name for o in s.objects if o.name.startswith(("Home pin ","Home tie "))]
assert not [o.name for o in ob if o.is_missing or 'Leader |' in o.name]
for l in bpy.data.libraries:
 assert not l.is_missing and l.filepath.startswith('//'),l.filepath
for f in bpy.data.fonts:
 if f.filepath=='<builtin>' or not f.users:continue
 assert f.packed_file or (f.filepath.startswith('//') and Path(bpy.path.abspath(f.filepath)).is_file()),(f.name,f.filepath)
strip,=s.sequence_editor.sequences
assert strip.frame_final_start==1 and strip.frame_final_duration==s.frame_end and strip.sound.packed_file
assert hashlib.sha256(strip.sound.packed_file.data).digest()==hashlib.sha256((P.parent/'audio-work/Unit-07.wav').read_bytes()).digest()
# The environment grid lives in the second render layer. Evaluate both in this audit process only.
s.view_layers[0].layer_collection.children["Origin grid"].exclude=False
s.frame_set(1)
e=dict(camera=compare(camera.matrix_world,A['camera']['world']),lens=compare(camera.data.lens,35.),plane=compare(ob['Hub | house map'].matrix_world,A['world']),grid=compare(ob[A['grid']['name']].matrix_world,A['grid']['world']),tips=max(compare(loc("Tip | "+v['id']),v['tip']) for v in A['homes']),drawings=max(compare(ob[v['id']+' | building'].matrix_world,v['drawing']) for v in A['homes']))
O=V(B['origin']);Q=Matrix(A['world']);inv=Q.inverted()
homes=[h['id'] for h in A['homes']];T=V(B['active']['house']['tip'])
tiles={k:[] for k in C['copy_times']}
peakxy=peakmean=diam=0.
sys.path.insert(0,str(P))
from clock07 import shot_frame
def frame(t):return shot_frame(round(t*30)+1)
data=read('spec/homes.json')
def local(f,ix):
 head=ob['House %02d • head'%ix]
 assert head.parent.name=='Tip | Home %02d'%ix and not head.hide_render and head.color[3]>.25
 return loc(head.name)
gaps=[];prev=None
for f in range(1,s.frame_end+1):
 s.frame_set(f);p=camera.matrix_world.translation.copy()
 if prev is not None:gaps.append((f,(prev-p).length))
 prev=p
 compare(loc('Hub | common'),O)
 if f<=frame(29.25):
  tips=[local(f,i)for i,n in enumerate(homes)];mean=sum(tips,V())/len(tips)
  peakmean=max(peakmean,(mean-T).length)
  for i,v in enumerate(tips):
   xy=inv@v;peakxy=max(peakxy,delta(xy[:2],A['homes'][i]['xy']))
   if f<=frame(22.87):assert abs(xy.z)<.000002,(f,i,xy)
  if f==1000:
   for i,r in enumerate(data['rows']):
    z=(r['materials_usd_per_m2']-data['mean'][2])*data['scale'][2]
    compare((inv@tips[i]).z,z)
   diam=(project2(tips[0])-project2(tips[2])).length
  if f<frame(16.33):assert ob['Price ruler 1'].hide_render
 for k,(a,b)in C['copy_times'].items():
  if frame(a)<=f<=frame(b):
   root=loc('Travel | '+k);v=loc('Carried tip | '+k);local=loc('Tip | small '+k)
   anchor=T if k in M['materials'] else V(B['active']['boat']['tip'])
   toward=(local-anchor).normalized()
   assert (root-anchor).cross(O-anchor).length<.000005,(k,f)
   tiles[k].append((f,(v-root).length,(v-root).normalized().cross(toward).length,(project2(v)-project2(root)).length,(O-root).length))

  if f==math.ceil(frame(b)):compare(loc('Travel | '+k),O)
for k,(a,b)in C['copy_times'].items():
 for sec in (a,b):
  t=frame(sec);s.frame_set(int(t),subframe=t-int(t))
  if sec==a:compare(loc('Carried tip | '+k),loc('Tip | small '+k),.00001)
  else:compare(loc('Travel | '+k),O)
print("MEANS",peakxy,peakmean,flush=True)
assert peakxy<.000002 and peakmean<.000002
stats={}
for k,rows in tiles.items():
 assert max(r[2]for r in rows)<.00006,(k,max(r[2] for r in rows))
 assert all(b[1]-a[1]>-1e-6 and b[4]-a[4]<1.e-6 for a,b in zip(rows,rows[1:])),k
 stats[k]=dict(frames=[rows[0][0],rows[-1][0]],max_direction_cross=max(r[2] for r in rows),from_px=rows[0][3],to_px=rows[-1][3],max_px=max(r[3] for r in rows),min_step_px=min(b[3]-a[3] for a,b in zip(rows,rows[1:])),max_step_px=max(b[3]-a[3] for a,b in zip(rows,rows[1:])))
 print('COPY',k,stats[k],flush=True)
assert all(row['min_step_px']>=-.001 for row in stats.values()),'premature transfer shrink'
out=dict(frames=s.frame_end,samples=s.frame_end*1600,linked=[l.filepath for l in bpy.data.libraries],incoming=e,max_xy=peakxy,max_mean_error=peakmean,pair_apart_px=diam,transfers=stats,largest_camera_steps=sorted(gaps,key=lambda x:-x[1])[:5])
(P.parent/'checks').mkdir(exist_ok=True);(P.parent/'checks'/'audit.json').write_text(json.dumps(out,indent=2)+'\n')
print('AUDIT',e,peakxy,peakmean,diam,flush=True)
