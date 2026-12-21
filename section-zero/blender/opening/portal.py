"""Unit 4. One dolly from the tray to the light inside the terminal."""
import bpy
from mathutils import Vector
import studio as h

def _smooth(t):
    t=max(0.,min(t,1.))
    return t*t*t*(10.-15.*t+6.*t*t)

def _travel(t):
    # Integrate a smooth velocity ramp. Leave a little forward velocity for B049.
    def ramp(x,w):
        if x<=0: return 0.
        if x>=w:return x-w*.5
        v=x/w
        return w*(v*v*v-.5*v*v*v*v)
    return (ramp(t,.61)-.51*ramp(t-.73,.27))/(1-.61*.5-.51*.27*.5)

def _key(obj,attr,value,f):
    setattr(obj,attr,value)
    obj.keyframe_insert(attr,frame=f)

def _visible(obj,f,visible):
    for prop in ('hide_render','hide_viewport'):
        _key(obj,prop,visible,f-1)
        _key(obj,prop,not visible,f)

def _linear(ob,lo,hi):
    for curve in ob.animation_data.action.fcurves:
        for k in curve.keyframe_points:
            if lo-.1 <= k.co.x <= hi+.1:k.interpolation='LINEAR'

def _field(reference,lo,span):
    # One distance profile for the phosphor image and the actual inner chamber.
    m,n,link,out=h.surf('B048 | Glow in deep teal')
    m.diffuse_color=h.color('#0A242C')
    p=n.new('ShaderNodeTexCoord');p.object=reference;p.location=(-970,170)
    mask=n.new('ShaderNodeVectorMath');mask.operation='MULTIPLY'
    mask.inputs[1].default_value=(1,0,1);mask.location=(-780,170)
    r=n.new('ShaderNodeVectorMath');r.operation='LENGTH';r.location=(-580,170)
    link(p.outputs['Object'],mask.inputs[0]);link(mask.outputs[0],r.inputs[0])
    stops=((0.,'#FFF2BD'),(.008,'#FFE7A1'),(.0097,'#FFD56B'),(.010,'#FFBA3D'),
           (.0112,'#D98035'),(.013,'#B8642B'),(.018,'#7F512F'),(.027,'#594232'),
           (.043,'#31403B'),(.077,'#19393B'),(.145,'#0D3137'),(.29,'#09262D'),
           (.5,'#071F28'),(.78,'#051922'),(1.,'#051720'))
    grad=n.new('ShaderNodeValToRGB');grad.location=(-370,165)
    ramp=grad.color_ramp
    ramp.interpolation='LINEAR'
    for i,(v,c) in enumerate(stops):
        a=(ramp.elements[0] if i==0 else ramp.elements[-1] if i==len(stops)-1 else ramp.elements.new(v))
        a.color=h.color(c)
    link(r.outputs['Value'],grad.inputs[0])
    mix=n.new('ShaderNodeMixRGB');mix.location=(-64,115)
    link(grad.outputs[0],mix.inputs[2])
    mix.inputs[1].default_value=tuple(c*.58 for c in h.color('#17433d')[:3])+(1.,)
    for t,x in [(.21,0),(.51,1)]:
        _key(mix.inputs[0],'default_value',x,lo+round(t*span))
    emission=n.new('ShaderNodeEmission');emission.location=(192,145)
    link(mix.outputs[0],emission.inputs[0]);link(emission.outputs[0],out.inputs[0])
    return m

def build(scene,start,end):
    """The incoming neutral pose belongs to the preceding map. End is inclusive."""
    span=end-start
    if span<48: raise ValueError('The terminal move needs at least 49 frames.')
    cam=scene.camera
    h.coll('B048  •  Inside the computer')
    screen=scene.objects['CRT | glass']
    bpy.context.view_layer.update()
    mat=screen.matrix_world.copy()
    front=-.018
    center=mat @ Vector((0,front,0))
    normal=mat.to_quaternion() @ Vector((0,-1,0))
    import move
    eye=Vector(move.LOW)
    aim=Vector(move.TARGET)
    d0=normal.dot(eye-center)
    offset=eye-center-d0*normal
    depth=1.29
    # The emissive glass is a second skin over the locked workshop prop.
    # It projects a point 1.29 units inside the case. Once the entire bezel
    # has passed out of view, open the aperture onto the real chamber below.
    focus=h.empty('B048 | Phosphor projection',(0,front,0),screen)
    field=_field(focus,start,span)
    skin=h.obj('B048 | Phosphor',screen.data.copy(),(0,-.003,0),None,screen)
    skin.data.materials.clear();skin.data.materials.append(field)
    skin.visible_shadow=False
    _visible(skin,start+round(.19*span),True)
    switch=None
    for f in range(start,end+1):
        t=(f-start)/span
        d=d0-(d0+.275)*_travel(t)
        # Pan the sight line early enough that the viewer can read the whole CRT.
        off=1-_smooth((t-.085)/.555)
        loc=center+normal*d+offset*off
        target=aim.lerp(center,_smooth((t-.072)/.51))
        axis=target-loc if t<.65 else -normal
        if f==start:loc=eye;axis=aim-eye
        _key(cam,'location',loc,f)
        _key(cam,'rotation_euler',axis.to_track_quat('-Z','Y').to_euler(),f)
        if switch is None and d<.49:
            switch=f
        if switch is None:
            _key(focus,'scale',(d/(d+depth),)*3,f)
    _linear(cam,start,end)
    _linear(focus,start,end)
    # In the aperture the projection plane and the real inner light are
    # exactly co-registered in camera space. No camera cut or lens change.
    _visible(skin,switch,False)
    _key(focus,'scale',(1.,)*3,switch)
    for name in ('glass','face gasket','screen surround','bevel lip',
                 'shadow recess','cream housing','shell gasket','tapered rear hood'):
        _visible(scene.objects['CRT | '+name],switch,False)
    # Clear the zero-scale echoes whose mathematical origin lies on the axis.
    for ob in screen.children_recursive:
        if ob.type in ('MESH','FONT','CURVE') and not ob.name.startswith('B048 |'):
            _visible(ob,start+round(.19*span),False)
    target=h.mesh('B048 | Interior',[(-1.2,0,-.7),(1.2,0,-.7),(1.2,0,.7),(-1.2,0,.7)],
                  [(0,1,2,3)],(0,front+depth,0),field,screen)
    target.visible_shadow=False
    _visible(target,switch,True)
    target['projection_frame']=switch
    target['origin_depth']=depth
    target['exit_step']=(d0+.275)*(_travel(1.)-_travel(1.-1/span))
    return target
