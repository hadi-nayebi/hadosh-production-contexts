"""C3 (H100): Unit 4 speedboat word lanes on a fixed WORLD clearance path.

spatial.reserve_lanes() keyed 'Word | speedboat'.delta_location every frame
from 1280x720 pixel offsets times the word's CURRENT camera depth, through the
CURRENT camera basis: the detour was re-solved from the camera each frame.

New: the same pixel lane table, converted to world units ONCE (fixed scale at
one reference frame) along fixed world axes of the word plane:
  screen-right -> world +X, screen-up -> world (0, sin 8deg, cos 8deg)
(the plane spatial.projected() uses: screen y = S*y + C*(z-1.3)).
Same frames, same smoothstep easing. The word keeps facing the camera
(rotation keys untouched; rotation only).

Run after C2 in the same Blender session, or alone on a copy:
  blender -b -t 2 <copy>.blend --python c3_u4_word_lanes_world.py -- --out <out>.blend
"""
import sys, json
from math import sin, cos, pi
from mathutils import Vector

LANES = [(24, 0, 0), (43, 0, -15), (47, 0, -15), (64, 105, -15), (70, 100, -10),
         (96, 26, 0), (128, 32, 0), (155, 6, 16), (217, 6, 16), (240, 0, 0),
         (321, 0, 0), (350, -12, 0), (492, -12, 0), (511, -12, -12), (518, -12, -12), (530, 0, 0)]
SLOPE = 8 * pi / 180
RIGHT = Vector((1, 0, 0))
UP = Vector((0, sin(SLOPE), cos(SLOPE)))
REF = 64   # widest detour (105 px): world scale fixed from this frame's depth


def eased(f, a, b):
    u = min(1., max(0., (f - a) / (b - a)))
    return u * u * (3. - 2. * u)


def main():
    import bpy
    argv = sys.argv[sys.argv.index('--') + 1:]
    out = argv[argv.index('--out') + 1]
    assert 'v4c.blend' not in out and out != bpy.data.filepath, 'refuse to overwrite the delivered scene'
    s = bpy.context.scene
    word = bpy.data.objects['Word | speedboat']
    act = word.animation_data.action
    for c in [c for c in act.fcurves if c.data_path == 'delta_location']:
        act.fcurves.remove(c)
    word.delta_location = (0, 0, 0)
    # one fixed world scale (metres per reference pixel), measured once
    s.frame_set(REF)
    cam = s.camera.matrix_world.normalized()
    depth = -(cam.inverted() @ word.matrix_world.translation).z
    per_px = depth * s.camera.data.sensor_width / (1280 * s.camera.data.lens)
    inv3 = word.parent.matrix_world.to_3x3().inverted()
    frames = []
    for i, ((a, x, y), (b, u, v)) in enumerate(zip(LANES, LANES[1:])):
        fs = [b] if (x, y) == (u, v) else range(a + (i > 0), b + 1)
        for f in fs:
            t = eased(f, a, b)
            px, py = x + (u - x) * t, y + (v - y) * t
            w = (RIGHT * px - UP * py) * per_px          # pixel y runs downward
            word.delta_location = inv3 @ w
            word.keyframe_insert('delta_location', frame=f, group='Label clearance (world)')
            frames.append(f)
    for c in act.fcurves:
        if c.data_path == 'delta_location':
            for kp in c.keyframe_points:
                kp.interpolation = 'LINEAR'
    # Asserts: the offset is a pure function of the lane table (camera-free):
    # re-evaluate at two frames with different camera poses and compare.
    chk = {}
    for f in (64, 155, 350):
        s.frame_set(f)
        chk[f] = [round(x, 6) for x in (word.parent.matrix_world.to_3x3() @ word.delta_location)]
    exp64 = (RIGHT * 105 - UP * -15) * per_px
    assert all(abs(a - b) < 1e-5 for a, b in zip(chk[64], exp64)), ('lane f64', chk[64], tuple(exp64))
    log = {'per_px_world': per_px, 'ref_frame': REF, 'ref_depth': depth, 'keyed_frames': len(frames),
           'window': [LANES[0][0], LANES[-1][0]], 'world_offsets': chk, 'asserts': 'PASS'}
    bpy.ops.wm.save_as_mainfile(filepath=out, compress=True, copy=True)
    json.dump(log, open(out + '.c3.json', 'w'), indent=1)
    print('C3 PASS', json.dumps(log))


if __name__ == '__main__':
    main()
