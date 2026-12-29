"""Read-only checks for Chapter 1's generated Unit 3.

From the chapter folder, run
    blender -b --factory-startup --disable-autoexec -t 2 --python-exit-code 1 \
      -P tests/map3_check.py -- out/03.blend --motion

Add --reference <an independent R5 picture> for F-curve comparison. Add
--edited <disposable picture> for the test with flight_top 48, hold_shift
0.1 and print_shift 0.1. --json <new receipt> saves aggregate findings.
The reference and edited files are optional and are never generation inputs.
"""
from pathlib import Path
import argparse
import hashlib
import json
import sys
import bpy
from mathutils import Vector

LABEL = 'B022 | Label galleon'
HOLD = (LABEL, 'delta_location', 0)
SPINDLE = 'Origin grid | Grid • size and history | z spindle'
OPENING = {(SPINDLE, path, 0) for path in ('hide_render', 'hide_viewport')}


def read_scene(path):
    if bpy.ops.wm.open_mainfile(filepath=str(path.resolve(strict=True)), load_ui=False,
                               use_scripts=False) != {'FINISHED'}:
        raise RuntimeError(f'Could not open {path}')
    scene = bpy.context.scene
    assert scene.frame_start == 1 and scene.frame_end == 4084
    assert scene.camera and not any(lib.is_missing for lib in bpy.data.libraries)
    return scene


def channels(scene):
    owners = [*scene.objects, scene.camera.data, scene]
    for owner in owners:
        anim = owner.animation_data
        if anim and anim.action:
            for c in anim.action.fcurves:
                yield (owner.name, c.data_path, c.array_index), c


def definition(c):
    return (c.mute, c.extrapolation,
            tuple((tuple(k.co), tuple(k.handle_left), tuple(k.handle_right), k.interpolation)
                  for k in c.keyframe_points))


def collect(scene):
    return {k: definition(c) for k, c in channels(scene)}


def values(scene, keys):
    return {k: [c.evaluate(f) for f in range(1, 4085)]
            for k, c in channels(scene) if k in keys}


def check_opening(scene):
    """The approved first picture retains GEN's transparent spindle in Cycles."""
    spindle = scene.objects[SPINDLE]
    tracks = [(key, c) for key, c in channels(scene) if key[0] == SPINDLE]
    assert len(tracks) == 2 and {key for key, c in tracks} == OPENING
    for key, c in tracks:
        assert not c.mute and not c.modifiers and not c.sampled_points, key
        assert c.extrapolation == 'CONSTANT'
        assert [(tuple(k.co), k.interpolation) for k in c.keyframe_points] == [
            ((1, 0), 'CONSTANT'), ((2, 1), 'CONSTANT')], key
        assert [c.evaluate(f) for f in range(1, 4085)] == [0.] + [1.]*4083, key
    for frame, fraction in ((1, 0.), (1, .5), (1, 255/256), (2, 0.), (241, 0.), (4084, 0.)):
        scene.frame_set(frame, subframe=fraction)
        assert spindle.hide_render == spindle.hide_viewport == (frame >= 2)
        if frame == 1:
            assert spindle['grid_alpha'] == spindle['grid_reveal'] == 0.
    return dict(object=SPINDLE, properties=sorted(k[1] for k in OPENING),
                zero_alpha_frame=1, hidden_from=2, interpolation='CONSTANT')


def compare(path_a, path_b, edited):
    a = collect(read_scene(path_a))
    current = read_scene(path_b)
    b = collect(current)
    assert not (a.keys()-b.keys()), 'Missing channels'
    assert b.keys()-a.keys() == ({HOLD} if edited else OPENING), 'Unexpected channels'
    assert len(a) == (2406 if edited else 2404)
    check_opening(current)
    differing = {k for k in a if a[k] != b[k]}
    new = values(current, differing)
    if edited:
        only = values(current, {HOLD})[HOLD]
        assert [i for i, v in enumerate(only, 1) if v] == [403] and abs(only[402]-.1)<1e-6
    old = values(read_scene(path_a), differing)
    changes = {}
    for k in sorted(differing):
        frames = [i for i, (x, y) in enumerate(zip(old[k], new[k]), 1) if x != y]
        if frames:
            changes[k] = frames
    expected = {(LABEL, 'location', 2): list(range(181, 219))} if edited else {}
    assert changes == expected, {k: (len(v), v[0], v[-1]) for k, v in changes.items()}
    return dict(common_channels=len(a), different_definitions=len(differing),
                added_channels=sorted(b.keys()-a.keys()),
                different_integer_values=[dict(channel=k, frames=v) for k, v in changes.items()],
                added_hold_frame=403 if edited else None)


def check_size_ink(scene):
    """Confirm local label shading and the approved ten-frame black interval."""
    label = scene.objects['Ink | SIZE']
    assert label.data.font.name == 'Oswald Bold' and label.data.body == 'SIZE'
    slot = label.material_slots[0]
    original = label.data.materials[0]
    assert slot.link == 'OBJECT' and original.library and original.name == 'Inlay | #FFF0CA'
    material = slot.material
    assert material.library is None and material.users == 1
    graph = material.node_tree
    source = original.node_tree
    def topology(tree):
        return (sorted((n.name, n.bl_idname) for n in tree.nodes),
                sorted((link.from_node.name, link.from_socket.identifier,
                        link.to_node.name, link.to_socket.identifier) for link in tree.links))
    assert topology(graph) == topology(source)
    channels = graph.animation_data.action.fcurves
    assert len(channels) == 6 and not graph.animation_data.drivers
    cream = (1., 0.8713670969009399, 0.5906188488006592, 1.)
    for name in ('Body', 'Bounce'):
        assert tuple(source.nodes[name].inputs[0].default_value) == cream
        path = graph.nodes[name].inputs[0].path_from_id('default_value')
        for i in range(3):
            c = channels.find(path, index=i)
            assert c and not c.mute and not c.modifiers and not c.sampled_points
            assert c.extrapolation == 'CONSTANT'
            assert [(tuple(k.co), k.interpolation) for k in c.keyframe_points] == [
                ((119, cream[i]), 'CONSTANT'), ((120, 0), 'CONSTANT'),
                ((130, cream[i]), 'CONSTANT')], (path, i)
    for f in (1, 119, *range(120, 130), 130, 2964, 4084):
        scene.frame_set(f)
        expected = (0., 0., 0., 1.) if 120 <= f <= 129 else cream
        for name in ('Body', 'Bounce'):
            assert tuple(graph.nodes[name].inputs[0].default_value) == expected
            assert tuple(source.nodes[name].inputs[0].default_value) == cream
    return dict(object=label.name, material=material.name, black=[120, 129],
                restored=130, rgb_curves=len(channels), interpolation='CONSTANT')


