"""Evaluate the actual animated Blender scene at each teaching cue."""
import bpy,json
from pathlib import Path
from mathutils import Vector
from bpy_extras.object_utils import world_to_camera_view
s=bpy.context.scene;D=Path(bpy.data.filepath).parent
def pos(o):
 v=world_to_camera_view(s,s.camera,o.matrix_world.translation)
 return [round(v.x*1280,2),round((1-v.y)*720,2)]
def root(key):return next(o for o in s.objects if o.name.startswith(key))
def intensity(material):
 return round(bpy.data.materials[material].node_tree.nodes['Principled BSDF'].inputs['Emission Strength'].default_value,4)
shots={}
for f in [1,46,67,154,205,284,334,395,450,495]:
 s.frame_set(f)
 shots[f]=dict(origin=pos(root('VESSEL PLOT')),houseboat_tip=pos(root('houseboat • callout')),cutter_tip=pos(root('cutter • callout')),gauge=round(root('SPEED DIAL').scale.x,3),pointer=round(root('Needle bearing').scale.x,3),houseboat=round(root('Houseboat ceramic model').scale.x,3),cottage=round(root('Cottage ceramic model').scale.x,3),cutter=round(root('Coastal cutter ceramic model').scale.x,3),house_light=intensity('Cabin porthole glass'),cottage_light=intensity('Cottage window'),strake=intensity('Porcelain hull rubbing strake'),arrow=intensity('Houseboat • green enamel'))
assert all(shots[f]['origin']==[640,360] for f in shots)
for k in ['houseboat_tip','cutter_tip']:assert len(set(tuple(x[k]) for x in shots.values()))==1
assert shots[67]['house_light']>.8 and shots[154]['gauge']==1 and shots[154]['pointer']<.001
assert shots[284]['gauge']<.001 and shots[284]['cottage']==1 and shots[284]['cutter']<.001
assert shots[284]['house_light']==shots[284]['cottage_light'] and shots[334]['strake']>.5
assert shots[395]['arrow']>.45 and shots[495]['arrow']==0
(D/'rig-verification.json').write_text(json.dumps(shots,indent=2));print('Editability and teaching cue checks passed')
