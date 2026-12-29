"""Build the independent, unanimated 500-word collection in Blender 4.3.2."""
import os,sys,json,bpy,math
from pathlib import Path
from mathutils import Euler
here=Path(__file__).resolve().parent
sys.path.insert(0,str(here/'kit'))
import word_sphere as ws
src=here/'unit10-build/spec/words.json'
g=ws.solve(src)
ws.validate(g)
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.context.preferences.filepaths.save_version=0
bpy.context.preferences.edit.use_global_undo=False
s=bpy.context.scene
s.name='Word Sphere • Nine grammatical families'
rig=ws.build(g)
rig.collection.asset_mark()
rig.collection.asset_data.description='500 word directions with one common origin. Native, fully editable, no shot animation.'
for name in ['English','Grammar','Word directions']:rig.collection.asset_data.tags.new(name)
rig.root['purpose']='Illustrative grammar and lexical families. One primary usage per surface form.'
s.world=bpy.data.worlds.new('Open the collection in the study for the film view')
s.world.color=(.003,.009,.017)
for window in bpy.data.screens:
 for area in window.areas:
  if area.type=='VIEW_3D':
   v=area.spaces.active
   v.overlay.show_overlays=False
   v.shading.type='SOLID';v.shading.light='FLAT';v.shading.color_type='OBJECT'
   v.shading.background_type='WORLD'
   v.clip_end=500;v.clip_start=.005
   v.region_3d.view_distance=119.;v.region_3d.view_location=(0,0,0)
   v.region_3d.view_rotation=Euler((-.036,.192,0.)).to_quaternion()
   v.region_3d.view_perspective='PERSP'
print(ws.verify_native(rig))
dst=here/'Word-Sphere.blend'
bpy.ops.wm.save_as_mainfile(filepath=str(dst),compress=True)
