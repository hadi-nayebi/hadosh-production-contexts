"""W21 / U5-21: move the Print example cutter + speedboat entrance (F653-664) by -3 so alpha = 100 % on F661 ("speed")."""
import bpy, sys
sys.path.insert(0, '/home/hatch/workspace/projects/section-zero-blender/unit5-ravi-v1/scripts')
import u5lib as L
OBJS = ('Print example cutter', 'Print example speedboat')
for n in OBJS:
    o = bpy.data.objects[n]
    a = next(fc for fc in L.fcurves(o) if fc.data_path == 'color' and fc.array_index == 3)
    assert abs(a.evaluate(664) - 1.0) < 1e-6 and a.evaluate(663) < 0.9999, n + ': already applied or scene differs'
    L.shift_segment(o, 653, 664, -3)
bpy.ops.wm.save_mainfile()
print('W21 applied')
