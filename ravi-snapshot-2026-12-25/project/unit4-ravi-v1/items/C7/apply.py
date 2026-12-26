"""C7 Unit 4: register highlights land on their words; houseboat lift starts on "Lift".

Run: blender -b <fresh copy of opening/Picture-04.blend> -t 1 -P apply.py  (saves in place; idempotent)

Measured original envelopes (all plateau-shaped, Glow node colour + scale):
  SIZE    Indicator scale 1340->1348 hold1390 shrink1397; Highlight scale 1337->1354 hold1386 shrink1399;
          'Speed grid | size' Glow colour 1337->1348 hold1388 fall1399.   Peak -> F1374 "size"
  HISTORY Indicator 1402->1410 hold1443 shrink1450; Highlight 1402->1419 hold1437 shrink1450;
          Glow colour 1402->1413 hold1439 fall1450.                        Peak -> F1426 "history."
  SPEED   Indicator 1454->1462 hold1505 shrink1512; Highlight 1454->1471 hold1502 shrink1515;
          Glow colour 1454->1465 hold1504 fall1515.                        Peak -> F1480 "speed"
Fix: shift ONLY the two rise keys (start+peak, handles too) later so the peak/plateau
starts exactly on the word frame. Rise duration/shape and every plateau-end, fall and
exit key are untouched (C3 owns F1490-1515 exits; later underline keys F1746+ untouched).
Before the delayed rise, CONSTANT extrapolation holds the hidden/base value, so no
stale glow remains at the old time. Houseboat size move (F1337-1363) untouched.

Lift: 'B044 | Home' location segment F1436-1478 (y return 1436->1451, hold 1453,
z lift 1453->1478) started 18f before "Lift" F1454. Affine time-scale of that segment
(keys+handles) to F1454-1478: start on the word, end frame/values and relative shape
preserved exactly. Keys outside the segment untouched.
"""
import bpy

# (kind, owner, old rise-start, old peak, word frame)
GLOWS = [
    ('object', 'B045 | SIZE',    1340, 1348, 1374),
    ('object', 'B045 | size',    1337, 1354, 1374),
    ('material', 'Speed grid | size',    1337, 1348, 1374),
    ('object', 'B045 | HISTORY', 1402, 1410, 1426),
    ('object', 'B045 | history', 1402, 1419, 1426),
    ('material', 'Speed grid | history', 1402, 1413, 1426),
    ('object', 'B045 | SPEED',   1454, 1462, 1480),
    ('object', 'B045 | speed',   1454, 1471, 1480),
    ('material', 'Speed grid | speed',   1454, 1465, 1480),
]
LIFT_OBJ, LIFT_OLD, LIFT_NEW, LIFT_END = 'B044 | Home', 1436.0, 1454.0, 1478.0


def action_of(kind, name):
    idb = bpy.data.objects[name] if kind == 'object' else bpy.data.materials[name].node_tree
    assert idb.animation_data and idb.animation_data.action, (kind, name)
    return idb.animation_data.action


def shift_key(k, delta):
    k.co.x += delta
    k.handle_left.x += delta
    k.handle_right.x += delta


def main():
    # Idempotence / freshness check across every touched channel first.
    state = []
    for kind, name, start, peak, word in GLOWS:
        delta = word - peak
        for fc in action_of(kind, name).fcurves:
            frames = [round(k.co.x, 3) for k in fc.keyframe_points]
            if start in frames and peak in frames:
                state.append('orig')
            elif start + delta in frames and word in frames:
                state.append('done')
            else:
                raise AssertionError(f'{name} {fc.data_path}[{fc.array_index}] frames {frames}')
    home = action_of('object', LIFT_OBJ)
    for fc in home.fcurves:
        if fc.data_path != 'location':
            continue
        frames = [round(k.co.x, 3) for k in fc.keyframe_points]
        if LIFT_OLD in frames:
            state.append('orig')
        elif LIFT_NEW in frames and LIFT_END in frames:
            state.append('done')
        else:
            raise AssertionError(f'Home location frames {frames}')
    if all(s == 'done' for s in state):
        print('C7 already applied; nothing changed')
        return
    assert all(s == 'orig' for s in state), f'mixed state {state}'

    for kind, name, start, peak, word in GLOWS:
        delta = float(word - peak)
        for fc in action_of(kind, name).fcurves:
            for k in fc.keyframe_points:
                if round(k.co.x, 3) in (float(start), float(peak)):
                    shift_key(k, delta)
            fc.update()
        print(f'C7 {name}: rise {start}->{peak} shifted +{delta:.0f}f, peak F{word}')

    scale = (LIFT_END - LIFT_NEW) / (LIFT_END - LIFT_OLD)   # 24/42
    def remap(f):
        return LIFT_NEW + (f - LIFT_OLD) * scale
    for fc in home.fcurves:
        if fc.data_path != 'location':
            continue
        for k in fc.keyframe_points:
            if LIFT_OLD <= k.co.x <= LIFT_END:
                k.handle_left.x = remap(k.handle_left.x) if k.handle_left.x >= LIFT_OLD else k.handle_left.x
                k.handle_right.x = remap(k.handle_right.x) if k.handle_right.x <= LIFT_END else k.handle_right.x
                k.co.x = remap(k.co.x)
        fc.update()
    print(f'C7 lift: Home location F{LIFT_OLD:.0f}-{LIFT_END:.0f} -> F{LIFT_NEW:.0f}-{LIFT_END:.0f} (x{scale:.4f})')


main()
if bpy.data.filepath:
    bpy.ops.wm.save_mainfile()
print('C7 done')
