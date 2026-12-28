"""Measure the rendered arrowheads, the three axes and the tilt in Direction 07 R7.

Open Picture-07-GEN.blend before -P. The optional -- output.json redirects
the report. Geometry readers below are shared by lesson07 and audit07.
"""
import itertools
import json
import math
import statistics
import sys
from pathlib import Path

import bpy
from mathutils import Vector as V, Matrix
from bpy_extras.object_utils import world_to_camera_view

P = Path(__file__).resolve().parent
sys.path.insert(0, str(P))
from clock07 import shot_frame

scene = bpy.context.scene
camera, objects = scene.camera, scene.objects
spec = P / 'unit7-build/spec'


def read(name):
    return json.loads((spec / (name + '.json')).read_bytes())


def write_report(name, data):
    path = P.parent / 'checks' / (name + '.json')
    if '--' in sys.argv:
        path = Path(sys.argv[sys.argv.index('--') + 1])
    path.parent.mkdir(exist_ok=True, parents=True)
    path.write_text(json.dumps(data, indent=2, ensure_ascii=False, allow_nan=False) + '\n')


def frame(t):
    return shot_frame(round(t * 30) + 1)


def projected(v):
    r = world_to_camera_view(scene, camera, v)
    assert r.z > 0, (scene.frame_current, v, 'behind camera')
    return V((1280 * r.x, 720 * (1 - r.y)))


def loc(name):
    return objects[name].matrix_world.translation.copy()


def average(points):
    # Avoid adding world coordinates in single precision.
    return V([statistics.fmean(v[j] for v in points) for j in range(3)])


def angle(u, v):
    assert u.length > 0 and v.length > 0
    return math.degrees(math.atan2(u.cross(v).length, u.dot(v)))


def visible(name, alpha=.2):
    o = objects[name]
    assert not (o.hide_render or o.hide_viewport) and o.color[3] >= alpha, (
        scene.frame_current, name, o.hide_render, o.hide_viewport, o.color[3])
    return o


class Ray:
    """Sample the real mesh rims, including any object transforms and constraints."""
    def __init__(self, name):
        self.head = objects[name + ' • head']
        self.shaft = objects[name + ' • shaft']
        for o in (self.head, self.shaft):
            assert o.type == 'MESH' and not o.modifiers and not o.data.shape_keys, o.name
            assert not o.data.animation_data and o.data.polygons and o.parent, o.name

        def rim(o, z, count, radius):
            ring = [v.co for v in o.data.vertices if abs(v.co.z - z) < 1e-6]
            assert len(ring) == count and max(abs(v.xy.length - radius) for v in ring) < 1e-5, o.name
            center = average(ring)
            assert center.xy.length < 1e-6, o.name
            return center

        self.apex = rim(self.head, 0., 24, .002)
        self.collar = rim(self.head, -1., 24, .94)
        self.start = rim(self.shaft, 0., 12, 1.)
        self.end = rim(self.shaft, 1., 12, 1.)

    def tip(self):
        return self.head.matrix_world @ self.apex

    def root(self):
        return self.shaft.matrix_world @ self.start

    def neck(self):
        return self.head.matrix_world @ self.collar

    def sample(self, alpha=.2, tol=2e-6):
        for o in (self.head, self.shaft):
            if alpha is not None:
                visible(o.name, alpha)
            assert min(o.scale) > 0, (scene.frame_current, o.name, tuple(o.scale))
        a, b, neck = self.root(), self.tip(), self.neck()
        err = (neck - self.shaft.matrix_world @ self.end).length
        assert err <= tol, (scene.frame_current, self.head.name, 'neck gap', err)
        assert (b - neck).dot(b - a) > 0, (scene.frame_current, self.head.name, 'reversed')
        return a, b


def measured_table():
    table = read('homes')
    fields, rows = table['axes'], table['rows']
    assert fields == ['era', 'size', 'wood'] == read('fans')['coordinates']
    assert len(rows) == 12 and len(set(r['word'] for r in rows)) == 12
    assert all(0 <= r[k] <= 10 for k in fields for r in rows)
    assert len(table['scale']) == 3 and all(u > 0 for u in table['scale'])
    means = [statistics.fmean(r[k] for r in rows) for k in fields]
    assert max(abs(a-b) for a,b in zip(means, table['mean'], strict=True)) < 1e-10
    ideal = [V([(r[k]-avg)*unit for k,avg,unit in zip(fields, means, table['scale'])]) for r in rows]
    assert max((a-V(b)).length for a,b in zip(ideal, table['xyz'], strict=True)) < 2e-7
    start = read('entrance')['next_entrance']
    assert start['frame'] == 2346 and start['axes'] == fields[:2]
    for i, (r,v,xy,item) in enumerate(zip(rows, ideal, table['xy'], start['homes'], strict=True)):
        assert (v.xy - V(xy)).length < 2e-7 and xy == item['xy']
        assert item['word'] == r['word'] and item['id'] == f'Home {i:02}', r
    assert [(i,j) for i,j in itertools.combinations(range(12),2) if ideal[i].xy == ideal[j].xy] == [(0,2)]
    return table, means, ideal, Matrix(start['world']).inverted()


