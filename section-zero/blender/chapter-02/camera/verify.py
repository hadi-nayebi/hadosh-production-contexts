"""Independent, disposable optical rig tests in Blender 4.3.2.

From the source folder run
blender -b --factory-startup --disable-autoexec -t 2 --python-exit-code 1 \
  -P camera/verify.py -- /absolute/output/path.json
The generated report covers an isolated camera and world witnesses. Reopened
full scene testing against the intake remains a separate operation.
"""
from pathlib import Path
import hashlib
import json
import math
import random
import sys
import time

import bpy
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import camera
import motion

LAST = motion.LAST
SAMPLES = range(4, 4*LAST+1)
FETCH = [4, 11232, 11233, 11234, 11235, 11236, 17956, 20618, 33258, 45756, 46432]
OUTPUT = {}


def digest(array):
    return hashlib.sha256(array.tobytes()).hexdigest()


def fresh(edits=()):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    s = bpy.context.scene
    s.frame_start, s.frame_end = 1, LAST
    s.render.resolution_x, s.render.resolution_y = 1280, 720
    s.render.resolution_percentage = 100
    s.render.fps = 30
    cam = camera.build(s, edits=edits)
    anchor = bpy.data.objects.new('Witness at common origin', None)
    s.collection.objects.link(anchor)
    anchor.location = motion.COMMON
    dg = bpy.context.evaluated_depsgraph_get()
    return s, cam, cam.data, anchor, dg


