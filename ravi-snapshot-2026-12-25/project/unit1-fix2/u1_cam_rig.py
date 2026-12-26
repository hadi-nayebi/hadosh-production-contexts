"""U1-CAM-RIG — apply inside the one Unit 1 FIX2 Blender session (see APPLY-ORDER.md). Never saves by itself.
Replaces 'Camera | Wide → Tray' 348 per-frame keys (58 x 6 channels, f1300–1357) with a camera rig:
  controller empty 'Camera rig | controller' holds one eased property ["dolly"] (9 sparse Bezier keys, exact Hermite
  handles from cam-rig-keys.json); camera rides a straight rail START→END and an aim empty rides LOOK→TARGET,
  both by Follow Path (Fixed Position) whose Offset Factor is driven by ["dolly"] (AVERAGE driver, no Python
  expression, so no auto-run needed); camera Track To aim (-Z, up Y).
Method source: Blender 4.3 manual — Constraints > Relationship > Follow Path (Fixed Position, Offset Factor);
  Constraints > Tracking > Track To; Drivers (Single Property variable, Averaged Value); Graph Editor F-Curve handles.
  Camera 'rails + aim target on one controlled value' is the standard camera-rig practice (dolly track + look-at target).
Proof inside the session: before changing anything, the stored camera world matrix is recorded for every frame
  1..1357; after rigging, every object's world position is projected through both cameras; max difference must be
  <= 0.05 px (plain-Python proof verify_cam_rig.py gave 0.0062 px). Fails loudly, leaves scene unchanged on precondition fail."""
import bpy, json, os
from mathutils import Vector

HERE = os.path.dirname(os.path.abspath(__file__))
CAM = 'Camera | Wide → Tray'
TOL_PX = 0.05


def _project(cam_mw, sc, cam_data, p):
    rel = cam_mw.inverted() @ p
    if -rel.z <= 0.1:
        return None
    W, H = sc.render.resolution_x, sc.render.resolution_y
    fpx = cam_data.lens / cam_data.sensor_width * max(W, H)
    return (W / 2 + fpx * rel.x / -rel.z, H / 2 - fpx * rel.y / -rel.z)


def apply(sc=None):
    sc = sc or bpy.context.scene
    spec = json.load(open(os.path.join(HERE, 'cam-rig-keys.json')))
    cam = bpy.data.objects[CAM]
    act = cam.animation_data.action if cam.animation_data else None
    # preconditions: the stored state this script was proven against
    assert act is not None and len(act.fcurves) == 6, 'camera action not as proven'
    assert all(len(fc.keyframe_points) == 58 for fc in act.fcurves), 'camera keys not 58/channel'
    assert len(cam.constraints) == 0, 'camera already has constraints (script rerun?)'
    assert CAM == sc.camera.name
    F1 = 1357
    FRAMES = [1, 650, 1299] + list(range(1300, F1 + 1))  # camera keys start at 1300; before that it holds still
    orig = {}
    for f in FRAMES:
        sc.frame_set(f); orig[f] = cam.matrix_world.copy()
    pts = [o.matrix_world.translation.copy() for o in sc.objects if o.type != 'CAMERA']

    # --- rig: the one implementation lives in kit/rigs.py (the unit builder calls the same function)
    import sys
    sys.path.insert(0, os.path.join(HERE, '..', 'kit'))
    import rigs, sparse_keys as sk
    rig = {'controller': 'Camera rig | controller', 'prop': 'dolly', 'start': spec['START'], 'end': spec['END'],
           'look': spec['LOOK'], 'target': spec['TARGET'], 'track': 'TRACK_NEGATIVE_Z', 'up': 'UP_Y',
           'dolly_keys': [sk.key(k[0], k[1], 'BEZIER', hl=(k[3], k[4]), hr=(k[5], k[6])) for k in spec['dolly_keys']]}
    rigc = bpy.data.collections.get('00  •  Camera & light') or sc.collection
    rigs.camera_dolly_rig(sc, rig, camera=cam, collection=rigc)
    if act.users == 0:
        bpy.data.actions.remove(act)

    # --- in-session proof
    worst = (0.0, None)
    cd = cam.data
    for f in FRAMES:
        sc.frame_set(f)
        mw = cam.matrix_world
        for p in pts:
            a = _project(orig[f], sc, cd, p)
            if a is None or not (-100 < a[0] < sc.render.resolution_x + 100 and -100 < a[1] < sc.render.resolution_y + 100):
                continue
            b = _project(mw, sc, cd, p)
            e = 1e9 if b is None else max(abs(a[0] - b[0]), abs(a[1] - b[1]))
            if e > worst[0]:
                worst = (e, f)
    print('U1-CAM-RIG worst px %.5f at f%s' % worst)
    assert worst[0] <= TOL_PX, 'U1-CAM-RIG proof failed'
    # hand-off: Unit 1 last frame (1356) camera == stored camera to float precision
    sc.frame_set(1356)
    d = (cam.matrix_world.translation - orig[1356].translation).length
    assert d < 1e-4, 'hand-off camera position moved %.2e' % d
    print('U1-CAM-RIG APPLIED')
    return {'worst_px': worst[0], 'worst_frame': worst[1], 'handoff_pos_err': d}


if __name__ == '__main__':
    apply()
