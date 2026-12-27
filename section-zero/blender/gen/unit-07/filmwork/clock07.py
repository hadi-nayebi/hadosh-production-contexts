"""Design poses -> measured speech time. All actions, including the grid, share one clock."""
import json
from pathlib import Path
points=json.loads((Path(__file__).parent/'unit7-build/spec/revision.json').read_text())['design_seconds']
assert all(a<c and b<d for (a,b),(c,d) in zip(points,points[1:]))
def shot_frame(f):
    t=(f-1.)/30.
    for (a,b),(c,d) in zip(points,points[1:]):
        if t<=c:
            return (f-1-30*a)*(d-b)/(c-a)+30*b+1
    return f+30*(points[-1][1]-points[-1][0])
def retime(actions):
    for act in actions:
        for fc in act.fcurves:
            k=fc.keyframe_points
            if not len(k):continue
            for prop in ('co','handle_left','handle_right'):
                xyz=[0.]*(len(k)*2);k.foreach_get(prop,xyz)
                xyz[::2]=[shot_frame(v) for v in xyz[::2]]
                k.foreach_set(prop,xyz)
            fc.update()
