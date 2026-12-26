# W38 / U6-38: one short warm-amber accent on the house direction on "live" (F2023), Units 1-5 mechanism
# (u6lib.add_glow: 0@P-6, full@P, hold to P+6, 0@P+14). Keys only F2017-2037, colour RGB only (added on top
# of whatever the colour does there), so it merges with W-House entrance edits that end by ~F1940.
import sys, bpy
sys.path.insert(0, '/home/hatch/workspace/projects/section-zero-blender/unit6-ravi-v1/scripts')
import u6lib as L
OBJS = ['House', 'Long label', 'House mean • head', 'House mean • shaft', 'House mean point', 'House mean point • core']
P = 2023
PEAK = float(__import__('os').environ.get('W38_PEAK', '1.0'))

def do_apply():
    for n in OBJS:
        L.add_glow(bpy.data.objects[n], P, PEAK)

if __name__ == '__main__':
    do_apply()
    bpy.ops.wm.save_mainfile()
