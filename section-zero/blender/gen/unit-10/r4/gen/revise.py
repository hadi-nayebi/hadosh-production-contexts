"""Apply the Unit 10 editorial change to the existing R3 scene in a working copy."""
import bpy,sys,json,numpy as np,hashlib
from pathlib import Path
here=Path(__file__).resolve().parent
W=here.parent
sys.path.insert(0,str(here));sys.path.insert(0,str(W))
import ride,opening,root_geometry,verify_scene as qc
def read(path):return json.loads(path.read_text())
old=np.array(read(here/'previous.json')['map'])
c=read(W/'conform/clock.json');new=np.array(c['map'])
assert np.min(np.diff(new))>0 and np.min(np.diff(old))>0
speech=read(W/'conform/speech.json')
def frame(t):return old[max(0,min(len(old)-1,round((t+14)*30)))]
def change(x):return np.interp(x,old,new)+np.minimum(x-1,0)+np.maximum(x-old[-1],0)
s=bpy.context.scene
assert s.frame_end==8370 and Path(bpy.data.filepath).name=='Direction-10-R3.blend'
s.frame_set(1)
by=bpy.data.objects
opening.apply(s,by,frame)
root_geometry.apply(s,by,frame)
ride.apply(s,by,frame,W/'filmwork/r3')
count=0;nb=0
for a in bpy.data.actions:
 if a.library:continue
 for fc in a.fcurves:
  pts=fc.keyframe_points
  if not len(pts):continue
  z=np.empty((len(pts),2),'f');vs={}
  for k in ['co','handle_left','handle_right']:
   pts.foreach_get(k,z.ravel());z[:,0]=change(z[:,0]);vs[k]=z.copy()
  for k,v in vs.items():pts.foreach_set(k,v.ravel())
  fc.update();count+=len(pts);nb+=1
print('Retimed',nb,'curves and',count,'keys',flush=True)
for m in s.timeline_markers:m.frame=int(round(float(change(m.frame))))
for p in speech['paragraphs']:s.timeline_markers[p['id']].frame=round(p['start']*30)+1
s.frame_end=c['totalFrames'];s.frame_start=1;s.frame_set(1)
s['source_clock']=json.dumps(c['knots']);s['local_revision']='Unit 10 / R4 • Boat plus ness'
s['clock']='R4 conformed'
s['alignment']='scored • 83 paragraphs'
s['speech_sha256']=qc.digest(W/'conform/speech.json')
s['clock_sha256']=qc.digest(W/'conform/clock.json')
s['mix_sha256']=speech['mixSHA256']
from pair import attach
attach(s,W/'Unit-09-R5-exit.json','R5')
s.render.use_sequencer=False;s.render.filepath='//../../renders/Unit-10-';s.frame_set(1)
out=W/qc.SCENE
assert not out.exists()
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(out),compress=True,relative_remap=False)
