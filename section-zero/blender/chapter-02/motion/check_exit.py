"""Read-only geometric checks on a freshly generated, reopened chapter.

blender -b --disable-autoexec -t 2 Chapter-2.blend --python-exit-code 1 \
  -P motion/check_exit.py [-- --all-frames] [-- --negative]

The optional negative test simulates an exposed terminal marker. It must fail.
The comparison data in exit_target.json do not participate in generation.
"""
from pathlib import Path
import json
import math
import sys

import bpy
from mathutils import Vector

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import motion


s = bpy.context.scene
ref = json.loads(Path(__file__).with_name('exit_target.json').read_text())
scene_objects = s.objects
zero = Vector((0, 0, 0))
z_axis = Vector((0, 0, 1))
maxima = {}
totals = {}


def require(condition, message):
    if not condition:
        raise ValueError(f'{s.frame_current_final:g} • {message}')


def compare(actual, target, name, limit=1.e-5, item=''):
    x, y = tuple(actual), tuple(target)
    require(len(x) == len(y), name+' length')
    error = max(abs(i-j) for i, j in zip(x, y))
    if name not in maxima or error > maxima[name]['max']:
        maxima[name] = dict(max=error, frame=s.frame_current_final, item=item)
    require(error <= limit, f'{name} {item}, error {error:g} > {limit:g}, got {x}, expected {y}')


def matrix(a, b, name, item=''):
    for x, y in zip(a, b):
        compare(x, y, name, item=item)


def seek(f):
    s.frame_set(math.floor(f), subframe=f-math.floor(f))


def get(name):
    obj = scene_objects.get(name)
    require(obj is not None, 'Missing '+name)
    return obj.evaluated_get(bpy.context.evaluated_depsgraph_get())


def visible(o):
    return o.visible_camera and not o.hide_render and not o.hide_viewport


def require_shown(o):
    require(visible(o), 'Hidden '+o.name)


def require_off(render, viewport, name):
    require(render and viewport, 'Exposed terminal opal '+name)


def parts(name):
    prefix = 'arrow/'+name+'/'
    bend = scene_objects.get(prefix+'bend')
    return (get(prefix+'head'), get(prefix+'shaft'), get(bend.name) if bend else None)


def compare_arrow(name, point, target):
    head, shaft, _ = parts(name)
    for key, o in [('head', head), ('shaft', shaft)]:
        require_shown(o)
        require(o.data.library is None, 'Unresolved mesh '+o.name)
        compare(o.color, target[key]['rgba'], 'exit color', item=o.name)
        # Axially symmetric profiles. Compare dimensions and directed axes
        # independently of local roll, with the new apex-anchored origin.
        expected = list(target[key]['scale'])
        if key == 'shaft':
            # The old English rod had an overlap inside the cone. Its shared
            # replacement reaches the actual neck, with no concealed extension.
            expected[2] = (point-Vector(ref['distant_origin'])).length-target['head']['scale'][2]
        compare(o.matrix_world.to_scale(), expected, 'exit profile', item=o.name)
        axis = (o.matrix_world.to_3x3() @ z_axis).normalized()
        compare(axis, (point-Vector(ref['distant_origin'])).normalized(), 'exit axis', item=o.name)
    compare(shaft.matrix_world.translation, ref['distant_origin'], 'exit origin', item=name)
    compare(head.matrix_world.translation, point, 'exit apex', item=name)
    compare(head.matrix_world @ -z_axis, shaft.matrix_world @ z_axis, 'exit neck', item=name)


