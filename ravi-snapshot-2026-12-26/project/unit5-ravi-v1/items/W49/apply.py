"""W49 / U5-49: move the 'Root | boat' accent entrance (F2650-2675, incl. rotation wiggle) by -7 so it is 100 % on 'boat' (F2662). Exit F2697-2717 untouched."""
import bpy, sys
sys.path.insert(0, '/home/hatch/workspace/projects/section-zero-blender/unit5-ravi-v1/scripts'); import u5lib as L
o = bpy.data.objects['Root | boat']
print('W49 shifted', L.shift_segment(o, 2650, 2675, -7))
bpy.ops.wm.save_mainfile()
