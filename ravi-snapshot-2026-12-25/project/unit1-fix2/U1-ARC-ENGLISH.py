"""U1-ARC-ENGLISH: 'B002 | English' per-frame arc/grow/bounce keys -> minimal exact Bezier keys.
Plain Python:  python3 U1-ARC-ENGLISH.py          -> regenerates and proves spec/U1-ARC-ENGLISH.json (no Blender)
Blender (builder or FIX2 patch session): import this file and call apply(obj) - writes the spec curves via
kit.sparse_keys.apply_spec_channels, which asserts Blender's own fcurve.evaluate() equals the old per-frame
values within 1e-5 at every frame 1..1356."""
import json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE); sys.path.insert(0, os.path.join(HERE, '..', 'kit'))
JOB, OBJECT = 'U1-ARC-ENGLISH', 'B002 | English'


def spec():
    return json.load(open(os.path.join(HERE, 'spec', JOB + '.json')))


def apply(obj=None):
    import bpy, sparse_keys as S
    obj = obj or bpy.data.objects[OBJECT]
    S.apply_spec_channels(obj, spec())


if __name__ == '__main__':
    import arc_fix
    arc_fix.main(JOB, OBJECT)