def exit_check():
    require(s.frame_start == 1 and s.frame_end == ref['frame'], 'Chapter extent')
    require(len(bpy.data.scenes) == len(bpy.data.cameras) == 1, 'One scene and one camera')
    require(sum(o.type == 'CAMERA' for o in scene_objects) == 1, 'Camera object count')
    require(not any(m.camera for m in s.timeline_markers), 'Camera binding on a marker')
    cam = ref['camera']
    for f in range(ref['hold_from'], ref['frame']+1):
        seek(f)
        c = get(s.camera.name)
        matrix(c.matrix_world.normalized(), cam['optical_world'], 'held camera')
        compare([c.data.lens, c.data.sensor_width, c.data.sensor_height, c.data.shift_x, c.data.shift_y],
                [cam['lens'], cam['sensor_width'], cam['sensor_height'], *cam['shift']], 'held lens')
    totals['camera_hold_frames'] = ref['frame']+1-ref['hold_from']
    primary = bpy.context.window.view_layer
    bpy.context.window.view_layer = s.view_layers['grid+background']
    seek(ref['frame'])
    grid = get(ref['grid']['name'])
    require_shown(grid)
    matrix(grid.matrix_world, ref['grid']['world'], 'exit grid')
    compare([grid['grid_alpha']], [ref['grid']['grid_alpha']], 'exit grid alpha')
    bpy.context.window.view_layer = primary
    seek(ref['frame'])
    for name, row in ref['labels'].items():
        o = get(row['name'])
        require_shown(o)
        require(o.data.body == row['body'], 'Text of '+name)
        matrix(o.matrix_world, row['world'], 'exit label', name)
        compare(o.color, row['rgba'], 'exit label color', item=name)
    compare(get('Hub | common').matrix_world.translation, ref['origin'], 'local hub')
    compare(get('Origin | apparent to distant').matrix_world.translation, ref['distant_origin'], 'distant hub')
    heads = [o for o in scene_objects if o.get('part') == 'head']
    names = sorted(o['identity'][8:] for o in heads if o['identity'].startswith('concept.'))
    require(names == sorted(ref['active']) and len(names) == 13, 'Concept identities')
    require(len(heads) == 46 and len({o.data.as_pointer() for o in heads}) == 1, 'Shared arrow mesh')
    require(len({o['identity'] for o in heads}) == 46, 'Duplicate head per identity')
    points = {}
    for n in names:
        row = ref['active'][n]
        p = get('Address | '+n).matrix_world.translation
        compare(p, row['tip'], 'concept address', item=n)
        opal = get('Opal | '+n)
        require_off(opal.hide_render, opal.hide_viewport, opal.name)
        compare_arrow('concept.'+n, p, row)
        points[n] = p
    mean = sum(points.values(), zero)/len(points)
    compare(mean, ref['english_mean'], 'English arithmetic mean')
    compare(get('Arithmetic mean of 13').matrix_world.translation, mean, 'English address')
    compare_arrow('english', mean, ref['english'])
    compare(points['boat']-mean, ref['boat_offset'], 'attached boat')
    totals['directions'] = len(points)
    totals['shared_profiles'] = len(heads)


def check_native(name, k):
    head, shaft, bend = parts(name)
    straight = visible(shaft)
    curved = bend is not None and visible(bend)
    require(visible(head) == k.visible, name+' head exposure')
    require((straight or curved) == k.shaft_visible, name+' shaft exposure')
    require(not (straight and curved), name+' straight and curved overlap')
    require(curved == bool(k.bend), name+' bend exposure')
    if not k.visible and not k.shaft_visible:
        return
    if k.visible:
        require(min(head.matrix_world.to_scale()) > 0, 'Collapsed head '+name)
        compare(head.matrix_world.translation, k.tip, 'apex', item=name)
        compare(head.matrix_world.to_scale(), (k.head_radius, k.head_radius, k.head_length),
                'cone profile', item=name)
        compare(head.color, k.color, 'cone color', item=name)
    if k.shaft_visible:
        if curved:
            pts = bend.data.splines[0].bezier_points
            require(len(pts) == 4 and len(k.bend) == 10, 'Expected two straight spans and one elbow '+name)
            tail, seat = bend.matrix_world @ pts[0].co, bend.matrix_world @ pts[-1].co
            for actual, expected in zip([bend.matrix_world @ v for p in pts for v in
                                         (p.handle_left, p.co, p.handle_right)][1:-1], k.bend):
                compare(actual, expected, 'cubic control', item=name)
            require(bend.data.bevel_depth > 0, 'Zero bend radius '+name)
            totals['curved'] += 1
        else:
            tail = shaft.matrix_world.translation
            seat = shaft.matrix_world @ z_axis
            require(min(shaft.matrix_world.to_scale()) > 0, 'Collapsed shaft '+name)
            if k.visible:
                require((seat-tail).dot(head.matrix_world.translation-tail) >= -1.e-10, 'Reversed shaft '+name)
        compare(tail, k.tail, 'shaft origin', item=name)
        if k.visible:
            gap = (seat - (head.matrix_world @ -z_axis)).length
            permitted = max(1.2e-6, .015*min(k.shaft_radius, k.head_radius))
            compare([gap], [0], 'neck separation', permitted, name)
            totals['joined'] += 1
    totals['active'] += 1


def test_seams():
    for edge in (2808, 5154, 8314):
        kind = {2808:'boat.', 5154:'home.', 8314:'concept.'}[edge]
        names = [kind+n for n in {2808:motion.BOATS, 5154:motion.HOMES, 8314:motion.CONCEPTS}[edge]]
        spans = []
        for q in (edge-2, edge-1, edge, edge+.25, edge+.5, edge+.75, edge+1, edge+2, edge+3):
            seek(q)
            locations = {}
            for n in names:
                head, shaft, _ = parts(n)
                require_shown(head)
                require_shown(shaft)
                locations[n] = (head.matrix_world.translation, shaft.matrix_world.translation)
                if edge <= q <= edge+1 and spans:
                    for pos, base in zip(locations[n], spans[-1][n]):
                        compare(pos, base, 'fixed join', item=n)
            spans.append(locations)
            if edge == 5154:
                castle, palace = parts('home.castle'), parts('home.palace')
                compare(castle[0].matrix_world.translation, palace[0].matrix_world.translation, 'shared reading')
                for a, b in zip(castle[:2], palace[:2]):
                    compare(a.color, b.color, 'shared green')
                    require(a.color[1] > max(a.color[0], a.color[2]), 'Landing hue')
            if edge == 8314:
                labels = [o for o in scene_objects if o.name.startswith('Type | end ') and visible(o)]
                require(len(labels) == 11, 'Inherited names')
                for n in ('glass', 'water'):
                    require(all(n not in o.name for o in labels), 'Suppressed '+n)
                for label in ['One common origin'] + ['Origin light '+str(i) for i in range(5)]:
                    require_shown(get(label))
                for i in range(28):
                    require_shown(get(f'Seed {i:02}'))
                seed = get('Seed 25')
                a, b, length = seed.matrix_world.to_scale()
                compare([a], [b], 'seed symmetry')
                if q in (8312, 8313, 8314):
                    compare((length, a, seed.color[3]), ref['seed25'][q-8312], 'seed approach', 1.e-4)
                elif q <= 8315:
                    compare((length,), (ref['radius'],), 'seed landing', 1.e-4)
    totals['seam_probes'] = 27


