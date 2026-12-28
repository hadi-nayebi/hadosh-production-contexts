"""Exercise a reversible isolated edit in memory. Never overwrite the source scene."""
from pathlib import Path
import sys,bpy,hashlib
s=bpy.context.scene
dest=Path(sys.argv[-1]);dest.mkdir(exist_ok=True,parents=True)
s.frame_set(2122)
def state():
 return {o.name:(o.matrix_world.copy(),o.hide_render,tuple(o.color)) for o in s.objects}
before=state();txt=s.objects['Title 0'];old=txt.data.body
txt.data.body='Review edit'
s.frame_set(2122)
assert before==state() and txt.data.users==1 and txt.data.body!=old
txt.data.body=old;s.frame_set(2122)
assert before==state()
assert s.sequence_editor.sequences[0].sound.packed_file
print('PASS • one editable title, other transforms and visibility unchanged')
