# W20 / U5-20: "Print example galleon" entrance (F632-642, 100 % at F642) moved -3 so it lands at 100 % on "history," F639.
# Exit (F657-668) untouched. Edits the blend it runs on and saves in place.
import sys, bpy
sys.path.insert(0, '/home/hatch/workspace/projects/section-zero-blender/unit5-ravi-v1/scripts')
import u5lib as L

OBJ = 'Print example galleon'
o = bpy.data.objects[OBJ]
alpha = [fc for fc in L.fcurves(o) if fc.data_path == 'color' and fc.array_index == 3][0]
# idempotence guard: only shift if the entrance still lands at F642 (unshifted source)
first_full = next(f for f in range(600, 700) if alpha.evaluate(f) >= 0.99999)
if first_full == 642:
    print('W20 range', L.shift_segment(o, 632, 642, -3))
else:
    print('W20 skip: already lands at F%d' % first_full)
bpy.ops.wm.save_mainfile()
