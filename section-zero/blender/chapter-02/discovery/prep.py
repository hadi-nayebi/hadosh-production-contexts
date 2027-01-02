import bpy,os,sys,hashlib
from pathlib import Path
p=Path(__file__).resolve().parent
sys.path[:0]=[str(p),str(p/'r2')]
import bridge
s=bpy.context.scene
bridge.install(s)
# Use the singular identity on the concept map, which the following zoom also names 'boat'.
for n in ('Type | family boat','Type | end boat'):
 o=s.objects[n]
 o.data=o.data.copy();o.data.body='boat';o['design']=o.data.name
if 'all' in sys.argv:
 import materials
 materials.install(s)
 out=p/'scene3.blend'
else:out=p/'early.blend'
s.frame_set(1)
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(out),compress=True,relative_remap=True)
