"""W48 / U5-48: 'dark' + 'ness' (darkness) entrances land on their words.
Root | dark entrance 2597-2619 -> -11 (100 % at F2608 'Dark'); Suffix | dark 2621-2640 -> -11 (100 % at F2629 'darkness.').
Exits 2685-2710 untouched. Same mechanism as W47 (kind/kindness)."""
import bpy, sys
sys.path.insert(0, '/home/hatch/workspace/projects/section-zero-blender/unit5-ravi-v1/scripts')
import u5lib as L
EDITS = [('Root | dark', 2597, 2619, -11), ('Suffix | dark', 2621, 2640, -11)]
for name, a, b, d in EDITS:
    L.shift_segment(bpy.data.objects[name], a, b, d)
if not globals().get('W48_NO_SAVE'):
    bpy.ops.wm.save_mainfile()
