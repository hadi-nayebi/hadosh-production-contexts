import bpy,json
from mathutils import Vector
from bpy_extras.object_utils import world_to_camera_view as w2c
s=bpy.context.scene;O=bpy.data.objects;W,H=1280,720
def rect(o):
    pts=[]
    objs=[o]+[c for c in o.children_recursive]
    for ob in objs:
        if ob.type in('MESH','CURVE','FONT') and ob.matrix_world.to_scale().length>1e-4 and not ob.hide_render:
            for c in ob.bound_box:
                p=w2c(s,s.camera,ob.matrix_world@Vector(c)); pts.append((p.x*W,(1-p.y)*H))
    if not pts: return None
    xs=[p[0] for p in pts];ys=[p[1] for p in pts]
    return [round(min(xs)),round(min(ys)),round(max(xs)),round(max(ys))]
def wp(o): return [round(v,3) for v in o.matrix_world.translation]
out={}
s.frame_set(1500)
for n in ['B045 | Shared corner','Speed | Rail','Size | Rail','History | Rail','B036 | Speed axis','Coordinate register','B045 | Speed']:
    out[n]=(wp(O[n]),rect(O[n]))
out['speedaxis_children']=[c.name for c in O['B036 | Speed axis'].children_recursive][:20]
reg={}
for f in range(1530,1612,4):
    s.frame_set(f)
    reg[f]={n:rect(O[n]) for n in ['Indicator | FOURTH','Bracket.001','Ink | SPEED.001','Ink | ?','Ink | ,.005','Ink | ,.004','Ink | ,.003','Coordinate ink','B046 | A fourth value']}
out['reg']=reg
sb={}
for f in [1,21,57,89,121,153,185,217,233]:
    s.frame_set(f)
    sb[f]={n:rect(O[n]) for n in ['Rim | speedboat','Head | yacht','Map pin | yacht','Head | hovercraft','Map pin | hovercraft','Head | galleon','Map pin | galleon','Rim | yacht','Rim | hovercraft','Rim | galleon']}
    sb[f]['wp_word']=wp(O['Word | speedboat'])
out['sb']=sb
cu={}
for f in [989,1040,1101,1200,1281]:
    s.frame_set(f)
    cu[f]={n:rect(O[n]) for n in ['B043 | Patrol course','Head | houseboat','Map pin | houseboat','Shaft | houseboat','Rim | houseboat','Head | cutter','Map pin | cutter','Shaft | cutter','Rim | cutter','Function | Patrol']}
    cu[f]['wp_patrol']=wp(O['B043 | Patrol course']); cu[f]['wp_pin']=wp(O['Map pin | cutter']); cu[f]['wp_hb']=wp(O['Map pin | houseboat'])
out['cu']=cu
out['patrol_children']=[(c.name,c.type) for c in O['B043 | Patrol course'].children_recursive][:30]
json.dump(out,open('probe4.json','w'),indent=0);print("DONE")
