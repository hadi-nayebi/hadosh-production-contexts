# W46 / U5-46: shift first accent of 'Ending | ness' (F2486-2509) by -7 so 100 % lands on "ness" F2500.
import sys, bpy
sys.path.insert(0, '/home/hatch/workspace/projects/section-zero-blender/unit5-ravi-v1/scripts')
import u5lib as L
o = bpy.data.objects['Ending | ness']
print('W46 rewrote', L.shift_segment(o, 2486, 2509, -7))
bpy.ops.wm.save_mainfile()