def validate(sc):
    assert all(lib.filepath.startswith('//') for lib in bpy.data.libraries)
    opening = check_opening(sc)
    size_ink = check_size_ink(sc)
    photo, = [im for im in bpy.data.images if im.name.startswith('B033 | ')]
    assert photo.packed_file and tuple(photo.size) == (1280, 720)
    assert photo.name == sc['unit3_exposure'] and sc['B033 shutter frame'] == 2964
    assert hashlib.sha256(bytes(photo.packed_file.data)).hexdigest() == sc['B033 exposure sha256']
    assert not any(o.name.startswith(('Tether.', 'Leader thread |', 'Leader | galleon',
                                      'B035 | Copper line')) for o in sc.objects)
    sc.frame_set(55)
    face = sc.objects['CRT | −5 · 17 • face']
    ink = sc.objects['Ink | −5']
    error = (face.matrix_world.translation - ink.matrix_world.translation).length
    assert error < .0001 and face.hide_render and not ink.hide_render
    sc.frame_set(4084)
    pins = [o for o in sc.objects if o.name.startswith('Map pin | ') and not o.hide_render]
    assert len(pins) == 12
    return dict(objects=len(sc.objects), visible_pins=len(pins), opening=opening, size_ink=size_ink,
                contact_error=error, exposure_sha256=sc['B033 exposure sha256'])


def motion(sc):
    """Check all projected dictionary flights, including simultaneous departures."""
    tracks = json.loads(sc['R4 | Dictionary'])
    assert len(tracks) == len({n for n, *_ in tracks}) == 16
    assert sum(a == 1666 for n,a,t,b in tracks) == 2
    assert sum(a == 2503 for n,a,t,b in tracks) == 7
    points = {n:{} for n, *_ in tracks}
    names = set(points) | {o.name for o in sc.objects
                           if o.name.startswith('Word | ') and '•' not in o.name}
    heads = {n:[o for o in (sc.objects[n], *sc.objects[n].children_recursive)
                if o.type == 'FONT' and 'Clear plate' not in o.name] for n in names}
    for f in sorted({i for _,a,_,b in tracks for i in range(a, b+1)}):
        sc.frame_set(f)
        cam = sc.camera
        projection = cam.calc_matrix_camera(bpy.context.evaluated_depsgraph_get(),
                                            x=960, y=540) @ cam.matrix_world.inverted()
        def rectangle(obj):
            m = projection @ obj.matrix_world
            coords = [m @ Vector((*v,1.)) for v in obj.bound_box]
            assert min(v.w for v in coords) > 0
            x, y = zip(*[(480+480*v.x/v.w, 270-270*v.y/v.w) for v in coords])
            return min(x), min(y), max(x), max(y)
        bounds = {n:rectangle(o) for n, chars in heads.items() for o in chars
                  if not o.hide_render and o.matrix_world.to_scale().length >= .0001}
        for n,a,_,b in tracks:
            if not a <= f <= b:
                continue
            l,t,r,d = bounds[n]
            assert 0 <= l < r <= 960 and 0 <= t < d <= 540, (n,f)
            cx,cy = (l+r)/2, (t+d)/2
            if f == a:
                x,y,u,v = rectangle(sc.objects['Dictionary | Right board'])
                assert x <= cx <= u and y <= cy <= v
            for other,(x,y,u,v) in bounds.items():
                if n != other:
                    assert min(r,u) <= max(l,x) or min(d,v) <= max(t,y), (n,other,f)
            points[n][f] = cy
    for n,a,t,b in tracks:
        series = points[n]
        top = min(series, key=series.get)
        assert abs(top-t) <= 2 and series[top] < min(series[a], series[b])-10
    assert sum(map(len, points.values())) == 759
    return dict(flights=len(tracks), positions=sum(map(len, points.values())))


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('scene', type=Path)
    parser.add_argument('--motion', action='store_true')
    parser.add_argument('--reference', type=Path)
    parser.add_argument('--edited', type=Path)
    parser.add_argument('--json', type=Path)
    opts = parser.parse_args(sys.argv[sys.argv.index('--')+1:])
    if not __debug__:
        raise RuntimeError('Checks require Python assertions enabled')
    sc = read_scene(opts.scene)
    evidence = {'picture': validate(sc)}
    if opts.motion:
        evidence['motion'] = motion(sc)
    if opts.reference:
        evidence['reference'] = compare(opts.reference, opts.scene, False)
    if opts.edited:
        evidence['edited'] = compare(opts.scene, opts.edited, True)
    report = json.dumps(evidence, ensure_ascii=False, indent=2)
    if opts.json:
        with opts.json.open('x') as fh:
            fh.write(report+'\n')
    print(report)


if __name__ == '__main__':
    main()
