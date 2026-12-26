# C3 Unit 4: harmonise visible exit lengths to kit 14-frame shrink (diff=14,
# kit/exits.py exit_shrink), keeping each exit's end frame; grid group ends
# F1768 on "three." Retime only: start values/mechanism preserved.
# Idempotent on fresh Picture-04 copy. Run: blender -b X.blend -t 1 -P apply.py
import bpy, re

HIDDEN = 1e-5
N = 14

def scale_fcurves(ob):
    assert ob.animation_data and ob.animation_data.action, ob.name
    act = ob.animation_data.action
    assert act.users == 1, (ob.name, act.name, act.users)
    return [fc for fc in act.fcurves if fc.data_path == 'scale']

def key_at(fc, frame):
    for k in fc.keyframe_points:
        if abs(k.co.x - frame) < 0.01:
            return k
    return None

def prev_key(fc, frame):
    ks = [k for k in fc.keyframe_points if k.co.x < frame - 0.01]
    return ks[-1] if ks else None

def retime_exit(name, end, new_end=None):
    """Move the start key of the exit ending at `end` to (new_end or end)-14.
    End key (hidden) moves to new_end if given. Start values preserved."""
    ob = bpy.data.objects[name]
    ne = new_end if new_end is not None else end
    for fc in scale_fcurves(ob):
        ek = key_at(fc, ne) if ne != end else None
        if ek is not None and abs(ek.co.y - HIDDEN) < 1e-4:
            pk = prev_key(fc, ne)
            if pk is not None and abs(pk.co.x - (ne - N)) < 0.01:
                continue  # already applied
        ek = key_at(fc, end)
        assert ek is not None, (name, fc.array_index, 'no end key', end,
                                 [(k.co.x, k.co.y) for k in fc.keyframe_points])
        pk = prev_key(fc, end)
        assert pk is not None, (name, fc.array_index, 'no start key')
        # audit: no stale keys between start and end on this channel
        between = [k for k in fc.keyframe_points if pk.co.x + 0.01 < k.co.x < end - 0.01]
        assert not between, (name, fc.array_index, 'stale keys', [k.co.x for k in between])
        if abs(pk.co.x - (ne - N)) < 0.01 and ne == end:
            continue  # already 14f
        pk.co.x = ne - N
        ek.co.x = ne
        for k in (pk, ek):
            k.interpolation = 'BEZIER'
            k.handle_left_type = k.handle_right_type = 'AUTO_CLAMPED'
        fc.update()
    print('C3 retime', name, '->', ne - N, ne)

def retime_parallels():
    """36 grid lines: shrinking axis 0.48@1744 -> 0.001@1781, hidden 1782;
    other axes full till 1781. Preserve mechanism, end F1768:
    full@1754, shrinking-axis 0.001@1767, all hidden@1768."""
    names = [o.name for o in bpy.data.objects
             if re.match(r'B037 \| Parallel to (size|history)(\.\d+)?$', o.name)]
    assert len(names) == 36, len(names)
    for name in sorted(names):
        ob = bpy.data.objects[name]
        for fc in scale_fcurves(ob):
            if key_at(fc, 1768) is not None and key_at(fc, 1754) is not None:
                continue
            k1744, k1781, k1782 = key_at(fc, 1744), key_at(fc, 1781), key_at(fc, 1782)
            assert k1744 and k1781 and k1782, (name, fc.array_index)
            between = [k for k in fc.keyframe_points if 1744.01 < k.co.x < 1781.99
                       and abs(k.co.x - 1781) > 0.01]
            assert not between, (name, fc.array_index, [k.co.x for k in between])
            k1744.co.x = 1754
            k1781.co.x = 1767
            k1782.co.x = 1768
            for k in (k1744, k1781, k1782):
                k.interpolation = 'BEZIER'
                k.handle_left_type = k.handle_right_type = 'AUTO_CLAMPED'
            fc.update()
        print('C3 parallel', name, '-> 1754 1767 1768')
    return names

