"""Find a supporting plane for the photograph across the raised dictionary spine."""
from mathutils import Vector,Euler
from bpy_extras.object_utils import world_to_camera_view as project
import math
def apply(s):
    # Check the actual binding profile and brass bands, not only the cover bounds.
    import bpy
    keep=s.frame_current
    s.frame_set(3011)
    o=s.objects
    obj=o['B033 | Photograph']
    board=o['Dictionary | Right board']
    p,q=[board.matrix_world @ Vector(board.bound_box[i]) for i in (0,2)]
    y=(q-p).normalized(); x=Vector((y.y,-y.x,0))
    rim=o['Photo | rim']
    local=[rim.matrix_local @ Vector(c) for c in rim.bound_box]
    w=max(c.x for c in local)
    bottom=min(c.z for c in local)
    scale=obj.animation_data.action.fcurves.find('scale',index=0).evaluate(3011)
    corners={}
    dg=bpy.context.evaluated_depsgraph_get()
    for inst in dg.object_instances:
        a=inst.object
        if a.type!='MESH' or a.hide_render or not a.name.startswith(('Dictionary |','Spine |','Binding |','Cover |','B008 | Tray • fluted stoneware')):continue
        pts=[]
        for vert in a.data.vertices:
            pos=inst.matrix_world@vert.co
            px=(pos-p).dot(x); py=(pos-p).dot(y)
            if -.7<px<.5 and -.5<py<.62 and pos.z>.084:
                pts.append((px,py,pos.z))
        if pts:corners[a.name]=pts
    labels={}
    for name in ('canoe','kayak','coracle','longship'):
        a=o['Rim | '+name]
        uv=[project(s,s.camera,a.matrix_world @ Vector(c))for c in a.bound_box]
        labels[name]=(min(v.x for v in uv),max(v.y for v in uv))
    poses=[]
    for ix in range(53,77):
        X=ix*.01
        slope,who,xx,yy,zz=max(((z-.083)/(X-u),n,u,v,z) for n,pts in corners.items() for u,v,z in pts)
        theta=math.atan(slope)
        rot=Euler((0,theta,math.atan2(x.y,x.x)),'XYZ').to_quaternion()
        for F in range(85,106):
            factor=F*.01
            k=scale*factor
            overlap=2*w*k-(X-xx)/math.cos(theta)
            if overlap<.025:continue
            for iy in range(2,22,2):
                Y=iy*.01
                anchor=p+x*X+y*Y;anchor.z=.085
                pos=anchor-rot@Vector((w*k,0,bottom*k))
                uv=[project(s,s.camera,pos+rot@(c*k))for c in local]
                l=min(v.x for v in uv); r=max(v.x for v in uv); t=max(v.y for v in uv); b=min(v.y for v in uv)
                gap=min(max(1280*(L-r),720*(b-T)) for L,T in labels.values())
                if l<.021 or t>.977 or gap<9:continue
                merit=min(r-l,.204)*48 + min(t-b,.26)*10 -abs(Y-.09)*2-abs(overlap-.072)*5-.2*theta
                poses.append((merit,(X,Y,who,xx,yy,zz,theta,factor,overlap,(l,r,b,t),gap),rot,pos,factor))
    assert poses,[(n,max(t[0]for t in pts),max(t[2]for t in pts))for n,pts in corners.items()]
    _,info,rot,pos,factor=max(poses,key=lambda row:row[0])
    print('SEAT',info,flush=True)
    obj.rotation_mode='QUATERNION';obj.rotation_quaternion=rot;obj.location=pos
    obj.delta_scale=(factor,)*3
    bpy.context.view_layer.update()
    z=rot@Vector((0,0,1))
    for name,pts in corners.items():
        distances=[]
        for u,v,h in pts:
            a=p+x*u+y*v;a.z=h
            distances.append((pos-a).dot(z)+bottom*scale*factor)
        assert min(distances)>.0001,(name,min(distances))
    s.frame_set(keep)
