"""W21 / U6-21: shift the "transport" use group (label 'Use 0' + arc segments 'Arc 0 *') entrance +14 frames,
so it is full on "goods." (F1070) instead of F1056. Exit F1315-1338 untouched. Saves in place."""
import bpy, sys
sys.path.insert(0, '/home/hatch/workspace/projects/section-zero-blender/unit6-ravi-v1/scripts')
import u6lib as L
A, B, D = 1035, 1056, 14   # last rest frame .. full frame of the entrance; shift

def targets():
    return sorted([o.name for o in bpy.data.objects if o.name == 'Use 0' or o.name.startswith('Arc 0 ')])

def run():
    names = targets()
    assert len(names) == 13, names
    for n in names:
        L.shift_segment(bpy.data.objects[n], A, B, D)
    return names

if __name__ == '__main__' and not getattr(sys, '_w21_noexec', False):
    print('W21 shifted', run())
    bpy.ops.wm.save_mainfile()
