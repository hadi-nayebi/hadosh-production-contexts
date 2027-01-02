"""Concept Space • one Cycles stage and one continuous compositor.

Place the origin grid directly under the scene root. Put other renderable
geometry in sibling collections so that the grid can stay behind the picture.
"""
from pathlib import Path
from types import SimpleNamespace
import math
import re


def _optics():
    values = {}
    source = Path(__file__).resolve().parent / 'camera' / 'glass.inc'
    for line in source.read_text().splitlines():
        name, value = re.fullmatch(r'OPTIC\((\w+), ([-.\d]+)\)', line).groups()
        values[name] = float(value)
    return SimpleNamespace(**values)


def _settings(scene):
    render = scene.render
    render.engine = 'CYCLES'
    render.film_transparent = True
    render.use_compositing = True
    render.use_sequencer = False
    render.use_motion_blur = False
    render.dither_intensity = 0
    render.image_settings.file_format = 'PNG'
    render.image_settings.color_mode = 'RGB'
    render.image_settings.color_depth = '8'
    scene.display_settings.display_device = 'sRGB'
    scene.view_settings.view_transform = 'Standard'
    scene.view_settings.look = 'None'
    scene.view_settings.exposure = 0
    scene.view_settings.gamma = 1
    c = scene.cycles
    c.max_bounces = 0
    c.transparent_max_bounces = 24
    c.samples = 3
    c.pixel_filter_type = 'BLACKMAN_HARRIS'
    c.filter_width = 1.5
    c.use_adaptive_sampling = False
    c.use_denoising = False
    c.use_light_tree = False
    c.use_animated_seed = False


def profile(scene):
    """Resolution multiplier and sample count for a native Cycles proof.

    After rendering a double-size proof reduce once with RGB Lanczos.
    """
    if scene.node_tree.nodes['Live side glass'].check:
        return 2, 9
    return 1, 6 if scene.frame_current >= 11416 else 3


def build(scene, grid):
    """Install the shared treatment. The world and the camera are supplied."""
    if not scene.camera or not scene.world:
        raise ValueError('Build world and camera before lighting')
    if scene.collection.children.get(grid.name) != grid:
        raise ValueError('The origin grid needs its own scene collection')
    if len(scene.view_layers) != 1 or scene.use_nodes:
        raise ValueError('Install the compositor once')
    _settings(scene)
    front = scene.view_layers[0]
    front.name = 'foreground'
    rear = scene.view_layers.new('grid+background')
    rear.use_pass_environment = True
    for layer in (front, rear):
        layer.cycles.use_denoising = False
        for collection in layer.layer_collection.children:
            collection.exclude = (collection.collection == grid) == (layer == front)

    scene.use_nodes = True
    tree = scene.node_tree
    tree.nodes.clear()

    def node(kind, name, left, top, **props):
        n = tree.nodes.new('CompositorNode' + kind)
        n.name = name
        n.location = left, top
        for prop, value in props.items():
            setattr(n, prop, value)
        return n

    def link(a, b, dest=0, src=0):
        tree.links.new(a.outputs[src], b.inputs[dest])

    def key(item, prop, rows):
        for frame, value in rows:
            setattr(item, prop, value)
            item.keyframe_insert(data_path=prop, frame=frame)

    far = node('RLayers', 'Environment', -1240, -270, layer=rear.name)
    near = node('RLayers', 'Subjects', -1010, 165, layer=front.name)
    base = node('AlphaOver', 'Grid over background', -935, -270)
    link(far, base, 1, 'Env')
    link(far, base, 2, 'Image')
    merge = node('AlphaOver', 'Foreground over grid', -680, 0)
    link(base, merge, 1)
    link(near, merge, 2, 'Image')

    optics = _optics()
    bloom = node('Glare', 'Glare', -445, 0, glare_type='FOG_GLOW',
                 quality='MEDIUM', threshold=optics.threshold, size=int(math.log2(optics.radius))+1)
    key(bloom, 'mix', [(1, -1.), (8358, -1.), (8453, -.87)])
    link(merge, bloom)

    # Both paths originate in this same image. The mask admits the live
    # enlargement only during the detailed crossing of the surface.
    pick = node('Translate', 'Pick up detail', -185, -230, use_relative=True)
    pick.inputs[1].default_value = optics.pick_x
    link(bloom, pick)
    zoom = node('Scale', 'Enlarge detail', 25, -230, space='RELATIVE')
    zoom.inputs[1].default_value = zoom.inputs[2].default_value = optics.enlarge
    link(pick, zoom)
    place = node('Translate', 'Place detail', 230, -230, use_relative=True)
    place.inputs[1].default_value = optics.place_x
    place.inputs[2].default_value = optics.place_y
    link(zoom, place)

    mask = node('EllipseMask', 'Glass aperture', -275, 565,
                x=optics.mask_x, y=optics.mask_y,
                mask_width=optics.diameter, mask_height=optics.diameter)
    soften = node('Blur', 'Glass rim', 30, 565,
                  size_x=int(optics.softness), size_y=int(optics.softness), filter_type='GAUSS')
    link(mask, soften)
    gain = node('Math', 'Math', 235, 565, operation='MULTIPLY')
    gain.label = 'Glass strength'
    link(soften, gain)
    key(gain.inputs[1], 'default_value',
        [(1, 0.), (11132, 0.), (11145, 1.), (11207, 1.), (11222, 0.)])
    mix = node('MixRGB', 'Detail under glass', 490, 0, blend_type='MIX')
    link(gain, mix)
    link(bloom, mix, 1)
    link(place, mix, 2)
    glass = node('Switch', 'Live side glass', 735, 180)
    key(glass, 'check', [(1, False), (11130, True), (11223, False)])
    link(bloom, glass)
    link(mix, glass, 1)
    output = node('Composite', 'Composite', 975, 180)
    link(glass, output)
    scene.frame_set(scene.frame_current, subframe=scene.frame_subframe)
    return tree
