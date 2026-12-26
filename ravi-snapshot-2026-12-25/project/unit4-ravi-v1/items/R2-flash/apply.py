"""R2 - Unit 4 flash fix (review Fail 2): shift photo block +7 MORE frames
(total +14 from Cut 16) so the VISIBLE blades-close/flash peak lands on
"keep" rendered 718 (out 701), not 7 f before it (rendered 711 / out 694).

Before (Ravi v1, C4 state): B040 viewfinder 691/706/711/712, Flash
705/706/717/718, shutter blades 707/711/716 (closed 711), Photograph ON
717/729, exit 781->795, capture_frame 707.
After: B040 698/713/718/719, Flash 712/713/724/725, blades 714/718/723
(closed 718 = "keep"), Photograph ON 724/736, exit UNCHANGED 781->795
(hold shortens 729-781 -> 736-781; no collision: no non-photo keys at all
in 680-900, next keys 901), capture_frame 714. Packed photo untouched:
relative state at 714 = original Cut 16 capture 700 (blades open key,
viewfinder+flash full) and 0 non-photo channels differ 700 vs 714 with
0 keys in (700,714] (checked in dump.py / verify.py).

Idempotent: on an already-shifted scene D = 0, no change. Loud asserts on
any other state. Usage: blender -b Picture-04-R2.blend -t 1 -P apply.py
(saves in place; NEVER run on Picture-04-Ravi-v1.blend)
"""
import bpy

D = 7
EXIT_START = 781
EXIT_END = 795
ob = bpy.data.objects

EXPECTED = {  # Ravi v1 (C4) key frames, every fcurve of the object
    'B040': [691.0, 706.0, 711.0, 712.0],
    'Flash': [705.0, 706.0, 717.0, 718.0],
    'Shutter blade': [707.0, 711.0, 716.0],
    'Shutter blade.001': [707.0, 711.0, 716.0],
    'B040 | Photograph': [717.0, 729.0, 781.0, 795.0],
}
SHIFTED = {
    'B040': [698.0, 713.0, 718.0, 719.0],
    'Flash': [712.0, 713.0, 724.0, 725.0],
    'Shutter blade': [714.0, 718.0, 723.0],
    'Shutter blade.001': [714.0, 718.0, 723.0],
    'B040 | Photograph': [724.0, 736.0, 781.0, 795.0],
}


def key_frames(name):
    frames = None
    for fc in ob[name].animation_data.action.fcurves:
        ks = [k.co[0] for k in fc.keyframe_points]
        assert frames is None or ks == frames, (name, fc.data_path, ks, frames)
        frames = ks
    return frames


state = {n: key_frames(n) for n in EXPECTED}
if all(state[n] == EXPECTED[n] for n in EXPECTED):
    delta = D
elif all(state[n] == SHIFTED[n] for n in EXPECTED):
    delta = 0
else:
    raise AssertionError('unexpected photo key state: %r' % (state,))


def shift_key(k, d):
    k.co[0] += d
    k.handle_left[0] += d
    k.handle_right[0] += d


if delta:
    for n in ('B040', 'Flash', 'Shutter blade', 'Shutter blade.001'):
        for fc in ob[n].animation_data.action.fcurves:
            for k in fc.keyframe_points:
                shift_key(k, delta)
            fc.update()
    for fc in ob['B040 | Photograph'].animation_data.action.fcurves:
        ks = sorted(fc.keyframe_points, key=lambda k: k.co[0])
        assert len(ks) == 4, (fc.data_path, len(ks))
        shift_key(ks[0], delta)   # ON dot 717 -> 724
        shift_key(ks[1], delta)   # ON full 729 -> 736
        assert ks[2].co[0] == EXIT_START and ks[3].co[0] == EXIT_END, \
            (fc.data_path, ks[2].co[0], ks[3].co[0])
        # exit keys untouched: end stays 795, hold shortens, no collision
        fc.update()
        assert ks[1].co[0] < ks[2].co[0] < ks[3].co[0]
        assert ks[3].co[0] - ks[2].co[0] == 14
    mat = bpy.data.materials['B040 | Photograph']
    assert mat['capture_frame'] == 707, mat['capture_frame']
    mat['capture_frame'] = 707 + delta

assert all(key_frames(n) == SHIFTED[n] for n in EXPECTED)
assert bpy.data.materials['B040 | Photograph']['capture_frame'] == 714
print('R2_APPLY delta', delta, 'blades_closed', key_frames('Shutter blade')[1],
      'flash', key_frames('Flash'),
      'capture_frame', bpy.data.materials['B040 | Photograph']['capture_frame'])
bpy.ops.wm.save_mainfile()
