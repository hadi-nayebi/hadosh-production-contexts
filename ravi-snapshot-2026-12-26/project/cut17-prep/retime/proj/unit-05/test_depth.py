"""Read-only audit of the saved Blender scene against the locked workshop.

Run with Blender 4.3.2, a saved Unit 5 scene and the two coordinate files
alongside this script. The final argument after -- is the JSON report.
The test uses Blender's evaluated meshes and camera, independent of the rig.
"""
import hashlib
import json
import sys
from pathlib import Path

import bpy
import numpy as np
from mathutils import Quaternion, Vector
from bpy_extras.object_utils import world_to_camera_view


ROOT = Path(__file__).resolve().parent
DATA = next(path for path in (ROOT, ROOT / 'Study05', ROOT / 'Unit05')
            if (path / 'plate4.json').is_file())
SCALE = 0.031
DEPTH = 33.0
NAMES = 'canoe kayak longship coracle runabout speedboat galleon yacht hovercraft houseboat cutter carrack trireme'.split()
SC = bpy.context.scene
FPS = SC.render.fps / SC.render.fps_base
MEAN_COMPLETE=json.loads((DATA/'motion-plan.json').read_text())['B055']['speech_cues']['average']+.21
BEAT = (SC.timeline_markers['B056'].frame-1) / FPS
TURN = BEAT + .33666666666666667
END = TURN + 4.71
SIZE = np.array([SC.render.resolution_x, SC.render.resolution_y]) * SC.render.resolution_percentage / 100
ERRORS = {}
REPORT = {}


def source(path, expected):
    raw = (DATA / path).read_bytes()
    actual = hashlib.sha256(raw).hexdigest()
    if actual != expected:
        raise ValueError('Mismatch with locked R4 reference in ' + path)
    REPORT.setdefault('source_sha256', {})[path] = actual
    return json.loads(raw)


def check(condition, name):
    if not condition:
        err = ERRORS.setdefault(name, {'first_frame': SC.frame_current, 'count': 0})
        err['last_frame'] = SC.frame_current
        err['count'] += 1


def unit(v):
    return v / np.maximum(np.linalg.norm(v, axis=-1, keepdims=True), 1e-15)


def degrees(cosine):
    return np.degrees(np.arccos(np.clip(cosine, -1., 1.)))


def spread(vectors, average):
    # A 5% transverse/axial ratio means atan(0.05), not five degrees.
    # Also check the largest angle between any two of the thirteen rays.
    rays = unit(vectors)
    along = rays @ unit(average)
    angular = float(degrees(along.min()))
    slope = np.sqrt(np.maximum(0., 1. - along ** 2)) / np.maximum(along, 1e-15)
    return {'max_angle_to_mean_deg': angular,
            'max_transverse_over_axial': float(slope.max()),
            'max_pair_angle_deg': float(degrees((rays @ rays.T).min()))}


def bundle(group, vectors, average):
    values = spread(vectors, average)
    for key, val in values.items():
        group[key] = max(group.get(key, 0.), val)
    check(values['max_transverse_over_axial'] < 0.05, group['name'] + ' maximum deviation must stay below 5%')
    check(values['max_pair_angle_deg'] < 5., group['name'] + ' total angular spread must stay below 5 degrees')


def point(ob):
    return np.array(ob.matrix_world.translation, dtype=float)


def axis(ob):
    # All rod and head meshes start at local Z = 0 and end at Z = 1.
    return np.array(ob.matrix_world.col[2][:3], dtype=float)


def end(ob):
    return point(ob) + axis(ob)


def visible(ob):
    return (not ob.hide_render and ob.color[3] >= .999 and
            min(abs(v) for v in ob.matrix_world.to_scale()) > 1e-8)


def screen(world):
    v = world_to_camera_view(SC, SC.camera, Vector(world))
    check(v.z > 0, 'Projection fell behind the camera')
    return SIZE * (v.x, 1. - v.y)


def frame(t):
    return int(round(t * FPS)) + 1


