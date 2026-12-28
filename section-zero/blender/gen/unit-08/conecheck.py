"""Measure the swept surface where a curved shaft meets its linked arrowhead. Run with Blender -P conecheck.py -- check.json."""
import bpy, math, sys, json
from mathutils import Vector as V
from collections import defaultdict
s=bpy.context.scene
objs=s.objects
Z=V((0,0,1))
schedule=defaultdict(list)
for o in objs:
 if o.type!='CURVE' or 'opening' not in o or 'target' not in o:continue
 a,b=o['opening']
 name=o.name.split(' · shaft')[0]
 for f in range(a+1,b+1):
  schedule[f].append((name,o,objs[name+' · head']))
findings=[]
samples=[]
for f,items in sorted(schedule.items()):
 s.frame_set(f)
 dg=bpy.context.evaluated_depsgraph_get()
 for name,o,h in items:
  holder=o.evaluated_get(dg);head=h.evaluated_get(dg)
  if holder.hide_render or holder.color[3]<.12:continue
  m=holder.to_mesh()
  count=4+2*holder.data.bevel_resolution
  xyz=[q.co.copy() for q in m.vertices[-count:]]
  assert xyz
  center=(holder.matrix_world @ (sum(xyz,V((0,0,0)))/len(xyz)))
  neck=head.matrix_world.translation
  line=(head.matrix_world@Z)-neck
  axial=(center-neck).dot(line)/line.length_squared
  radial=(center-neck).cross(line).length/line.length_squared
  test=[f,name,axial,radial]
  samples.append(test)
  if not(.10<axial<.35 and radial<.08):
   findings.append(test)
  holder.to_mesh_clear()
print('SUMMARY',len(samples),'axial',min(s[2] for s in samples),max(s[2] for s in samples),'off center',max(s[3] for s in samples),'flags',len(findings),'samples',findings[:6])
from pathlib import Path
import hashlib
if not samples or len(set(a[1] for a in samples))!=56:raise ValueError('Expected 56 visible bearings')
with open(bpy.data.filepath,'rb') as file:
 digest=hashlib.file_digest(file,'sha256').hexdigest()
results=dict(scene_sha256=digest,checks=len(samples),bearings=56,ok=not findings,
             min_axial=min(q[2] for q in samples),max_axial=max(q[2] for q in samples),
             max_radial=max(q[3] for q in samples),issues=findings)
Path(sys.argv[-1]).write_text(json.dumps(results,indent=1)+'\n')
if findings:raise ValueError('Inspect the listed cone joints')
