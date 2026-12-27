# W27 / U5-27: one amber glow pulse on the origin on "is." (F1031), Units 2-3 mechanism (u5lib.add_glow).
import sys, os, bpy
sys.path.insert(0, '/home/hatch/workspace/projects/section-zero-blender/unit5-ravi-v1/scripts'); import u5lib as L
P = 1031
PEAK = float(os.environ.get('W27_PEAK', '0.6'))
OBJS = ['Distant | hearth', 'Distant | hearth | heart']
for n in OBJS:
    L.add_glow(bpy.data.objects[n], P, PEAK)
bpy.ops.wm.save_mainfile()
print('W27 applied peak', PEAK)
