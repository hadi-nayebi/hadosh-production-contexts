"""Build Chapter 2 from the native full-length R4 clock."""
from pathlib import Path
import sys,subprocess,json
p=Path(__file__).resolve().parent
sys.path.insert(0,str(p))
import bpy,numpy as np
import revise4 as R
from timeline5 import *
s=bpy.context.scene
draft='--seed' in sys.argv
out=p/'final5'
if not draft:
 import visual5
 visual5.before(s)
for action in bpy.data.actions:
 for c in action.fcurves:
  q=c.keyframe_points
  if not len(q) or q[-1].co.x<196*30:continue
  z=np.empty((len(q),2),np.float32)
  for field in ('co','handle_left','handle_right'):
   q.foreach_get(field,z.ravel());z[:,0]=W(z[:,0]);q.foreach_set(field,z.ravel())
  c.update()
s.frame_start=1;s.frame_end=FRAMES
if not draft:visual5.after(s)
s.frame_set(1)
s.timeline_markers.clear()
cues=json.loads((out/'cues.json').read_text())
for c in cues:s.timeline_markers.new(c['name']+' • '+c['text'][:40],frame=F(c['start']))
q=s.sequence_editor.sequences
oldsound=q[0].sound;q.remove(q[0]);bpy.data.sounds.remove(oldsound)
file=out/'sound'/('Voice.flac' if draft else 'Chapter.flac')
strip=q.new_sound('Chapter 2 • Concept Space',str(file),1,1)
strip.show_waveform=True
assert abs(strip.frame_final_end-FRAMES-1)<=1
s.sync_mode='AUDIO_SYNC'
s['timing_edition']='Chapter 2 R5'
s['audio_pcm_sha256']=subprocess.check_output(['ffmpeg','-v','error','-i',str(file),'-f','hash','-hash','sha256','-']).decode().strip().split('=')[-1]
s['audio_cue_count']=len(cues)
for t in list(bpy.data.texts):
 if t.name.startswith(('R3','R4')):bpy.data.texts.remove(t)
for k,f in [('R5 dialogue','Narration.txt'),('R5 speech timing','cues.json')]:bpy.data.texts.new(k).write((out/f).read_text())
bpy.context.preferences.filepaths.save_version=0
target=str(out/('seed-tail.blend' if draft else 'Chapter-2.blend'))
bpy.ops.wm.save_as_mainfile(filepath=target,compress=True,relative_remap=True)
bpy.ops.file.make_paths_relative()
print('paths',set(bpy.utils.blend_paths(absolute=False,packed=False)))
bpy.ops.wm.save_as_mainfile(filepath=target,compress=True,relative_remap=False)
