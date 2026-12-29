"""Keep location markers during placement only. An arrow ends at its cone."""
import bpy

BOATS = 'galleon yacht runabout canoe kayak coracle longship trireme carrack hovercraft houseboat speedboat'.split()
PLACEMENTS = {'galleon': 'galleon.002', 'yacht': 'yacht.002', 'runabout': 'runabout',
              'canoe': 'canoe.002', 'kayak': 'kayak'}


def pair(root):
    parts = [child for child in root.children if child.type != 'EMPTY']
    assert root.type == 'EMPTY' and len(parts) == 2, root.name
    assert all(p.type == 'MESH' and p.name.startswith('Porcelain pin') for p in parts), root.name
    return parts


def handover(scene, boat):
    """Use the actual head visibility cue, even when the delivery clock holds poses."""
    head = scene.objects['Arrowhead | ' + boat]
    track = head.animation_data.action.fcurves.find('hide_render')
    return min(int(k.co.x) for k in track.keyframe_points if k.co.y < .5)


def placements(scene):
    for boat, suffix in PLACEMENTS.items():
        first = handover(scene, boat)
        for marker in pair(scene.objects['B022 | Pin ' + suffix]):
            yield marker, first


def install(scene, unit, registry=None):
    """Run after the native animation lanes are authored and before any shutter fires."""
    names = BOATS + (['cutter'] if unit == 4 else [])
    roots = {o.name for o in scene.objects if o.name.startswith('Map pin | ')}
    assert roots == {'Map pin | ' + boat for boat in names}
    if unit == 3:
        for marker, first in placements(scene):
            action = marker.animation_data.action
            assert action.users == 1 and action.library is None
            track = action.fcurves.find('hide_render')
            before, reveal, end = track.keyframe_points
            assert before.co.y == end.co.y == 1 and reveal.co.y == 0
            assert reveal.co.x < first < end.co.x
            end.co.x = first
            track.update()
            viewport = action.fcurves.new('hide_viewport')
            for key in track.keyframe_points:
                assert key.interpolation == 'CONSTANT'
                viewport.keyframe_points.insert(*key.co).interpolation = 'CONSTANT'
            viewport.update()
    for name in sorted(roots):
        for part in pair(scene.objects[name]):
            if unit == 3:
                # Blender resynchronizes linked collection overrides on reopen.
                # Keep their identity intact and author permanent visibility locally.
                action = part.animation_data.action
                assert part.override_library and action.users == 1 and action.library is None
                for path in ('hide_render', 'hide_viewport'):
                    curve = action.fcurves.find(path)
                    if curve is None:
                        curve = action.fcurves.new(path)
                    curve.keyframe_points.clear()
                    curve.keyframe_points.insert(1, 1).interpolation = 'CONSTANT'
                    curve.update()
                    setattr(part, path, True)
            else:
                assert registry.pop(part.name) == part
                bpy.data.objects.remove(part, do_unlink=True)
    validate(scene, unit)


def validate(scene, unit):
    names = BOATS + (['cutter'] if unit == 4 else [])
    for boat in names:
        root = scene.objects['Map pin | ' + boat]
        assert root.type == 'EMPTY', root.name
        if unit == 3:
            for part in pair(root):
                assert part.name in scene.objects
                for path in ('hide_render', 'hide_viewport'):
                    curve = part.animation_data.action.fcurves.find(path)
                    point, = curve.keyframe_points
                    assert tuple(point.co) == (1, 1) and point.interpolation == 'CONSTANT'
                    assert not curve.mute and not curve.modifiers and curve.evaluate(4084) == 1
                    assert getattr(part, path), (part.name, path)
        else:
            assert all(c.type == 'EMPTY' for c in root.children), root.name
        assert 'Shaft | ' + boat in scene.objects
    heads = [o for o in scene.objects if o.type == 'MESH' and o.name.startswith('Arrowhead')]
    assert len(heads) == {3: 14, 4: 16}[unit], len(heads)
    if unit == 3:
        for marker, first in placements(scene):
            for path in ('hide_render', 'hide_viewport'):
                curve = marker.animation_data.action.fcurves.find(path)
                assert curve.evaluate(first - 1) == 0 and curve.evaluate(first) == 1
                assert all(k.co.y == 1 for k in curve.keyframe_points if k.co.x >= first)


if __name__ == '__main__':
    current = bpy.context.scene
    validate(current, current['Chapter unit'])
    print('Verified arrowheads after Blender library reload', current['Chapter unit'])
