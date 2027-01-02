"""The shared higher-dimensional direction comes into view as the fleet folds.

The tiny bend remains part of each bearing. During the alignment, the
coincident first segments of the thirteen curves give way to the one shared
construction line. All dimensions below are measured on the held view.
"""
from math import pi, sin, cos, atan2
import bpy
from mathutils import Vector, Quaternion
from bpy_extras.object_utils import world_to_camera_view
import motion
from animate import visible,channel

GUIDE = (1711,1716,1894,1899)
CAPTION = (1715,1728,1872,1886)
WORDING = 'perpendicular to all three'
DASH, GAP, DIAMETER = 21., 13., 3.55
WORD_HEIGHT = 43.
TIP_CUES = (1716,1733,1878,1893)
TIPS = {
    'longship': ('RIGHT',-20.,9.),
    'hovercraft': ('LEFT',20.,3.),
    'houseboat': ('LEFT',14.,-23.),
}

V = Vector

def _project(s,p):
    pos=world_to_camera_view(s,s.camera,p)
    if pos.z<=0:raise ValueError('Guide left the forward view')
    return V((s.render.resolution_x*pos.x,s.render.resolution_y*pos.y)),pos.z

def _space(s,xy,distance):
    data=s.camera.data
    width=data.sensor_width*distance/data.lens
    center=V((s.render.resolution_x/2,s.render.resolution_y/2))
    p=(xy-center)*width/s.render.resolution_x
    v=V((p.x+width*data.shift_x,p.y+width*data.shift_y,-distance))
    return s.camera.matrix_world.normalized()@v

def _mesh(s,run,a,b):
    """Build real disconnected rods. Perspective division determines each gap."""
    A,za=_project(s,a)
    B,zb=_project(s,b)
    length=(B-A).length
    mat=run.active_material
    matrix=run.matrix_world
    inv=matrix.inverted()
    axis=(b-a).normalized()
    x=axis.orthogonal().normalized()
    y=axis.cross(x).normalized()
    v=[]; faces=[]
    def ring(along):
        u=1-along/length
        t=u*za/(zb+(za-zb)*u)
        radius=DIAMETER/2*((1-t)*za+zb*t)*s.camera.data.sensor_width/(s.camera.data.lens*s.render.resolution_x)
        center=a+(b-a)*t
        for j in range(12):
            angle=2*pi*j/12
            v.append(tuple(inv@(center+(x*cos(angle)+y*sin(angle))*radius)))
    for i in range(int(length/(DASH+GAP))+1):
        offset=i*(DASH+GAP)
        if offset>=length:break
        base=len(v)
        ring(min(length,offset+DASH))
        ring(offset)
        for j in range(12):
            k=(j+1)%12
            faces.append((base+j,base+k,base+k+12,base+j+12))
        faces.append(tuple(reversed(range(base,base+12))))
        faces.append(tuple(range(base+12,base+24)))
    mesh=bpy.data.meshes.new('Common direction · interrupted construction')
    mesh.from_pydata(v,[],faces)
    mesh.materials.append(mat)
    mesh.update()
    run.data=mesh
    run['dash_px']=DASH
    run['gap_px']=GAP
    return A,B

def _type(s,run,ident,body,center,color,clock,size,align='CENTER',angle=0.):
    d=.115
    text=bpy.data.curves.new(ident,'FONT')
    text.font=bpy.data.fonts['Lora Bold']
    text.align_x=align
    text.align_y='CENTER'
    text.resolution_u=12
    text.size=size*d*s.camera.data.sensor_width/(s.render.resolution_x*s.camera.data.lens)
    text.body=body
    text.materials.append(run.active_material)
    label=bpy.data.objects.new('Type | '+ident,text)
    run.users_collection[0].objects.link(label)
    label.rotation_mode='QUATERNION'
    label.rotation_quaternion=s.camera.matrix_world.to_quaternion()@Quaternion((0,0,1),angle)
    label.location=_space(s,center,d)
    label.color=color
    a,b,c,e=clock
    visible(label,[(a,e)])
    channel(label,'color',3,[(a,0),(b,1),(c,1),(e,0)])
    return label

def _caption(s,run,A,B):
    unit=(B-A).normalized()
    center=V((274.,A.y+unit.y*(274.-A.x)/unit.x))
    center+=V((unit.y,-unit.x))*43
    label=_type(s,run,'fourth direction',WORDING,center,(1.,.758,.383,1.),
                CAPTION,WORD_HEIGHT,angle=atan2(unit.y,unit.x))
    label['reference']=run.name
    label['dimensions']='size, history, speed'
    for name,(align,x,y) in TIPS.items():
        tip=s.objects['arrow/boat.'+name+'/head']
        at,_=_project(s,tip.matrix_world.translation)
        title=_type(s,run,'local '+name,name,at+V((x,y)),tuple(tip.color),TIP_CUES,45.,align)
        title['reference']=tip.name

def install(scene,cfg):
    before=scene.frame_current
    start,inplace,leave,end=GUIDE
    scene.frame_set(inplace)
    run=scene.objects['Common run']
    a=run.matrix_world.translation
    b=run.matrix_world@V((0,0,1))
    assert (a-V(motion.COMMON)).length<1.e-5
    A,B=_mesh(scene,run,a,b)
    _caption(scene,run,A,B)
    for name in motion.BOATS:
        curve=scene.objects['arrow/boat.'+name+'/bend'].data
        knots=curve.splines[0].bezier_points
        assert len(knots)==4 and (knots[1].co-b).length<1.e-5
        curve.bevel_factor_mapping_start='RESOLUTION'
        # One of three cubic spans coincides with the shared guide. Withdraw
        # it while the dashes resolve, then restore the full length to unfold.
        channel(curve,'bevel_factor_start',0,[(start-1,0),(start,.095),(start+1,.195),
                (start+2,.254),(start+3,.295),(start+4,.322),(inplace,1/3),
                (leave,1/3),(end-4,.322),(end-3,.295),(end-2,.254),(end-1,.195),(end,.095),(end+1,0)])
    scene.frame_set(before)
