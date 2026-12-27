import bpy,json,math
from mathutils import Vector
from bpy_extras.object_utils import world_to_camera_view as w2c
s=bpy.context.scene;O=bpy.data.objects;W,H=1280,720
def rect(o):
    pts=[]
    for ob in [o]+list(o.children_recursive):
        if ob.type in('MESH','CURVE','FONT') and ob.matrix_world.to_scale().length>1e-4 and not ob.hide_render:
            for c in ob.bound_box:
                p=w2c(s,s.camera,ob.matrix_world@Vector(c)); pts.append((p.x*W,(1-p.y)*H))
    if not pts: return None
    xs=[p[0] for p in pts];ys=[p[1] for p in pts]
    return [min(xs),min(ys),max(xs),max(ys)]
def gap(a,b):
    if not a or not b: return 999
    dx=max(a[0]-b[2],b[0]-a[2]); dy=max(a[1]-b[3],b[1]-a[3]); return max(dx,dy)
# SB card vs heads/pins every frame 1-280
worst={}
for f in range(1,281):
    s.frame_set(f); r=rect(O['Rim | speedboat'])
    for n in ('Head | yacht','Map pin | yacht','Head | hovercraft','Map pin | hovercraft','Head | galleon','Map pin | galleon'):
        g=gap(r,rect(O[n]))
        if n not in worst or g<worst[n][0]: worst[n]=(round(g,1),f)
print('SBWORST',json.dumps(worst))
# cutter every frame 982-1295
worst={}
for f in range(982,1296):
    s.frame_set(f); r=rect(O['B043 | Patrol course'])
    for n in ('Head | houseboat','Map pin | houseboat','Rim | cutter','Rim | houseboat'):
        g=gap(r,rect(O[n]))
        if n not in worst or g<worst[n][0]: worst[n]=(round(g,1),f)
print('CUWORST',json.dumps(worst))
# register every frame 1530-1610: indicator vs bracket and SPEED ink
worst={}
for f in range(1530,1611):
    s.frame_set(f); r=rect(O['Indicator | FOURTH'])
    for n in ('Bracket.001','Ink | SPEED.001','Ink | ?'):
        g=gap(r,rect(O[n]))
        if n not in worst or g<worst[n][0]: worst[n]=(round(g,1),f)
print('REGWORST',json.dumps(worst))
# grid life + hub heights
g=[o for o in O if o.name.startswith('B037 | Parallel to size')][0]
for f in (504,545,1000,1500,1845,1855,1862,1900,1962):
    s.frame_set(f)
    print('GRID',f,'alpha',round(g.color[3],3),'scale',[round(v,3) for v in g.matrix_world.to_scale()],
          'susp_z',round(O['B037 | Suspended XY'].matrix_world.translation.z,4),
          'traygrid_z',round(O['Grid • size and history'].matrix_world.translation.z,4))
for f in (1,60,93,128,150,190):
    s.frame_set(f)
    print('HUB',f,'susp',[round(v,4) for v in O['B037 | Suspended XY'].matrix_world.translation],
          'tray',[round(v,4) for v in O['Grid • size and history'].matrix_world.translation])
# end pose for J18
s.frame_set(1962)
sh=[o for o in O if o.name.startswith('Shaft | ')]
print('END cam',[round(v,3) for v in s.camera.matrix_world.translation],
      'susp',[round(v,3) for v in O['B037 | Suspended XY'].matrix_world.translation],
      'shaft0',[round(v,3) for v in sh[0].matrix_world.translation],sh[0].name)
print('DONE')
