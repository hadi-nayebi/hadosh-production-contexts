"""U1-PENCIL-PATH — FIX1 patch fallback (APPLY-ORDER.md); the unit builder calls kit/rigs.py stroke_follower()
with spec/u1-pencil-path.json directly. Never saves by itself.
Replaces the pencil's 85-key-per-channel bake (location + rotation, f523–646) and the stroke's bevel keys with one
["draw"] value (2 keys) on 'B004 | A single idea' driving: stroke bevel_factor_end, the pencil's Follow Path offset
(remap driver curve, 9 keys = polyline index→arc length), heading (delta rot Z, Generator) and tilt
('Cedar pencil' delta rot Y, Built-in Function SIN). Approach/exit stay as sparse offset keys.
Method source: see kit/rigs.py docstring (Blender 4.3 manual: Follow Path, Drivers, F-Curve Modifiers, Delta
Transforms, Bevel Start & End Mapping).
In-session proof: tip and eraser-end world positions and the stroke bevel factor are recorded for frames 500–1120
before the change; after: bevel factor identical (≤1e-6), tip/eraser projected ≤0.15 px from FIX1 while drawing
(plain-Python proof: 0.096 px; tip now on the ink end ≤0.034 px), ≤0.001 px on every other frame."""
import bpy, json, os, sys
from mathutils import Vector

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', 'kit'))


def _px(sc, cam, p):
    rel = cam.matrix_world.inverted() @ p
    W, H = sc.render.resolution_x, sc.render.resolution_y
    fpx = cam.data.lens / cam.data.sensor_width * max(W, H)
    return Vector((W / 2 + fpx * rel.x / -rel.z, H / 2 - fpx * rel.y / -rel.z))


def apply(sc=None):
    import rigs
    sc = sc or bpy.context.scene
    spec = json.load(open(os.path.join(HERE, 'spec', 'u1-pencil-path.json')))
    pen = bpy.data.objects[spec['pencil']]; stroke = bpy.data.objects[spec['stroke']]; ced = bpy.data.objects[spec['tilt_child']]
    act = pen.animation_data.action
    assert pen.parent and pen.parent.name == spec['card'], 'pencil parent not as proven'
    assert all(len(fc.keyframe_points) == 85 for fc in act.fcurves if fc.data_path in ('location', 'rotation_euler'))
    assert not pen.constraints and not (pen.animation_data and pen.animation_data.drivers), 'pencil already rigged'
    frames = range(500, 1121)
    old = {}
    for f in frames:
        sc.frame_set(f)
        old[f] = (pen.matrix_world.translation.copy(), (ced.matrix_world @ Vector((0, 0, 2.05))).copy(),
                  stroke.data.bevel_factor_end)
    rigs.stroke_follower(sc, spec)
    cam = sc.camera
    w_draw = w_kept = w_bev = 0.0
    for f in frames:
        sc.frame_set(f)
        t1 = pen.matrix_world.translation; e1 = ced.matrix_world @ Vector((0, 0, 2.05))
        e = max((_px(sc, cam, t1) - _px(sc, cam, old[f][0])).length, (_px(sc, cam, e1) - _px(sc, cam, old[f][1])).length)
        w_bev = max(w_bev, abs(stroke.data.bevel_factor_end - old[f][2]))
        if 531 <= f <= 623: w_draw = max(w_draw, e)
        else: w_kept = max(w_kept, e)
    print('U1-PENCIL-PATH drawing %.4f px, other frames %.6f px, bevel %.2e' % (w_draw, w_kept, w_bev))
    assert w_draw <= 0.15 and w_kept <= 1e-3 and w_bev <= 1e-6, 'U1-PENCIL-PATH proof failed'
    print('U1-PENCIL-PATH APPLIED')
    return {'draw_px': w_draw, 'kept_px': w_kept, 'bevel': w_bev}


if __name__ == '__main__':
    apply()
