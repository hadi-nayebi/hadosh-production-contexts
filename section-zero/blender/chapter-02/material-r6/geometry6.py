"""Sample the saved R6 scene in place, without rebuilding the drawing.

blender -b -t 1 --factory-startup --disable-autoexec final6/Chapter-2.blend --python-exit-code 1 -P geometry6.py
"""
import hashlib
import json
from pathlib import Path
import sys

import bpy
import numpy as np
from numpy.linalg import norm

ROOT = Path(__file__).resolve().parent
sys.dont_write_bytecode = True
sys.path[:0] = [str(ROOT), str(ROOT/'r2')]
import map6
import r4data as D

s = bpy.context.scene
objects = s.objects
source = Path(bpy.data.filepath).resolve()
assert source == ROOT/'final6/Chapter-2.blend', source
digest = hashlib.sha256(source.read_bytes()).hexdigest()
assert len(bpy.data.scenes) == 1 and s.camera and not any(m.camera for m in s.timeline_markers)
assert sum(o.type == 'CAMERA' for o in objects) == 1
assert s.render.fps == 30 and s.render.fps_base == 1
assert s.frame_start <= 4965 and s.frame_end >= 8150
assert len(D.HOMES) == 12
vectors = [tuple(objects['arrow/home.'+n+'/'+k] for k in ('head','shaft','bend')) for n in D.HOMES]
groups = {k: [D.HOMES.index(n) for n in v] for k,v in D.GROUPS.items()}
assert set(groups) == {'wood','brick','stone'} and all(len(v) == 4 for v in groups.values())
assert sorted(sum(groups.values(), [])) == list(range(12))

# Reconstruct the three readings from the saved examples before using the display transform.
rows = json.loads(s['fixtures'])
assert rows == [list(r) for r in D._FIXTURE]
fixture = np.array([r[1:] for r in rows], dtype=float)
pitch = fixture[:,4:]
crossings = np.divide(1., pitch, out=np.zeros_like(pitch), where=pitch != 0.)
raw = np.column_stack([crossings, fixture[:,2]])
features = (raw-raw.mean(axis=0))/raw.std(axis=0)*[1.,1.,-1.]
np.testing.assert_allclose(features, map6.X, rtol=0, atol=1e-10)
measurements = json.loads((ROOT/'r2/motion/measurements.json').read_text())
H = np.array(measurements['house'])
B = np.array(measurements['dwellings']['basis'])
trans = np.array(json.loads(s['display_coordinates']))
np.testing.assert_allclose(trans, map6.T6, rtol=0, atol=1e-9)
assert np.linalg.matrix_rank(trans) == 3
axes = trans@B.T
final = H+features@axes
np.testing.assert_allclose(final, map6.pos, rtol=0, atol=1e-8)

def orthogonality_error(basis):
    # Row directions may be reflected and have different lengths.
    unit = basis/norm(basis,axis=1)[:,None]
    err = float(np.max(abs(unit@unit.T-np.eye(3))))
    assert err <= 2e-6, ('axis cosine', err)
    return err

orthogonality = {name:orthogonality_error(a) for name,a in (
    ('inherited',B.T), ('display',trans), ('world',axes))}
TOL = 2.e-6   # Blender world units, about four float32 increments near x=5
peaks = {}

def check(name, delta):
    error = float(np.max(norm(np.atleast_2d(delta),axis=1)))
    assert error <= TOL, (s.frame_current, name, error, TOL)
    peaks[name] = max(error,peaks.get(name,0.))

def mark(name):
    return np.array(objects[name].matrix_world.translation)

def on(o):
    return not o.hide_render and not o.hide_viewport and o.color[3] > 0

def cap_center(mesh, z):
    ring = [v.co[:] for v in mesh.vertices if abs(v.co.z-z) < 1.e-7]
    assert len(ring) >= 8, (mesh.name,z)
    return np.r_[np.mean(ring,axis=0),1.]

caps = {}
def ends(o, head=False):
    # Sample the mesh rings at tip and seat, or tail and neck, in world space.
    assert o.type == 'MESH' and not o.modifiers and min(abs(v) for v in o.scale) > 0, o.name
    key = (o.data.as_pointer(),head)
    if key not in caps:
        planes = (0,-1) if head else (0,1)
        caps[key] = np.stack([cap_center(o.data,z) for z in planes],axis=1)
    return (np.array(o.matrix_world)[:3] @ caps[key]).T

