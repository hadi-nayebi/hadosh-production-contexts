import bpy
from mathutils import Vector
sc=bpy.context.scene
for f in (80,245):
    sc.frame_set(f)
    root=bpy.data.objects['Dictionary | lift or move this root']
    pts=[]
    for o in root.children_recursive:
        if o.type=='MESH' and o.visible_get():
            dg=o.evaluated_get(bpy.context.evaluated_depsgraph_get())
            me=dg.to_mesh()
            pts+= [o.matrix_world@v.co for v in me.vertices]
            dg.to_mesh_clear()
    xs=[p.x for p in pts]; ys=[p.y for p in pts]; zs=[p.z for p in pts]
    print('frame',f,'book bounds',round(min(xs),2),round(max(xs),2),round(min(ys),2),round(max(ys),2),round(min(zs),3),round(max(zs),3))
    # top surface near center
    cx=(min(xs)+max(xs))/2; cy=(min(ys)+max(ys))/2
    near=[p.z for p in pts if abs(p.x-cx)<.5 and abs(p.y-cy)<.3]
    print(' center',round(cx,2),round(cy,2),'z near center max',round(max(near),3) if near else None)
    for side in (-1,1):
        px=cx+side*0.7
        near=[p.z for p in pts if abs(p.x-px)<.2 and abs(p.y-cy)<.2]
        print(' page',side,round(px,2),'zmax',round(max(near),3) if near else None)
g=bpy.data.objects['CRT | glass']
print('glass matrix', [list(map(lambda x:round(x,3),r)) for r in g.matrix_world])
me=g.data
import statistics
n=Vector((0,0,0))
for p in me.polygons: n+=p.normal*p.area
print('glass avg local normal',n.normalized(), 'world', (g.matrix_world.to_3x3()@n).normalized())
for name in ('B001 | Words','B001 | Numbers','B002 | English','B003 | First numbers'):
    o=bpy.data.objects[name]
    print(name, dict(launch=o.get('launch_frame'),arrival=o.get('arrival_frame'),contacts=list(o.get('contact_frames',[])),arc=o.get('arc_height')))
    act=o.animation_data.action
    for fc in act.fcurves:
        ks=[k.co.x for k in fc.keyframe_points]
        print('  ',fc.data_path,fc.array_index,len(ks),min(ks),max(ks))
    sc.frame_set(int(o['launch_frame'])); print('  launch pos',tuple(round(x,3) for x in o.matrix_world.translation))
cam=sc.camera; print('cam', cam.location, cam.rotation_euler)
