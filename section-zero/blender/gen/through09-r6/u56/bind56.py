"""Attach the final unit mix on a frame-1 strip to the revised camera scene."""
from pathlib import Path
import bpy,json,hashlib
root=Path(__file__).resolve().parent
s=bpy.context.scene
u=s['unit']
p=Path(bpy.data.filepath);expected=f'Picture-0{u}-R6.blend';assert p.name==expected
src=p.parent/f'Unit-0{u}.wav'
assert src.is_file(),src
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
record=root/f'scene0{u}.json';facts=json.loads(record.read_text())
assert facts['sha256']==sha(p)
bpy.context.preferences.filepaths.save_version=0
timeline=s.sequence_editor_create()
for a in list(timeline.sequences):
 assert a.type=='SOUND' and a.name==f'Final mix {u}'
 timeline.sequences.remove(a)
strip=timeline.sequences.new_sound(f'Final mix {u}',str(src),1,1)
strip.sound.filepath='//'+src.name
strip.volume=1.
assert strip.frame_final_duration==s.frame_end and strip.frame_final_start==1,(strip.frame_final_duration,s.frame_end)
s.sync_mode='AUDIO_SYNC'
s.render.use_sequencer=True
s['unit_revision']='Through 09 • revision 6'
s['picture_base']=facts['base_sha256']
s['strip_source']=src.name
s['mix_sha256']=sha(src)
s.frame_set(1)
lines=json.loads((root/f'evidence/narration0{u}.json').read_text())
def start(line):return 1+round(lines[line]['start']*30)
def mark(name,frame):
 item=s.timeline_markers.get(name)
 if item:item.frame=frame
 else:s.timeline_markers.new(name,frame=frame)
if u==5:
 mark('Coin the word',start(0));mark('Spoken cue • Now look back',start(1))
else:
 mark('Choose a different three',start(0));mark('Question: What are the boats used for?',start(2))
facts['narration_seconds']=lines
if u==5:
 for img in bpy.data.images:
  key=img.name[:4]
  if key not in ('B033','B040'):continue
  rel='//../'+facts['photos'][key]['file']
  assert sha(Path(bpy.path.abspath(rel)))==facts['photos'][key]['sha256']
  img.filepath_raw=rel
  for it in img.packed_files:it.filepath=rel
 for m in s.timeline_markers:
  if m.name=='Turn toward the local origin':m.frame=2545
else:
 for m in s.timeline_markers:
  if m.name=='Load':m.name='Capacity'
bpy.ops.outliner.orphans_purge(do_local_ids=True,do_linked_ids=True,do_recursive=True)
bpy.ops.wm.save_as_mainfile(filepath=str(p),compress=True,relative_remap=True)
facts.update(sha256=sha(p),audio={'file':src.name,'sha256':sha(src),'frame_start':strip.frame_start,'frame_count':strip.frame_final_duration})
record.write_text(json.dumps(facts,ensure_ascii=False,indent=2)+'\n')
print('BOUND',u,strip.name,strip.sound.filepath,strip.frame_final_duration)
