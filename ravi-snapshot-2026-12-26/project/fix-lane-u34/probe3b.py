import bpy
from mathutils import Vector
s=bpy.context.scene;O=bpy.data.objects
for f in (445,500,600,700,876,1100):
    s.frame_set(f)
    for name in ('Arrowhead','Arrowhead.001'):
        o=O[name]; bb=[o.matrix_world@Vector(c) for c in o.bound_box]
        print(f,name,'par',o.parent.name,'dims',[round(x,3) for x in o.dimensions],
              'cen',[round(v,3) for v in sum(bb,Vector())/8],'zmin',round(min(v.z for v in bb),3),
              'wsc',[round(v,3) for v in o.matrix_world.to_scale()])
    # history rod width: objects under B023
for o in O:
    if o.parent and o.parent.name.startswith('B023'):
        print('B023 child',o.name,o.type,'dims',[round(x,3) for x in o.dimensions])
