"""Add nine voice clips plus workshop music to the native Blender camera scene."""
import bpy, os, sys
from pathlib import Path
root=Path(__file__).resolve().parent
sys.path.insert(0,str(root))
from cues import TAKES,LEAD
media=Path(os.environ.get("UNIT_AUDIO",str(root/"u1audio")))
sc=bpy.context.scene
assert len(sc.timeline_markers)==9 and (not sc.sequence_editor or len(sc.sequence_editor.sequences)==0)
ed=sc.sequence_editor_create()
def sound(name,path,ch,f,gain):
 fp=media/path
 if not fp.is_file():raise FileNotFoundError(fp)
 s=ed.sequences.new_sound(name,str(fp),ch,f)
 s.volume=gain
 s.show_waveform=True
 s.select=False
 return s
score=sound("Workshop  •  music","score.wav",1,1,1)
assert (score.frame_final_start,score.frame_final_end)==(1,sc.frame_end+1)
for beat,start,end,line,words in TAKES:
 strip=sound(beat+"   /   "+" ".join(line.split()[:5]),"takes/"+beat+".wav",2,start,2**.5)
 strip['script']=line
 strip['beat_id']=beat
 assert (strip.frame_final_start,strip.frame_final_end)==(start,end+1)
sc.render.use_sequencer=True
sc.render.image_settings.file_format='FFMPEG'
sc.render.ffmpeg.format='MPEG4'
sc.render.ffmpeg.codec='H264'
sc.render.ffmpeg.constant_rate_factor='HIGH'
sc.render.ffmpeg.audio_codec='AAC'
sc.render.ffmpeg.audio_bitrate=256
sc.render.ffmpeg.audio_mixrate=48000
sc.render.filepath='//exports/Unit-01-'
sc.sync_mode='AUDIO_SYNC'
sc.use_audio_scrub=True
sc.use_audio=True
sc.frame_set(119+LEAD)
st=next(t for t in bpy.data.texts if t.name.startswith('START HERE'))
st.write('\nAUDIO\nSwitch an area to Video Sequencer (Shift F8). Channel 1 is music,\nchannel 2 holds the nine voice takes. The WAVs and fonts are packed.\n')
bpy.context.preferences.filepaths.save_version=0
bpy.ops.file.pack_all()
assert len(bpy.data.sounds)==10
for snd in bpy.data.sounds:
 assert snd.packed_file,snd.name
 snd.filepath="//u1audio/"+str(Path(snd.filepath).relative_to(media))
for face in bpy.data.fonts:
 if face.filepath!='<builtin>':assert face.packed_file,face.name
bpy.ops.wm.save_as_mainfile(filepath=str(root/'Section-Zero-Unit-01-v3.blend'),compress=True)
