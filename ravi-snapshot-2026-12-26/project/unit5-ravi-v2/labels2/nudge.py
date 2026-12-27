import bpy,os,json
from bpy_extras.object_utils import world_to_camera_view as w2c
from mathutils import Vector
sc=bpy.context.scene; cam=sc.camera
W=bpy.data.objects['Axis word speed']; P=bpy.data.objects['Axis pill speed']
def top(o,f):
    sc.frame_set(f); dg=bpy.context.evaluated_depsgraph_get(); eo=o.evaluated_get(dg)
    if eo.color[3]<=1e-5: return None
    return min((1-w2c(sc,cam,eo.matrix_world@Vector(c)).y)*720 for c in eo.bound_box)
tops={f:top(P,f) for f in range(380,1100,5)}
vis={f:t for f,t in tops.items() if t is not None}
fmin=min(vis,key=vis.get)
print('N visible',min(vis),max(vis),'min top',fmin,round(vis[fmin],1))
# location animated?
keyed=[fc.data_path for fc in P.animation_data.action.fcurves if fc.data_path=='location']
print('N loc keyed',bool(keyed),'parent',P.parent and P.parent.name)
# screen px per world unit along -Z at fmin
sc.frame_set(fmin); dg=bpy.context.evaluated_depsgraph_get(); m=P.evaluated_get(dg).matrix_world.translation
a=(1-w2c(sc,cam,m).y)*720; b=(1-w2c(sc,cam,m-Vector((0,0,1e-3))).y)*720
pxu=(b-a)/1e-3
shift=float(os.environ.get('SHIFT_PX','7'))
dz=shift/pxu
for o in (W,P):
    ks=[fc for fc in o.animation_data.action.fcurves if fc.data_path=='location' and fc.array_index==2]
    if ks:
        for k in ks[0].keyframe_points: k.co.y-=dz; k.handle_left.y-=dz; k.handle_right.y-=dz
        ks[0].update()
    else: o.location.z-=dz
tops2={f:top(P,f) for f in vis}
print('N after min top',round(min(t for t in tops2.values() if t is not None),1),'dz',dz,'px/unit',round(pxu,1))
json.dump(dict(min_frame=fmin,top_before=vis[fmin],dz=dz,shift_px=shift,first=min(vis),last=max(vis)),open('labels2/nudge.json','w'))
bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath('project/Direction-05-Ravi-v2-labels2.blend'))
