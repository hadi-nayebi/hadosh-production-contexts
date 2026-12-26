"""W20 / U6-20: one amber glow pulse on the 13 arrowheads on "directions." (F988), Units 1-5 mechanism
(u6lib.add_glow: 0@P-6, full@P, hold to P+6, 0@P+14). The hearth is not on screen in this hold (scale ~2e-4), so the
accent goes on what the sentence names: the directions the regrouped arrows point. Saves in place."""
import bpy, sys, os
sys.path.insert(0, '/home/hatch/workspace/projects/section-zero-blender/unit6-ravi-v1/scripts')
import u6lib as L
P = 988
PEAK = float(os.environ.get('W20_PEAK', '0.6'))

def targets():
    return sorted(o.name for o in bpy.data.objects if o.name.startswith('Head | '))

def run():
    names = targets()
    assert len(names) == 13, names
    for n in names:
        L.add_glow(bpy.data.objects[n], P, PEAK)
    return names

if __name__ == '__main__' and not getattr(sys, '_w20_noexec', False):
    print('W20 glowed', run(), 'peak', PEAK)
    bpy.ops.wm.save_mainfile()
