"""U1-TRAY-SPARSE — apply inside the one Unit 1 FIX2 Blender session (APPLY-ORDER.md). Never saves by itself.
Replaces 'B008 | Tray • drop' 354 per-frame keys (59 x 6, f1186–1244) with 5 keys: location Z = 3 Bezier keys
(1186, 1208 join, 1244), rotation Y = 2 Bezier keys (1186, 1244), exact Hermite handles from tray-sparse-keys.json
(the stored motion is exactly two cubics + one quadratic). Location X/Y and rotation X/Z never change: their F-curves
are deleted and the values set on the object.
Method source: Blender 4.3 manual — Graph Editor > Key > Density > Decimate (Allowed Change) / Clean Channels
(the same result computed exactly instead of greedily); F-Curve Bezier keyframe handles (Free); bouncing-ball keying
(keys only at launch/contact/apex with shaped handles).
Proof in session: evaluated world matrix of the tray root is recorded for every frame 1186..1250 before the change and
compared after: position <= 5e-6 u, rotation matrix elements <= 1e-5 (plain-Python proof verify_tray_sparse.py: 0.00005 px)."""
import bpy, json, os

HERE = os.path.dirname(os.path.abspath(__file__))
OBJ = 'B008 | Tray • drop'


def apply(sc=None):
    sc = sc or bpy.context.scene
    spec = json.load(open(os.path.join(HERE, 'tray-sparse-keys.json')))
    ob = bpy.data.objects[OBJ]
    act = ob.animation_data.action
    assert len(act.fcurves) == 6 and all(len(fc.keyframe_points) == 59 for fc in act.fcurves), 'tray keys not as proven'
    frames = list(range(1180, 1251))
    orig = {}
    for f in frames:
        sc.frame_set(f); orig[f] = ob.matrix_world.copy()
    const = {('location', 0): spec['const']['location[0]'], ('location', 1): spec['const']['location[1]'],
             ('rotation_euler', 0): spec['const']['rotation_euler[0]'], ('rotation_euler', 2): spec['const']['rotation_euler[2]']}
    for (path, idx), v in const.items():
        fc = act.fcurves.find(path, index=idx); act.fcurves.remove(fc)
        getattr(ob, path)[idx] = v

    def rekey(path, idx, ks):
        fc = act.fcurves.find(path, index=idx)
        fc.keyframe_points.clear(); fc.keyframe_points.add(len(ks))
        for kp, k in zip(fc.keyframe_points, ks):
            kp.co = (k[0], k[1]); kp.interpolation = 'BEZIER'
            kp.handle_left_type = 'FREE'; kp.handle_right_type = 'FREE'
            kp.handle_left = (k[3], k[4]); kp.handle_right = (k[5], k[6])
        fc.extrapolation = 'CONSTANT'; fc.update()
        for kp, k in zip(fc.keyframe_points, ks):
            kp.handle_left = (k[3], k[4]); kp.handle_right = (k[5], k[6])
    rekey('location', 2, spec['z_keys'])
    rekey('rotation_euler', 1, spec['rot_y_keys'])
    wp = wr = 0.0
    for f in frames:
        sc.frame_set(f); m = ob.matrix_world
        wp = max(wp, (m.translation - orig[f].translation).length)
        wr = max(wr, max(abs(m[i][j] - orig[f][i][j]) for i in range(3) for j in range(3)))
    print('U1-TRAY-SPARSE worst pos %.2e u, rot-matrix %.2e, keys %d' % (wp, wr, sum(len(fc.keyframe_points) for fc in act.fcurves)))
    assert wp <= 5e-6 and wr <= 1e-5, 'U1-TRAY-SPARSE proof failed'
    print('U1-TRAY-SPARSE APPLIED')
    return {'worst_pos': wp, 'worst_rot': wr}


if __name__ == '__main__':
    apply()
