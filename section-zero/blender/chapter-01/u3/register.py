"""Coordinate register. Only the first dimension launches from the CRT."""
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
def stage(s):
    # Continue the opening camera tilt smoothly. The lens shift supplies
    # headroom on the opening jump. The local origin angle is unchanged.
    cam=s.camera.data
    end=100
    a,b,h=(23,34,56)
    assert not cam.shift_y
    for f in range(1,end+1):
        key(cam,'shift_y',h/1280*ease((f-1)/(a-1))*ease((end-f)/(end-b)),f)
def frame_entrance(s):
    # A single camera move from the inherited tray to the established plane.
    # Open the angle early enough to include the glass behind the keyboard.
    cam=s.camera;ctrl=s.objects['Camera rig | controller']
    fc=ctrl.animation_data.action.fcurves.find('["dolly"]')
    end=fc.evaluate(170)
    for p in list(fc.keyframe_points)[::-1]:
        if p.co.x<171: fc.keyframe_points.remove(p,fast=True)
    fc.update()
    for frame,v in [(1,0),(21,19),(44,29),(83,40),(122,57),(157,end),(170,end)]:
        fc.keyframe_points.insert(frame,v)
    fc.update()
    # Protect the established camera hold against Blender's long auto
    # handle. Otherwise the dolly drifts by two degrees after the new arc.
    k=next(k for k in fc.keyframe_points if k.co.x==170)
    k.handle_right_type='FREE';k.handle_right.y=end;fc.update()
    assert all(abs(fc.evaluate(i)-end)<.0001 for i in range(170,1305))
    for frame,v in [(1,35),(21,25.5),(38,25.5),(85,28.8),(157,35),(170,35)]:
        key(cam.data,'lens',v,frame)
def paint(name,rgb,strength=1.):
    b=bpy.data.materials.new(name)
    b.diffuse_color=(*rgb,1)
    b.use_nodes=True
    graph=b.node_tree;graph.nodes.clear()
    glow=graph.nodes.new('ShaderNodeEmission');glow.inputs[0].default_value=(*rgb,1)
    glow.inputs[1].default_value=strength
    output=graph.nodes.new('ShaderNodeOutputMaterial')
    graph.links.new(glow.outputs[0],output.inputs[0])
    return b
def install(s):
    O=s.objects
    frame_entrance(s)
    # Negative values denote the earlier direction.
    form=O['Ink | 4']
    form.data=form.data.copy()
    form.data.body='1'
    form.data.name='B035 | Earlier by one'
    form.name='Ink | 1 · earlier'
    form.parent.name='Coordinates | 1 · earlier'
    ink=paint('R3 | CRT amber',(1.,.52,.111),2.0)
    rim=paint('R3 | CRT ink edge',(.002,.012,.018),.85)
    n,first,last,vanish='Ink | −5',17,55,192
    orig=O[n]
    title='CRT | −5 · 17'
    # Suppress the fixed copy until the very frame on which the jump ends.
    # On a reused number preserve the pre-existing change and reset keys.
    if orig.animation_data and orig.animation_data.action:
        cv=orig.animation_data.action.fcurves.find('hide_render')
        if cv is not None:
            for pt in list(cv.keyframe_points)[::-1]:
                if (first)<=pt.co.x<=last:cv.keyframe_points.remove(pt,fast=True)
            cv.update()
    key(orig,'hide_render',True,first)
    key(orig,'hide_render',True,last-1)
    key(orig,'hide_render',False,last)
    if vanish:key(orig,'hide_render',True,vanish)
    # Use the same individual font data, minus sign, spacing and baseline
    # as the settled character. An ink keyline keeps it legible on cream.
    def letter(suffix,mat,offset):
        data=orig.data.copy();data.materials.clear();data.materials.append(mat)
        data.offset+=offset;data.extrude=.004;data.bevel_depth=.001
        glyph=bpy.data.objects.new(title+suffix,data)
        s.collection.objects.link(glyph)
        for p in ('visible_shadow','visible_diffuse','visible_glossy','visible_transmission','visible_volume_scatter'):setattr(glyph,p,False)
        for f,v in [(1,True),(first,False),(last,True)]:
            key(glyph,'hide_render',v,f)
        return glyph
    ob=letter(' • face',ink,.004)
    edge=letter(' • edge',rim,.056)
    edge.parent=ob;edge.location=(0,0,-.022)
    ob.rotation_mode='QUATERNION'
    # Let the original glyph settle without moving its neighbours.
    for f,h in [(last-1,1.),(last,1.),(last+3,1.112),(last+8,1.)]:
        key(orig,'delta_scale',(h,h,h),f)
    for item in (ob,edge,orig):
        for c in item.animation_data.action.fcurves:
            if c.data_path=='hide_render':
                for p in c.keyframe_points:p.interpolation='CONSTANT'
    def gate(o,keys):
        for ch in ['hide_render','hide_viewport']:
            if not o.animation_data:o.animation_data_create()
            if o.animation_data.action:
                fc=o.animation_data.action.fcurves.find(ch)
                if fc:o.animation_data.action.fcurves.remove(fc)
            for f,v in keys:
                setattr(o,ch,bool(v));o.keyframe_insert(ch,frame=f)
            for k in o.animation_data.action.fcurves.find(ch).keyframe_points:k.interpolation='CONSTANT'
    for nm in ['6','7','2','1 · earlier']:
        o=O['Ink | '+nm]
        curve=o.parent.animation_data.action.fcurves.find('hide_render')
        keys=[(round(k.co.x),round(k.co.y))for k in curve.keyframe_points]
        gate(o,keys)
    s['R4 | CRT']=json.dumps([['−5',first,last,n]],ensure_ascii=False)
    fly(s)

