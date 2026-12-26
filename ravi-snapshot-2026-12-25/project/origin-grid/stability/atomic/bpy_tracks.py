"""bpy track I/O for the atomic world-space edits. Objects in the Unit 5 scene are unparented and
keyed through their own action (stage.bake). We read every channel per frame with fcurve.evaluate
(no frame_set over 11k objects) and write per-frame keys back, so untouched frames keep their
exact old values. Camera reads are used only for: the reference-frame conversion (once per span)
and the reporting/asserts; never to place an object per frame."""
import bpy, numpy as np, json, os, time
from pathlib import Path

CH = {'location': 3, 'rotation_quaternion': 4, 'scale': 3, 'color': 4}
HERE = Path(__file__).resolve().parent
REPORTS = HERE / 'reports'

def frames():
    sc = bpy.context.scene
    return np.arange(sc.frame_start, sc.frame_end + 1)

def ob(name):
    o = bpy.data.objects.get(name)
    assert o is not None, f'missing object: {name}'
    assert o.parent is None, f'{name} is parented; per-fcurve read would be wrong'
    assert not o.constraints, f'{name} has constraints'
    ad = o.animation_data
    if ad:
        assert not ad.nla_tracks, f'{name} has NLA tracks'
        assert not ad.drivers, f'{name} has drivers'
    if o.type != 'CAMERA':
        assert o.rotation_mode == 'QUATERNION', f'{name} rotation_mode {o.rotation_mode}'
    return o

def read(o, prop, fr):
    n = CH[prop]; out = np.empty((len(fr), n))
    act = o.animation_data.action if o.animation_data else None
    static = np.array(getattr(o, prop)[:], float)
    for i in range(n):
        fc = act.fcurves.find(prop, index=i) if act else None
        out[:, i] = [fc.evaluate(float(f)) for f in fr] if fc else static[i]
    return out

def read_all(o, fr):
    return {p: read(o, p, fr) for p in (CH if o.type != 'CAMERA' else ('location', 'rotation_quaternion'))}

def visible(tr):
    return (tr['color'][:, 3] > 1e-3) & (tr['scale'].min(1) > 1e-7)

def write(o, prop, fr, values):
    """Replace prop's fcurves with one key per frame (linear). Equal neighbours keep exact holds."""
    act = o.animation_data_create().action or bpy.data.actions.new(o.name)
    o.animation_data.action = act
    for i in range(CH[prop]):
        fc = act.fcurves.find(prop, index=i)
        if fc: act.fcurves.remove(fc)
        col = np.ascontiguousarray(values[:, i], dtype='f8')
        if np.ptp(col) < 1e-12:
            v = list(getattr(o, prop)); v[i] = float(col[0]); setattr(o, prop, v); continue
        fc = act.fcurves.new(prop, index=i, action_group=prop)
        pts = fc.keyframe_points; pts.add(len(fr))
        pts.foreach_set('co', np.column_stack([fr.astype('f8'), col]).ravel())
        pts.foreach_set('interpolation', np.ones(len(fr), dtype=np.int32))  # LINEAR
        fc.update()

def cam_track(fr):
    cam = bpy.context.scene.camera
    assert cam.parent is None and not cam.constraints
    tr = read_all(cam, fr)
    q = tr['rotation_quaternion']; q /= np.linalg.norm(q, axis=1, keepdims=True)
    data = cam.data; sc = bpy.context.scene
    assert data.sensor_fit in ('AUTO', 'HORIZONTAL') and sc.render.resolution_x >= sc.render.resolution_y
    F = sc.render.resolution_x * data.lens / data.sensor_width
    return tr['location'], q, F

def spans(mask):
    """Contiguous True runs -> list of (i0, i1) inclusive indices."""
    idx = np.flatnonzero(mask)
    if not len(idx): return []
    cut = np.flatnonzero(np.diff(idx) > 1)
    starts = np.r_[idx[0], idx[cut + 1]]; ends = np.r_[idx[cut], idx[-1]]
    return list(zip(starts.tolist(), ends.tolist()))

class Timer:
    def __init__(self, job): self.job = job; self.t0 = time.time()
    def report(self, data):
        data = dict(job=self.job, seconds=round(time.time() - self.t0, 2), **data)
        REPORTS.mkdir(exist_ok=True)
        (REPORTS / f'{self.job}.json').write_text(json.dumps(data, indent=1, default=float))
        print(f'{self.job} REPORT', json.dumps(data, default=float))
        return data