def audit():
    plate = source('plate4.json', '7fe1551116055d7a11f246fe1d53b0f114b3c5e0c3da92c9d921b09adc2563e6')
    first = source('plate3.json', '9420c6c5b9d4de13bf75f87888c7bd999e49605b9d19ce8fc21845ba93fe0006')
    handoff = source('assets/camera-handoff.json', '3da24eed1cf4758a3fb8e5e53dccc0cb069255aedae4f9dd1da96da99e7589d4')
    turn = Quaternion(handoff['unit4_end'][-1]['rotation_wxyz']) @ Quaternion(first['camera']['rx']).inverted()
    original = np.array([np.subtract(plate['Map pin | ' + k]['pos'], plate['Vector | ' + k]['pos']) for k in NAMES])
    local = np.array([turn @ Vector(v) for v in original])
    center = np.array(handoff['origin_world'])
    forward = unit(np.array(turn @ (Quaternion(plate['camera']['rx']) @ Vector((0, 0, 1)))))
    far = center - forward * DEPTH * SCALE
    pins = center + SCALE * local
    mean = pins.mean(axis=0)
    expected_back = (local @ forward) < 0
    assert sum(expected_back) == 7 and np.linalg.matrix_rank(local) == 3
    objects = SC.objects
    points = [objects['Pin | ' + k] for k in NAMES]
    heads = [objects['Head | ' + k] for k in NAMES]
    stems = [objects['Shaft | ' + k] for k in NAMES]
    shared = objects['Common run']
    middle, arrow = objects['Mean • shaft'], objects['Mean • head']
    for ob in stems + heads + [shared, middle, arrow]:
        extent = np.array([v.co.z for v in ob.data.vertices])
        check(ob.type == 'MESH' and np.allclose([extent.min(), extent.max()], [0., 1.]),
              'Expected a unit-length shaft or head mesh')
    check(len([o for o in objects if o.name.startswith('Pin | ')]) == len(NAMES), 'Unexpected number of pins')
    check((SC.frame_start, SC.frame_end, FPS) == (1, SC.timeline_markers['B056'].frame+252, 30), 'Duration or frame rate changed')
    check(tuple(SIZE) == (1280, 720), 'Preview size changed')
    REPORT['duration_seconds'] = (SC.frame_end - SC.frame_start + 1) / FPS
    REPORT['frames'] = SC.frame_end - SC.frame_start + 1
    REPORT['fps'] = FPS
    REPORT['limits'] = dict(slope_exclusive=.05, corresponding_half_angle_deg=float(np.degrees(np.arctan(.05))),
                            diameter_exclusive_deg=5., terminal_tangent_error_deg=.08,
                            world_error_m=3e-6, final_separation_exclusive_px=.1)
    REPORT['geometry'] = dict(local_rank=int(np.linalg.matrix_rank(local)), scene_scale=SCALE,
                              expected_shared_depth=DEPTH, local_zero_world=center.tolist(),
                              mean_world=mean.tolist(), expected_far_world=far.tolist())
    # The conceptual fourth coordinate is orthogonal to the three workshop
    # coordinates. Keep this separate from the camera's three-dimensional model.
    lifted = np.column_stack((original, np.full(len(original), DEPTH)))
    REPORT['orthogonal_reference_4d'] = spread(lifted, lifted.mean(axis=0))
    groups = {name: {'name': name} for name in ('world', 'wide screen', 'close screen')}
    counts = {name: 0 for name in ('wide', 'close', 'original directions', 'mean', 'end-on')}
    keys = {frame(t): t for t in (33, 35.4, 39, 40.1, 42.11, 42.87, 43.56, 43.85, 44.15, 44.52,
                                  44.88, 48, 52.27, 54.33, 54.53, 55.75, 56.4, 57.3, 59.56, 61.3,
                                  62.33, 64.05, 65.92, MEAN_COMPLETE, 80.78, TURN, TURN+1.06, TURN+2.32, TURN+4.31, END+.02, (SC.frame_end-1)/FPS)}
    cues, progression, maxerr = [], [], {}

    def track(name, val, limit):
        value = float(val)
        maxerr[name] = max(maxerr.get(name, 0.), value)
        check(value < limit, name)

    for f in range(frame(33), SC.frame_end + 1):
        SC.frame_set(f)
        t = (f - 1) / FPS
        p = np.array([point(o) for o in points])
        track('pin_error_m', np.linalg.norm(p - pins, axis=1).max(), 3e-6)
        wide = 44.90 <= t <= 51.64 or 65.92 <= t <= TURN-.01
        close = 54.47 <= t <= 61.50
        bent = 56.27 <= t <= 61.50
        if wide or close or bent or f in keys or t >= TURN:
            coords = np.array([screen(pt) for pt in p])
            far_px, zero_px, mean_px = screen(far), screen(center), screen(p.mean(axis=0))
        if close:
            # The shafts now share one stem throughout the approach. Compare
            # the endpoint cone to its distant reference in the close view.
            counts['close'] += 1
            check(visible(shared), 'Missing common segment in close view')
            track('common_root_error_m',np.linalg.norm(point(shared)-far),3e-6)
            bundle(groups['close screen'], coords - far_px, mean_px - far_px)
        if wide:
            kind = 'wide'
            counts[kind] += 1
            roots = np.array([point(o) for o in stems])
            check(all(visible(o) for o in stems), 'Straight shafts hidden')
            track('shaft_root_error_m', np.linalg.norm(roots - far, axis=1).max(), 3e-6)
            root = roots.mean(axis=0)
            shaft_rays = unit(np.array([axis(o) for o in stems]))
            track('straight_shaft_error_deg', degrees(np.sum(shaft_rays * unit(p - root), axis=1)).max(), .08)
            if 'measured_shared_depth' not in REPORT['geometry']:
                REPORT['geometry']['measured_shared_depth'] = float(np.linalg.norm(center - root) / SCALE)
            bundle(groups['world'], p - root, p.mean(axis=0) - root)
            origin_px = screen(root)
            bundle(groups[kind + ' screen'], coords - origin_px, mean_px - origin_px)
            if wide:
                check(np.all((origin_px >= 0) & (origin_px < SIZE)), 'Far origin outside the wide frame')
        if bent:
            counts['original directions'] += 1
            check(visible(shared) and all(visible(o) for o in heads), 'Missing incoming run or head')
            track('incoming_start_error_m', np.linalg.norm(point(shared) - far), 3e-6)
            track('local_joint_error_m', np.linalg.norm(end(shared) - center), 3e-6)
            rays = unit(np.array([axis(o) for o in heads]))
            delta = degrees(np.sum(rays * unit(local), axis=1))
            track('terminal_tangent_error_deg', delta.max(), .08)
            signed = (p - end(shared)) @ forward / SCALE
            check(np.array_equal(signed < 0, expected_back) and sum(signed > 0) == 6, 'Wrong forward and backward identities')
            check(np.array_equal(rays @ forward < 0, expected_back), 'Terminal heads point the wrong way')
            offset = coords - screen(end(shared))
            check(np.array_equal(offset[:, 0] < 0, expected_back), 'Backward branches lost in projection')
            quadrants = [int(np.sum((x * offset[:, 0] > 0) & (y * offset[:, 1] > 0)))
                         for x, y in ((-1, -1), (1, -1), (-1, 1), (1, 1))]
            check(min(quadrants) > 0, 'Projected local tips do not occupy all quadrants')
            if 'local_view' not in REPORT:
                REPORT['local_view'] = dict(backward=[k for k, v in zip(NAMES, signed) if v < 0],
                                            forward=[k for k, v in zip(NAMES, signed) if v > 0],
                                            signed_depth=dict(zip(NAMES, signed.tolist())),
                                            quadrants=dict(zip(('upper_left', 'upper_right', 'lower_left', 'lower_right'), quadrants)),
                                            center_px=screen(end(shared)).tolist(),
                                            tip_positions_px=dict(zip(NAMES, coords.tolist())))
        if t >= MEAN_COMPLETE:
            counts['mean'] += 1
            check(visible(middle) and visible(arrow), 'Mean hidden, faded or collapsed')
            track('mean_start_error_m', np.linalg.norm(point(middle) - far), 3e-6)
            track('mean_end_error_m', np.linalg.norm(end(arrow) - mean), 3e-6)
            check(float(np.dot(unit(axis(middle)), unit(mean - far))) > .999999 and
                  float(np.dot(unit(axis(arrow)), unit(mean - far))) > .999999, 'Mean meshes are off-axis')
            # The head base may overlap the shaft to prevent a raster seam.
            # Its tip must still be attached to the shaft on the same line.
            u = unit(mean - far)
            a, b = point(arrow) - far, end(middle) - far
            track('mean_base_off_axis_m', np.linalg.norm(a - (a @ u) * u), 3e-6)
            check(0 < a @ u <= b @ u + 3e-6 <= np.linalg.norm(mean - far) + 6e-6,
                  'Mean shaft and arrowhead are disconnected')
            if t >= TURN:
                gap = float(np.linalg.norm(screen(point(middle)) - screen(end(arrow))))
                progression.append(gap)
                if t >= END+.02:
                    counts['end-on'] += 1
                    track('end_on_mean_separation_px', gap, .1)
        if f in keys:
            data = dict(cue_s=keys[f], frame=f, actual_s=round(t, 5), far_px=far_px.tolist(),
                        zero_px=zero_px.tolist(), mean_px=mean_px.tolist(),
                        far_to_mean_px=float(np.linalg.norm(far_px - mean_px)),
                        far_to_local_px=float(np.linalg.norm(far_px - zero_px)),
                        tip_spread_px=np.ptp(coords, axis=0).tolist())
            if shared.color[3] > .01:
                data['junction_px'] = screen(end(shared)).tolist()
            if t >= MEAN_COMPLETE:
                data['mean_mesh_span_px'] = float(np.linalg.norm(screen(point(middle)) - screen(end(arrow))))
                data['mean_mesh_opacity'] = [float(o.color[3]) for o in (middle, arrow)]
            cues.append(data)
    check(all(counts.values()), 'An entire test interval was absent')
    if progression:
        REPORT['return'] = dict(start_px=progression[0], final_px=progression[-1],
                                max_increase_px=float(max(0., np.diff(progression).max())))
        check(REPORT['return']['max_increase_px'] < .05, 'Mean separation grows during the return')
    REPORT.update(angle_tests=groups, measured_frames=counts, maximum_errors=maxerr, cues=cues, failures=ERRORS)


saved_frame = SC.frame_current
try:
    audit()
finally:
    SC.frame_set(saved_frame)
result = json.dumps(REPORT, indent=2, ensure_ascii=False, allow_nan=False)
if '--' in sys.argv:
    Path(sys.argv[sys.argv.index('--') + 1]).write_text(result + '\n', encoding='utf-8')
print(result)
if ERRORS:
    raise AssertionError('Depth audit failed: ' + ', '.join(ERRORS))