def absolute_keys(camera, destination, glass, frame, start, end, position, attitude):
    """Preserve Blender's float32 rounding for two previously offset channels.

    The approved keys were stored by adding edit deltas to an implicit base.
    Writing absolute values directly can move a glyph boundary by one pixel.
    Reconstruct the two scalar origins mathematically and emit one curve only.
    """
    t=max(0.,(frame-start-7)/(end-start-7))
    r=t*.46+ease(t)*.54
    origin=glass.matrix_world @ Vector((-.36,-.118,-.21))
    base=origin.lerp(destination.translation,r)+Vector((0.,-.22*(4*r*(1-r)),0.))
    q=camera.matrix_world.to_quaternion().slerp(destination.to_quaternion(),ease((r-.8)/.2))
    offset=Vector((base.y,q.x))
    position.y,attitude.x=offset+(Vector((position.y,attitude.x))-offset)


def fly(s):
    O=s.objects
    stage(s)
    cues=json.loads(s['R4 | CRT']);assert len(cues)==1
    metrics=[]
    for text,start,end,target in cues:
        glass=O['CRT | glass']
        ob=O[f'CRT | {text} · {start} • face']
        edge=O[f'CRT | {text} · {start} • edge']
        # Keep the keyline centred on the letter even near the oblique tray.
        edge.location.z=-.008
        local,sz,ceiling,power=(-.255,-.082,-.337),.335,48.,1.0
        s.frame_set(end);dst=O[target].matrix_world.copy()
        last=xy(projection(s),dst.translation)
        take=start+5
        s.frame_set(take);origin=glass.matrix_world@Vector(local)
        first=xy(projection(s),origin)
        d1=math.sqrt(first.y-ceiling);d2=math.sqrt(last.y-ceiling)
        top=d1/(d1+d2)
        print('AIR',text,list(first),list(last),top,flush=True)
        assert first.x>last.x and first.y>ceiling+34
        pts=[]
        for f in range(start,end+1):
            s.frame_set(f)
            P=projection(s)
            c=s.camera
            t=max(0.,(f-take)/(end-take))
            # Smooth the last fraction, approaching the final baseline
            # with zero residual speed. Remap time, keeping the same arc.
            w=min(1.,max(0.,(t-.73)/.27))
            t+=.27*w*w*(1-w)*.93
            y=ceiling+((d1+d2)*t-d1)**2
            x=last.x+(first.x-last.x)*(1-t)**power
            if f<=take:
                pos=origin
                x,y=xy(P,pos)
            elif f==end:pos=dst.translation
            else:
                # Continuous depth on the visible side of the map.
                eye=c.matrix_world.translation
                p=origin.lerp(dst.translation,t)
                pos=inv(P,x,y,p)
                pos=eye.lerp(pos,1-.19*4*t*(1-t))
            orientation=c.matrix_world.to_quaternion().slerp(dst.to_quaternion(),ease((t-.89)/.11))
            fac=.14+.86*ease((f-start)/4)
            grow=Vector((sz,)*3).lerp(dst.to_scale(),ease((t-.63)/.37))
            weight=1-.19*4*t*(1-t)
            absolute_keys(c,dst,glass,f,start,end,pos,orientation)
            key(ob,'location',pos,f)
            key(ob,'rotation_quaternion',orientation,f)
            key(ob,'scale',grow*(fac*weight*(1+.15*4*t*(1-t))),f)
            pts.append((f,round(x,1),round(y,1)))
        for c in ob.animation_data.action.fcurves:
            if c.data_path in ('location','rotation_quaternion','scale'):
                for p in c.keyframe_points:p.interpolation='LINEAR'
        metrics.append([text,take,min(pts[5:],key=lambda q:q[2])[0],end])
    s['R4 | Apex']=json.dumps(metrics,ensure_ascii=False)
    s.frame_set(1)
