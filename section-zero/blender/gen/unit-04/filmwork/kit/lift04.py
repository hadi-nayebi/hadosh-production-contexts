"""Blender 4.3.2, Direction Unit 4. Preserve the authored word path.
Build the speedboat clearance movement and both cutter connectors locally.
No frame handlers or driver scripts are needed during playback.
"""
import math
from pathlib import Path
import bpy
from mathutils import Matrix, Vector

SPEED='Word | speedboat'
CARD='Word | cutter'
PIN='Map pin | cutter'
CUTTER='B043 | Patrol course'
THREAD='Function | Patrol'
PATROL='Connection | Patrol'
FINE='Filament | cutter'
LIFT='Word | speedboat • lift'
PROFILE=((1,0.),(40,1.),(240,1.),(310,0.))
CLEARANCE=Vector((.06,0.,.30))
EPS=1.e-5

def _curves(o,path):
    ad=o.animation_data
    if not ad or not ad.action:
        return {}
    return {fc.array_index:fc for fc in ad.action.fcurves if fc.data_path==path}

def _ease(fc):
    # Horizontal handles at one-third interval give exact cubic smoothstep.
    p=fc.keyframe_points
    for i,k in enumerate(p):
        x,y=k.co
        l=(x-p[i-1].co.x)/3 if i else 1
        r=(p[i+1].co.x-x)/3 if i+1<len(p) else 1
        k.interpolation='BEZIER'
        k.handle_left_type=k.handle_right_type='FREE'
        k.handle_left=(x-l,y)
        k.handle_right=(x+r,y)
    fc.update()

def _propagate(source,dest):
    dest.keyframe_points.clear()
    dest.keyframe_points.add(len(source.keyframe_points))
    for orig,point in zip(source.keyframe_points,dest.keyframe_points):
        point.co=orig.co
        point.interpolation=orig.interpolation
        point.handle_left_type=orig.handle_left_type
        point.handle_right_type=orig.handle_right_type
        point.handle_left=orig.handle_left
        point.handle_right=orig.handle_right
    dest.extrapolation=source.extrapolation
    dest.update()

def _empty(scene,name,parent,local):
    assert name not in scene.objects,name
    obj=bpy.data.objects.new(name,None)
    collection=parent.users_collection[0] if parent.users_collection else scene.collection
    collection.objects.link(obj)
    obj.parent=parent
    obj.matrix_parent_inverse=Matrix.Identity(4)
    obj.location=local
    obj.empty_display_size=.012
    obj.hide_render=True
    return obj

def _lift(scene, original_v5_path):
    w=scene.objects[SPEED]
    scene.frame_set(1)
    before=w.matrix_world.translation.copy()
    # Append only the three original delta channels' owning action.
    # This keeps the working scene and the editor's other changes intact.
    name='Word | speedboatAction'
    with bpy.data.libraries.load(str(Path(original_v5_path).resolve()),link=False) as (src,dst):
        assert name in src.actions, name
        dst.actions=[name]
    action=dst.actions[0]
    old=_curves(w,'delta_location')
    start_values=[Vector(tuple(old[i].evaluate(f) for i in range(3))) for f in range(1,532)]
    original={fc.array_index:fc for fc in action.fcurves if fc.data_path=='delta_location'}
    assert set(original)==set(old)=={0,1,2}
    for i,fc in original.items():
        assert max(abs(fc.evaluate(f)-old[i].evaluate(f)) for f in range(331,532))<1.e-5, 'Unrelated speedboat tail changed'
        _propagate(fc,old[i])
    if not action.users:
        bpy.data.actions.remove(action)
    parent=w.parent
    pinv=w.matrix_parent_inverse.copy()
    lift=_empty(scene,LIFT,parent,(0,0,0))
    w.parent=lift
    w.matrix_parent_inverse=pinv
    for f,t in PROFILE:
        lift.location=CLEARANCE*t
        lift.keyframe_insert('location',frame=f,group='Speedboat • lift')
    c=_curves(lift,'location')
    for fc in c.values():
        _ease(fc)
    # Validate the whole amended range without forcing a full scene rebuild
    # on every frame of the flight.
    values=[Vector(tuple(old[i].evaluate(f)+c[i].evaluate(f) for i in range(3))) for f in range(1,532)]
    delta=max((p-q).length for p,q in zip(values,start_values))
    step=max((p-q).length for p,q in zip(values[:329],values[1:330]))
    assert delta<.01,(delta,'clearance envelope')
    assert step<.04,step
    scene.frame_set(1)
    error=(w.matrix_world.translation-before).length
    assert error<1.e-6,('opening moved',error)
    return dict(join_error=error,flight_error=delta,delta_step=step,original_keys=[len(old[j].keyframe_points) for j in range(3)])

# The cutter card and grounded pin belong to the authored map. The second
# line leads from that same card to the purpose-study model above its pin.
# Contacts are expressed in the corresponding object's local coordinates.
ATTACH={
    FINE:  (PIN,(0.,0.,.004), CARD,(-.321,-.037,.004)),
    PATROL:(CARD,(.3075,0.,0.), CUTTER,(0.,0.,.03)),
}
RAMP={
    FINE:((618,EPS),(619,.03),(633,1.)),
    PATROL:((1018,EPS),(1032,1.),(1269,1.),(1282,EPS)),
}

def _remove(obj,paths):
    ad=obj.animation_data
    if ad and ad.action:
        assert ad.action.users==1,('Unexpected shared action',obj.name)
        ac=ad.action
        for fc in list(ac.fcurves):
            if fc.data_path in paths:
                ac.fcurves.remove(fc)

