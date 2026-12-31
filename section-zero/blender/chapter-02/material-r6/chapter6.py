from pathlib import Path
import sys,json,subprocess,bpy
p=Path(__file__).resolve().parent
sys.path[:0]=[str(p),str(p/'r2')]
import illustrate6
from timeline5 import F,FRAMES
s=bpy.context.scene
out=p/'final6';draft=False
import stage6
stage6.reset();stage6.orbit();stage6.directions()
illustrate6.install()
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
s['timing_edition']='Chapter 2 R6'
s['audio_pcm_sha256']=subprocess.check_output(['ffmpeg','-v','error','-i',str(file),'-f','hash','-hash','sha256','-']).decode().strip().split('=')[-1]
s['audio_cue_count']=len(cues)
for t in list(bpy.data.texts):
 if t.name.startswith(('R3','R4','R5')):bpy.data.texts.remove(t)
for k,f in [('R6 dialogue','Narration.txt'),('R6 speech timing','cues.json')]:bpy.data.texts.new(k).write((out/f).read_text())
bpy.context.preferences.filepaths.save_version=0
target=str(out/('seed-tail.blend' if draft else 'Chapter-2.blend'))
bpy.ops.wm.save_as_mainfile(filepath=target,compress=True,relative_remap=True)
bpy.ops.file.make_paths_relative()
print('paths',set(bpy.utils.blend_paths(absolute=False,packed=False)))
bpy.ops.wm.save_as_mainfile(filepath=target,compress=True,relative_remap=False)
