"""Direction | Unit 3, map and photograph. Small corrections to the reviewed GEN spec.

prepare() runs before the ordinary unit layers. apply() handles scene ownership
after library overrides, and can bind a packed exposure from this very shot.
No camera-dependent object placements. Coordinates are in the tray's world axes.
"""
import json
import math
from copy import deepcopy
from pathlib import Path

SPEED_TAG = 'Word | speedboat'
SPEED_PIN = 'Map pin | speedboat'
PHOTO = 'B033 | Photograph'
# Rim half widths measured in the linked u3_props meshes. Seat inside the
# outside edge by 0.004 u so a line cannot end just short of the card.
# time, contact X and contact Y are local to Word, independent of camera.
CONTACTS = {
    'carrack':   (2549, -.363113, -.056),
    'houseboat': (2569,  .381916,  .012),
    'speedboat': (2579, -.372857,  .047),
}


def _read(directory, name):
    return json.loads((directory / (name + '.json')).read_text(encoding='utf-8'))


def _store(directory, name, obj):
    path = directory / (name + '.json')
    if obj != json.loads(path.read_text(encoding='utf-8')):
        path.write_text(json.dumps(obj, ensure_ascii=False, indent=1) + '\n', encoding='utf-8')


def _tag_travel(channels):
    """B035, the arrow and porcelain pin already have the full coordinate trip.
    Echo the horizontal movement on the label using the pin's authored timing,
    preserving the B031 dictionary flight and keeping the letter row under
    hovercraft's shaft. The readout stays still for the digit changes.
    """
    tracks = {(c['owner'], c['index']): c for c in channels
              if c['owner'] in (SPEED_PIN, SPEED_TAG) and c['path'] == 'location'}
    pin, word = tracks.get((SPEED_PIN, 0)), tracks.get((SPEED_TAG, 0))
    if not pin or not word:
        return
    travel = [k for k in pin['keys'] if k['co'][0] >= 3704]
    if not travel:
        return
    prior = [k for k in word['keys'] if k['co'][0] < travel[0]['co'][0]]
    if not prior:
        return
    # Both parents are the same physical map coordinate system. Labelling
    # follows pin X, retaining the final inlay's spacing and the pin's easing.
    start = travel[0]['co'][1]
    rest = prior[-1]['co'][1]
    shifted = deepcopy(travel)
    for key in shifted:
        for vector in ('co', 'hl', 'hr'):
            if vector in key:
                key[vector][1] = rest + (key[vector][1] - start)
    prior[-1]['ipo'] = 'LINEAR'
    word['keys'] = prior + shifted


def prepare(spec_dir):
    """Idempotent. Keep static world-space head sizing from the filled map."""
    d = Path(spec_dir)
    if not (d / 'arrows.json').is_file():
        return
    arrows = _read(d, 'arrows')
    entries = arrows['map_arrows']['items']
    if not entries:
        return
    episodes = arrows.get('overlap_episodes')
    if isinstance(episodes, str) and 'TODO_DUMP' in episodes and all(
            (e.get('overlap') or {}).get('timing') != 'episode' for e in entries):
        # 0.627 for houseboat/speedboat, 0.826 for canoe/kayak. The rig
        # consumes these directly and keeps every tip at its story length.
        arrows['overlap_episodes'] = []
        _store(d, 'arrows', arrows)
    leaders = _read(d, 'leaders')
    hide = _read(d, 'u3-hide-render')
    for line in leaders['items']:
        boat = line['to']['obj'].removeprefix('Word | ')
        if boat not in CONTACTS:
            continue
        landing, x, y = CONTACTS[boat]
        # The visible map pin is 0.091 u beyond its arrow's point. Lacing
        # from a historical cone length left the leader floating in space.
        line['from'] = {'obj': 'Map pin | ' + boat, 'local': [0., 0., .012]}
        line['to']['local'] = [x, y, .004]
        line['shadow'] = False
        # No transient line across the map while a word flies from the book.
        line['enter']['frame'] = landing
        if line['id'] in hide['objects']:
            hide['objects'][line['id']]['runs'][0][0] = landing
    if 'print' in leaders:
        for key in ('rim_offset','turn_deg'):
            leaders['print'].pop(key,None)
        leaders['print'].update({
            'placement': 'Paper rests on raised spine bands and tray, measured by spine.py',
            'support': 'evaluated surfaces',
            'exposure_frame': 2964,
        })
    _store(d, 'leaders', leaders)
    _store(d, 'u3-hide-render', hide)
    anim = _read(d, 'anim')
    _tag_travel(anim['channels'])
    _store(d, 'anim', anim)