def bend_ends(bend, tip):
    assert len(bend.data.splines) == 1 and bend.data.bevel_depth > 0
    curve = bend.data.splines[0]
    assert len(curve.bezier_points) == 4 and not curve.use_cyclic_u
    world = np.array(bend.matrix_world)[:3]
    def point(p):
        return world @ np.r_[p,1.]
    tail,left,right,last = curve.bezier_points
    direction = (tip-H)/norm(tip-H)
    for p in (right.co,right.handle_right,last.handle_left,last.co):
        check('bend_exit_off_radial',np.cross(point(p)-H,direction))
    assert np.dot(point(last.co)-H,direction) > 0
    assert max(norm(point(p.co)-H) for p in (left,right)) < .00411
    return point(tail.co),point(last.co)

def frame(seconds):
    return round(seconds*30)+1

review = frame(265.8)
samples = sorted({4965, 5060, 5154, 5155, 5210, frame(175.2), review, 8150}
                 | {frame(t) for t in (181, 189, 198, 206, 214, 223, 230, 237, 244, 252, 259, 263)}
                 | set(range(8002,8009)) | {8022,8054,8086,8118})
straight = bent = 0
bent_frames = []
full_lengths = {}
for f in samples:
    s.frame_set(f)
    tips, tails = [], []
    for head,shaft,bend in vectors:
        assert on(head) and (on(shaft) != on(bend)), (f,head.name)
        tip,seat = ends(head,head=True)
        if on(shaft):
            straight += 1
            tail,neck = ends(shaft)
            check('straight_cap_to_head',neck-seat)
            if f >= frame(175.2):
                check('straight_origin',tail-H)
        else:
            bent += 1
            bent_frames.append(f)
            tail,neck = bend_ends(bend,tip)
            check('bend_end_to_head',neck-seat)
        tips.append(tip)
        tails.append(tail)
    assert bent_frames.count(f) in (0,12), ('mixed shaft states',f)
    check('common_tail',np.array(tails)-tails[0])
    tips = np.array(tips)
    check('fixed_display',tips-final)
    middle = tips.mean(axis=0)
    check('overall_mean',middle-H)
    check('all_homes_marker',mark('Material | mean of 12')-middle)
    for tag,indices in groups.items():
        center = tips[indices].mean(axis=0)
        check(tag+'_centroid',center-mark('Mean of words | '+tag))
        if f == review:
            head,shaft = (objects['Material | R6 '+tag+' mean '+k] for k in ('head','shaft'))
            assert on(head) and on(shaft), (f,tag)
            tip,seat = ends(head,head=True)
            tail,neck = ends(shaft)
            check(tag+'_from_mean',tail-middle)
            check(tag+'_to_group',tip-center)
            check(tag+'_shaft_to_head',neck-seat)
            check(tag+'_full_length',norm(neck-tail)+norm(tip-seat)-norm(center-middle))
            full_lengths[tag] = float(norm(tip-tail))

assert straight+bent == 12*len(samples) and straight and bent
assert len(full_lengths) == 3
assert hashlib.sha256(source.read_bytes()).hexdigest() == digest
report = dict(scene_sha256=digest, camera=s.camera.name, homes=len(vectors),
              checked_frames=samples, sampled_bend_frames=sorted(set(bent_frames)),
              straight_connections=straight, bent_connections=bent,
              mean_arrow_frame=review, mean_arrow_lengths_world_units=full_lengths,
              home_heads_enabled_at_mean_frame=len(vectors),
              readings=['seams crossed going up one metre','seams crossed going across one metre',
                        'weight of equal volumes (lighter is positive)'],
              world_units_per_standard_deviation=norm(axes,axis=1).tolist(),
              max_abs_cosine_error=orthogonality, tolerance_world_units=TOL,
              max_error_world_units=peaks)
dest = ROOT/'final6/qa/geometry.json'
dest.parent.mkdir(exist_ok=True)
dest.write_text(json.dumps(report,indent=2)+'\n')
print(dest.name,report)
