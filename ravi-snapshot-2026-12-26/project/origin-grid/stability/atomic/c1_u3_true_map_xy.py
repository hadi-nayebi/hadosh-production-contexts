"""C1 (H100, Hadi 15:21): Unit 3 map boats at their TRUE data positions.

maproom.radial() bent the canoe, kayak, speedboat, houseboat and hovercraft
positions by inverting the 30-degree camera's projection, so their arrows LOOK
equal from that one pose. Hadi's world-space rule: every object sits at its real
location; only the camera moves. True position = length * (cos a, sin a) on the
plane, with the story's lengths (canoe = kayak = 1.01, speedboat = houseboat =
0.80, hovercraft 1.43).

Usage (needs the render slot; one Blender run):
  flock -w 900 /home/hatch/workspace/projects/section-zero-blender/render-slot/blender.lock \
    ~/workspace/tools/blender-4.3.2/blender -b -t 2 \
    unit3-ravi-v3/work/project/opening/Picture-03-Ravi-v5.blend \
    --python origin-grid/stability/atomic/c1_u3_true_map_xy.py -- \
    --out unit3-ravi-v3/work/project/opening/Picture-03-Ravi-v6-C1.blend

Never saves over the input (v5 is delivered). Writes <out>.c1.json with every
object moved (old/new), the changed frame window, and the asserts.
"""
import sys, json, re
from math import radians, cos, sin, atan2, hypot

C = cos(.457)


def radial(angle, projected):  # the old camera-compensated placement (maproom.py:6)
    a = radians(angle)
    d = 5.49 - C * .038
    w = projected * d / (5.49 - projected * sin(a) * sin(.457) / C)
    return (w * cos(a), w * sin(a) / C)


SPEC = {'canoe': (149, 1.01), 'kayak': (141, 1.01), 'speedboat': (-61, .800),
        'houseboat': (-69, .800), 'hovercraft': (-31, 1.43)}
OLD = {k: radial(a, L) for k, (a, L) in SPEC.items()}
NEW = {k: (L * cos(radians(a)), L * sin(radians(a))) for k, (a, L) in SPEC.items()}
# First frame each boat's map objects can be visible (maproom.py: canoe pin
# 1700, kayak 1724, NEW fan f=2519+i*10 -> hovercraft 2559, houseboat 2569,
# speedboat 2579). They hold to the unit's end (the shot carries into Unit 4).
FIRST = {'canoe': 1700, 'kayak': 1724, 'hovercraft': 2559, 'houseboat': 2569,
         'speedboat': 2579}
TOL = 1e-4
SLIDE = (3748, 3893)            # maproom._slide per-frame keys in BUILD frames; v5 is retimed,
                                # so main() reads the real span from the pin's keys (C1f).
TETHER_FIX = (.417, -.802)      # B035 tether's fixed word end
HOUSE_LEADER_END = (.152, -.804)


def base(name):
    return re.sub(r'\.\d{3}$', '', name)