def check_tilt():
    start, stop = math.floor(frame(14.85)), math.ceil(frame(22.87))
    poses = []
    for f in range(start, stop+1):
        scene.frame_set(f)
        q = camera.matrix_world.to_quaternion()
        norm = math.sqrt(sum(x*x for x in q))
        poses.append(tuple(x/norm for x in q))

    def turn(q1, q2):
        return math.degrees(2*math.acos(min(1., abs(sum(x*y for x,y in zip(q1,q2))))))

    steps = [turn(a,b) for a,b in zip(poses, poses[1:])]
    accel = max(abs(a-b) for a,b in zip(steps, steps[1:]))
    assert max(steps) < .92 and accel < .1, (max(steps), accel)
    total = turn(poses[0],poses[-1])
    assert 63.5 < total < 65.5, total
    assert steps[0] < .001 and steps[-1] < .001
    return dict(tilt_window=[start,stop], total_tilt_deg=total, peak_tilt_deg_per_frame=max(steps), peak_tilt_acceleration=accel)


def main():
    assert scene.get('unit_revision') == 'R8-candidate'
    assert scene.frame_end == read('revision')['frames'] == read('map')['frames']
    wood_end = round(read('map')['cues']['B070']*30)
    table, means, ideal, inv = measured_table()
    config = read('fans')
    rows = table['rows']
    assert frame(25.26) < config['measure_at'] < wood_end
    assert not any(o.name.startswith('Bundle |') for o in objects)
    rays = [Ray(f'House {i:02}') for i in range(12)]
    scene.frame_set(1)
    colors = {}
    for i, ray in enumerate(rays):
        a,b = ray.sample(.7)
        assert (b-loc(f'Tip | Home {i:02}')).length < 1e-7
        assert (projected(a)-projected(loc('Hub | house map'))).length < .05
        # Keys for the later recoloring must not tint earlier frames.
        source = objects[f'Home {i:02} | rim']
        for piece in (ray.head,ray.shaft):
            assert (V(piece.color[:3])-V(source.color[:3])).length < 1e-6, (i,piece.name,'premature recolor')
        colors[rows[i]['word']] = tuple(round(v,4) for v in ray.head.color[:3])
    assert len(set(colors.values())) == 12

    scene.frame_set(config['measure_at'])
    hub = loc('Hub | house map')
    points, fields, local = [], [], []
    for i, (ray,r,val) in enumerate(zip(rays, rows, ideal)):
        a,q = ray.sample(.5)
        assert ray.head.parent.name == f'Tip | Home {i:02}' and (a-hub).length < 2e-6
        v = inv @ q
        assert (v-val).length < 2e-6, (i,v,val)
        assert tuple(round(c,4) for c in ray.head.color[:3]) == colors[r['word']]
        assert (loc('Neck | '+ray.head.name)-ray.neck()).length < 1e-6
        xy = projected(q)
        assert (projected(ray.neck())-xy).length > 3 and 24 < xy.x < 1256 and 35 < xy.y < 685
        points.append(xy)
        local.append(v)
        measured = [v[j]/table['scale'][j]+means[j] for j in range(3)]
        assert max(abs(measured[j]-r[k]) for j,k in enumerate(table['axes'])) < .0004
        fields.append(dict(word=r['word'], cone=ray.head.name, x_y_z=list(v), screen=list(xy),
                           recovered_scores=measured))
    center = projected(hub)
    near, i, j = min(((points[i]-points[j]).length,i,j) for i,j in itertools.combinations(range(12),2))
    radii = [(a-center).length for a in points]
    span = [max(a[j] for a in points)-min(a[j] for a in points) for j in (0,1)]
    bounds = config['bounds']
    assert near >= max(35,bounds['min_gap']) and min(radii) > bounds['min_radius'], (near,i,j,min(radii))
    assert all(v > lo for v,lo in zip(span, bounds['min_span'], strict=True))
    assert average(local).length < 2e-6 and len(set(r['wood'] for r in rows)) > 3
    # Equal wood associations must give the same relative height.
    shared = {}
    for i0, r in enumerate(rows):
        at = shared.setdefault(r['wood'], [])
        for j0 in at:
            assert (local[i0].xy-local[j0].xy).length > .001
            assert abs(local[i0].z-local[j0].z) < 2e-6
        at.append(i0)
    assert len({tuple(p) for p in local}) == 12
    out = dict(frame=config['measure_at'], before_regrouping=True, nearest_px=near, nearest_indices=[i,j],
               min_radius_px=min(radii), span_px=span, colors_per_word=colors, arrows=fields,
               shared_levels={k:[rows[i]['word'] for i in v] for k,v in shared.items() if len(v)>1},
               **check_tilt())
    write_report('balance',out)
    print('MEASURED', near, min(radii), span, out['peak_tilt_deg_per_frame'], out['peak_tilt_acceleration'])


if __name__ == '__main__':
    main()
