"""Apply revised geometry to the approved R7 Blender scene and embed the new listening mix."""
from pathlib import Path
import sys,json
sys.path.insert(0,str(Path(__file__).resolve().parent))
from direction8 import *
from audit8 import camera_fingerprint
def install():
 original=Path(bpy.data.filepath)
 assert sha(original)=='2e1ac805da823d83cc2ba2038581a822380498b6ab045d2e4529324d5732a99e'
 target=original.with_name('Picture-08-Direction-R6.blend')
 assert not target.exists(),target
 audio=original.parent.parent/'audio'
 cues=audio/'Direction-08-R6.json'
 j=json.loads(cues.read_text())
 full=audio/'Direction-08-R6.wav'
 assert all(sha(audio/k)==v for k,v in j['audio_sha256'].items())
 cam=camera_fingerprint()
 revise()
 assert cam==camera_fingerprint()
 strip,=[strip for strip in s.sequence_editor.sequences_all if strip.type=='SOUND']
 old=strip.sound
 sound=bpy.data.sounds.load(str(full),check_existing=False)
 sound.pack()
 sound.filepath='//../audio/Direction-08-R6.wav'
 strip.sound=sound
 if old.users==0:bpy.data.sounds.remove(old)
 assert strip.frame_final_start==1 and strip.frame_final_duration==3294
 assert sound.packed_file and sound.packed_file.size==full.stat().st_size
 strip.name='Direction • 08 • R6'
 s.use_audio=True
 s.sync_mode='AUDIO_SYNC'
 s['R6 camera signature']=cam
 s['R6 source SHA-256']=sha(original)
 s['R6 recording SHA-256']=sha(full)
 s['R6 timing SHA-256']=sha(cues)
 s['R6 transcript']=json.dumps(j['cues'],ensure_ascii=False)
 src={'audio/'+p.name:sha(p) for p in audio.glob('Direction-08-R6*')}
 for group in ('kit/fonts','kit/assets','sources'):
  for p in (original.parent.parent/group).glob('*'):
   if p.is_file():src[group+'/'+p.name]=sha(p)
 s['build']=json.dumps(src,sort_keys=True)
 for fname in ['Direction-08-R6.md','Direction-08-R6.json']:
  text=bpy.data.texts.new(fname)
  text.write((audio/fname).read_text())
  text.use_fake_user=True
 s.frame_set(1)
 bpy.context.preferences.filepaths.save_version=0
 bpy.ops.wm.save_as_mainfile(filepath=str(target),compress=True,relative_remap=True)
 print('Saved',target,sha(target),flush=True)
if __name__=='__main__':install()
