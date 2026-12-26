"""C2 (H100): Unit 4 patrol cutter example at its TRUE map spot, world size.

purpose.vessels() put 'B043 | Patrol course' at placed(x, y, 1.55): a point
1.55 units in front of the camera's picture plane, chosen so it shows at a
screen spot (lower right). The cutter has a real data point: its arrow tip
('Map pin | cutter', spatial.py stem/liftword: (x, y, z-.005)). Hadi's rule:
put it there, world size, camera moves around it.

New placement: the model rests ON the cutter's tip; the glide keeps its old
world length and timing (old x(f) - x(1040)) and ends at the tip at f1040.
Size stays the authored world scale (.46), never camera-compensated.
The 'Function | Patrol' thread runs from the cutter word's right edge to the
model, per frame (both ends are world objects).

Not changed (flag for Ravi/Hadi): 'B044 | Home' + the trials study and the
B045 register use the same placed() construction but are demonstrations with
no data point of their own (see report).

Run in Blender on a COPY of Picture-04-Ravi-v4c.blend (never save over it):
  blender -b -t 2 Picture-04-Ravi-v4c.blend --python c2_u4_cutter_world.py \
     [--python c3_u4_word_lanes_world.py] -- --out Picture-04-Ravi-v5-C.blend
"""
import sys, json
from mathutils import Vector

SPAN = (985, 1301)        # patrol on at 985, off(1281, 20)
THREAD = (1021, 1293)     # 'Function | Patrol' on 1021, off(1280, 13)
REST = 1040
WORD_HALF = .615 / 2      # spatial.stem: SLOTS['cutter'] width .615


def main():
    import bpy
    argv = sys.argv[sys.argv.index('--') + 1:]
    out = argv[argv.index('--out') + 1]
    assert 'v4c.blend' not in out and out != bpy.data.filepath, 'refuse to overwrite the delivered scene'
    s = bpy.context.scene
    O = bpy.data.objects
    patrol, pin, word = O['B043 | Patrol course'], O['Map pin | cutter'], O['Word | cutter']
    thread = O['Function | Patrol']
    rod = [c for c in thread.children if c.type == 'MESH'][0]
    act = patrol.animation_data.action
    fx = act.fcurves.find('location', index=0)
    glide = {f: fx.evaluate(f) - fx.evaluate(REST) for f in range(SPAN[0], SPAN[1] + 1)}
    for i in range(3):
        c = act.fcurves.find('location', index=i)
        if c:
            act.fcurves.remove(c)
    v_old = rod.location * 2          # rod built (0,0,0)->(b-a): centre = v/2
    sz0 = rod.scale.z
    log = {'patrol': {}, 'thread': {}}

    def tip(f):
        s.frame_set(f)
        return pin.matrix_world.translation + Vector((0, 0, .005))

    for f in range(SPAN[0], SPAN[1] + 1):
        w = tip(f) + Vector((glide[f], 0, 0))
        patrol.location = patrol.parent.matrix_world.inverted() @ w
        patrol.keyframe_insert('location', frame=f)
        if f in (SPAN[0], REST, SPAN[1]):
            log['patrol'][f] = [round(v, 5) for v in w]
    for c in act.fcurves:
        if c.data_path == 'location':
            for kp in c.keyframe_points:
                kp.interpolation = 'LINEAR'

    # Thread: word edge -> model, both world points, keyed per frame.
    for c in list(thread.animation_data.action.fcurves if thread.animation_data and thread.animation_data.action else []):
        if c.data_path == 'location':
            thread.animation_data.action.fcurves.remove(c)
    for f in range(THREAD[0], THREAD[1] + 1):
        s.frame_set(f)
        a = word.matrix_world @ Vector((WORD_HALF, 0, 0))
        b = patrol.matrix_world.translation + Vector((0, 0, .03))
        inv = thread.parent.matrix_world.inverted()
        thread.location = inv @ a
        thread.keyframe_insert('location', frame=f)
        v = inv.to_3x3() @ (b - a)
        rod.location = v / 2
        rod.rotation_euler = v.to_track_quat('Z', 'Y').to_euler()
        rod.scale.z = sz0 * v.length / v_old.length
        for path in ('location', 'rotation_euler', 'scale'):
            rod.keyframe_insert(path, frame=f)
        if f in (THREAD[0], THREAD[1]):
            log['thread'][f] = {'a': [round(x, 5) for x in a], 'b': [round(x, 5) for x in b]}

    # Asserts: the model sits on the cutter tip from REST to the end of the span.
    for f in range(REST, SPAN[1] + 1):
        t = tip(f)
        d = (patrol.matrix_world.translation - t).length
        assert d < 1e-5, ('patrol off tip', f, d)
    for f in range(SPAN[0], REST):
        t = tip(f)
        d = patrol.matrix_world.translation - t
        assert abs(d.y) < 1e-5 and abs(d.z) < 1e-5, ('glide leaves the tip line', f)
    log['window'] = [SPAN[0], SPAN[1]]
    log['asserts'] = 'PASS'
    bpy.ops.wm.save_as_mainfile(filepath=out, compress=True, copy=True)
    json.dump(log, open(out + '.c2.json', 'w'), indent=1)
    print('C2 PASS', json.dumps(log['patrol']))


if __name__ == '__main__':
    main()
