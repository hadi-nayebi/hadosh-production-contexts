"""Check register stability and flight clearance in a saved Unit 4 scene.

blender -b -t 2 --factory-startup --disable-autoexec --python-exit-code 1 \
  out/04.blend -P tests/map4_register.py

The assertions use the generated camera, the local actors and the source crest
value stored in the scene. No previous scene or render is required.
"""
import json, math, hashlib
import bpy
from mathutils import Vector

s = bpy.context.scene
if s.get('Chapter unit') == 4:
    import runpy
    from pathlib import Path
    runpy.run_path(str(Path(__file__).resolve().parents[1] / 'arrow_tips.py'))['validate'](s, 4)
obj = s.objects
cam = s.camera
top = json.loads(s['controls'])['arc_top']
mark = obj['CRT | ? · 1563 • face']
edge = obj['CRT | ? · 1563 • edge']
target = obj['Ink | ?']
ink = [obj[n] for n in ['Coordinate ink', 'Bracket', 'Bracket.001', 'Ink | SIZE.001',
                         'Ink | HISTORY', 'Ink | SPEED.001', 'Ink | ,.003', 'Ink | ,.004']]
nameplates = [o for o in obj if o.type == 'MESH' and o.name.startswith('Rim | ')]
arrows = [o for o in obj if o.type in {'MESH','CURVE'} and
          o.name.startswith(('Arrowhead', 'Porcelain pin', 'Shaft | '))]
assert len(nameplates) >= 13 and len(arrows) >= 26


def box(o):
    view = project @ o.matrix_world
    corners = [view @ Vector((*xyz, 1)) for xyz in o.bound_box]
    assert all(p.w > 0 for p in corners)
    xs, ys = zip(*[(640 + 640 * p.x / p.w, 360 - 360 * p.y / p.w) for p in corners])
    return min(xs), min(ys), max(xs), max(ys)


def center(o):
    p = project @ o.matrix_world.translation.to_4d()
    return 640 + 640 * p.x / p.w, 360 - 360 * p.y / p.w


def gap(a, b):
    return max(a[0] - b[2], b[0] - a[2], a[1] - b[3], b[1] - a[3])


def depth_range(o):
    view = project @ o.matrix_world
    ds = [(view @ Vector((*xyz, 1))).w for xyz in o.bound_box]
    return min(ds), max(ds)


def drift(label, rectangle):
    baseline = fixed.setdefault(label, rectangle)
    return max(abs(x-y) for x,y in zip(baseline, rectangle))


report = {'arc_top':top, 'register_checks':0, 'clearance_checks':0, 'max_register_drift':0.,
          'max_right_name_drift':0., 'min_ink_gap':1280., 'min_arrow_gap':1280.}
motion, fixed = {}, {}
for frame in range(1323, 1842):
    s.frame_set(frame)
    project = cam.calc_matrix_camera(bpy.context.evaluated_depsgraph_get(), x=1280, y=720) @ cam.matrix_world.inverted()
    for part in ink:
        report['max_register_drift'] = max(report['max_register_drift'], drift(part.name, box(part)))
    cell = center(target)
    assert drift('landing', cell) < .1
    if 1538 <= frame <= 1596:
        line = box(obj['Indicator | FOURTH'])
        assert 40 < line[2]-line[0] < 52
        assert abs((line[0]+line[2])*.5-cell[0]) < .2
        assert line[0] > fixed['Ink | SPEED.001'][2]+18
        assert line[2] < fixed['Bracket.001'][0]-8
    if 1563 <= frame <= 1652:
        for name in ('galleon','yacht','hovercraft'):
            plate = obj['Rim | '+name]
            report['max_right_name_drift'] = max(report['max_right_name_drift'], drift(plate.name, box(plate)))
    report['register_checks'] += 1
    if frame >= 1603:
        assert mark.hide_render and edge.hide_render and not target.hide_render
        assert gap(box(target),box(obj['Ink | ,.005'])) > 18
    if not 1563 <= frame <= 1603:
        continue
    motion[frame] = center(mark)
    if frame == 1603:
        assert mark.hide_render and not target.hide_render
        assert math.dist(cell, motion[frame]) < .01
        continue
    assert not mark.hide_render and target.hide_render
    actor = box(edge)
    assert not edge.hide_render and min(actor[:2])>0 and actor[2]<1280 and actor[3]<720
    if frame <= 1568:
        local = obj['CRT | glass'].matrix_world.inverted() @ mark.matrix_world.translation
        assert -.86 < local.x < .86 and -.55 < local.z < .55 and -.17 < local.y < 0
    for obstacle in nameplates + ink[1:] + [obj['Ink | ,.005']]:
        if obstacle.hide_render:
            continue
        px = gap(actor, box(obstacle))
        assert px > 4, (frame, obstacle.name, px)
        report['min_ink_gap'] = min(report['min_ink_gap'], px)
    if gap(actor, fixed['Coordinate ink']) <= 0:
        assert depth_range(ink[0])[0] - depth_range(edge)[1] > .003
    for arrow in arrows:
        if arrow.hide_render or arrow.matrix_world.to_scale().length < .0001:
            continue
        px = gap(actor, box(arrow))
        assert px > 6, (frame, arrow.name, px)
        report['min_arrow_gap'] = min(report['min_arrow_gap'], px)
    report['clearance_checks'] += 1

assert report['max_register_drift'] < .1 and report['max_right_name_drift'] < .1
assert min(motion, key=lambda f:motion[f][1]) == 1576
assert abs(motion[1576][1]-top) < .01
for f in range(1568,1603):
    a,b = motion[f],motion[f+1]
    assert a[0]>b[0] and (a[1]>b[1])==(f<1576)
    assert math.dist(a,b)<27
assert math.dist(motion[1602], motion[1603])<2
report['apex'] = motion[1576]
report['landing'] = motion[1603]
packed = [im for im in bpy.data.images if im.packed_file]
assert len(packed)==1 and packed[0].name == 'B040 | Current map'
report['packed_exposure_sha256'] = hashlib.sha256(bytes(packed[0].packed_file.data)).hexdigest()
print('REGISTER_CHECK', json.dumps(report), flush=True)
