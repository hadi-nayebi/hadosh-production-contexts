"""Apply a bounded local translation to a named Blender object, in a new file."""
import bpy
import sys
from pathlib import Path
import argparse, math

def offset(name, a, b, xyz, destination):
    s=bpy.context.scene
    if not s.frame_start < a < b < s.frame_end or b-a < 3:
        raise ValueError("Choose at least four frames with room for one guard frame on each side")
    if any(not math.isfinite(v) for v in xyz):
        raise ValueError("All offsets must be finite")
    target=Path(destination).resolve()
    if target.exists() or target.suffix!='.blend':
        raise ValueError("Choose a new .blend path")
    obj=s.objects[name]
    anim=obj.animation_data
    if obj.library or obj.constraints or (anim and (anim.drivers or anim.nla_tracks)):
        raise ValueError("Inspect constraints, links and existing animation manually")
    if anim and anim.action:
        if any(f.data_path=='delta_location' for f in anim.action.fcurves):
            raise ValueError("This object already has a delta location action")
        if anim.action.users>1:
            obj.animation_data.action=anim.action.copy()
    home=tuple(obj.delta_location)
    ramp=min(5,(b-a)//3)
    for frame,weight in ((a-1,0),(a+ramp,1),(b-ramp,1),(b+1,0)):
        obj.delta_location=tuple(v+weight*d for v,d in zip(home,xyz))
        obj.keyframe_insert(data_path="delta_location",frame=frame,group="Local adjustment")
    curves=[c for c in obj.animation_data.action.fcurves if c.data_path=="delta_location"]
    assert len(curves)==3
    for c in curves:
        for k in c.keyframe_points:
            k.handle_left_type=k.handle_right_type="AUTO_CLAMPED"
        c.extrapolation="CONSTANT"
        c.update()
        for f in range(s.frame_start,s.frame_end+1):
            if f<a or f>b: assert abs(c.evaluate(f)-home[c.array_index])<1e-6
    s.frame_set((a+b)//2)
    bpy.ops.wm.save_as_mainfile(filepath=str(target),compress=True,check_existing=True)
    print("Offset saved",name,a,b,target)

if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('name')
    parser.add_argument('start',type=int)
    parser.add_argument('end',type=int)
    parser.add_argument('xyz',type=float,nargs=3)
    parser.add_argument('new_file')
    p=parser.parse_args(sys.argv[sys.argv.index('--')+1:])
    offset(p.name,p.start,p.end,p.xyz,p.new_file)