def main():
    import bpy
    from mathutils import Vector
    argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
    out = argv[argv.index('--out') + 1]
    src = bpy.data.filepath
    assert out and out != src and not out.endswith('Picture-03-Ravi-v5.blend'), 'refuse to overwrite v5'
    log = {'old': OLD, 'new': NEW, 'moved': [], 'rescaled': [], 'rekeyed': [], 'unmatched_named': []}
    O = bpy.data.objects

    def fc(ob, path, idx):
        ad = ob.animation_data
        if not ad or not ad.action:
            return None
        return ad.action.fcurves.find(path, index=idx)

    def near(x, y, k):
        ox, oy = OLD[k]
        return abs(x - ox) < TOL and abs(y - oy) < TOL

    # 1. Translate every object that sits at (or is keyed through) an old point.
    for ob in O:
        fx, fy = fc(ob, 'location', 0), fc(ob, 'location', 1)
        for k in SPEC:
            dx, dy = NEW[k][0] - OLD[k][0], NEW[k][1] - OLD[k][1]
            if fx and fy:
                hit = any(near(a.co[1], b.co[1], k) for a, b in zip(fx.keyframe_points, fy.keyframe_points))
                if hit:
                    for kp in fx.keyframe_points:
                        kp.co[1] += dx; kp.handle_left[1] += dx; kp.handle_right[1] += dx
                    for kp in fy.keyframe_points:
                        kp.co[1] += dy; kp.handle_left[1] += dy; kp.handle_right[1] += dy
                    log['moved'].append([ob.name, k, 'keys'])
                    break
            elif near(ob.location.x, ob.location.y, k):
                ob.location.x += dx; ob.location.y += dy
                log['moved'].append([ob.name, k, 'static'])
                break

    # 2. Projection drops (maproom.drop): marks run from the point to an axis,
    #    so their length is -x or -y. Rescale the swept axis' scale curve.
    for ob in O:
        if not base(ob.name).startswith('Projection | '):
            continue
        k = base(ob.name).split(' | ')[1]
        if k not in SPEC:
            continue
        kids = [c for c in ob.children if c.type == 'MESH']
        axis = 0 if any(abs(c.location.x) > 1e-6 for c in kids) else 1
        ratio = NEW[k][axis] / OLD[k][axis]
        curve = fc(ob, 'scale', axis)
        if curve:
            for kp in curve.keyframe_points:
                kp.co[1] *= ratio; kp.handle_left[1] *= ratio; kp.handle_right[1] *= ratio
        else:
            ob.scale[axis] *= ratio
        log['rescaled'].append([ob.name, k, axis, ratio])

    # 3. Arrows: direction and length from the true point.
    for k in SPEC:
        x, y = NEW[k]
        oldlen = hypot(*OLD[k]) - .096
        newlen = hypot(x, y) - .096
        vec, arm, head = O['Vector | ' + k], O['Length | ' + k], O['Head | ' + k]
        if not fc(vec, 'rotation_euler', 2):
            vec.rotation_euler.z = atan2(y, x)
        for ob, path, idx, old, new in ((arm, 'scale', 0, oldlen + .005, newlen + .005),
                                        (head, 'location', 0, oldlen, newlen)):
            curve = fc(ob, path, idx)
            n = 0
            for kp in (curve.keyframe_points if curve else []):
                if abs(kp.co[1] - old) < TOL:
                    kp.co[1] = new; kp.handle_left[1] = new; kp.handle_right[1] = new; n += 1
            log['rekeyed'].append([ob.name, path, idx, n])

    # 4. Speedboat slide (3748-3893): recompute arrow, length, head, tether from
    #    the moved pin path, exactly as maproom._slide does.
    pin = O['Map pin | speedboat']
    vec, arm, head = O['Vector | speedboat'], O['Length | speedboat'], O['Head | speedboat']
    teth = O['B035 | Tether']
    px, py = fc(pin, 'location', 0), fc(pin, 'location', 1)

    def setkey(ob, path, idx, f, v):
        curve = fc(ob, path, idx)
        for kp in curve.keyframe_points:
            if int(round(kp.co[0])) == f:
                kp.co[1] = v; kp.handle_left[1] = v; kp.handle_right[1] = v
                return 1
        return 0

    # C1f: the scene is retimed (v5 slide sits at f3704-3849, not build 3748-3893);
    # take the slide span from the speedboat vector's own per-frame yaw keys.
    yaw = fc(vec, 'rotation_euler', 2)
    slide_frames = sorted({int(round(kp.co[0])) for kp in yaw.keyframe_points}) if yaw else []
    assert len(slide_frames) > 100, ('slide keys not found', len(slide_frames))
    log['slide_span'] = [slide_frames[0], slide_frames[-1]]
    nslide = 0
    for f in slide_frames:
        x, y = px.evaluate(f), py.evaluate(f)
        r = hypot(x, y) - .096
        tx, ty = x - TETHER_FIX[0], y - TETHER_FIX[1]
        nslide += setkey(vec, 'rotation_euler', 2, f, atan2(y, x))
        setkey(arm, 'scale', 0, f, r + .005)
        setkey(head, 'location', 0, f, r)
        setkey(teth, 'scale', 0, f, hypot(tx, ty) - .023)
        setkey(teth, 'rotation_euler', 2, f, atan2(ty, tx))
    # tether grow key (maproom.py:234, build f2598; retimed in v5): rekey by value,
    # every tether length key equal to the OLD-point length outside the slide.
    x0, y0 = NEW['speedboat']; ox, oy = OLD['speedboat']
    t_old = hypot(ox - TETHER_FIX[0], oy - TETHER_FIX[1]) - .023
    t_new = hypot(x0 - TETHER_FIX[0], y0 - TETHER_FIX[1]) - .023
    ntg = 0
    for kp in fc(teth, 'scale', 0).keyframe_points:
        if int(round(kp.co[0])) not in slide_frames and abs(kp.co[1] - t_old) < TOL:
            kp.co[1] = t_new; kp.handle_left[1] = t_new; kp.handle_right[1] = t_new; ntg += 1
    assert ntg >= 1, 'tether grow key not found'
    log['tether_grow_keys_rekeyed'] = ntg
    log['slide_frames_rekeyed'] = nslide

    # 5. Houseboat leader thread: parent moved with the pin (step 1); keep the
    #    rod ending on the word (maproom.py:160-164).
    for ob in O:
        if base(ob.name) == 'Leader thread | houseboat':
            v_old = Vector((HOUSE_LEADER_END[0] - OLD['houseboat'][0], HOUSE_LEADER_END[1] - OLD['houseboat'][1], 0))
            v_new = Vector((HOUSE_LEADER_END[0] - NEW['houseboat'][0], HOUSE_LEADER_END[1] - NEW['houseboat'][1], 0))
            ob.location = v_new / 2
            ob.rotation_euler = v_new.to_track_quat('Z', 'Y').to_euler()
            ob.scale.z *= v_new.length / v_old.length
            log['rekeyed'].append([ob.name, 'leader', v_old.length, v_new.length])

    # 6. Anything else named after these boats that did not sit on an old point.
    moved = {m[0] for m in log['moved']}
    for ob in O:
        b = base(ob.name)
        if ' | ' in b and b.split(' | ')[-1] in SPEC and ob.name not in moved and ob.parent and \
                ob.parent.name.startswith('03.04'):
            log['unmatched_named'].append([ob.name, round(ob.location.x, 4), round(ob.location.y, 4)])

    # Asserts: every pin/vector of the five boats now on its true point; true lengths.
    s = bpy.context.scene
    for k in SPEC:
        f = s.frame_end
        if k == 'speedboat':
            f = slide_frames[0] - 4  # before the slide
        s.frame_set(f)
        p = O['Map pin | ' + k]
        assert abs(p.location.x - NEW[k][0]) < 1e-5 and abs(p.location.y - NEW[k][1]) < 1e-5, ('pin', k, tuple(p.location))
        assert abs(O['Vector | ' + k].rotation_euler.z - atan2(NEW[k][1], NEW[k][0])) < 1e-5, ('angle', k)
        assert abs(O['Head | ' + k].location.x - (hypot(*NEW[k]) - .096)) < 1e-5, ('len', k)
    # C1f: every slide key re-aimed from the moved pin with maproom._slide's formulas.
    for f in slide_frames:
        x, y = px.evaluate(f), py.evaluate(f)
        r = hypot(x, y) - .096
        tx, ty = x - TETHER_FIX[0], y - TETHER_FIX[1]
        for curve, want, tag in ((yaw, atan2(y, x), 'yaw'), (fc(arm, 'scale', 0), r + .005, 'arm'),
                                 (fc(head, 'location', 0), r, 'head'),
                                 (fc(teth, 'scale', 0), hypot(tx, ty) - .023, 'tether len'),
                                 (fc(teth, 'rotation_euler', 2), atan2(ty, tx), 'tether yaw')):
            assert abs(curve.evaluate(f) - want) < 1e-5, ('slide', tag, f, curve.evaluate(f), want)
    # slide starts at the true point (pin path translated rigidly by step 1)
    assert abs(px.evaluate(slide_frames[0]) - NEW['speedboat'][0]) < 1e-5 and \
        abs(py.evaluate(slide_frames[0]) - NEW['speedboat'][1]) < 1e-5, 'slide start off true point'
    assert abs(hypot(*NEW['canoe']) - hypot(*NEW['kayak'])) < 1e-9
    assert abs(hypot(*NEW['speedboat']) - hypot(*NEW['houseboat'])) < 1e-9
    # C1f: FIRST is in build frames; the scene is retimed, so measure the window from
    # the earliest key of anything moved/rescaled (their scale-in keys), FIRST as a cross-check.
    firsts = []
    for name in {m[0] for m in log['moved']} | {r[0] for r in log['rescaled']}:
        ad = O[name].animation_data
        if ad and ad.action:
            firsts += [min(kp.co[0] for c in ad.action.fcurves for kp in c.keyframe_points)]
    log['window'] = [int(min(firsts + [min(FIRST.values())])), s.frame_end]
    log['window_first_keys_min'] = int(min(firsts)) if firsts else None
    log['asserts'] = 'PASS'
    bpy.ops.wm.save_as_mainfile(filepath=out, compress=True, copy=True)
    json.dump(log, open(out + '.c1.json', 'w'), indent=1)
    print('C1 PASS', json.dumps({'moved': len(log['moved']), 'rescaled': len(log['rescaled']),
                                 'unmatched': len(log['unmatched_named']), 'window': log['window']}))


if __name__ == '__main__':
    main()