def check_guide(f):
    """A dash must have real space behind it, including on the native curves."""
    run = get('Common run')
    hold = 1716 <= f <= 1894
    require(visible(run) == (1711 <= f <= 1899), 'Common guide exposure')
    if f == 1716:
        mesh = run.data
        count, remainder = divmod(len(mesh.vertices), 24)
        require(count >= 18 and not remainder, 'Expected separated guide rods')
        end = 1.001
        for i in range(count):
            heights = [mesh.vertices[j].co.z for j in range(24*i, 24*(i+1))]
            require(min(heights) < max(heights) < end, 'Missing gap between dashes')
            end = min(heights)
        for face in mesh.polygons:
            require(len({j//24 for j in face.vertices}) == 1, 'Joined dashes')
        totals['guide_dashes'] = count
    for name in motion.BOATS:
        bend = get('arrow/boat.'+name+'/bend')
        if hold:
            require_shown(bend)
            require(bend.data.bevel_factor_mapping_start == 'RESOLUTION', 'Wrong trim parameter '+name)
            compare((bend.data.bevel_factor_start,), (1/3,), 'shared stem trim', item=name)
            first = bend.data.splines[0].bezier_points[1]
            compare(bend.matrix_world @ first.co, run.matrix_world @ z_axis, 'trim to guide', item=name)
        if f <= 1710 or f >= 1900:
            compare((bend.data.bevel_factor_start,), (0.,), 'restored bearing', item=name)
    if f in (1710, 1750, 1880, 1900):
        caption = get('Type | fourth direction')
        require(visible(caption) == hold, 'Normal caption exposure')
        require(caption.data.body == 'perpendicular to all three', 'Normal caption text')
        for name in ('longship','hovercraft','houseboat'):
            label = get('Type | local '+name)
            require(visible(label) == hold, 'Tip label exposure '+name)
            require(label.data.body == name and label['reference'] == 'arrow/boat.'+name+'/head',
                    'Tip association '+name)


def motion_check():
    tracks = motion.tracks()
    points = {1, 118, 119, 329, 357, 861, 901, 1005, 2289, 2498, 2508, 2534, 2544, 2545,
              2808, 2809, 3558, 3610, 3666, 4230, 4249, 4459, 4460, 4580, 4699, 4700,
              4894, 4965, 5154, 5155, 5229, 6311, 6344, 6377, 6491, 6603, 6958, 7000,
              7058, 7178, 7229, 7343, 7710, 7841, 7990, 8274, 8314, 8315, 8493, 8629,
              8880, 8881, 9134, 9135, 9228, 9592, 9593, 10571, 10710, 10733, 10734, 10784,
              11137, 11281, 11290, 11296, 11300, 11416, 11439, 11608}
    for lo, hi in ((1646, 1954), (6782, 6959), (11279, 11306)):
        points.update(range(lo, hi+1))
    if '--all-frames' in sys.argv:
        points = range(1, s.frame_end+1)
    totals.update(active=0, joined=0, curved=0, inspected_frames=len(points))
    for f in sorted(points):
        seek(f)
        if 1710 <= f <= 1900:
            check_guide(f)
        for n, tr in tracks.items():
            check_native(n, tr.at(f))
        if f in (9134, 9135, 9592, 9593, 10571, 10733, 10734):
            for n in motion.CONCEPTS:
                opal = visible(get('Opal | '+n))
                require(opal == (9135 <= f <= 9592 or 10571 <= f <= 10733), 'Opal exposure '+n)
                require(not (opal and visible(parts('concept.'+n)[0])), 'Point and tip overlap '+n)
    test_seams()


if __name__ == '__main__':
    exit_check()
    motion_check()
    if '--negative' in sys.argv:
        require_off(False, True, 'synthetic regression')
    print('CHECKED_MOTION', json.dumps(dict(counts=totals, maxima=maxima), sort_keys=True), flush=True)
