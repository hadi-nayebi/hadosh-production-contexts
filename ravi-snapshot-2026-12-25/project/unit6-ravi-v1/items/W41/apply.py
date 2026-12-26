# W41 / U6-41: retime the average glint so it reaches full brightness on "average." (F2286) instead of F2296.
# Whole entrance (scale pop-in F2258-2270 + alpha fade-in F2258-2296) moves -10 frames; shape and end hold unchanged.
import sys, bpy
sys.path.insert(0, '/home/hatch/workspace/projects/section-zero-blender/unit6-ravi-v1/scripts')
import u6lib as L
OBJS = ['Average glint', 'Average glint \u2022 core']
A, B, D = 2258, 2296, -10

def do_apply():
    for n in OBJS:
        L.shift_segment(bpy.data.objects[n], A, B, D)

if __name__ == '__main__':
    do_apply()
    bpy.ops.wm.save_mainfile()
