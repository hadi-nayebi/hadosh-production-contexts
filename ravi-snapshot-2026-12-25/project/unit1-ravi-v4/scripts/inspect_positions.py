import bpy
from mathutils import Vector
sc=bpy.context.scene
print("SCENE",sc.name,sc.frame_start,sc.frame_end,sc.render.engine,sc.cycles.samples, sc.camera.name)
for o in sorted(sc.objects,key=lambda o:o.name):
    if o.parent is None or o.name.startswith(('B00','Book','Binding','CRT','Terminal','Camera','Screen','Display')):
        bb=[o.matrix_world@Vector(c) for c in o.bound_box] if o.type in('MESH','CURVE','FONT') else []
        lo=[round(min(v[i] for v in bb),2) for i in range(3)] if bb else ''
        hi=[round(max(v[i] for v in bb),2) for i in range(3)] if bb else ''
        print(o.name,'|',o.type,'| parent=',o.parent.name if o.parent else None,'| world=',[round(x,3) for x in o.matrix_world.translation],lo,hi)
