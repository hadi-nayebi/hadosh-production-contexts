"""Open an unpacked scene in isolation and validate local resources and the packed mix."""
from pathlib import Path
import json,hashlib,bpy,sys
s=bpy.context.scene
f=Path(bpy.data.filepath).resolve();root=f.parent.parent
def digest(x):return hashlib.sha256(x).hexdigest()
r={'scene':f.name,'sha256':digest(f.read_bytes()),'frames':s.frame_end,'sources':{},'sound':{}}
for q in (*bpy.data.libraries,*bpy.data.fonts):
 if not q.users or q.filepath=='<builtin>' or q.packed_file:continue
 assert q.filepath.startswith('//') and not q.is_missing,q.filepath
 p=Path(bpy.path.abspath(q.filepath)).resolve()
 assert p.is_relative_to(root) and p.is_file(),str(p)
 r['sources'][p.relative_to(root).as_posix()]=digest(p.read_bytes())
strip,=s.sequence_editor.sequences
assert strip.sound.packed_file and strip.frame_final_duration==s.frame_end
r['sound']['sha256']=digest(strip.sound.packed_file.data)
assert s.frame_end==3340 and s.render.fps==30
assert len(s.timeline_markers)==22
assert s.get("unit_revision")=="R5"
assert r['sound']['sha256']=="f1ae47f03f0fbfff010d1ebeef2ce594c8ef41b39df63871e7123ca2195e1067"
r["cue_frames"]={m.name:m.frame for m in s.timeline_markers}
s.frame_set(1);assert s.camera and not s.render.use_sequencer
s.frame_set(3340);assert len([o for o in s.objects if o.type=='FONT' and not o.hide_render and o.color[3]>.5])==11
print('PORTABLE',json.dumps(r))
if '--' in sys.argv:
 path=Path(sys.argv[sys.argv.index('--')+1])
 path.write_text(json.dumps(r,indent=1)+'\n')
