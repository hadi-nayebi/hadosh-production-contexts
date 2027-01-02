"""Apply the scored chapter to the R6 production scene. No video strips or cuts."""
import bpy,sys,hashlib,json,subprocess,os
from pathlib import Path as P
root=P(__file__).resolve().parent
sys.path[:0]=[str(root),str(root/'r2')]
import clock11 as cl
from stage6 import *
assert hashlib.sha256(P(bpy.data.filepath).read_bytes()).hexdigest()=='0af6f19d22288b28ba143c62c2ac5d4c5c55f829e8a0b94ac23e79ae72bb77f7'
draft=os.getenv('PROBE11')=='1'
out=root/'final11'
assert len(bpy.data.scenes)==len(bpy.data.cameras)==1
assert len(s.sequence_editor.sequences)==1
print('Loading chapter',flush=True)
if not draft or (root/'close11.py').exists() and os.getenv('CLOSE11'):
 import close11
 close11.install()
print('Retime',flush=True)
cl.retime()
import house11
house11.install()
print('Finishing',flush=True)
s.frame_set(1)
s.timeline_markers.clear()
cues=json.loads((out/'cues.json').read_text())
for c in cues:s.timeline_markers.new(c['name']+' • '+c['text'][:36],frame=F(c['start']))
q=s.sequence_editor.sequences
old=q[0].sound;q.remove(q[0]);bpy.data.sounds.remove(old)
s['timing_edition']='Chapter 2 · House and materials'
s['audio_cue_count']=len(cues)
if not draft:
 file=out/'sound'/'Chapter.flac'
 strip=q.new_sound('Concept Space • continuous stereo',str(file),1,1)
 strip.show_waveform=True
 assert strip.frame_final_end==cl.FRAMES+1
 s.sync_mode='AUDIO_SYNC'
 s['audio_pcm_sha256']=subprocess.check_output(['ffmpeg','-v','error','-i',str(file),'-f','hash','-hash','sha256','-']).decode().strip().split('=')[-1]
 (out/'qa/mix.json').write_text(json.dumps(dict(pcm=s['audio_pcm_sha256'],frames=cl.FRAMES,samples=cl.FRAMES*1600),indent=2))
for t in list(bpy.data.texts):
 if t.name.startswith(('R3','R4','R5','R6')):bpy.data.texts.remove(t)
(out/'Chapter-2.txt').write_text('\n'.join(c['text']for c in cues)+'\n')
for k,f in [('Chapter 2 • spoken words','Chapter-2.txt'),('Chapter 2 • timing','cues.json')]:bpy.data.texts.new(k).write((out/f).read_text())
bpy.context.preferences.filepaths.save_version=0
target=str(out/('probe.blend' if draft else os.getenv('OUTPUT11','Chapter-2.blend')))
s.use_preview_range=False;s.frame_preview_start=1;s.frame_preview_end=cl.FRAMES
s.render.filepath='//render/'
bpy.ops.wm.save_as_mainfile(filepath=target,compress=True,relative_remap=True)
if not draft:
 bpy.ops.file.make_paths_relative()
 print('Unpacked paths',set(bpy.utils.blend_paths(absolute=False,packed=False)))
 bpy.ops.wm.save_as_mainfile(filepath=target,compress=True,relative_remap=False)
