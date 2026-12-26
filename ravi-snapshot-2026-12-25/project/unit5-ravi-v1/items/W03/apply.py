"""W03 / U5-03: Print accent 00 (SIZE badge highlight) entrance F124-134 shifted +3 so it reaches 100 % on "size" (F137). Exit F155-165 unchanged."""
import bpy, sys
sys.path.insert(0, '/home/hatch/workspace/projects/section-zero-blender/unit5-ravi-v1/scripts'); import u5lib as L
o = bpy.data.objects['Print accent 00']
a = o.animation_data.action.fcurves.find('color', index=3)
assert abs(a.evaluate(134) - 1.0) < 1e-6 and a.evaluate(133) < 0.999, 'already applied or scene changed'
print('W03 rewritten', L.shift_segment(o, 124, 134, 3))
bpy.ops.wm.save_mainfile()
