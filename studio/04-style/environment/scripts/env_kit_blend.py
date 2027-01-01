"""Save the quay kit as blend/quay_kit.blend: one collection per module (shots instance a collection or link it), laid
in a row 12 m apart along x so the file opens as a catalogue. The builders in env_kit.py remain the way to lay out
whole fronts procedurally; this file is the linkable set of the same pieces, with the kit materials (EnvPaint linked
from paint_lib.blend) and the interior atlas packed.
Modules: window_room0-3 (the four lit rooms), window_dark, window_shutters, window_flowerbox, balcony_flowers,
mansard_dormer, lamp, tree_a-d, quay_20m, front_sample (4 bays, ground + 3 floors + cornice + mansard)."""
import os
import sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import env_common as E  # noqa: E402
import env_kit as K  # noqa: E402
import bpy  # noqa: E402


def module(name, fn, M, x):
    coll = bpy.data.collections.new(name)
    bpy.context.scene.collection.children.link(coll)
    kit = K.Kit(M)
    pts = fn(kit, x)
    kit.build(name, coll=coll)
    if isinstance(pts, list) and pts:
        K.crown_object(name + '_crown', pts, M['leaf'], coll=coll)
    return coll


def main():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    E.scene('quay_kit', paint_sky=False, streaks=False)
    M = K.materials()
    mods = []
    for k in range(4):
        mods.append(('window_room%d' % k, lambda kit, x, k=k: kit.window(x, 0.0, 1.0, 1.3, 2.0, True, k, 1, 1)))
    mods.append(('window_dark', lambda kit, x: kit.window(x, 0.0, 1.0, 1.3, 2.0, False, 0, 1, 1)))
    mods.append(('window_shutters', lambda kit, x: kit.window(x, 0.0, 1.0, 1.3, 2.0, False, 0, 1, 1, shutters=True)))
    mods.append(('window_flowerbox', lambda kit, x: kit.window(x, 0.0, 1.0, 1.3, 2.0, True, 2, 1, 1, box=True)))
    mods.append(('balcony_flowers', lambda kit, x: kit.balcony(x - 2.0, x + 2.0, 0.0, 1.0, 1, 2)))
    mods.append(('mansard_dormer', lambda kit, x: kit.mansard(1, x - 4.0, x + 4.0, 0.0, 0.0, 10.0,
                                                              [x], 3.2, 1, 0.5)))
    mods.append(('lamp', lambda kit, x: kit.lamp(x, 0.0, 0.0)))
    for d in range(4):
        mods.append(('tree_%s' % 'abcd'[d], lambda kit, x, d=d: kit.tree(x, 0.0, 0.0, d)))
    mods.append(('quay_20m', lambda kit, x: kit.quay(x - 10.0, x + 10.0, y_back=8.0)))
    mods.append(('front_sample', lambda kit, x: kit.facade(5, x - 7.0, x + 7.0, 0.0, 0.0, 4, lit_p=0.4,
                                                           balconies=((2, 1, 2),), boxes={(1, 0)}, depth=10.0)))
    x = 0.0
    for name, fn in mods:
        module(name, fn, M, x)
        x += 12.0 if not name.startswith(('front', 'quay', 'mansard')) else 24.0
    K.interior_atlas().pack()
    E.save_blend(os.path.join(E.BLEND, 'quay_kit.blend'))


if __name__ == '__main__':
    main()
