import bpy,json
from mathutils import Vector
s=bpy.context.scene;O=bpy.data.objects
teth,word,pin=O['B035 | Tether'],O['Word | speedboat'],O['Map pin | speedboat']
ANCH=Vector((-0.275,0.075,-0.043))
worst=0; wf=None
for f in range(2600,4085):
    s.frame_set(f)
    a=word.matrix_world@ANCH
    d=(teth.matrix_world.translation-a).length
    if d>worst: worst,wf=d,f
print('TETHER anchor worst',round(worst,6),'at',wf)
for f in (2600,2700,3760,3800,4084):
    s.frame_set(f)
    end=teth.matrix_world@Vector((1,0,0))
    print('TETH',f,'end',[round(v,3) for v in end],'pin',[round(v,3) for v in pin.matrix_world.translation],
          'len',round(teth.scale.x,3))
s.frame_set(4084)
for o in O:
    if o.type=='MESH' and o.parent and o.parent.name.startswith('Head | ') and not o.name.startswith('Clear'):
        bb=[o.matrix_world@Vector(c) for c in o.bound_box]
        print('HEAD',o.parent.name[7:],'zmin',round(min(v.z for v in bb),4),'dims',[round(x,3) for x in o.dimensions])
print('THREADS',{o.name:o.visible_shadow for o in O if o.name.startswith('Leader thread')})
print('GRIDZ',round(O['Grid • size and history'].matrix_world.translation.z,4))
print('DONE')
