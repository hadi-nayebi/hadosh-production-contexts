"""Bind exactly one lossless full-chapter track to one scene. Run after opening the scene."""
from pathlib import Path
import bpy,csv,hashlib,json,subprocess,sys,re
root=Path(__file__).resolve().parent
choice=sys.argv[sys.argv.index('--')+1]
assert choice in ('A','B')
target=root/('Chapter-2.blend' if choice=='A' else 'Chapter-2-B.blend')
if target.exists():raise FileExistsError('Please move the existing destination first: '+str(target))
s=bpy.context.scene
q=s.sequence_editor.sequences
assert len(bpy.data.scenes)==len(bpy.data.cameras)==len(q)==1 and q[0].type=='SOUND'
f=root/f'sound/Chapter-{choice}.flac'
expected=json.loads((root/f'review/sound-{choice}.json').read_text())['master']
pcm=subprocess.check_output(['ffmpeg','-v','error','-i',str(f),'-c:a','pcm_s16le','-f','hash','-hash','sha256','-']).decode().strip().split('=')[-1]
assert expected==pcm
old=q[0];sound=old.sound
q.remove(old)
assert not sound.users
bpy.data.sounds.remove(sound)
obj=q.new_sound('Continuous • '+choice,str(f),1,1)
obj.sound.filepath='//sound/'+f.name
obj.show_waveform=True
obj.volume=1.
assert obj.frame_final_end==11609
rows=list(csv.DictReader((root/f'sound/cues-{choice}.csv').open()))
for m in list(s.timeline_markers):
 if (m.name.startswith('VO • ') or (re.match(r'^B[0-9]{3}',m.name) and (4141<m.frame<5155 or 5530<m.frame<8320))):
  s.timeline_markers.remove(m)
for row in rows:
 if row['timing']=='new':
  s.timeline_markers.new('VO • '+row['text'][:49],frame=round(int(row['start_sample'])/1600)+1)
s['audio_pcm_sha256']=pcm
s['audio_cue_count']=len(rows)
s['timing_edition']='Chapter 2 • R3'+choice
s.frame_set(1)
s.sync_mode='AUDIO_SYNC'
bpy.context.preferences.filepaths.save_version=0
# Local Blender appends record their originating studio. Keep that provenance portable.
orig=Path(bpy.data.filepath).resolve().parent
if orig!=root:
 obj.sound.filepath='//'+f.relative_to(orig).as_posix()
 bpy.ops.wm.save_as_mainfile(filepath=str(target),relative_remap=True,compress=True)
else:
 bpy.ops.wm.save_as_mainfile(filepath=str(target),relative_remap=False,compress=True)
print('External resources',set(bpy.utils.blend_paths(absolute=False,packed=False)))
# Blender keeps a second reference inside the sequence. Normalize that one as well.
bpy.ops.file.make_paths_relative()
assert all(q.startswith('//') for q in bpy.utils.blend_paths(absolute=False,packed=False))
bpy.ops.wm.save_as_mainfile(filepath=str(target),relative_remap=False,compress=True)