def _gates(obj,name):
    # Width enters and leaves on the original beats. Keep both ends attached
    # throughout. The concealed mesh stays short and strictly non-singular.
    for f,width in RAMP[name]:
        for index in (0,2):
            obj.scale[index]=width
            obj.keyframe_insert('scale',index=index,frame=f,group='Width')
    for c in _curves(obj,'scale').values():
        _ease(c)
    for f,shown in _visibility(name):
        obj.scale.y=1. if shown else EPS
        obj.keyframe_insert('scale',index=1,frame=f,group='Visibility')
    for k in _curves(obj,'scale')[1].keyframe_points:
        k.interpolation='CONSTANT'

def _visibility(name):
    return ((618,False),(619,True)) if name==FINE else ((1018,False),(1019,True),(1282,False))

def _line(scene,name):
    objs=scene.objects
    line=objs[name]
    control=line.parent
    src,u,dst,v=ATTACH[name]
    a=_empty(scene,name+' • A',objs[src],u)
    b=_empty(scene,name+' • B',objs[dst],v)
    # A world-space rig of unit scale separates Stretch To from the child's
    # concealment keys. No zero-scale parent or coincident target at f1000.
    rig=bpy.data.objects.new(name+' • span',None)
    scene.collection.objects.link(rig)
    rig.hide_render=True
    rig.empty_display_size=.01
    c=rig.constraints.new('COPY_LOCATION')
    c.name='Start'
    c.target=a
    st=rig.constraints.new('STRETCH_TO')
    st.name='End'
    st.target=b
    st.keep_axis='PLANE_Z'
    st.volume='NO_VOLUME'
    st.rest_length=1.
    paths={'location','rotation_euler','rotation_quaternion','scale'}
    _remove(control,paths)
    control.parent=rig
    control.matrix_parent_inverse=Matrix.Identity(4)
    control.matrix_basis=Matrix.Identity(4)
    _gates(control,name)
    # Preserve the shared two-layer mesh. Its original longitudinal axis is
    # Z, passing through its midpoint. Map both copies to the [0,1] Y span.
    for ob in (line,objs.get('Clear plate | '+name)):
        if ob is None: continue
        _remove(ob,paths)
        z=[p[2] for p in ob.bound_box]
        length=max(z)-min(z)
        assert length>1.e-4 and abs(max(z)+min(z))<1.e-5,('unexpected cylinder',ob.name)
        ob.parent=control
        ob.matrix_parent_inverse=Matrix.Identity(4)
        ob.location=(0.,.5,0.)
        ob.rotation_mode='XYZ'
        ob.rotation_euler=(-math.pi/2,0.,0.)
        ob.scale=(1.,1.,1./length)
        ob.visible_shadow=False
        if name==PATROL:
            for f,shown in _visibility(name):
                ob.hide_render=not shown
                ob.keyframe_insert('hide_render',frame=f,group='Visibility')
            for k in _curves(ob,'hide_render')[0].keyframe_points:
                k.interpolation='CONSTANT'

def _ends(ob):
    z=[p[2] for p in ob.bound_box]
    return tuple(ob.matrix_world@Vector((0.,0.,k)) for k in (min(z),max(z)))

def apply(scene,original_v5_path):
    """Amend a working v7 copy in place, returning a serializable audit."""
    assert LIFT not in scene.objects,'The speedboat lift already exists'
    start=scene.frame_current
    proof=_lift(scene,original_v5_path)
    scene.frame_set(1200)
    before=_ends(scene.objects[PATROL])
    for name in (FINE,PATROL):
        _line(scene,name)
    scene.frame_set(1200)
    after=_ends(scene.objects[PATROL])
    error=max((p-q).length for p,q in zip(before,after))
    proof['patrol_reference_error']=error
    scene.frame_set(start)
    return proof

def verify(scene, dense=True):
    """Measure actual cylinder ends including ramps and the invisible f1000."""
    O=scene.objects
    start=scene.frame_current
    checks={1,40,240,310,330,618,619,620,633,705,971,982,1000,1018,1019,1020,1021,1032,1058,1101,1200,1269,1276,1281,1282,1283,1293,1294,1301,1610,1962}
    if dense:
        checks.update(range(618,634))
        checks.update(range(1000,1302))
    max_err=hidden=0.
    active=0
    lift=O[LIFT]
    assert O[SPEED].parent==lift
    assert all(len(c.keyframe_points)==4 for c in _curves(lift,'location').values())
    for f in sorted(checks):
        scene.frame_set(f)
        if f in dict(PROFILE):
            assert (lift.location-CLEARANCE*dict(PROFILE)[f]).length<1.e-6
        for name,(src,u,dst,v) in ATTACH.items():
            ob=O[name]
            visible=(f>=619 if name==FINE else 1019<=f<=1281)
            assert ob.hide_render!=visible,('gate',name,f,ob.hide_render)
            for obj in [ob,ob.parent,ob.parent.parent,O[name+' • A'],O[name+' • B']]:
                assert all(math.isfinite(x) for r in obj.matrix_world for x in r),('finite',obj.name,f)
            a,b=_ends(ob)
            if visible:
                if name==PATROL: active+=1
                err=max((a-O[src].matrix_world@Vector(u)).length,(b-O[dst].matrix_world@Vector(v)).length)
                assert err<1.e-4,('endpoint',name,f,err)
                max_err=max(max_err,err)
            else:
                hidden=max(hidden,(b-a).length)
                assert (b-a).length<1.e-3,('hidden length',name,f,(b-a).length)
    scene.frame_set(start)
    return dict(frames=len(checks),patrol_active=active,endpoint_error=max_err,hidden_length=hidden)
