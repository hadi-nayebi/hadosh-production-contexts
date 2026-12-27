"""Keyed rigid lettering. Locations are Blender units and frames are one-based."""
from mathutils import Vector

# 30 fps. Shorter flights lose energy with the square of flight duration.
def travel(obj, origin, destination, start, contact, arc, ease, grow,
           hops=(9,6,4), acceleration=.030):
    a=Vector(origin)
    b=Vector(destination)
    span=contact-start
    poses=[]
    for f in range(start,contact+1):
        u=(f-start)/span
        p=a.lerp(b,1-(1-u)**ease)
        p.z=a.z*(1-u)+b.z*u+4*arc*u*(1-u)
        poses.append((f,p))
    hits=[contact]
    for duration in hops:
        for i in range(1,duration+1):
            z=.5*acceleration*i*(duration-i)
            poses.append((hits[-1]+i,b+Vector((0,0,z))))
        hits.append(hits[-1]+duration)
    for f,p in poses:
        obj.location=p
        obj.keyframe_insert('location',frame=f,group='Flight and impacts')
    for f,k in ((start,.0001),(start+grow,1.0),(contact,1.0)):
        obj.scale=(k,k,k)
        obj.keyframe_insert('scale',frame=f,group='Emergence')
    # Auto handles would round off impacts. Per-frame samples preserve sharp
    # reversals while keeping all curves editable in the Blender Graph Editor.
    for curve in obj.animation_data.action.fcurves:
        if curve.data_path=='location':
            for key in curve.keyframe_points:key.interpolation='LINEAR'
    obj['arrival_frame']=contact
    obj['contact_frames']=hits
    obj['launch_frame']=start
    obj['hop_count']=len(hops)
    obj['gravity_per_frame']=acceleration
    obj['arc_height']=arc
    return obj
