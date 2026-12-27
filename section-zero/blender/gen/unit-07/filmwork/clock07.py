"""Map the original cue sheet to the new take. Only the quiet pose between the
last material name and the onset of the separation has a shorter duration."""
def shot_frame(f):
    left,right=598.9,676.0
    if f<=left:return f
    if f>=right:return f-60
    return left+(f-left)*(right-left-60)/(right-left)

def retime(actions):
    for a in actions:
        for fc in a.fcurves:
            keys=fc.keyframe_points
            if not len(keys) or keys[-1].co.x<=598:continue
            for prop in ['co','handle_left','handle_right']:
                parts=[0.]*(len(keys)*2)
                keys.foreach_get(prop,parts)
                parts[::2]=[shot_frame(v) for v in parts[::2]]
                keys.foreach_set(prop,parts)
            fc.update()
