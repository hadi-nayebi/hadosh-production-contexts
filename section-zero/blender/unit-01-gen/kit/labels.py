"""Section Zero label builders: the film's label kinds, built the way Units 1-5 build them.

Measured from the real scenes / builders (not invented):
  boat tag, Oswald capitals  - Unit 3 maproom._letter / plane.tag: cream tablet (#FFEEC5)
      on a #996331 rim, Oswald Bold capitals in #33271C, cap height 0.105 world,
      tablet 0.186 tall, text at z 0.022, tilt rotation_x 0.457 on the tray.
  boat plaque, Lora lowercase - Unit 2 revision.tile: clay (#B78A56) / ivory (#FFF8DA) /
      face (#F8E8C6) stacked plates 0.238 tall, Lora Bold lowercase in INK,
      cap height 0.119 world, text depth 0.002 at z 0.043.
  axis title                 - Unit 3 plane.grid: Oswald pill (SIZE teal, EARLIER/RECENT ink),
      cap 0.096-0.097, pill 0.168-0.172 tall, PAPER text.
  direction word             - 'smaller'/'larger': plain Lora Bold lowercase, teal, no plate
      (Unit 3 cap 0.075, Unit 2 cap 0.121).
  number readout             - '[8]', '[6, 2]': DM Mono pill, cap 0.118-0.14, pill
      0.205-0.244 tall, PAPER/ivory text on ink or the boat colour.
  word card                  - the Unit 2 dictionary card: the Lora plaque (revision.tile)
      as a card, or the Unit 3 Oswald tablet; style= picks, Hadi's call is open.
  leader line                - motifs.rod: cylinder radius 0.005 in the boat/ink colour.
      Entrance: Unit 5 fades it in over the tag's 8 grow frames (fix J4b, Dec 23; since Dec 25 via kit/fades sz_fade);
      Unit 3 grows it with on() over 9 frames. animate_leader() does both; fade is default.
  materials                  - studio.mat contract: 'Body' diffuse + 'Bounce' emission 0.36,
      named 'Inlay | #RRGGBB'. The fast tray renderer reads Glow/Body/Bounce only,
      so no other node types may carry the look.
  text                       - motifs.typ: resolution_u 5, Oswald tracking 1.035, cap-height
      scale = cap / CAP_RATIO[face], extrude 0.0015 (0.002 on the Lora plaque).

Size is asked for in PIXELS of cap height. Defaults (Hadi chose B, Dec 23 16:30): boat names 20 px lowercase
(18 px floor in crowded frames), axis titles / axis end words 16 px CAPITALS, readouts >= 24 px.
Pixels only mean something at a camera, so pass px_per_unit for the shot, or measure it
with px_per_unit_at(camera, at, up). REFERENCE_PX_PER_UNIT is the Unit 3 tray calibration
(cap 0.105 world measured ~16 px on the delivered frame) for when no camera is handy.

Every builder returns the root Empty; children are ordinary editable objects.
Root custom props record kind / cap_px / cap_world for QA.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import style
import motion as M
import origins

# MEASURED glyph cap height as a fraction of the font size (em), per face, in Blender with the
# film's own fonts (Dec 23 2026, ortho camera + rendered pixels): Oswald cap 0.484 em, Lora cap
# 0.479 em (ascender 0.70 em, so a lowercase word with ascender+descender spans ~0.90 em),
# DM Mono digit 0.566 em. cap_px in this module = measured glyph cap height in pixels, and
# text() scales by cap_world / CAP_RATIO, so the glyph lands on cap_px exactly.
CAP_RATIO = dict(label=0.484, book=0.479, number=0.55, mono=0.566)
FACE_FONT = dict(label='axis', book='word', number='title', mono='readout')  # style.FONTS keys
REFERENCE_PX_PER_UNIT = 186.0   # Unit 3 tray: glyph cap 0.086 world -> ~16 px delivered
# motifs.typ's size parameter is cap height; CAP_RATIO now carries the true glyph ratio, so no
# second conversion is needed (the old 0.82/0.903/1.064 values were glyph/nominal under the old
# CAP_RATIO and double-counted, oversizing glyphs ~22% Oswald / ~11% Lora). Kept at 1.0 so any
# caller dividing by it stays correct; builders ask for cap height directly.
GLYPH_FRACTION = dict(label=1.0, book=1.0, number=1.0, mono=1.0)
TRAY_TILT = 0.457               # rotation_x of tray labels facing the tilted camera (Units 3-5)

INK, TEAL, PAPER = style.INK, style.TEAL, style.PAPER
OSWALD_RIM, OSWALD_FACE, OSWALD_INK = '#996331', '#FFEEC5', '#33271C'
LORA_CLAY, LORA_IVORY, LORA_FACE = '#B78A56', '#FFF8DA', '#F8E8C6'
LEADER_RADIUS = 0.005
LEADER_FADE_FRAMES = 8          # Unit 5 J4b: fade over the tag's 8 grow frames


# ---------------------------------------------------------------- primitives
def _srgb(hexrgb):
    a = [int(hexrgb.strip('#')[i:i + 2], 16) / 255.0 for i in (0, 2, 4)]
    return tuple(v / 12.92 if v < 0.04045 else ((v + 0.055) / 1.055) ** 2.4 for v in a) + (1.0,)


def material(colour, name=None):
    """studio.mat contract: Body diffuse + Bounce emission 0.36, 'Inlay | #hex' naming."""
    import bpy
    if not isinstance(colour, str):
        return colour
    name = name or ('Inlay | ' + colour.upper())
    m = bpy.data.materials.get(name)
    if m:
        return m
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    m.cycles.emission_sampling = 'NONE'
    c = _srgb(colour)
    m.diffuse_color = c
    n = m.node_tree.nodes
    n.clear()
    out = n.new('ShaderNodeOutputMaterial'); out.location = (510, 0)
    body = n.new('ShaderNodeBsdfDiffuse'); body.name = 'Body'; body.location = (-120, 80)
    body.inputs['Color'].default_value = c
    bounce = n.new('ShaderNodeEmission'); bounce.name = 'Bounce'; bounce.location = (-120, -80)
    bounce.inputs[0].default_value = c
    bounce.inputs[1].default_value = 0.36
    add = n.new('ShaderNodeAddShader'); add.location = (250, 10)
    link = m.node_tree.links.new
    link(body.outputs[0], add.inputs[0])
    link(bounce.outputs[0], add.inputs[1])
    link(add.outputs[0], out.inputs[0])
    return m


def _font(face):
    import bpy
    path = style.font_path(FACE_FONT[face])
    for fo in bpy.data.fonts:
        if os.path.basename(fo.filepath) == os.path.basename(path):
            return fo
    return bpy.data.fonts.load(path, check_existing=True)


def _link(obj, parent=None, collection=None):
    import bpy
    (collection or bpy.context.scene.collection).objects.link(obj)
    if parent is not None:
        obj.parent = parent
    return obj


def _empty(name, loc, parent=None, collection=None, rot=(0, 0, 0)):
    import bpy
    o = bpy.data.objects.new(name, None)
    o.empty_display_type = 'PLAIN_AXES'
    o.empty_display_size = 0.18
    _link(o, parent, collection)
    o.location = loc
    o.rotation_euler = rot
    return o


def _mesh(name, verts, faces, loc, mat, parent=None, collection=None):
    import bpy
    me = bpy.data.meshes.new(name)
    me.from_pydata(verts, [], faces)
    me.update()
    if mat:
        me.materials.append(mat)
    o = bpy.data.objects.new(name, me)
    _link(o, parent, collection)
    o.location = loc
    return o


def plate(parent, title, pos, w, ht, tint, roundness=0.04, dep=0.02, collection=None):
    """motifs.plate: rounded extruded tablet, hand-built outline."""
    r = min(roundness, ht * 0.48, w * 0.48)
    pts = [(sx * (w * 0.5 - r) + r * math.cos(a), sy * (ht * 0.5 - r) + r * math.sin(a))
           for i, (sx, sy) in enumerate([(1, 1), (-1, 1), (-1, -1), (1, -1)])
           for a in [(i + j / 6) * math.pi / 2 for j in range(7)]]
    n = len(pts)
    v = [(x, y, z) for z in (-dep / 2, dep / 2) for x, y in pts]
    f = [list(reversed(range(n))), list(range(n, 2 * n))] + \
        [(i, (i + 1) % n, (i + 1) % n + n, i + n) for i in range(n)]
    return _mesh(title, v, f, pos, material(tint), parent, collection)


def text(parent, word, pos, cap_world, colour=INK, face='label', wide=None, name=None,
         depth=0.0015, collection=None):
    """motifs.typ: cap-height sized text, Oswald tracking 1.035, squeezed to `wide` if needed."""
    import bpy
    data = bpy.data.curves.new(name or ('Ink | ' + word), 'FONT')
    data.body = word
    data.size = 1.0
    data.align_x = 'CENTER'
    data.align_y = 'CENTER'
    data.font = _font(face)
    data.extrude = depth
    data.bevel_depth = 0
    data.resolution_u = 5
    data.space_character = 1.035 if face == 'label' else 1.0
    o = bpy.data.objects.new(data.name, data)
    _link(o, parent, collection)
    o.location = pos
    if colour:
        data.materials.append(material(colour))
    s = cap_world / CAP_RATIO[face]
    o.scale = (s, s, s)
    if wide:
        bpy.context.view_layer.update()
        if o.dimensions.x > wide:
            o.scale.x *= wide / o.dimensions.x
    return o


def _text_width(word, cap_world, face):
    """Measured glyph width in world units at this cap height (temporary object)."""
    import bpy
    t = text(None, word, (0, 0, 0), cap_world, None, face)
    bpy.context.view_layer.update()
    w = t.dimensions.x
    bpy.data.objects.remove(t, do_unlink=True)
    return w


def px_per_unit_at(camera, at, up=(0, 1, 0)):
    """Screen pixels per world unit along `up` at point `at`, for the current render size."""
    import bpy
    from bpy_extras.object_utils import world_to_camera_view
    from mathutils import Vector
    bpy.context.view_layer.update()
    scene = bpy.context.scene
    a = world_to_camera_view(scene, camera, Vector(at))
    b = world_to_camera_view(scene, camera, Vector(at) + Vector(up))
    w = scene.render.resolution_x * scene.render.resolution_percentage / 100.0
    h = scene.render.resolution_y * scene.render.resolution_percentage / 100.0
    return math.hypot((b.x - a.x) * w, (b.y - a.y) * h)


def cap_world(cap_px, px_per_unit=None):
    return cap_px / (px_per_unit or REFERENCE_PX_PER_UNIT)


def _root(kind, name, loc, parent, collection, rot, cap_px, cw):
    r = _empty(name, loc, parent, collection, rot)
    r['kit_label_kind'] = kind
    r['cap_px'] = float(cap_px)
    r['cap_world'] = float(cw)
    return r


# ---------------------------------------------------------------- label kinds
def boat_tag(name, style_name='standard', cap_px=20, px_per_unit=None, colour=None,
             loc=(0, 0, 0), parent=None, collection=None, tilt=TRAY_TILT, role='context_boat'):
    """Boat-name label.
    style_name='standard' (DEFAULT, Hadi Dec 23 14:35; size B chosen 16:30): lowercase Lora, 20 px cap (18 px floor when crowded), near-black ink
        (style.LABEL_INK) on the cream card (style.LABEL_CARD); the card BORDER carries the role colour
        (role='focus_boat' -> deep honey, 3 px; 'context_boat' -> quiet grey, 2 px). Give the boat's
        arrow/leader the same role colour (role_accent(role)). Never the axis colours.
    'oswald' / 'lora' rebuild the OLD Unit 3 capital tablet / Unit 2 plaque only (for matching
        legacy frames); do not use them for new work."""
    cw = cap_world(cap_px, px_per_unit)
    if style_name == 'standard':
        r_ = style.LABEL_ROLES[role]
        nominal = cw / GLYPH_FRACTION['book']
        k = nominal / 0.105
        word = name.lower()
        ppu = px_per_unit or REFERENCE_PX_PER_UNIT
        pad = 0.228 * cw / 0.086
        ht = 0.168 * cw / 0.086
        bw = r_['border_px'] / ppu
        w = _text_width(word, nominal, 'book') + pad
        r = _root('boat_tag_' + role, 'Word | ' + word, loc, parent, collection, (tilt, 0, 0), cap_px, cw)
        r['label_role'] = role
        plate(r, 'Rim | ' + word, (0, 0, 0.004 * k), w + 2 * bw, ht + 2 * bw,
              colour or r_['accent'], 0.043 * k, 0.011 * k, collection)
        plate(r, 'Glaze | ' + word, (0, 0, 0.014 * k), w, ht, r_['card'], 0.036 * k, 0.012 * k, collection)
        text(r, word, (0, 0.003 * k, 0.022 * k), nominal, r_['text'], 'book', w - pad * 0.5,
             collection=collection)
        return r
    colour = colour or style.BOATS.get(name.lower(), INK)
    if style_name == 'oswald':
        nominal = cw / GLYPH_FRACTION['label']
        k = nominal / 0.105                  # Unit 3 reference nominal cap height
        word = name.upper()
        w = _text_width(word, nominal, 'label') + 0.296 * k
        r = _root('boat_tag_oswald', 'Word | ' + name.lower(), loc, parent, collection,
                  (tilt, 0, 0), cap_px, cw)
        plate(r, 'Rim | ' + name.lower(), (0, 0, 0.004 * k), w, 0.186 * k,
              OSWALD_RIM, 0.043 * k, 0.011 * k, collection)
        plate(r, 'Glaze | ' + name.lower(), (0, 0, 0.014 * k), w - 0.018 * k, 0.168 * k,
              OSWALD_FACE, 0.036 * k, 0.012 * k, collection)
        text(r, word, (0, 0.003 * k, 0.022 * k), nominal, OSWALD_INK, 'label', w - 0.080 * k,
             collection=collection)
        return r
    if style_name == 'lora':
        nominal = cw / GLYPH_FRACTION['book']
        k = nominal / 0.119                  # Unit 2 reference nominal cap height
        word = name.lower()
        w = _text_width(word, nominal, 'book') + 0.094 * k
        r = _root('boat_tag_lora', 'Plaque | ' + word, loc, parent, collection,
                  (tilt, 0, 0), cap_px, cw)
        plate(r, 'Clay | ' + word, (0, 0, 0.013 * k), w, 0.238 * k,
              LORA_CLAY, 0.046 * k, 0.022 * k, collection)
        plate(r, 'Ivory glaze | ' + word, (0, 0, 0.028 * k), w - 0.014 * k, 0.222 * k,
              LORA_IVORY, 0.044 * k, 0.012 * k, collection)
        plate(r, 'Face | ' + word, (0, 0, 0.036 * k), w - 0.038 * k, 0.198 * k,
              LORA_FACE, 0.034 * k, 0.008 * k, collection)
        text(r, word, (0, 0.004 * k, 0.043 * k), nominal, INK, 'book', w - 0.094 * k,
             depth=0.002 * k, collection=collection)
        return r
    raise ValueError("style_name must be 'oswald' or 'lora', got %r" % style_name)


def _pill(word, cap_px, px_per_unit, bg, fg, face, loc, parent, collection, tilt,
          kind, name, ht_ratio=0.168 / 0.097, pad_ratio=1.95, min_w_ratio=0.0):
    cw = cap_world(cap_px, px_per_unit)
    nominal = cw / GLYPH_FRACTION[face]
    ht = ht_ratio * nominal
    w = max(_text_width(word, nominal, face) + pad_ratio * nominal, min_w_ratio * nominal)
    k = ht / 0.168                           # motifs.pill reference height
    r = _root(kind, name, loc, parent, collection, (tilt, 0, 0), cap_px, cw)
    plate(r, word + ' | enamel', (0, 0, 0.011 * k), w, ht, bg, ht * 0.235, 0.02 * k, collection)
    text(r, word, (0, 0, 0.025 * k), nominal, fg, face, w * 0.91, collection=collection)
    return r


def axis_title(word, cap_px=16, px_per_unit=None, colour=None, loc=(0, 0, 0),
               parent=None, collection=None, tilt=TRAY_TILT, axis='size'):
    """SIZE / EARLIER / RECENT: Oswald CAPITALS 16 px (Hadi chose B, Dec 23 16:30), PAPER on a pill in the axis's own
    reserved colour (style.LABEL_ROLES['axis']['colours'][axis]); never a boat colour."""
    colour = colour or style.LABEL_ROLES['axis']['colours'][axis]
    return _pill(word.upper(), cap_px, px_per_unit, colour, PAPER, 'label', loc, parent,
                 collection, tilt, 'axis_title', 'Tag | ' + word.upper())


def direction_word(word, cap_px=16, px_per_unit=None, colour=TEAL, loc=(0, 0, 0),
                   parent=None, collection=None, tilt=0.0):
    """'smaller' / 'larger': plain Lora Bold lowercase, no plate."""
    cw = cap_world(cap_px, px_per_unit)
    r = _root('direction_word', 'Ink | ' + word, loc, parent, collection, (tilt, 0, 0), cap_px, cw)
    text(r, word, (0, 0, 0), cw / GLYPH_FRACTION['book'], colour, 'book', collection=collection)
    return r


def axis_end_word(word, cap_px=16, px_per_unit=None, axis='size', loc=(0, 0, 0),
                  parent=None, collection=None, tilt=0.0):
    """Axis end words ('SMALLER'/'LARGER'): about the axis, so Oswald CAPITALS in the axis colour, no plate
    (replaces the old lowercase Lora direction_word on axes, Hadi Dec 23 14:35). Flat-on-tray text is
    foreshortened: confirm cap_px from rendered pixels (Unit 3 proof needed x1.78 over the up-vector estimate)."""
    cw = cap_world(cap_px, px_per_unit)
    r = _root('axis_end_word', 'Ink | ' + word.lower(), loc, parent, collection, (tilt, 0, 0), cap_px, cw)
    text(r, word.upper(), (0, 0, 0), cw / GLYPH_FRACTION['label'],
         style.LABEL_ROLES['axis']['colours'][axis], 'label', collection=collection)
    return r


def role_accent(role):
    """Border/arrow/leader colour for a boat role."""
    return style.LABEL_ROLES[role]['accent']


def remap_keyed_label_colours(mat, part, rest_rgb_linear=None, tol=0.02):
    """Convert an existing unit's keyed label colours to the role standard WITHOUT touching key times
    (the focus switching already follows the narration). part: 'ink' -> LABEL_INK, 'tablet' -> LABEL_CARD,
    'edge'/'line' -> CONTEXT where the key equals the rest colour, FOCUS for any highlight state.
    Returns {(old_rgb): new_hex} so the change log can list every state mapped."""
    lin = lambda h: list(_srgb(h)[:3])
    ad = mat.node_tree.animation_data if mat.node_tree else None
    curves = list(ad.action.fcurves) if ad and ad.action else []
    by = {}
    for c in curves:
        if c.array_index < 3:
            for k in c.keyframe_points:
                by.setdefault((c.data_path, int(round(k.co.x))), [None] * 3)[c.array_index] = k.co.y
    mapping = {}
    def target(rgb):
        if part == 'ink':
            return style.LABEL_INK
        if part == 'tablet':
            return style.LABEL_CARD
        rest = rest_rgb_linear and all(v is not None and abs(v - w) < tol for v, w in zip(rgb, rest_rgb_linear))
        return style.CONTEXT if rest else style.FOCUS
    for c in curves:
        if c.array_index >= 3:
            continue
        for k in c.keyframe_points:
            rgb = by[(c.data_path, int(round(k.co.x)))]
            h = target(rgb)
            mapping[tuple(round(v, 3) for v in rgb)] = h
            k.co.y = k.handle_left.y = k.handle_right.y = lin(h)[c.array_index]
        c.update()
    if not curves:
        h = target([None] * 3) if part in ('ink', 'tablet') else style.CONTEXT
        cc = list(_srgb(h))
        mat.diffuse_color = cc
        for n in mat.node_tree.nodes:
            if n.name in ('Body', 'Bounce', 'Glow') and 'Color' in n.inputs:
                n.inputs['Color'].default_value = cc
        mapping['static'] = h
    return mapping


def readout(word, cap_px=24, px_per_unit=None, colour=INK, fg=PAPER, loc=(0, 0, 0),
            parent=None, collection=None, tilt=TRAY_TILT):
    """'[8]' / '[6, 2]': DM Mono pill. DM Mono is the readout font (not the tag font)."""
    return _pill(word, cap_px, px_per_unit, colour, fg, 'mono', loc, parent, collection,
                 tilt, 'readout', 'Readout | ' + word,
                 ht_ratio=0.205 / 0.118, pad_ratio=0.9, min_w_ratio=3.8)


def word_card(word, style_name='lora', cap_px=16, px_per_unit=None, colour=None,
              loc=(0, 0, 0), parent=None, collection=None, tilt=TRAY_TILT):
    """Dictionary word card. 'lora' = Unit 2 card plaque; 'oswald' = Unit 3 word tablet."""
    r = boat_tag(word, style_name, cap_px, px_per_unit, colour, loc, parent, collection, tilt)
    r.name = 'Card | ' + word.lower()
    r['kit_label_kind'] = 'word_card_' + style_name
    return r


# ---------------------------------------------------------------- leader line
def leader_line(start, end, colour=INK, radius=LEADER_RADIUS, parent=None,
                collection=None, name='Leader'):
    """motifs.rod leader: cylinder radius 0.005 from start to end (parent-local points).
    Built as a unit cylinder along +Z so animate_leader(mode='grow') can scale its length."""
    from mathutils import Vector
    a, b = Vector(start), Vector(end)
    d = b - a
    n = 16
    v = [(math.cos(2 * math.pi * i / n), math.sin(2 * math.pi * i / n), z)
         for z in (0.0, 1.0) for i in range(n)]
    f = [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)] + \
        [tuple(range(n - 1, -1, -1)), tuple(range(n, 2 * n))]
    o = _mesh(name, v, f, tuple(a), material(colour), parent, collection)
    for p in o.data.polygons[:n]:
        p.use_smooth = True
    o.rotation_euler = d.to_track_quat('Z', 'Y').to_euler()
    o.scale = (radius, radius, d.length)
    o['kit_leader_length'] = float(d.length)
    o['kit_leader_radius'] = float(radius)
    return o


def animate_leader(line, start_frame, frames=LEADER_FADE_FRAMES, mode='fade', handle=None):
    """Bring a leader in WITH its tag, never popping on at full length (Unit 5 J4b).
    mode='fade': one-view-layer fade (kit/fades.py, U2-LEADER-FADE Dec 25 2026): the leader object is its own fade
        control; fades.key_fade writes 2 Bezier keys on line['sz_fade'] (1 -> 0 over `frames`, the tag's grow
        frames; flat handles at ratio `handle`, default 1/3 = smoothstep, else the ratio measured from the reference
        unit's own curve) and keys presence through asset_place.add_presence (hidden before, CONSTANT).
        Its material gets the shared ADD-0 fade node (fades.ensure_fade_material). No per-object colour alpha, no
        'dissolves' triplet (that fed the retired fast renderer's second-layer dissolve).
    mode='grow': length scales 0 -> full over `frames` (Unit 3 on() behaviour)."""
    if mode == 'fade':
        F = _fades()
        for slot in getattr(line, 'material_slots', []):
            if getattr(slot, 'material', None) is not None and slot.material.library is None:
                F.ensure_fade_material(slot.material)
        F.key_fade(line, start_frame, start_frame + frames, 'enter', hide_after=True, carriers=[line],
                   handle=F.HANDLE_SMOOTHSTEP if handle is None else handle)
    elif mode == 'grow':
        length = float(line['kit_leader_length'])
        radius = float(line['kit_leader_radius'])
        for frame, s in [(start_frame, 0.0), (start_frame + frames, length)]:
            line.scale = (radius, radius, max(s, 1e-5))
            line.keyframe_insert('scale', frame=frame)
        _clamp(line, 'scale')
        # never renderable while at the 1e-5 hold length (REV-U1-SCALEHIDE per-frame rule)
        _AP().add_presence(line, [(start_frame, 1), (start_frame + 1, 0)])
    else:
        raise ValueError("mode must be 'fade' or 'grow', got %r" % mode)
    return start_frame, start_frame + frames


def _fades():
    """kit/fades (the one fade path), imported lazily like _AP."""
    import fades
    return fades


def _AP():
    """kit/asset_place (the one presence-keying path), imported lazily so plain-Python label planning runs anywhere."""
    import asset_place
    return asset_place


def _clamp(obj, path):
    ad = obj.animation_data
    if not ad or not ad.action:
        return
    for c in ad.action.fcurves:
        if c.data_path == path:
            for k in c.keyframe_points:
                k.interpolation = 'BEZIER'
                k.handle_left_type = k.handle_right_type = 'AUTO_CLAMPED'
            c.update()


# ---------------------------------------------------------------- fly-in
def fly_in(root, origin_name, origin_point, land_point, land_frame, up, project,
           frames=M.FLIGHT_FRAMES, asset_kind='tag', bounce_px=M.U1_HOP_PX):
    """Hadi's entrance, from kit.motion: ballistic arc out of a named origin, grow from a
    3% dot to full at the apex, land on `land_frame` (the spoken word), three bounces.
    project(point, i) -> (x_px, y_px) screen, as motion.solve_arc expects.
    Keys location + scale on `root` (parent-local space); hidden before launch."""
    from mathutils import Vector
    origins.require_origin(asset_kind, origin_name)
    launch, land, up = Vector(origin_point), Vector(land_point), Vector(up)
    sol = M.solve_arc(launch, land, frames, up, project,
                      min_rise_px=M.MIN_RISE_PX, min_above_land_px=25)
    grow = M.grow_profile(frames, sol['apex_i'])
    start = land_frame - frames
    # bounce gravity: first hop peak (10g world along up) = bounce_px on screen
    p0, p1 = project(land, 0), project(land + up, 0)
    px_per_unit_up = math.hypot(p1[0] - p0[0], p1[1] - p0[1]) or 1.0
    g_bounce = bounce_px / (10.0 * px_per_unit_up)
    hops = M.bounce_heights(g_bounce)
    _AP().add_presence(root, [(start - 1, 1), (start, 0)])   # hidden before launch, CONSTANT keys
    for i, p in enumerate(sol['pts']):
        root.location = p
        root.keyframe_insert('location', frame=start + i)
        root.scale = (grow[i],) * 3
        root.keyframe_insert('scale', frame=start + i)
    for j, h in enumerate(hops):
        if j == 0:
            continue
        root.location = land + up * h
        root.keyframe_insert('location', frame=land_frame + j)
        root.scale = (1.0,) * 3
        root.keyframe_insert('scale', frame=land_frame + j)
    for c in root.animation_data.action.fcurves:
        for k in c.keyframe_points:
            k.interpolation = 'LINEAR'
        c.update()
    root['kit_origin'] = origins.require_origin(asset_kind, origin_name)
    return dict(launch_frame=start, land_frame=land_frame, apex_frame=start + sol['apex_i'],
                rise_px=sol['rise_px'], met=sol['met'],
                contact_frames=M.contact_frames(land_frame))
