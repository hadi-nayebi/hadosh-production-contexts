"""Unit 2 FINAL fixes (Hadi, Dec 23 02:16).
F1 canoe blink: B013 | Card canoe kept two stale Cut 13 keys (scale 1 @1108, 0 @1109: the old post-dissolve snap-off)
   after the new X2 shrink (1 @1088 -> 0 @1102). Scale climbed back to 1 over 1103-1108, so the card reappeared.
   Fix: delete keys after 1102; card stays at 0.
F2 brass reader overshoot: B019 | Brass reader location.x key @2410 = 1.518 slid it past key 3 (galleon, 1.3) while shrinking.
   Fix: hold x = 1.3 at 2410, so it shrinks in place on the galleon key (scale timing 2410-2421 unchanged)."""
import bpy
o = bpy.data.objects['B013 | Card canoe']
for fc in o.animation_data.action.fcurves:
    if fc.data_path == 'scale':
        for k in [k for k in fc.keyframe_points if k.co[0] > 1102.5][::-1]:
            fc.keyframe_points.remove(k)
        fc.update()
r = bpy.data.objects['B019 | Brass reader']
for fc in r.animation_data.action.fcurves:
    if fc.data_path == 'location' and fc.array_index == 0:
        for k in fc.keyframe_points:
            if abs(k.co[0] - 2410) < .5:
                k.co[1] = 1.3; k.handle_left[1] = 1.3; k.handle_right[1] = 1.3
        fc.update()
# verify
for f in (1100,1102,1104,1106,1108,1110):
    print('canoe', f, round(o.animation_data.action.fcurves.find('scale',index=0).evaluate(f),3))
fx = r.animation_data.action.fcurves.find('location', index=0)
print('reader max x 2390-2421', max(fx.evaluate(f) for f in range(2390, 2422)))
bpy.ops.wm.save_mainfile()
