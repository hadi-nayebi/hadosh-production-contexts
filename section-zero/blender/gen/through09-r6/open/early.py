import bpy,json,sys
from mathutils import Vector
from bpy_extras.object_utils import world_to_camera_view
from pathlib import Path
s=bpy.context.scene
i=3 if s.frame_end==4084 else 4
r=Path(__file__).resolve().parent
fs=sorted(set(json.load(open(r/f'Chapter-1/inputs/cadence/unit-0{i}-R5.json'))))
pins=[p for p in s.objects if p.parent and p.parent.name.startswith('Map pin | ') and p.name.startswith('Porcelain pin')]
if i==3:
 pins+=[s.objects['Porcelain pin.%03d'%i] for i in (43,44,46,47,49,50,62,63,65,66)]
 fs=[n for n in fs if 1300<=n<=2605]
print([(o.name,o.parent.name,o.data.name) for o in pins[:4]],flush=True)
print('extra',[(o.name,o.parent.name if o.parent else '') for o in s.objects if 'pin' in o.name.lower() and o.type=='MESH' and o not in pins][:30])
print('pics',[(o.name,o.size[:]) for o in bpy.data.images][:15])
print('fps',len(fs))
a={}
for frame in fs:
 s.frame_set(frame)
 row={}
 for p in pins:
  if p.hide_render or p.color[3]<.001 or max(p.matrix_world.to_scale())<.0001:continue
  if p.parent.name.startswith('B022'):
   head=s.objects['Head | '+p.parent.name.split()[-1].split('.')[0]]
   if head.hide_render or max(head.matrix_world.to_scale())<.001:continue
  v=p.matrix_world.translation
  u=world_to_camera_view(s,s.camera,v)
  if u.z<=0 or not (-.04<u.x<1.04 and -.05<u.y<1.05):continue
  z=s.camera.data.lens*960/s.camera.data.sensor_width*max(p.dimensions)*.5/u.z
  if z<.4:continue
  row[p.name]=[round(u.x*960,2),round(540*(1-u.y),2),round(z,2),round(p.color[3],2)]
 if row:a[frame]=row
print('total',len(a),min(a),max(a))
for f in list(a)[::max(len(a)//10,1)]:print(f,len(a[f]),list(a[f].items())[:2])
(r/f'early{i}.json').write_text(json.dumps(a))
