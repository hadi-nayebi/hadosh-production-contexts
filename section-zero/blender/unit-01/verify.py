"""Check archive completeness, visual timing, a camera frame and the audio export."""
from pathlib import Path
import sys,bpy
work=Path.cwd()
sys.path.insert(0,str(Path(__file__).resolve().parent))
from cues import TAKES
s=bpy.context.scene
assert (s.frame_start,s.frame_end,s.render.fps,s.render.fps_base)==(1,1264,30,1)
assert len(s.timeline_markers)==9
assert len([f for f in bpy.data.fonts if f.packed_file])==3
assert len(bpy.data.sounds)==10
for snd in bpy.data.sounds:
 print('SOUND',snd.name,snd.packed_file.size if snd.packed_file else None,snd.filepath)
 assert snd.packed_file and snd.packed_file.size>1024
assert len(s.sequence_editor.sequences)==10
for b,lo,hi,w,markers in TAKES:
 strip=next(x for x in s.sequence_editor.sequences if x.name.startswith(b))
 assert (strip.frame_final_start,strip.frame_final_end)==(lo,hi+1)
 assert strip['script']==w
assert not bpy.data.libraries
print('COMPLETE',len(bpy.data.objects),'objects',len(bpy.data.actions),'actions')
bpy.ops.sound.mixdown(filepath=str(work/'editor-mix.wav'),container='WAV',codec='PCM',format='S24',split_channels=False)
s.frame_set(119)
s.render.image_settings.file_format='PNG'
s.render.image_settings.color_mode='RGB'
s.render.filepath=str(work/'reopened.png')
bpy.ops.render.render(write_still=True)
