"""Write a relocated copy with a portable sound strip and a verified embedded master."""
import sys,bpy,hashlib
from pathlib import Path
s=bpy.context.scene
track,=s.sequence_editor.sequences
sound=track.sound
h=s['mix_sha256']
print('paths',list(bpy.utils.blend_paths(absolute=True,packed=False)),sound.filepath,[x for x in dir(track) if x in ['filepath','directory','sound']],flush=True)
root=Path(bpy.data.filepath).resolve().parent.parent.parent
source=root/'sound/mix.wav'
assert source.is_file()
assert hashlib.file_digest(source.open('rb'),'sha256').hexdigest()==h
s.sequence_editor.sequences.remove(track);bpy.data.sounds.remove(sound,do_unlink=True)
name='//../../sound/mix.wav'
track=s.sequence_editor.sequences.new_sound('10 • The definition of a canoe',name,1,1)
track.sound.pack();track.sound.filepath=name
print('new paths',list(bpy.utils.blend_paths(absolute=True,packed=False)),flush=True)
assert hashlib.sha256(track.sound.packed_file.data).hexdigest()==h
assert track.frame_final_duration==7578
bpy.context.preferences.filepaths.save_version=0
s.frame_set(1)
bpy.ops.wm.save_as_mainfile(filepath=sys.argv[-1],compress=True,relative_remap=False)
