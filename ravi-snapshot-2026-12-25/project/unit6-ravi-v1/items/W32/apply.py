# W32 / U6-32: one amber glow pulse on the little step arrow on "direction" (F1545), Units 1-5 arrow-accent
# mechanism (Unit 5 W06 heads on "direction.", u6lib.add_glow). Keys F1539-1559 only (ends before F1560).
import sys, os, bpy
sys.path.insert(0, '/home/hatch/workspace/projects/section-zero-blender/unit6-ravi-v1/scripts'); import u6lib as L
P = 1545
PEAK = float(os.environ.get('W32_PEAK', '3.0'))
OBJS = ['Step • original • shaft', 'Step • original • head']
for n in OBJS:
    o = bpy.data.objects[n]
    if o.get('w32_applied'):
        raise SystemExit('W32 already applied to ' + n)
for n in OBJS:
    o = bpy.data.objects[n]
    L.add_glow(o, P, PEAK)
    o['w32_applied'] = PEAK
bpy.ops.wm.save_mainfile()
print('W32 applied peak', PEAK, 'at P', P)
