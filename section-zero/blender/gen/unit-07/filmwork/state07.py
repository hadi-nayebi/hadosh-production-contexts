"""Fingerprint visible animation inputs on every requested frame of the Blender scene.
Includes live poses, lettering and deformed strokes. Compare together with RGB renders.
"""
import sys,bpy,hashlib,json,struct,math
from pathlib import Path
a,b,path=sys.argv[sys.argv.index('--')+1:]
s=bpy.context.scene;c=s.camera
s.view_layers[0].layer_collection.children["Origin grid"].exclude=False
objects=sorted((o for o in s.objects if o.type not in ('CAMERA','EMPTY')),key=lambda o:o.name)
def matrix(o):return [x for row in o.matrix_world for x in row]
def state():
 rows=[['camera',*matrix(c),c.data.lens,c.data.shift_x,c.data.shift_y]]
 for o in objects:
  if o.hide_render or o.color[3]<=.000001:continue
  row=[o.name,*matrix(o),*o.color]
  if o.type=='FONT':row.extend([o.data.body,o.data.font.name])
  if o.type=='CURVE' and '|' in o.name and o.name.startswith(('Compare component','Family bracket','Home ')):
   row.extend([o.data.bevel_factor_end,o.data.bevel_depth])
   for sp in o.data.splines:
    for p in sp.points:row.extend(p.co)
    for p in sp.bezier_points:row.extend([*p.co,*p.handle_left,*p.handle_right])
  rows.append(row)
 return rows
r={}
for f in range(int(a),int(b)+1):
 s.frame_set(f)
 row=state()
 block=json.dumps(row,separators=(',',':'),ensure_ascii=False,allow_nan=False).encode()
 r[f]=hashlib.sha256(block).hexdigest()
Path(path).write_text(json.dumps(r,indent=1)+'\n')
print('EVALUATED',len(r),'frames',path)
