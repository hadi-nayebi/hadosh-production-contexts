"""Exercise a reversible isolated edit in memory. Never overwrite the source scene."""
from pathlib import Path
import sys,bpy,hashlib,json
s=bpy.context.scene
sys.path.insert(0,str(Path(__file__).resolve().parent/'filmwork/kit'))
from clock09 import curve
title_frame=round(curve(json.loads(s['staging_clock']))(2122))
dest=Path(sys.argv[-1]);dest.mkdir(exist_ok=True,parents=True)
s.frame_set(title_frame)
def state():
 return {o.name:(o.matrix_world.copy(),o.hide_render,tuple(o.color)) for o in s.objects}
before=state();txt=s.objects['Title 0'];old=txt.data.body
txt.data.body='Review edit'
s.frame_set(title_frame)
assert before==state() and txt.data.users==1 and txt.data.body!=old
txt.data.body=old;s.frame_set(title_frame)
assert before==state()
assert s.sequence_editor.sequences[0].sound.packed_file
print('PASS • one editable title, other transforms and visibility unchanged')
s.frame_set(941)
letters=[o for o in s.objects if o.get('role')=='phrase' and not o.hide_render]
assert len(letters)==2 and {o.data.body for o in letters}=={'Il mare è calmo.','La mer est calme.'}
txt=next(o for o in letters if o['row']==1)
prior=state();old=txt.data.body;txt.data.body='La mer est belle.'
s.frame_set(941)
assert txt.data.users==1 and prior==state() and sum(1 for o in letters if o.data.body=='La mer est belle.')==1
txt.data.body=old;s.frame_set(941)
assert prior==state()
print('PASS • lower French sentence isolated, no changes saved')
