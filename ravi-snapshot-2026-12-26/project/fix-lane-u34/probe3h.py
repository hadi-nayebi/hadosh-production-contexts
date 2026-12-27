import bpy
from mathutils import Vector
s=bpy.context.scene;O=bpy.data.objects
for name in ('Arrowhead','Arrowhead.001'):
    o=O.get(name)
    if o: print(name,o.parent.name if o.parent else None,'dims',[round(x,3) for x in o.dimensions],'wsc',[round(x,3) for x in o.matrix_world.to_scale()])
for k in ('galleon','houseboat'):
    o=[x for x in O if x.type=='MESH' and x.parent and x.parent.name=='Head | '+k][0]
    print(k,o.name,'loc',[round(v,3) for v in o.location],'rot',[round(v,3) for v in o.rotation_euler],'scale',[round(v,3) for v in o.scale])
    vs=[v.co for v in o.data.vertices]
    for i in range(3): print('  axis',i,'min',round(min(v[i] for v in vs),4),'max',round(max(v[i] for v in vs),4))
    print('  parent loc',[round(v,3) for v in o.parent.location],'rot',[round(v,3) for v in o.parent.rotation_euler])
# B023 axis heads: objects named Arrowhead* not under Head |
for o in O:
    if o.name.startswith('Arrowhead') and not (o.parent and o.parent.name.startswith('Head | ')):
        print('AH',o.name,o.parent.name if o.parent else None,'dims',[round(x,3) for x in o.dimensions],
              'cen',[round(v,3) for v in sum([o.matrix_world@Vector(c) for c in o.bound_box],Vector())/8])
