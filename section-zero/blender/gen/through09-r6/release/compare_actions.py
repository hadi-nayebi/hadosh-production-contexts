"""Diagnose the precise frame range invalidated by a label-timing correction."""
import bpy,sys,hashlib,json,struct
from pathlib import Path
import numpy as np
scene=bpy.context.scene
obj=dict()
def trace(o):
 if not o.animation_data or not o.animation_data.action:return
 for c in o.animation_data.action.fcurves:
  ks=c.keyframe_points
  points=np.zeros(2*len(ks),dtype='f')
  key=o.name+' / '+c.data_path+' / '+str(c.array_index)
  h=hashlib.sha256()
  for p in ('co','handle_left','handle_right'):
   ks.foreach_get(p,points);h.update(points.tobytes())
  h.update(str([k.interpolation for k in ks]).encode())
  obj[key]=h.hexdigest()
  if o.name.startswith(('Text | Language | ','Shade | Language | ')):obj[key]=[obj[key][0:32],[v.co[:] for v in ks],[c.evaluate(f) for f in range(1,2395)]]
for o in scene.objects:
 trace(o)
 if o.data:trace(o.data)
Path(sys.argv[-1]).write_text(json.dumps(obj,sort_keys=True))
