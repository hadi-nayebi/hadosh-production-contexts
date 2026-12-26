"""W47 / U5-47: land 'kind' and 'ness' entrances at 100 % on their words (Kind F2554, kindness. F2580).
Shift both baked entrances by -11 with u5lib.shift_segment. Exits (2685-2710) untouched."""
import bpy, sys
sys.path.insert(0, '/home/hatch/workspace/projects/section-zero-blender/unit5-ravi-v1/scripts')
import u5lib as L
EDITS = [('Root | kind', 2544, 2565, -11), ('Suffix | kind', 2572, 2591, -11)]
for name, a, b, d in EDITS:
    print('W47 shift', name, L.shift_segment(bpy.data.objects[name], a, b, d))
bpy.ops.wm.save_mainfile()
