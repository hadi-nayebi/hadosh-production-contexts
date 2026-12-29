from pathlib import Path
import bpy,sys,json,hashlib,wave
P=Path(__file__).resolve().parent
sc=bpy.context.scene
assert sc.render.engine=='CYCLES' and sc.render.resolution_x==1280 and sc.render.resolution_y==720
assert sc.render.fps==30 and sc.render.resolution_percentage==100
assert len(bpy.data.scenes)==1 and sc.camera is not None
assert [o for o in sc.objects if o.type=='CAMERA']==[sc.camera]
assert not any(m.camera for m in sc.timeline_markers)
def file_hash(path):
 with path.open('rb') as f:
  return hashlib.file_digest(f,'sha256').hexdigest()
pins=json.loads((P/'unit9-build/dependencies.json').read_text())
def local(datablock):
 assert datablock.filepath.startswith('//'), 'Absolute resource link: '+datablock.name
 path=Path(bpy.path.abspath(datablock.filepath,library=datablock.library)).resolve()
 assert path.is_relative_to(P) and path.is_file(),path
 name=path.relative_to(P).as_posix()
 assert file_hash(path)==pins[name], 'Different linked resource: '+name
 return name
links=[local(lib) for lib in bpy.data.libraries]
assert sorted(links)==['kit/assets/grid.blend','sources/Concepts.blend','sources/Yacht05.blend'],links
for font in bpy.data.fonts:
 if font.users and font.filepath and font.filepath!='<builtin>' and not font.packed_file:
  local(font)
editor=sc.sequence_editor
assert editor and len(editor.sequences_all)==1
strip=editor.sequences_all[0]
assert strip.type=='SOUND' and not strip.mute and sc.use_audio
assert strip.frame_final_start==sc.frame_start==1
assert strip.frame_final_duration==sc.frame_end and strip.frame_offset_start==0
assert strip.frame_start==1 and strip.volume==1.
src=P/'audio/Unit-09.wav'
packed=strip.sound.packed_file
assert packed and packed.size==src.stat().st_size, 'Packed mix length differs'
assert hashlib.sha256(packed.data).hexdigest()==file_hash(src), 'Packed mix differs from staged WAV'
with wave.open(str(src),'rb') as track:
 assert track.getparams()[:4]==(2,3,48000,sc.frame_end*1600),'Check mix sample clock'
assert sc.render.fps_base==1.0 and sc.render.ffmpeg.audio_mixrate==48000
print('Local libraries, fonts, packed WAV and stereo sample clock verified.',flush=True)
sys.path.insert(0,str(P/'kit'))
from clock09 import curve
at=curve(json.loads(sc['staging_clock']))
for f in [round(at(frame)) for frame in [1,211,301,837,1338,1957,2067,2700]]:
 sc.frame_set(f)
 assert not any(not x.driver.is_valid for o in sc.objects if o.animation_data for x in o.animation_data.drivers)
print('OK • one scene, three local linked libraries, valid drivers, synchronized audio',flush=True)
