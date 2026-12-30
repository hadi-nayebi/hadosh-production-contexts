"""Chapter 3 drawing controls. The dinghy speaks seconds. Scene keys use chapter frames."""
import bpy, math
from pathlib import Path
from mathutils import Vector as V, Matrix, Quaternion
X,Y,Z = V((1,0,0)),V((0,1,0)),V((0,0,1))
ZERO=V((0,0,0))
def color(hexcode,power=1):
    return tuple((int(hexcode[i:i+2],16)/255.)**2.2*power for i in (0,2,4))
WHITE=color('fff6dc',1.18)
def initialise():
    global grp, scene, ink, profile, font
    scene=bpy.context.scene
    grp=bpy.data.collections.new("Chapter 3 • The job a word does")
    scene.collection.children.link(grp)
    profile={part:bpy.data.meshes['Concept | '+part] for part in ('Shared head','Shared shaft','Origin')}
    ink=profile['Origin'].materials[0]
    font=next((f for f in bpy.data.fonts if 'Lora' in f.name or 'Lora' in f.filepath),None)
    if font is None:
        font=bpy.data.fonts.load(str(Path(__file__).parent/'kit/fonts/Lora_700Bold.ttf'),check_existing=True)
def seconds(f):
    return (f-1)/30.
def ramp(t,a,b):
    u=max(0.,min(1.,(t-a)/(b-a)))
    return u*u*(3-2*u)
def key(o,prop,vals,mode='BEZIER',index=-1):
    for frame,v in vals:
        if index==-1:setattr(o,prop,v)
        else:getattr(o,prop)[index]=v
        o.keyframe_insert(data_path=prop,index=index,frame=frame)
    for c in o.animation_data.action.fcurves:
        if c.data_path==prop and (index==-1 or c.array_index==index):
            for k in c.keyframe_points:
                k.interpolation=mode
                if mode=='BEZIER':
                    k.handle_left_type=k.handle_right_type='AUTO_CLAMPED'
def vec(o,prop,seq):
    key(o,prop,[(round(1+30*t,5),v) for t,v in seq],'LINEAR')
def fade(a,b,c,d,w):
    return [(a,0.),(b,w),(c,w),(d,0.)]
def expose(o,env):
    a,z=env[0][0],env[-1][0]
    key(o,'color',env,index=3)
    for p in ['hide_render','hide_viewport']:
        key(o,p,[(1,True),(a,False),(z,True)],'CONSTANT')
    return o
def new(n,data,parent,pos=ZERO,col=WHITE,env=None):
    o=bpy.data.objects.new(n,data)
    grp.objects.link(o)
    o.parent=parent
    o.location=pos
    o.rotation_mode='QUATERNION'
    o.visible_shadow=False
    o.color=(*col,1.)
    if not data:o.empty_display_size=.014
    if env:expose(o,env)
    return o
def line(n,parent,paths,r,col,env):
    c=bpy.data.curves.new(n,'CURVE')
    c.dimensions='3D'
    c.bevel_depth=r
    c.bevel_resolution=1
    c.materials.append(ink)
    for pts in paths:
        p=c.splines.new('POLY')
        p.points.add(len(pts)-1)
        p.points.foreach_set('co',[v for pt in pts for v in (*pt,1)])
    return new(n,c,parent,ZERO,col,[(1+t*30,v) for t,v in env])
def label(n,parent,word,p,offset,size,col,env):
    tag=new('Tag | '+n,None,parent,p)
    tag['pixel_size']=float(size)
    tag['text']=word
    rot=tag.constraints.new('COPY_ROTATION')
    rot.target=scene.camera
    rot.owner_space=rot.target_space='WORLD'
    probe=new('Range | '+n,None,scene.camera)
    probe.constraints.new('COPY_LOCATION').target=tag
    optical=new('Optical size | '+n,None,tag)
    for i in range(3):
        d=optical.driver_add('scale',i).driver
        v=d.variables.new()
        v.name='z'
        v.type='TRANSFORMS'
        t=v.targets[0]
        t.id=probe
        t.transform_type='LOC_Z'
        t.transform_space='LOCAL_SPACE'
        for name,path,typ,owner in [('lens','lens','CAMERA',scene.camera.data),('pt','["pixel_size"]','OBJECT',tag)]:
            v=d.variables.new()
            v.name=name
            v.type='SINGLE_PROP'
            v.targets[0].id_type=typ
            v.targets[0].id=owner
            v.targets[0].data_path=path
        d.expression='max(0.00001,-z)*pt*36/(1280*lens)'
    data=bpy.data.curves.new('Lora | '+n,'FONT')
    data.font=font
    data.body=word
    data.size=1
    data.resolution_u=10
    data.align_x=data.align_y='CENTER'
    data.materials.append(ink)
    for role,sx,sy,sz,c in [('Shade',.7,-1.4,-.018,(.002,.007,.014)),('Text',0,0,0,col)]:
        new(role+' | '+n,data,optical,((offset[0]+sx)/size,(offset[1]+sy)/size,sz),c,env)
    return tag
