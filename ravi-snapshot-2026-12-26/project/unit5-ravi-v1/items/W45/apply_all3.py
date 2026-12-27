# ALTERNATIVE (as briefed): shift lettering + card + edge entrances all by +4. Card would then land at F2451 (4 f late).
import bpy, sys
sys.path.insert(0, '/home/hatch/workspace/projects/section-zero-blender/unit5-ravi-v1/scripts'); import u5lib as L
for n in ('Name • boatness', 'Keystone | porcelain', 'Keystone | amber edge'):
    L.shift_segment(bpy.data.objects[n], 2432, 2447, 4)
bpy.ops.wm.save_mainfile()
