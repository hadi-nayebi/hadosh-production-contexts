"""B046. Project a single arc from the CRT glass to the reserved register cell.
Source control is the crest height in 1280 × 720 camera coordinates. The
camera and both physical endpoints drive the generated Blender action.
"""
from bisect import bisect_left
from mathutils import Vector
import bpy, json, math
def ease(t):
    t=min(1,max(0,t));return t*t*(3-2*t)
def projection(s):
    c=s.camera
    return c.calc_matrix_camera(bpy.context.evaluated_depsgraph_get(),x=1280,y=720)@c.matrix_world.inverted()
def xy(P,m):
    q=P@m.to_4d()
    return Vector((640+640*q.x/q.w,360-360*q.y/q.w))
def inv(P,x,y,z):
    q=P@z.to_4d()
    q.x=(x/640-1)*q.w;q.y=(1-y/360)*q.w
    return (P.inverted()@q).to_3d()
def key(o,p,v,f):
    setattr(o,p,v);o.keyframe_insert(p,frame=f)

CUE, TAKE, CREST, CONTACT = 1563, 1568, 1576, 1603
def _segment(a,b,c,d,n=160):
    a,b,c,d = map(Vector,(a,b,c,d))
    for i in range(1,n+1):
        t = i/n
        yield a*(1-t)**3+b*(3*t*(1-t)**2)+c*(3*t*t*(1-t))+d*t**3


def _track(first,last,top):
    # One crest. Tangent-matched controls on the outside of the yacht and
    # hovercraft plaques keep the question mark clear of the fixed names.
    # Bring the descent over the slot before it crosses the upper edge.
    crest = (1193.,top)
    turn = (1132.,464.)
    path = [first,*_segment(first,(1228.,325.),(1216.,top),crest)]
    count = len(path)
    path.extend(_segment(crest,(1146.,top),(1172.,420.),turn))
    path.extend(_segment(turn,(1048.,556.4),(873.,516.),last))
    lengths = [0.]
    for a,b in zip(path,path[1:]):
        lengths.append(lengths[-1]+(b-a).length)
    arc = lengths[count-1]
    total = lengths[-1]
    # Arc-length timing avoids speed changes at the control points.
    # Decelerate into the crest and use a soft stop in the new slot.
    rise,fall = CREST-TAKE,CONTACT-CREST
    slow,ramp,stop = 5.,7.,5.
    cruise = (total-arc-.5*slow*ramp)/(fall-.5*(ramp+stop))
    def smooth_area(t):
        return t**3*(1-.5*t)
    def distance(frame):
        t = frame-CREST
        if t <= 0:
            return arc+slow*t-(arc-slow*rise)*(t/rise)**2
        if t < ramp:
            return arc+slow*t+(cruise-slow)*ramp*smooth_area(t/ramp)
        if t < fall-stop:
            return arc+slow*.5*ramp+cruise*(t-.5*ramp)
        return total-stop*cruise*smooth_area((fall-t)/stop)
    for f in range(CUE,CONTACT+1):
        d = distance(max(f, TAKE))
        j = min(len(path)-1,max(1,bisect_left(lengths,d)))
        yield f,path[j-1].lerp(path[j],(d-lengths[j-1])/(lengths[j]-lengths[j-1]))


def apply(scene,top):
    o = scene.objects
    saved = scene.frame_current
    actor = o['CRT | ? · 1563 • face']
    assert actor.parent is None
    scene.frame_set(CONTACT)
    dst = o['Ink | ?'].matrix_world.copy()
    end = xy(projection(scene),dst.translation)
    depth1 = (projection(scene)@dst.translation.to_4d()).w
    scene.frame_set(TAKE)
    src = o['CRT | glass'].matrix_world@Vector((.30,-.075,-.32))
    start = xy(projection(scene),src)
    depth0 = (projection(scene)@src.to_4d()).w
    for f,point in _track(start,end,top):
        scene.frame_set(f)
        t = max(0., (f-TAKE)/(CONTACT-TAKE))
        cam = scene.camera
        eye = cam.matrix_world.translation
        # Pass in front of the plaque before landing. The target plane is
        # approached with zero depth velocity at the moment of contact.
        depth = depth1+(1-t)**2*(depth0-depth1-6.5*t)
        pos = eye.lerp(inv(projection(scene),point.x,point.y,src),depth/depth0)
        if f<=TAKE:
            pos=src
        elif f==CONTACT:
            pos=dst.translation
        rot = cam.matrix_world.to_quaternion().slerp(dst.to_quaternion(),ease((t-.82)/.18))
        size = Vector((.345/depth0,)*3).lerp(dst.to_scale()/depth1,ease(t))
        grow = (.14+.86*ease((f-CUE)/4))*(1.+.19*4*t*(1-t))
        key(actor,'location',pos,f)
        key(actor,'rotation_quaternion',rot,f)
        key(actor,'scale',size*(depth*grow),f)
    for curve in actor.animation_data.action.fcurves:
        if curve.data_path in ('scale','rotation_quaternion','location'):
            for pt in curve.keyframe_points:
                pt.interpolation='LINEAR'
    scene.frame_set(saved)