def retime_projections():
    """11 dashed projections: baked LINEAR xy shrink full@S -> hidden@S+16,
    z full till S+16, hidden S+17. Compress xy profile to 14f keeping end;
    z drop stays end -> end+1."""
    names = [o.name for o in bpy.data.objects
             if o.name.startswith('B039 | Vertical projection ')]
    assert len(names) == 11, names
    for name in sorted(names):
        ob = bpy.data.objects[name]
        fcs = {fc.array_index: fc for fc in scale_fcurves(ob)}
        # exit end = last xy key with hidden value that follows full keys
        xy = fcs[0]
        ks = list(xy.keyframe_points)
        end = None
        for k in reversed(ks):
            if abs(k.co.y - HIDDEN) < 1e-4:
                end = k.co.x
                if prev_key(xy, end) is not None and prev_key(xy, end).co.y > 0.001:
                    break
                end = None
        assert end is not None, name
        # start = last full (1.0) key before end
        full = [k for k in ks if k.co.x < end and abs(k.co.y - 1.0) < 1e-4]
        start = full[-1].co.x
        if abs((end - start) - N) < 0.01:
            print('C3 projection already 14f', name); continue
        assert abs((end - start) - 16) < 0.01, (name, start, end)
        for idx in (0, 1):
            fc = fcs[idx]
            # sample original profile before deleting
            prof = [(end - N + i, fc.evaluate(start + i * 16.0 / N)) for i in range(N + 1)]
            for i in sorted((i for i, k in enumerate(fc.keyframe_points)
                             if start - 0.01 < k.co.x < end + 0.01), reverse=True):
                fc.keyframe_points.remove(fc.keyframe_points[i], fast=True)
            for f, v in prof:
                fc.keyframe_points.insert(f, max(v, HIDDEN), options={'FAST'})
            for k in fc.keyframe_points:
                if end - N - 0.01 < k.co.x < end + 0.01:
                    k.interpolation = 'LINEAR'
            fc.update()
        # z: flat 1.0 through end, hidden end+1; remove stale keys in window
        fc = fcs[2]
        for i in sorted((i for i, k in enumerate(fc.keyframe_points)
                         if end - N - 0.01 < k.co.x < end + 1.01), reverse=True):
            fc.keyframe_points.remove(fc.keyframe_points[i], fast=True)
        fc.keyframe_points.insert(end - N, 1.0, options={'FAST'})
        fc.keyframe_points.insert(end, 1.0, options={'FAST'})
        fc.keyframe_points.insert(end + 1, HIDDEN, options={'FAST'})
        for k in fc.keyframe_points:
            if k.co.x > end - N - 0.01:
                k.interpolation = 'LINEAR'
        fc.update()
        print('C3 projection', name, start, end, '->', end - N, end)
    return names

def retime_entry(name, end):
    """Register indicator grow 7f -> 14f, keeping end (full) frame."""
    ob = bpy.data.objects[name]
    for fc in scale_fcurves(ob):
        ek = key_at(fc, end)
        assert ek is not None and abs(ek.co.y - 1.0) < 1e-4, (name, fc.array_index)
        pk = prev_key(fc, end)
        assert pk is not None and abs(pk.co.y - HIDDEN) < 1e-4, (name, fc.array_index)
        if abs(pk.co.x - (end - N)) < 0.01:
            continue
        pk.co.x = end - N
        for k in (pk, ek):
            k.interpolation = 'BEZIER'
            k.handle_left_type = k.handle_right_type = 'AUTO_CLAMPED'
        fc.update()
    print('C3 entry', name, '->', end - N, end)

# U4-07 axis tags + smaller ink (ends 37 / 33)
for n in ('Tag | SIZE', 'Tag | EARLIER', 'Tag | RECENT'):
    retime_exit(n, 37)
retime_exit('Ink | smaller', 33)
# U4-08 leader + tether (end 47)
retime_exit('Leader | houseboat', 47)
retime_exit('B035 | Tether', 47)
# U4-10 compass cap (end 92); grid morph untouched
retime_exit('B027 | Compass cap', 92)
# U4-21 clean-up (heading 491-505 already 14f: retime is a no-op check)
retime_exit('Arrowhead', 505)
retime_exit('B036 | Speed heading', 505)
for n in ('B037 | Lift houseboat', 'B037 | Lift speedboat',
          'B036 | Speedboat coordinates', 'B038 | Plumb line'):
    retime_exit(n, 518)
retime_exit('B038 | Size and history stay fixed', 517)
# U4-24 dashed projections (name tags/leaders untouched: C1)
retime_projections()
# U4-37 cutter course (model is child) + Patrol/Home tags; original numbering
retime_exit('B043 | Patrol course', 1301)
retime_exit('Function | Patrol', 1293)
retime_exit('Function | Home', 1293)
# U4-42 speed underline + SPEED register tag (glow untouched: C7)
retime_exit('B045 | speed', 1515)
retime_exit('B045 | SPEED', 1512)
# U4-48 corner marks / trial arrow (witness pulse + Shared-corner parent
# exit untouched: rivet under Shared corner is Keep)
retime_exit('B047 | Trial direction', 1746)
retime_exit('B047 | Corner extension', 1783)
retime_exit('B047 | Right angle.001', 1782)
# U4-49 grid group ends F1768 on "three."; register indicators 7f -> 14f
retime_parallels()
retime_exit('B037 | Size', 1782, new_end=1768)
retime_exit('B037 | History', 1782, new_end=1768)
retime_exit('B037 | Fulcrum', 1783, new_end=1768)
retime_entry('B045 | SIZE', 1753)
retime_entry('B045 | HISTORY', 1759)
retime_entry('B045 | SPEED', 1765)

bpy.ops.wm.save_mainfile()
print('C3 DONE saved', bpy.data.filepath)
