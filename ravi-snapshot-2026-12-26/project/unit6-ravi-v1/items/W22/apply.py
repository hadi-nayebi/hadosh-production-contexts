"""W22 / U6-22: shift the 'sport' use arc + label entrance (F1104-1124) by +8 so it is full on 'sport' F1132.
Objects: 'Use 1' and 'Arc 1 0'..'Arc 1 11'. Exit F1315-1338 untouched. Saves in place."""
import bpy, sys
sys.path.insert(0, '/home/hatch/workspace/projects/section-zero-blender/unit6-ravi-v1/scripts'); import u6lib as L
OBJS = ['Use 1'] + ['Arc 1 %d' % i for i in range(12)]
for n in OBJS:
    L.shift_segment(bpy.data.objects[n], 1104, 1124, 8)
bpy.ops.wm.save_mainfile()
print('W22 applied', OBJS)
