"""C2 (U4-05/14/18): readout third slot widens + digits grow in place, no overshoot.
Run: blender -b Picture-04-C2.blend -t 1 -P apply.py   (saves in place)
Idempotent on a fresh Picture-04 copy and on re-run. Touches only:
  Coordinates | ink.001, Ink | ]  (bracket widen retime F17-37 -> F9-29)
  Third slot | , / 0 / 3 / 4      (scale only)
Design (original Unit 4 frames):
  - B035[6,2]->B036 swap at F9 is identical geometry ([6,2] both sides); kept.
    Widen (ink scaleX/locX, ] locX, +constant axes) shifted -8f, shape preserved,
    so bracket finishes widening exactly on "number," F29.
  - Comma and "0": hidden 1e-5 at F19, 3% dot F20, kit grow_profile to 100% F29.
  - "3": hidden F233, dot F234 -> 100% on "above" F239. Swell 1.15 removed.
  - "4": hidden F360, dot F361 -> 100% at top of rise F368. Swell 1.17 removed.
    Later emphasis pulse F435-456 untouched. Outgoing digits keep their 1f exit
    (0: F234-235, 3: F361-362) while incoming is still a dot/small.
  - Hold anchors kept at old landing frames (0:F40, 3:F247, 4:F375 = 1.0) so no
    bezier drift past the new landings. 0's F71-92 pulse untouched.
"""
import bpy, os, sys
sys.path.insert(0, os.path.expanduser("~/workspace/projects/section-zero-blender/kit"))
from motion import grow_profile, DOT

HIDDEN = 1e-5

def fcurves(obj, path):
    act = obj.animation_data.action
    return [fc for fc in act.fcurves if fc.data_path == path]

def delete_keys(fc, lo, hi):
    for i in sorted((i for i, k in enumerate(fc.keyframe_points)
                     if lo <= k.co.x <= hi), reverse=True):
        fc.keyframe_points.remove(fc.keyframe_points[i])

def insert(fc, frame, value, interp='LINEAR'):
    kp = fc.keyframe_points.insert(frame, value)
    kp.interpolation = interp
    return kp

def grow(obj, start, land, hold=None):
    """Scale xyz: hidden at start-1, DOT at start, grow_profile to 1.0 at land."""
    prof = grow_profile(land - start, land - start, dot=DOT)
    for fc in fcurves(obj, 'scale'):
        delete_keys(fc, start - 30, hold if hold else land)
        insert(fc, start - 1, HIDDEN)
        for i, v in enumerate(prof):
            insert(fc, start + i, v)
        if hold:
            insert(fc, hold, 1.0)
        fc.update()

def shift_widen(obj, paths, delta=-8):
    """Shift the F17/F37 widen keys to F9/F29, preserving handles/shape.
    Guarded: no-op if already shifted (idempotent)."""
    for path in paths:
        for fc in fcurves(obj, path):
            frames = [round(k.co.x) for k in fc.keyframe_points]
            if 17 in frames and 37 in frames:
                for kp in fc.keyframe_points:
                    if round(kp.co.x) in (17, 37):
                        kp.co.x += delta
                        kp.handle_left.x += delta
                        kp.handle_right.x += delta
                fc.update()
            elif 9 in frames and 29 in frames:
                pass  # already applied
            else:
                raise AssertionError(f"{obj.name} {path}[{fc.array_index}] unexpected keys {frames}")

# 1. Bracket/third-slot widen lands F29
shift_widen(bpy.data.objects['Coordinates | ink.001'], ['scale', 'location'])
shift_widen(bpy.data.objects['Ink | ]'], ['location'])

# 2. Comma + "0" grow in place F20-29 (land "number,")
grow(bpy.data.objects['Third slot | ,'], 20, 29, hold=36)
grow(bpy.data.objects['Third slot | 0'], 20, 29, hold=40)

# 3. "3" grows F234-239 (land "above"), no 115% swell
grow(bpy.data.objects['Third slot | 3'], 234, 239, hold=247)

# 4. "4" grows F361-368 (land top of rise), no 117% swell; F435-456 pulse kept
grow(bpy.data.objects['Third slot | 4'], 361, 368, hold=375)

for name in ['Coordinates | ink.001', 'Ink | ]', 'Third slot | ,',
             'Third slot | 0', 'Third slot | 3', 'Third slot | 4']:
    o = bpy.data.objects[name]
    for fc in o.animation_data.action.fcurves:
        kps = [(round(k.co.x), round(k.co.y, 5)) for k in fc.keyframe_points]
        print(f"C2 {name} {fc.data_path}[{fc.array_index}] {kps}")

bpy.ops.wm.save_mainfile()
print("C2 applied + saved", bpy.data.filepath)
