# W11 / U6-11: one amber glow pulse on the three drums' brass (rim, lamps, window bars), peak on "properties." F461.
import sys, json, bpy
sys.path.insert(0, '/home/hatch/workspace/projects/section-zero-blender/unit6-ravi-v1/scripts'); import u6lib as L
P, PEAK = 461, 0.60
PARTS = ['rim', 'lamp-1', 'lamp1', '(-1, 0)', '(-1, 1)', '(1, 0)', '(1, 1)']
NAMES = ['Drum %d %s' % (d, p) for d in (1, 2, 3) for p in PARTS]
def run():
    for n in NAMES: L.add_glow(bpy.data.objects[n], P, PEAK)
if __name__ == '__main__' and '--no-save' not in sys.argv:
    run(); bpy.ops.wm.save_mainfile()
