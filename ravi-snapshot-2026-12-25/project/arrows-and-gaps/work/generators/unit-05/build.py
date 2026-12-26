"""Rebuild native, editable Unit 5 from local cue and asset data."""
import os,sys,time,json,csv
from pathlib import Path
R=Path(__file__).resolve().parent
sys.path.insert(0,str(R))
import stage as s
import direction as d
import bpy, numpy as np
start=time.monotonic()
guide=s.read(R/'guide.json')
clock=s.read(R/'clock.json') if (R/'clock.json').is_file() else guide
sc=s.sc;sc['unit']=5;sc['preceding frames']=10125;sc.frame_end=round(clock[-1]['end']*sc.render.fps)
assert len(guide)==len(clock) and clock[-1]['beat']=='B056'
assert round(clock[-1]['start']*30)+1==d.RETURN_FRAME
text=bpy.data.texts.new('START HERE • Direction 05')
text.write('Inside the computer   /   local frame 1 = master frame 10126, 05:37.500 at 30 fps.\nMotion is keyed on individual actors. See the cue markers below.\n\n')
for i,(x,y) in enumerate(zip(clock,guide)):
 assert x['beat']==y['beat']
 first=round(x['start']*30)+1;sc.timeline_markers.new(x['beat'],frame=first)
 text.write(x['beat']+'   '+str(first)+'\n'+'   '.join(str(round(w['t0']*30)+1)+' '+w['w'] for w in x.get('words',[]))+'\n\n')
def moment(fr):
 tc=(fr-1)/30
 return tc
scenesheet=[]
mode=os.getenv('TEST','')
frames=list(range(1,sc.frame_end+1)) if not mode else sorted(set(round(float(t)*30)+1 for t in mode.split(',')))
for j,fr in enumerate(frames):
 s.f=fr;t=moment(fr)
 if fr<1 or fr>sc.frame_end:raise ValueError("Frame outside the unit")
 d.shot(t);d.frames(t);d.grille(t);d.vectors(t)
 scenesheet.append([fr,round(t,5),*s.C,*s.A,*s.project(s.O),d.progress(t),d.closeup(t)])
 if j%450==0:print('sampled',fr,round(time.monotonic()-start,2),flush=True)
print('scene',len(s.tracks),'tracks at',round(time.monotonic()-start,2),flush=True)
out=Path(os.environ.get('OUT',R)).resolve();out.mkdir(exist_ok=True,parents=True)
for kind,rows in [('tags',s.rects),('paths',s.diag),('camera',scenesheet)]:
 with (out/(kind+'.csv')).open('w') as fh:csv.writer(fh).writerows(rows)
if mode:
 # Isolated samples. No objects are allowed to interpolate across omitted test frames.
 for n,ar in s.tracks.items():
  if n==s.cam.name:continue
  have={v[0] for v in ar}
  if ar:
   for fr in frames:
    if fr not in have:ar.append((fr,0,0,0,1,0,0,0,0,0,0,0,0,0,0))
   ar.sort()
 for n in s.tracks:s.bake(n)
 s.arrow_standard()
 sc.frame_set(1)
 if os.getenv('NORENDER'):
  bpy.ops.wm.save_as_mainfile(filepath=str(out/'Direction-05-test.blend'),compress=False);raise SystemExit(0)
 import light
 render=light.Renderer(sc)
 for fr in frames:
  sc.frame_set(fr)
  render.render(out/('%05d.png'%fr))
 render.close()
else:
 s.save(out/'Direction-05.blend')
print('elapsed',time.monotonic()-start,flush=True)