def replace_exposure(scene, path):
    """Bind the new pre-flash map as a packed object-level material override.
    Can run separately on an existing generated scene after f2964 is rendered.
    The upstream props library and its old exposure remain untouched.
    """
    import bpy
    ob = scene.objects['Photo | Full frame']
    slot = ob.material_slots[0]
    material = slot.material.copy()
    material.name = 'B033 | Photograph · Unit 03 GEN'
    image = bpy.data.images.load(str(Path(path).resolve()), check_existing=False)
    image.name = 'B033 | Map exposure · Unit 03 GEN'
    image.pack()
    image.use_fake_user = False
    textures = [n for n in material.node_tree.nodes if n.type == 'TEX_IMAGE']
    if not textures:
        raise ValueError('Photo surface has no texture node')
    for node in textures:
        node.image = image
    slot.link = 'OBJECT'
    slot.material = material
    scene['unit3_exposure'] = image.name
    return image


def _optics(scene, layout):
    """The linked props cannot contain the generated camera.
    Restore ONLY the viewfinder and shutter using editable child constraints.
    The print itself stays on the set and is never a child of the camera.
    """
    from mathutils import Matrix
    for name in ('B033', 'Flash'):
        root = scene.objects[name]
        if root.parent == scene.camera:
            continue
        if root.parent is not None:
            root.parent = None
        root.location = layout[name]['loc']
        root.rotation_mode = 'XYZ'
        root.rotation_euler = layout[name]['rot_euler']
        c = root.constraints.get('Optics | Camera')
        if c is None:
            c = root.constraints.new('CHILD_OF')
            c.name = 'Optics | Camera'
        c.target = scene.camera
        c.inverse_matrix = Matrix.Identity(4)
        # An identity inverse places the optical geometry in camera space,
        # preserving the authored distances and keyed viewfinder/flash scale.
        if hasattr(c, 'set_inverse_pending'):
            c.set_inverse_pending = False


def apply(scene, spec_dir, frame0, frame1):
    """Resolve anchors against shot overrides, never against stale library IDs."""
    d = Path(spec_dir)
    leaders = _read(d, 'leaders')
    if frame1 >= 2951 and frame0 <= 2976:
        _optics(scene, _read(d, 'layout')['objects'])
    # The galleon line comes from the earlier workshop shot. Its anchors
    # need the same local remapping as the later map annotations.
    for spec in leaders.get('items', []) + leaders.get('more_items', []):
        name = spec['id']
        line = scene.objects.get(name)
        if line is None:
            continue
        line.visible_shadow = False
        for letter, end in (('A', 'from'), ('B', 'to')):
            tether = scene.objects['Tether.' + letter + ' | ' + name]
            parent = scene.objects[spec[end]['obj']]
            if tether.parent != parent:
                tether.parent = parent
                tether.matrix_parent_inverse.identity()
            tether.location = spec[end]['local']
    if frame1 >= 2977 and frame0 <= 3046 and PHOTO in scene.objects:
        before = scene.frame_current
        scene.frame_set(leaders['print']['hold_frame'])
        import spine
        spine.apply(scene)
        path = d.parent / 'B033-exposure.png'
        if path.exists():
            replace_exposure(scene, path)
        scene.frame_set(before)