def sample(rig, index):
    s, cam, optics, anchor, dg = rig
    s.frame_set(index//4, subframe=(index%4)*.25)
    if s.camera != cam or s.camera.data != optics:
        raise ValueError('Camera switch')
    if tuple(anchor.evaluated_get(dg).matrix_world.translation) != motion.COMMON:
        raise ValueError('Moved common origin')
    c = cam.evaluated_get(dg)
    m = c.matrix_world.normalized()
    o = c.data
    if (o.type != 'PERSP' or o.sensor_width != 36 or o.sensor_fit != 'HORIZONTAL'
            or o.dof.use_dof or abs(o.clip_start-.0001)>1e-9 or o.clip_end != 145):
        raise ValueError('Unregistered projection')
    return (*m.translation, *m.to_quaternion(), o.lens, o.shift_x, o.shift_y)


def peak(values):
    index = int(np.argmax(values))
    return dict(from_frame=1+index/4, magnitude=float(values[index]))


def review(rig):
    begin = time.perf_counter()
    s, cam, body, anchor, _ = rig
    assert camera.capture(cam) == []
    curves = [fc for owner in (cam, body, cam.constraints[0].target)
              for fc in owner.animation_data.action.fcurves]
    segments = 0
    for fc in curves:
        points = list(fc.keyframe_points)
        for a, b in zip(points, points[1:]):
            assert a.co.x < b.co.x
            assert a.interpolation in {'BEZIER', 'LINEAR'}
            if a.interpolation == 'BEZIER':
                assert a.co.x <= a.handle_right.x <= b.co.x
                assert a.co.x <= b.handle_left.x <= b.co.x
            assert all(math.isfinite(z) for z in (*a.co, *a.handle_right, *b.handle_left, *b.co))
            segments += 1
    data = np.array([sample(rig, i) for i in SAMPLES])
    for index in random.Random(42).sample(SAMPLES, 512):
        assert np.array_equal(data[index-4], sample(rig,index))
    q = data[:, 3:7]
    q = q / np.linalg.norm(q, axis=1)[:,None]
    dq = np.sum(q[1:]*q[:-1], axis=1)
    angles = 2*np.rad2deg(np.arccos(np.minimum(1,np.abs(dq))))
    movement = np.linalg.norm(np.diff(data[:,:3],axis=0), axis=1)
    lens = np.abs(np.diff(data[:,7]))
    velocity = np.diff(data[:,:3],axis=0)
    accel = np.linalg.norm(np.diff(velocity,axis=0),axis=1)
    drift = abs(data[4*(11439-1):]-data[-1]).max()
    assert movement.max()<.13 and angles.max()<.33 and lens.max()<.94 and drift==0
    assert data[-1,7]==35
    for f in (2808,5154,8314):
        bridge = data[(f-1)*4:f*4+1]
        assert np.max(np.abs(bridge-bridge[0])) < 1e-5
    OUTPUT['inspection'] = dict(
        blender=bpy.app.version_string, curves=len(curves), segments=segments,
        forward_samples=len(data), reproducible_random_seeks=512,
        elapsed_seconds=round(time.perf_counter()-begin,4), fingerprint=digest(data),
        lens_limits_mm=[data[:,7].min(), data[:,7].max()], hold_drift=drift,
        quarter_frame_peaks=dict(translation=peak(movement), rotation_deg=peak(angles),
            lens_mm=peak(lens), translation_second_difference=peak(accel),
            rotation_speed_change=peak(abs(np.diff(angles))),
            focal_second_difference=peak(abs(np.diff(data[:,7],n=2)))))
    return data


def reject(call, token):
    try:
        call()
    except ValueError as exc:
        if token not in str(exc):
            raise
    else:
        raise AssertionError('Undetected fault ' + token)


def faults(rig, data):
    s, cam, body, anchor, dg = rig
    def verify(index):
        got = sample(rig,index)
        if got[7] != data[index-4,7]:
            raise ValueError('Lens discontinuity')
        assert np.array_equal(got, data[index-4])
    def restored():
        assert len(bpy.data.cameras) == 1
        assert not any(m.camera for m in s.timeline_markers)
        for i in FETCH:
            verify(i)
        assert not camera.capture(cam)
    other = cam.copy()
    s.collection.objects.link(other)
    markers = s.timeline_markers
    start = markers.new('fault', frame=2808)
    end = markers.new('return', frame=2809)
    start.camera, end.camera = other, cam
    reject(lambda: verify(2808*4), 'Camera switch')
    markers.remove(start)
    markers.remove(end)
    s.camera = cam
    bpy.data.objects.remove(other, do_unlink=True)
    restored()

    fc = body.animation_data.action.fcurves.find('lens',index=0)
    key = fc.keyframe_points.insert(8314.5,65)
    fc.update()
    reject(lambda: verify(8314*4+2), 'Lens discontinuity')
    reject(lambda: camera.capture(cam), 'Unsupported channel edit')
    fc.keyframe_points.remove(next(k for k in fc.keyframe_points if k.co.x==8314.5))
    fc.update()
    restored()

    for f,dx in [(5154,0.),(5154.5,1.),(5155,0.)]:
        anchor.location.x = motion.COMMON[0]+dx
        anchor.keyframe_insert(data_path='location', frame=f)
    reject(lambda: verify(5154*4+2), 'Moved common origin')
    anchor.animation_data_clear()
    anchor.location = motion.COMMON
    restored()
    OUTPUT['rejected_and_reverted'] = ['One-frame camera switch at 2808',
        'Subframe lens jump at 8314.5', 'Common origin reset at 5154.5']


def lens_samples(cam):
    curve = cam.data.animation_data.action.fcurves.find('lens',index=0)
    return np.array([curve.evaluate(i*.25) for i in SAMPLES])


def trial(rig, data):
    begin = time.perf_counter()
    samples = {}
    def timing(name):
        nonlocal begin
        now = time.perf_counter()
        samples[name] = round(now-begin,4)
        begin = now
    # Change the easing of the in-progress zoom by nudging its central
    # control. Blender recomputes the surrounding clamped tangent sequence.
    forecast = [4481,4496]
    cam = rig[1]
    fc = cam.data.animation_data.action.fcurves.find('lens',index=0)
    knot = next(k for k in fc.keyframe_points if k.co.x==4489)
    knot.co.y += .1
    fc.update()
    edits = camera.capture(cam)
    assert len(edits)==1
    edited = lens_samples(cam)
    timing('capture_and_measure')
    rig = fresh()
    baseline = lens_samples(rig[1])
    assert np.array_equal(baseline,data[:,7])
    timing('fresh_and_measure')
    spans = camera.apply(rig[1],edits)
    assert spans == {'lens.0':forecast}
    assert np.array_equal(lens_samples(rig[1]), edited)
    assert camera.capture(rig[1]) == edits
    timing('incremental_and_measure')
    reject(lambda: camera.apply(rig[1],edits), 'changed underneath')
    delta = np.where(edited != baseline)[0]/4+1
    assert forecast[0]<=delta.min()<=delta.max()<=forecast[1]
    rig = fresh(edits)
    assert np.array_equal(lens_samples(rig[1]),edited)
    timing('independent_edit_and_measure')
    rig = fresh()
    assert np.array_equal(lens_samples(rig[1]),baseline)
    timing('undo_and_measure')
    OUTPUT['edit'] = dict(changes=edits, forecast=forecast, predicted_support=spans,
        observed_support=[delta.min(),delta.max()], changed_samples=len(delta),
        measured_samples=len(edited), clean_matches_incremental=True, stale_rejected=True,
        clean_undo=True, baseline=digest(baseline), edited=digest(edited), phase_seconds=samples)



def easing():
    """Edit only a free tangent. Integer key values themselves remain fixed."""
    start = time.perf_counter()
    predicted = [758,761]
    rig = fresh()
    cam = rig[1]
    def location(camera):
        f = camera.animation_data.action.fcurves.find('location',index=0)
        return np.array([f.evaluate(i*.25) for i in SAMPLES])
    x = cam.animation_data.action.fcurves.find('location',index=0)
    k = next(k for k in x.keyframe_points if k.co.x==758.)
    baseline = location(cam)
    k.handle_right.y += .00005
    x.update()
    edits = camera.capture(cam)
    assert len(edits)==1 and edits[0]['before']==edits[0]['after']
    reference = location(cam)
    changed = np.where(reference != baseline)[0]/4+1
    assert min(changed)>predicted[0] and max(changed)<predicted[1]
    original = fresh()[1]
    assert camera.apply(original,edits) == {'location.0':predicted}
    assert np.array_equal(location(original), reference)
    assert np.array_equal(location(fresh(edits)[1]), reference)
    assert np.array_equal(location(fresh()[1]), baseline)
    OUTPUT['easing'] = dict(changes=edits, forecast=predicted,
        observed_support=[changed.min(),changed.max()],
        changed_samples=len(changed), measured_samples=len(baseline),
        elapsed_seconds=round(time.perf_counter()-start,4),
        incremental_matches_clean=True, undo=True)


if __name__ == '__main__':
    assert bpy.app.version == (4,3,2)
    rig = fresh()
    baseline = review(rig)
    faults(rig,baseline)
    trial(rig,baseline)
    easing()
    report = json.dumps(OUTPUT, indent=2, ensure_ascii=False)+'\n'
    if '--' in sys.argv:
        Path(sys.argv[sys.argv.index('--')+1]).write_text(report)
    print(report)
