import sys,bpy,json,math
from bpy_extras.object_utils import world_to_camera_view
from mathutils import Vector
s=bpy.context.scene
r=s.render
print("GRID",s['grid_done'],[l.name for l in s.view_layers])
obs=s.objects
b=[o for o in obs if o.name.startswith(('Focus | ','Carried light ','Carried halo ','Depart ','Find the step'))]
print('TIPS',len(b))
rows={}
def xy(p): 
 a=world_to_camera_view(s,s.camera,p)
 return (1280*a.x,720*(1-a.y))
for f in range(1660,2174):
 s.frame_set(f)
 active=[o for o in b if not o.hide_render and o.color[3]>.000001]
 if not active:continue
 corners=[xy(o.matrix_world@Vector(k)) for o in active for k in o.bound_box]
 x,y=zip(*corners)
 left=max(0, math.floor(min(x))-10);top=max(0, math.floor(min(y))-10);right=min(1280, math.ceil(max(x))+10);bottom=min(720, math.ceil(max(y))+10)
 rows[f]=(left,top,right,bottom)
 if f%30==0:print(f,rows[f],len(active),active[0].name)
print('RANGE',min(rows),max(rows),len(rows))
open('../../bounds.json','w').write(json.dumps(rows))
