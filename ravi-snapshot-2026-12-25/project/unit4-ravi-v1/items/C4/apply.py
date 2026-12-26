"""C4 - Unit 4 - Ravi v1 (row U4-28): photo moment onto "keep" (F718).

Original: viewfinder B040 684/699/704/705, Flash 698/699/710/711 (snap off F711 on
"Let's"), shutter blades 700/704/709 (closed F704), Photograph ON 710/722,
OFF 783/795, material capture_frame 700 (= blades-closed peak 704 - 4, exposure.py).

Change (Unit 3 v2 W5 pattern, +7 here instead of +14): shift every photo-moment
key +7 as one block - B040, Flash, both shutter blades, and the Photograph ON
keys - so the flash ends / snap lands on "keep" F718 (blades closed F711,
capture F707). As in W5 the Photograph OFF end key stays (F795) so the inset
still clears on the original frame; the exit start moves 783 -> 781 so the exit
is the kit 14-frame shrink (781 -> 795; measured original span was 12 f).
Texture is NOT re-rendered: relative timing inside the photo set is unchanged
and nothing outside it animates between F700 and F707 (checked in verify), so
the packed photo is still the last clear frame before the shutter; only the
capture_frame prop moves 700 -> 707. Shutter SOUND is C5/coordinator, not here.

Idempotent: on an already-shifted scene (Flash last key F718) D = 0, no change.
Usage: blender -b X.blend -t 1 -P apply.py   (saves in place)
"""
import bpy

D = 7
EXIT_START = 781          # 795 - 14 (kit exit)
EXIT_END = 795
ob = bpy.data.objects

EXPECTED = {  # original key frames, every fcurve of the object
    'B040': [684.0, 699.0, 704.0, 705.0],
    'Flash': [698.0, 699.0, 710.0, 711.0],
    'Shutter blade': [700.0, 704.0, 709.0],
    'Shutter blade.001': [700.0, 704.0, 709.0],
    'B040 | Photograph': [710.0, 722.0, 783.0, 795.0],
}
SHIFTED = {
    'B040': [691.0, 706.0, 711.0, 712.0],
    'Flash': [705.0, 706.0, 717.0, 718.0],
    'Shutter blade': [707.0, 711.0, 716.0],
    'Shutter blade.001': [707.0, 711.0, 716.0],
    'B040 | Photograph': [717.0, 729.0, 781.0, 795.0],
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
        shift_key(ks[0], delta)                 # ON 710 -> 717
        shift_key(ks[1], delta)                 # ON full 722 -> 729
        shift_key(ks[2], EXIT_START - ks[2].co[0])   # exit start 783 -> 781 (14 f)
        # ks[3] exit end stays 795, as W5 kept the OFF end
        fc.update()
        assert ks[1].co[0] < ks[2].co[0] < ks[3].co[0]
        assert ks[3].co[0] - ks[2].co[0] == 14
    mat = bpy.data.materials['B040 | Photograph']
    assert mat['capture_frame'] == 700, mat['capture_frame']
    mat['capture_frame'] = 700 + delta

assert all(key_frames(n) == SHIFTED[n] for n in EXPECTED)
print('C4_APPLY delta', delta, 'flash_off', key_frames('Flash')[-1],
      'capture_frame', bpy.data.materials['B040 | Photograph']['capture_frame'])
bpy.ops.wm.save_mainfile()
