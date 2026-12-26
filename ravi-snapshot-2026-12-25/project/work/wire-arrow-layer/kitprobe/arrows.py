"""CHANGELOG (newest first)
  2026-12-23 ~19:35 EST  overlap separation stable in time (Unit 6 flicker, Hadi 19:14):
    CHANGED        separate_baked_heads(heads, track, ...) no longer decides per frame with
                   "the smaller gives way" (equal heads swapped the shrink every frame = flicker).
                   It now uses true triangles, equal heads (<=1.25x) shrink together, and one
                   constant factor per head per overlap episode with eased ramps of >=20 frames
                   (longer for deep shrinks: no frame step above 6%, OVERLAP_RAMP_MAX_STEP).
    NEW constants  OVERLAP_EQUAL_RATIO=1.25, OVERLAP_MERGE_FRAMES=45, OVERLAP_RAMP_FRAMES=20,
                   OVERLAP_PAD_PX=3.3, OVERLAP_RAMP_MAX_STEP=0.06, SIZE_STEP_MAX=0.08
    NEW functions  overlap_need(frames_rows) / stable_overlap_factors(need, frames_of) / ramp_frames  (pure)
                   size_jumps(shrunk, unshrunk)  QA: >8% frame-to-frame size steps not in the
                   unshrunk arrow. Test: selftest_overlap_stable.py (python3, Unit 6 v2 FAIL/v3 PASS).
    LEGACY         overlap_factors (circle footprints, per frame) kept only for old callers/tests;
                   do not use it for anything animated.
  2026-12-23 ~15:10 EST  tray overlap (REVIEW.md proof a: houseboat/speedboat heads merge on a phone):
    NEW constant   TRAY_TOUCH_PAD_PX=3.3 (one phone pixel at 390 px wide)
    NEW functions  head_triangle_px, poly_gap (true triangle overlap, separating axis),
                   overlap_factors_tri(heads) -> (factors, unresolved)  smaller gives way about
                   its tip; equal heads (within 10%) or a smaller one that cannot clear at
                   the 11 px floor: both give way equally; TRAY_EQUAL_FRAC=0.10;
                   tray_head_screen, shrink_head_about_tip(obj, k),
                   separate_tray_heads(heads, scene, frames, step)  one worst-case factor per
                   cone over sampled frames, mesh shrunk once (static, stable in motion).
    Units 5/6 overlap_factors / separate_baked_heads unchanged.
  2026-12-23 ~15:10 EST  b1 review fix (REVIEW.md, arrow pointing away read as a dot):
    NEW constants  VIEW_HEAD_MIN_PX=14, VIEW_HEAD_MIN_RATIO=1.0, BASE_DARKEN=0.70,
                   CAP_AWAY_FACING=(-0.35,-0.60), BLOOM_FACING=(0.60,0.90), BLOOM_FACING_CAP=0.30
    NEW functions  view_fit_head_length(apex, ray, hl, base_d, track, f, max_vis_px=, max_len=)
                   facing(track, f, apex, ray)        +1 = points at the camera, -1 = away
                   capped_bloom(bloom, facing)        glow cap for heads pointing at the camera
                   add_base_cap(head, darken=)        darker disc on the back of a cone (same hue)
                   bake_base_cap(head, cap, track)    per-frame cap colour/alpha (only shows when
                                                      the arrow points away)
                   bake_bloom_cap(head, track)        per-frame '["bloom"]' keys
                   head_footprint(...) / overlap_factors(...) / separate_baked_heads(heads, track)
                                                      overlapping heads: shrink the smaller about
                                                      its tip until they at most touch
    CHANGED        arrow_3d(..., view=None, frame=None, base_cap=None): with a view, the head
                   length is fitted on screen and a darker base cap is added when it points away.
                   upgrade_baked_arrow(..., view_fit=True, base_cap=True, bloom_cap=True): same
                   rules per frame for Units 5/6. Generators that build arrows themselves call
                   view_fit_head_length + add_base_cap/bake_base_cap + bake_bloom_cap, then
                   separate_baked_heads once per group.
"""
"""Section Zero arrow standard (Hadi, Dec 23, 2026 14:26 EST).

Hadi's words, in meaning:
  * "the arrow heads are often too small ... double the size of the arrow heads so that
    they are clearly a direction, an arrow."
  * 2D scenes: arrows may stay flat lines, with the bigger flat head.
  * 3D / computer space: arrows are distinctly three-dimensional - a round shaft and a
    cone head - so perspective shows depth: an arrow pointing toward the camera gets
    thicker toward its tip, one pointing back gets thinner. "Not exaggerated but
    thoughtful thickness."

The principle (why, not just a number):
  An arrow's job is to read as a DIRECTION at phone size. The head carries the direction,
  so it must be big enough to read at a glance, but never so big that a short arrow
  becomes all head or that heads crowd each other where many arrows meet.
  The TIP is the data point (the position the arrow points at), so it never moves:
  a bigger head grows backwards from the tip, over the shaft.
  In a 3D space the arrow is a real object, so its thickness follows the camera the way
  any object would - but only "thoughtfully": we keep a floor so a far arrow still reads,
  and a ceiling so a near arrow never becomes a pipe.

What this module gives every unit (import it; never re-implement):
  head_dims(shaft_d, length)            film-wide proportions for NEW arrows
  arrow_2d(...)                         flat arrow mesh (shaft quad + triangle head)
  arrow_3d(...)                         round tube shaft + cone head, real geometry,
                                        built Vector/Length/Head like Units 3-4 so the
                                        same draw-on keys work (draw_on())
  arrow_3d_curve(...)                   tube along a curved polyline + cone (Unit 5 arcs)
  draw_on(arrow, f0, f1)                grow along its length, head riding the tip
  upgrade_rodcone_head(obj)             in place: Units 3/4 map cones (keeps all keys)
  upgrade_flat_head(obj, ...)           in place: flat triangle heads (Unit 3 B016,
                                        Unit 4 Size/History/Speed rails)
  upgrade_baked_arrow(head, shafts...)  in place: Units 5/6 per-frame baked arrows drawn by
                                        the unit's light renderer (keeps every frame's
                                        motion, colour, alpha; bigger head, real 3D
                                        shading, thoughtful perspective thickness)
  measure_arrow(...)                    screen-pixel head/shaft numbers for QA

Numbers recorded Dec 23, 2026 (measured from the scene files, see
arrows-and-gaps/ARROW-STANDARD-NUMBERS.md): Unit 3/4 map arrows: shaft dia 0.018,
cone 0.077 long x 0.062 base -> head = 5.7% of a 1.35 arrow. Doubled: 0.154 x 0.124.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

# --------------------------------------------------------------------------- standard
HEAD_SCALE = 2.0            # Hadi: "double the size of the arrow heads"
# Film-wide proportions for NEW arrows = the Unit 3/4 map arrow after doubling.
HEAD_LEN_PER_SHAFT_D = 8.5  # 0.154 / 0.018
HEAD_BASE_PER_LEN = 0.80    # 0.124 / 0.154 (cone base diameter / cone length)
HEAD_MAX_FRACTION = 0.35    # NEW arrows: a head never takes more than 35% of its length
# Upgrades: a doubled head never passes half its arrow (Unit 5 bend heads that point at the
# camera were already stretched by the generator to ~37% of the arrow; doubling them
# blindly made balloons). It also never ends up smaller than it was.
UPGRADE_MAX_FRACTION = 0.50
# ...measured ON SCREEN, so a head pointing at the camera cannot balloon, and its base never
# exceeds this many pixels across on the 1280x720 frame ("thoughtful, not exaggerated").
MAX_HEAD_PX = 30.0
# 3D thickness follows the camera "thoughtfully": size *= (d_origin / d_tip) ** P,
# clamped. P=1 would be full physical perspective about the arrow's origin; 0 = none.
PERSPECTIVE = 1.0           # world-constant thickness about the group's middle depth
PERSPECTIVE_CLAMP = (0.6, 1.8)
MIN_SHAFT_PX = 1.6          # a far shaft never thins below this (unless it already was)
# Minimum readable head on a 1280x720 frame (phone): about 14 px long, 11 px wide.
MIN_HEAD_PX = (14.0, 11.0)
SEGMENTS_3D = 24            # round enough to shade smoothly at any size we use
# Arrow pointing (almost) at or away from the camera: the cone is foreshortened and, seen from
# behind, shows only its round base - it reads as a dot, not a direction (b1 review, Dec 23).
# Lengthen the cone BACKWARDS from the fixed tip until its visible length on screen is at least
# its visible base width and at least 14 px. Width is unchanged, so 'thinner going away' holds.
VIEW_HEAD_MIN_PX = 14.0
VIEW_HEAD_MIN_RATIO = 1.0
# The back of a cone is drawn 30% darker than the head colour (same hue, no new colour), so
# from behind it reads as the bottom of a cone rather than a lit dot.
BASE_DARKEN = 0.70
# The darker cap shows only while the arrow points away (facing below -0.35, full by -0.60);
# from the side or front it would only tint a translucent head.
CAP_AWAY_FACING = (-0.35, -0.60)
# Glow on a head pointing at the camera washes out the cone shading (b2/b3 yellow): bloom is
# eased down to BLOOM_FACING_CAP as facing goes 0.60 -> 0.90. Colour never changes.
BLOOM_FACING = (0.60, 0.90)
BLOOM_FACING_CAP = 0.30
# Overlap separation must be STABLE IN TIME (Unit 6 flicker, Hadi 19:14 Dec 23, 2026: the
# houseboat/cutter heads "keep growing small and big"). Cause: the old step decided per frame and
# "the smaller gives way" was a coin toss between equal heads, so the shrink swapped every frame.
# Rule now: heads within 1.25x of each other shrink TOGETHER by one factor; a clearly smaller head
# gives way alone; each head holds ONE constant factor for its whole overlap episode (episodes
# closer than 45 frames merge), easing in/out over 20 frames outside it. Tips never move.
OVERLAP_EQUAL_RATIO = 1.25
OVERLAP_MERGE_FRAMES = 45
OVERLAP_RAMP_FRAMES = 20
OVERLAP_RAMP_MAX_STEP = 0.06  # a deep shrink gets a LONGER ramp (>= 20 frames) so the eased size never
                              # changes more than 6% between frames (well inside SIZE_STEP_MAX)
OVERLAP_PAD_PX = 3.3        # = TRAY_TOUCH_PAD_PX: one phone pixel between heads
# QA: a head's on-screen size may not change by more than 8% from one frame to the next unless
# the unshrunk arrow itself does (scene growth, camera moves). size_jumps() checks it.
SIZE_STEP_MAX = 0.08


def head_dims(shaft_d, length=None):
    """(head_length, head_base_diameter) for a new arrow with this shaft diameter."""
    hl = HEAD_LEN_PER_SHAFT_D * shaft_d
    if length is not None:
        hl = min(hl, HEAD_MAX_FRACTION * length)
    return hl, HEAD_BASE_PER_LEN * hl


def needs_upgrade(head_len, shaft_d):
    """Hadi's 2x applies to the film's small heads. A head that already meets the
    standard proportion (e.g. Unit 2/3 B016 'Right means larger', head 9.4x its shaft)
    is left alone - doubling it again would make it all head."""
    return shaft_d <= 0 or head_len < HEAD_LEN_PER_SHAFT_D * shaft_d * 0.9


def perspective_factor(d_origin, d_tip, p=PERSPECTIVE, clamp=PERSPECTIVE_CLAMP):
    if d_origin <= 1e-9 or d_tip <= 1e-9:
        return 1.0
    k = (d_origin / d_tip) ** p
    return max(clamp[0], min(clamp[1], k))


# --------------------------------------------------------------------------- Blender
def _bpy():
    import bpy
    return bpy


def _V(x):
    from mathutils import Vector
    return Vector(x)


def _link(obj, parent=None, collection=None):
    bpy = _bpy()
    (collection or bpy.context.scene.collection).objects.link(obj)
    if parent is not None:
        obj.parent = parent
    return obj


def _mesh_obj(name, verts, faces, mat=None, parent=None, collection=None, smooth=False):
    bpy = _bpy()
    me = bpy.data.meshes.new(name)
    me.from_pydata(verts, [], faces)
    me.update()
    if smooth:
        for p in me.polygons:
            p.use_smooth = True
    if mat is not None:
        me.materials.append(mat)
    return _link(bpy.data.objects.new(name, me), parent, collection)


def _empty(name, parent=None, collection=None):
    bpy = _bpy()
    return _link(bpy.data.objects.new(name, None), parent, collection)


def cone_mesh_data(name, base_r=1.0, length=1.0, segments=SEGMENTS_3D):
    """Cone along +Z, base at z=0, apex at z=length. Separate base-cap vertices so the
    smooth side does not smear into the cap (cap is seen on arrows pointing away)."""
    bpy = _bpy()
    n = segments
    ring = [(base_r * math.cos(2 * math.pi * i / n), base_r * math.sin(2 * math.pi * i / n), 0.0)
            for i in range(n)]
    verts = ring + [(0, 0, length)] + ring + [(0, 0, 0)]
    apex, c0, cc = n, n + 1, 2 * n + 1
    faces = [(i, (i + 1) % n, apex) for i in range(n)]
    faces += [(c0 + (i + 1) % n, c0 + i, cc) for i in range(n)]
    me = bpy.data.meshes.new(name)
    me.from_pydata(verts, [], faces)
    me.update()
    for p in me.polygons[:n]:
        p.use_smooth = True
    return me


def tube_mesh_data(name, points, radius, segments=SEGMENTS_3D, cap=True):
    """Round tube along a polyline (straight = 2 points). Parallel-transport frames so a
    curved arc does not twist. Returns mesh data."""
    bpy = _bpy()
    from mathutils import Vector
    P = [Vector(p) for p in points]
    T = []
    for i in range(len(P)):
        a = P[max(0, i - 1)]
        b = P[min(len(P) - 1, i + 1)]
        T.append((b - a).normalized())
    up = Vector((0, 0, 1)) if abs(T[0].z) < 0.9 else Vector((1, 0, 0))
    N = T[0].cross(up).normalized()
    verts, faces = [], []
    n = segments
    for i, p in enumerate(P):
        if i:
            N = (N - T[i] * N.dot(T[i])).normalized()
        B = T[i].cross(N)
        for j in range(n):
            a = 2 * math.pi * j / n
            verts.append(tuple(p + (N * math.cos(a) + B * math.sin(a)) * radius))
    for i in range(len(P) - 1):
        for j in range(n):
            faces.append((i * n + j, i * n + (j + 1) % n, (i + 1) * n + (j + 1) % n, (i + 1) * n + j))
    if cap:
        faces.append(tuple(reversed(range(n))))
        faces.append(tuple(range((len(P) - 1) * n, len(P) * n)))
    me = bpy.data.meshes.new(name)
    me.from_pydata(verts, [], faces)
    me.update()
    for p in me.polygons[:(len(P) - 1) * n]:
        p.use_smooth = True
    return me


def arrow_2d(name, start, end, width, mat=None, normal=(0, 0, 1), head=None,
             parent=None, collection=None):
    """Flat arrow in the plane with the given normal: shaft rectangle + triangle head.
    width = shaft width. head=(length, base_width) or None for the film-wide standard.
    The tip sits exactly on `end`. Returns the mesh object."""
    from mathutils import Vector
    s, e, nrm = Vector(start), Vector(end), Vector(normal).normalized()
    v = e - s
    L = v.length
    d = v.normalized()
    side = nrm.cross(d).normalized()
    hl, hw = head or head_dims(width, L)
    neck = e - d * hl
    w = width / 2
    verts = [s + side * w, s - side * w, neck - side * w, neck + side * w,
             neck + side * hw / 2, neck - side * hw / 2, e]
    faces = [(0, 1, 2, 3), (4, 5, 6)]
    o = _mesh_obj(name, [tuple(p) for p in verts], faces, mat, parent, collection)
    o['arrow_kind'] = '2d'
    o['arrow_head'] = (hl, hw)
    return o


def arrow_3d(name, start, end, radius, mat=None, head=None, parent=None, collection=None,
             segments=SEGMENTS_3D, view=None, frame=None, base_cap=None):
    """True 3D arrow: round tube shaft + cone head, as real geometry.
    Built like the Units 3/4 map arrows so the same draw-on keys work:
        'Vector | name'  (Empty at start, +X along the arrow)
          'Length | name'  (scale.x = shaft length) -> 'Shaft | name' (unit tube on +X)
          'Head | name'    (location.x = head base)  -> 'Arrowhead | name' (cone on +X)
    head=(length, base_diameter) or None for the standard. Tip exactly at `end`.
    view=CameraTrack, frame=f: fit the head on screen (view_fit_head_length; pointing at or
    away from the camera -> cone lengthened backwards from the tip, width unchanged, at most
    half the arrow on screen). base_cap: True/False, or None = add the darker base disc only
    when the arrow points away in that view."""
    from mathutils import Vector
    s, e = Vector(start), Vector(end)
    v = e - s
    L = v.length
    hl, hd = head or head_dims(2 * radius, L)
    fit = None
    if view is not None:
        f = frame if frame is not None else _bpy().context.scene.frame_current
        half = 0.5 * (Vector(view.project(f, e)) - Vector(view.project(f, s))).length
        hl, fit = view_fit_head_length(e, v, hl, hd, view, f, max_vis_px=half, max_len=0.5 * L)
        face = facing(view, f, e, v)
        if base_cap is None:
            base_cap = face < CAP_AWAY_FACING[0]
    root = _empty('Vector | ' + name, parent, collection)
    root.location = s
    root.rotation_mode = 'QUATERNION'
    root.rotation_quaternion = v.to_track_quat('X', 'Z')
    ln = _empty('Length | ' + name, root, collection)
    sh_me = tube_mesh_data('Shaft | ' + name, [(0, 0, 0), (1, 0, 0)], 1.0, segments)
    if mat is not None:
        sh_me.materials.append(mat)
    sh = _link(_bpy().data.objects.new('Shaft | ' + name, sh_me), ln, collection)
    # tube is unit length on +X with radius 1; scale radius on the shaft object
    sh.scale = (1, radius, radius)
    shaft_len = L - hl + min(hl * 0.25, radius * 2)   # tuck into the cone, never past it
    ln.scale = (shaft_len, 1, 1)
    hd_empty = _empty('Head | ' + name, root, collection)
    hd_empty.location = (L - hl, 0, 0)
    cme = cone_mesh_data('Arrowhead | ' + name, hd / 2, hl, segments)
    if mat is not None:
        cme.materials.append(mat)
    cone = _link(_bpy().data.objects.new('Arrowhead | ' + name, cme), hd_empty, collection)
    cone.rotation_euler = (0, math.pi / 2, 0)     # local +Z -> parent +X
    if base_cap:
        add_base_cap(cone)
    if fit is not None:
        root['arrow_view_fit'] = '%.2f px vis / %.2f px base, grew x%.2f, met %s' % (
            fit['vis_px'], fit['base_px'], fit['grew'], fit['met'])
    root['arrow_kind'] = '3d'
    root['arrow_len'] = L
    root['arrow_head'] = (hl, hd)
    return root


def arrow_3d_curve(name, points, radius, mat=None, head=None, parent=None, collection=None,
                   segments=SEGMENTS_3D):
    """Curved 3D arrow (e.g. the Unit 5 bend arcs): tube along `points` up to the head
    base, cone tangent to the last segment, tip exactly at points[-1]."""
    from mathutils import Vector
    P = [Vector(p) for p in points]
    total = sum((b - a).length for a, b in zip(P, P[1:]))
    hl, hd = head or head_dims(2 * radius, total)
    # walk back hl along the polyline to find the neck
    remain, i = hl, len(P) - 1
    while i > 0 and (P[i] - P[i - 1]).length < remain:
        remain -= (P[i] - P[i - 1]).length
        i -= 1
    seg = (P[i] - P[i - 1]).normalized() if i > 0 else (P[1] - P[0]).normalized()
    neck = P[i] - seg * remain
    body = P[:i] + [neck + seg * min(hl * 0.25, radius * 2)]
    tip_dir = (P[-1] - neck).normalized()
    root = _empty('Vector | ' + name, parent, collection)
    sme = tube_mesh_data('Shaft | ' + name, body, radius, segments)
    if mat is not None:
        sme.materials.append(mat)
    _link(_bpy().data.objects.new('Shaft | ' + name, sme), root, collection)
    cme = cone_mesh_data('Arrowhead | ' + name, hd / 2, (P[-1] - neck).length, segments)
    if mat is not None:
        cme.materials.append(mat)
    cone = _link(_bpy().data.objects.new('Arrowhead | ' + name, cme), root, collection)
    cone.location = neck
    cone.rotation_mode = 'QUATERNION'
    cone.rotation_quaternion = tip_dir.to_track_quat('Z', 'Y')
    root['arrow_kind'] = '3d_curve'
    root['arrow_head'] = (hl, hd)
    return root


def draw_on(root, f0, f1, interpolation='BEZIER'):
    """Grow an arrow_3d along its length from f0 to f1 (Units 3/4 grammar): the shaft
    lengthens from the origin and the head rides the growing tip, growing from a dot
    over the first quarter (never popping on)."""
    L = root['arrow_len']
    hl = root['arrow_head'][0]
    ln = [c for c in root.children if c.name.startswith('Length |')][0]
    hd = [c for c in root.children if c.name.startswith('Head |')][0]
    full = ln.scale.x
    for f, k in ((f0, 0.003), (f1, 1.0)):
        ln.scale.x = max(1e-5, full * k)
        ln.keyframe_insert('scale', index=0, frame=f)
        hd.location.x = (L - hl) * k
        hd.keyframe_insert('location', index=0, frame=f)
    g = f0 + max(1, round((f1 - f0) / 4))
    for f, s in ((f0, 0.03), (g, 1.0)):
        hd.scale = (s, s, s)
        hd.keyframe_insert('scale', frame=f)
    for o in (ln, hd):
        for fc in o.animation_data.action.fcurves:
            for kp in fc.keyframe_points:
                kp.interpolation = interpolation


# --------------------------------------------------------------------------- converters
TRAY_CONE_SEGMENTS = 32     # the tray renderer shades by face normal (no smooth
                            # normals), so a doubled 16-sided cone shows facets; 32 reads round


def upgrade_rodcone_head(obj, factor=HEAD_SCALE, segments=TRAY_CONE_SEGMENTS):
    """K1 (Units 3/4 plane.arrow / plane.cone): `obj` is the cone mesh (base z=0, apex
    z=+L in mesh space). Rebuilds the cone `factor` x larger about its APEX (the tip stays
    exactly where it was; the shaft continues hidden inside the bigger cone) and with
    `segments` sides. Same object, same material slots, same parent; parent keys
    (draw-on, glow, exits) untouched. Idempotent via obj['arrow_upgraded']."""
    if obj.get('arrow_upgraded'):
        return False
    me = obj.data
    zs = [v.co.z for v in me.vertices]
    zmax, zmin = max(zs), min(zs)
    r = max((v.co.x ** 2 + v.co.y ** 2) ** 0.5 for v in me.vertices)
    L = zmax - zmin
    nl, nr = L * factor, r * factor
    new = cone_mesh_data(me.name + ' x%.1f' % factor, nr, nl, segments)
    for v in new.vertices:                     # put the apex where the old apex was
        v.co.z += zmax - nl
    for m in me.materials:
        new.materials.append(m)
    obj.data = new
    obj['arrow_upgraded'] = 'rodcone x%.2f seg%d' % (factor, segments)
    return True


def head_to_cone(obj, axis, factor=HEAD_SCALE, segments=TRAY_CONE_SEGMENTS):
    """K2-in-3D / K3 / K8: replace a FLAT head (triangle, bevelled prism) with a real cone
    in place - same object, keys, parent and material. `axis` = arrow direction in the
    head's MESH space. Tip = farthest vertex along axis (kept fixed); old head length and
    half-width define the cone, then x factor. For 2D scenes use upgrade_flat_head."""
    from mathutils import Vector
    if obj.get('arrow_upgraded'):
        return False
    a = Vector(axis).normalized()
    co = [v.co.copy() for v in obj.data.vertices]
    tip = max(co, key=lambda c: c.dot(a))
    L = max(1e-6, tip.dot(a) - min(c.dot(a) for c in co))
    r = max(((c - tip) - a * (c - tip).dot(a)).length for c in co)
    nl, nr = L * factor, r * factor
    new = cone_mesh_data(obj.data.name + ' cone', nr, nl, segments)
    q = a.to_track_quat('Z', 'Y')
    for v in new.vertices:
        v.co = tip + q @ (v.co - Vector((0, 0, nl)))
    for m in obj.data.materials:
        new.materials.append(m)
    obj.data = new
    obj['arrow_upgraded'] = 'flat->cone x%.2f' % factor
    return True


def upgrade_curve_arrow(curve_obj, head_obj, factor=HEAD_SCALE, segments=SEGMENTS_3D):
    """K3 (Unit 1 B003 curl, the one curve-based arrow): keeps the Bezier tube - its
    bevel, keys, drivers and material are untouched - and swaps its flat prism head for a
    cone aimed along the curve's end tangent. Head object, keys and material are kept."""
    from mathutils import Vector
    sp = curve_obj.data.splines[0]
    if sp.type == 'BEZIER':
        p1 = sp.bezier_points[-1]
        d = p1.co - p1.handle_left
    else:
        d = (sp.points[-1].co - sp.points[-2].co).to_3d()
    d_world = curve_obj.matrix_world.to_3x3() @ d
    axis = head_obj.matrix_world.to_3x3().inverted() @ d_world
    return head_to_cone(head_obj, axis, factor, segments)


def upgrade_flat_head(obj, factor=HEAD_SCALE, tip_index=None, axis=None):
    """Flat triangle/arrowhead meshes (Unit 3 B016 head, Unit 4 Size/History/Speed rail
    heads, 'Direction | head'). Scales the mesh about its tip vertex in mesh space.
    tip_index: vertex index of the tip; or axis: (x,y,z) mesh-space arrow direction (tip
    = farthest vertex along it); default: the vertex farthest from the others' centroid."""
    from mathutils import Vector
    if obj.get('arrow_upgraded'):
        return False
    me = obj.data
    if me.users > 1:
        obj.data = me = me.copy()
    co = [v.co.copy() for v in me.vertices]
    if tip_index is None:
        if axis is not None:
            a = Vector(axis).normalized()
            tip_index = max(range(len(co)), key=lambda i: co[i].dot(a))
        else:
            def far(i):
                rest = [c for j, c in enumerate(co) if j != i]
                cen = sum(rest, Vector()) / len(rest)
                return (co[i] - cen).length
            tip_index = max(range(len(co)), key=far)
    tip = co[tip_index]
    for v, c in zip(me.vertices, co):
        v.co = tip + (c - tip) * factor
    me.update()
    obj['arrow_upgraded'] = 'flat x%.2f tip %d' % (factor, tip_index)
    return True


def _fc_eval(obj, path, n, default):
    ad = obj.animation_data
    fcs = {}
    if ad and ad.action:
        for fc in ad.action.fcurves:
            if fc.data_path == path:
                fcs[fc.array_index] = fc
    def at(f):
        return [fcs[i].evaluate(f) if i in fcs else default[i] for i in range(n)]
    return at, fcs


def _key_range(obj):
    ad = obj.animation_data
    if not (ad and ad.action):
        return None
    lo, hi = 1e9, -1e9
    for fc in ad.action.fcurves:
        if len(fc.keyframe_points):
            lo = min(lo, fc.keyframe_points[0].co.x)
            hi = max(hi, fc.keyframe_points[-1].co.x)
    return (int(lo), int(hi)) if lo <= hi else None


def _write_dense(obj, path, n, rows, frames):
    """Replace a channel's keys with one key per frame (LINEAR; equal neighbours -> CONSTANT
    exactly like the units' own bake, so holds cannot drift)."""
    import numpy as np
    act = obj.animation_data.action
    for fc in [fc for fc in act.fcurves if fc.data_path == path]:
        act.fcurves.remove(fc)
    arr = np.asarray(rows, dtype='f8')
    fr = np.asarray(frames, dtype='f8')
    for i in range(n):
        col = arr[:, i]
        if np.ptp(col) < 1e-12:
            setattr_vec = list(getattr(obj, path))
            setattr_vec[i] = float(col[0])
            setattr(obj, path, setattr_vec)
            continue
        fc = act.fcurves.new(path, index=i, action_group=path)
        fc.keyframe_points.add(len(fr))
        fc.keyframe_points.foreach_set('co', np.column_stack([fr, col]).ravel())
        modes = np.ones(len(fr), dtype=np.int32)
        modes[:-1][col[:-1] == col[1:]] = 0
        fc.keyframe_points.foreach_set('interpolation', modes)
        fc.update()


class CameraTrack:
    """Camera eye and view axis per frame, recorded once by stepping the scene (handles
    any camera rig: parents, constraints, euler or quaternion)."""
    def __init__(self, scene=None, frames=None):
        bpy = _bpy()
        from mathutils import Vector
        self.scene = scene or bpy.context.scene
        fs = frames or range(self.scene.frame_start, self.scene.frame_end + 1)
        keep = self.scene.frame_current
        self.at = {}
        self.F = {}
        for f in fs:
            self.scene.frame_set(f)
            m = self.scene.camera.matrix_world
            self.at[f] = (m.translation.copy(), (m.to_3x3() @ Vector((0, 0, 1))).normalized(),
                          m.to_3x3() @ Vector((1, 0, 0)), m.to_3x3() @ Vector((0, 1, 0)))
            c = self.scene.camera.data
            r = self.scene.render
            w = r.resolution_x * r.resolution_percentage / 100
            self.F[f] = w * c.lens / c.sensor_width
        self.scene.frame_set(keep)

    def depth(self, f, p):
        if f not in self.at:
            f = min(self.at, key=lambda g: abs(g - f))
        C, B = self.at[f][:2]
        return (C - p).dot(B)

    def project(self, f, p):
        """Pixel (x, y) offsets from frame centre (y up)."""
        if f not in self.at:
            f = min(self.at, key=lambda g: abs(g - f))
        C, B, X, Y = self.at[f]
        d = p - C
        z = max(1e-9, -d.dot(B))
        return (self.F[f] * d.dot(X) / z, self.F[f] * d.dot(Y) / z)

    def px(self, f, p, size):
        """World size at p -> pixels."""
        if f not in self.at:
            f = min(self.at, key=lambda g: abs(g - f))
        return size * self.F[f] / max(1e-9, self.depth(f, p))


def upgrade_baked_arrow(head, shafts=(), track=None, factor=HEAD_SCALE,
                        perspective=PERSPECTIVE, clamp=PERSPECTIVE_CLAMP, shade=True,
                        extra_heads=(), extra_shafts=(), shaft_k=True, ref_depth=None,
                        view_fit=True, base_cap=True, bloom_cap=True):
    """Units 5/6 (inside the computer): arrows are baked one key per frame by the unit's
    stage.line(): object location = base, rotation_quaternion turns +Z onto the ray,
    scale = (radius, radius, length) on the shared 'rod'/'tip' meshes, colour = linear
    RGBA. Rendered by the unit's light renderer, which shades a mesh with a soft
    directional + edge response unless obj['flat'] is true.

    For every frame of `head`:
      1. apex = loc + ray * length; head length and radius x `factor`; base moved back so
         the apex is unchanged (the tip is the data point);
      2. world-constant thickness: the generators size shafts and heads in screen pixels
         at the tip (pix = depth/F), which cancels perspective - every arrow looks the
         same thickness wherever it is. k = clamp((ref_depth / depth(apex)) ** P) gives
         perspective back: ref_depth = the median apex depth of the arrows shown together
         (group_ref_depth), so one shared world thickness; P = 1 is fully world-constant.
         Head (all three dims, apex fixed) and every shaft/arc chord radius x k (one k per
         arrow, so arcs, shaft and head never mismatch). Floors keep far arrows readable
         (head base >= MIN_HEAD_PX, shaft >= MIN_SHAFT_PX); the ceilings stop near ones
         becoming pipes or balloons (MAX_HEAD_PX, head <= half the arrow on screen).
         Net look: an arrow pointing at the camera thickens toward its tip and ends in a
         fat cone; one pointing away thins and ends in a small cone;
      3. shade: obj['flat']=False on head and shafts so the light renderer's soft
         directional + rim response shades the round tube and cone (it already is False
         on the delivered Units 5/6 arrows - measured Dec 23 - kept as a guarantee).
    extra_heads/extra_shafts: outline objects that must track this arrow (Unit 5 'Mean •
    tip edge' / 'shaft edge'), upgraded with the same per-frame k (heads keep their own
    apex). Colour/alpha keys are not touched. Idempotent via obj['arrow_upgraded']."""
    from mathutils import Quaternion, Vector
    bpy = _bpy()
    if head.get('arrow_upgraded'):
        return None
    rng = _key_range(head)
    if rng is None:
        return None
    frames = list(range(rng[0], rng[1] + 1))
    cam = track or CameraTrack(bpy.context.scene, frames)
    kof = {}

    origin_of = {}

    def head_rows(obj, use_k):
        at_l, _ = _fc_eval(obj, 'location', 3, list(obj.location))
        at_q, _ = _fc_eval(obj, 'rotation_quaternion', 4, list(obj.rotation_quaternion))
        at_s, _ = _fc_eval(obj, 'scale', 3, list(obj.scale))
        L, S = [], []
        for f in frames:
            loc, q, s = Vector(at_l(f)), Quaternion(at_q(f)).normalized(), at_s(f)
            ray = q @ Vector((0, 0, 1))
            apex = loc + ray * s[2]
            k = kof.get(f, 1.0) if use_k else 1.0
            r = factor * k
            o = origin_of.get(f)
            if o is not None and s[2] > 1e-9:
                pa, po = Vector(cam.project(f, apex)), Vector(cam.project(f, o))
                pn = Vector(cam.project(f, loc))
                head_px = (pa - pn).length
                if head_px > 1e-6:
                    r = min(r, UPGRADE_MAX_FRACTION * (pa - po).length / head_px)
            base_px = cam.px(f, loc, 2 * s[0])
            if base_px > 1e-6:
                r = min(r, MAX_HEAD_PX / base_px)
                r = max(r, MIN_HEAD_PX[1] / base_px)     # floor: always readable
            r = max(1.0, r)
            ns = (s[0] * r, s[1] * r, s[2] * r)
            if view_fit and use_k:
                mv = None
                if o is not None:
                    mv = UPGRADE_MAX_FRACTION * (Vector(cam.project(f, apex)) -
                                                 Vector(cam.project(f, o))).length
                nl, _info = view_fit_head_length(apex, ray, ns[2], 2 * ns[0], cam, f,
                                                 max_vis_px=mv)
                ns = (ns[0], ns[1], max(ns[2], nl))
            L.append(tuple(apex - ray * ns[2]))
            S.append(ns)
        return L, S

    # per-frame perspective factor from the head apex vs the first shaft's start
    at_l, _ = _fc_eval(head, 'location', 3, list(head.location))
    at_q, _ = _fc_eval(head, 'rotation_quaternion', 4, list(head.rotation_quaternion))
    at_s, _ = _fc_eval(head, 'scale', 3, list(head.scale))
    sh_at = [(_fc_eval(s, 'location', 3, list(s.location))[0],
              _fc_eval(s, 'scale', 3, list(s.scale))[0]) for s in shafts]
    ks = []
    for f in frames:
        loc, q, s = Vector(at_l(f)), Quaternion(at_q(f)).normalized(), at_s(f)
        apex = loc + (q @ Vector((0, 0, 1))) * s[2]
        for la, sa in sh_at:
            if max(sa(f)) > 1e-7:
                origin_of[f] = Vector(la(f))
                break
        k = 1.0
        if perspective:
            da = cam.depth(f, apex)
            if ref_depth is not None and f in ref_depth:
                k = perspective_factor(ref_depth[f], da, perspective, clamp)
            else:
                origin = None
                for la, sa in sh_at:
                    if max(sa(f)) > 1e-7:
                        origin = Vector(la(f))
                        break
                if origin is not None:
                    k = perspective_factor(cam.depth(f, origin), da, perspective, clamp)
        kof[f] = k
        ks.append(k)

    for obj in (head, *extra_heads):
        if obj.get('arrow_upgraded'):
            continue
        L, S = head_rows(obj, True)
        _write_dense(obj, 'location', 3, L, frames)
        _write_dense(obj, 'scale', 3, S, frames)
        if shade:
            obj['flat'] = False
        if base_cap and obj is head and obj.type == 'MESH':
            cap = add_base_cap(obj)
            bake_base_cap(obj, cap, cam, frames)
        if bloom_cap:
            bake_bloom_cap(obj, cam, frames,
                           objs=[c for c in obj.children if c.get('arrow_base_cap')])
        obj['arrow_upgraded'] = 'baked head x%.2f p%.2f fit%d' % (factor, perspective, view_fit)
    for obj in (*shafts, *extra_shafts):
        if obj.get('arrow_upgraded'):
            continue
        rng2 = _key_range(obj)
        at_s2, _ = _fc_eval(obj, 'scale', 3, list(obj.scale))
        at_l2, _ = _fc_eval(obj, 'location', 3, list(obj.location))
        fr2 = list(range(rng2[0], rng2[1] + 1)) if rng2 else frames
        S = []
        for f in fr2:
            s = at_s2(f)
            k = kof.get(f, 1.0) if shaft_k else 1.0
            nr = s[0] * k
            if k < 1 and s[0] > 0:
                px = cam.px(f, Vector(at_l2(f)), 2 * s[0])
                if px > 1e-6:
                    nr = max(nr, s[0] * min(1.0, MIN_SHAFT_PX / px))
            S.append((nr, nr, s[2]))
        if obj.animation_data is None:
            obj.animation_data_create()
        if obj.animation_data.action is None:
            obj.animation_data.action = bpy.data.actions.new(obj.name)
        _write_dense(obj, 'scale', 3, S, fr2)
        if shade:
            obj['flat'] = False
        obj['arrow_upgraded'] = 'baked shaft p%.2f' % perspective
    return dict(frames=len(frames), k_min=min(ks), k_max=max(ks))


def baked_apexes(head):
    """{frame: apex world point} for a baked head while it is visible."""
    from mathutils import Quaternion, Vector
    rng = _key_range(head)
    if rng is None:
        return {}
    at_l, _ = _fc_eval(head, 'location', 3, list(head.location))
    at_q, _ = _fc_eval(head, 'rotation_quaternion', 4, list(head.rotation_quaternion))
    at_s, _ = _fc_eval(head, 'scale', 3, list(head.scale))
    out = {}
    for f in range(rng[0], rng[1] + 1):
        s = at_s(f)
        if s[2] > 1e-7:
            out[f] = Vector(at_l(f)) + (Quaternion(at_q(f)).normalized() @ Vector((0, 0, 1))) * s[2]
    return out


def group_ref_depth(heads, track):
    """Per-frame reference depth = median apex depth of the visible heads. Heads nearer
    than the group's middle grow, farther ones shrink: one world size for all heads,
    softened by PERSPECTIVE. (A shared distant origin such as Unit 5's FAR point cannot
    be the reference - it would max out every arrow.)"""
    per = {}
    for h in heads:
        for f, p in baked_apexes(h).items():
            per.setdefault(f, []).append(track.depth(f, p))
    def med(v):
        v = sorted(v); n = len(v)
        return v[n // 2] if n % 2 else 0.5 * (v[n // 2 - 1] + v[n // 2])
    return {f: med(v) for f, v in per.items()}


def baked_groups(names):
    """Pair Units 5/6 baked arrow objects by name. Returns {arrow: (head, [shafts])}.
    Conventions found in the scenes: 'Head | k' + 'Shaft | k' + 'Arc | k <j>';
    '<name> • head' + '<name> • shaft'."""
    out = {}
    for n in names:
        if n.startswith('Head | '):
            k = n[7:]
            arcs = sorted((m for m in names if m.startswith('Arc | ' + k + ' ')),
                          key=lambda m: int(m.rsplit(' ', 1)[1]) if m.rsplit(' ', 1)[1].isdigit() else 0)
            sh = [m for m in names if m == 'Shaft | ' + k] + arcs
            out[k] = (n, sh)
        elif n.endswith(' • head'):
            k = n[:-7]
            sh = [m for m in names if m == k + ' • shaft']
            out[k] = (n, sh)
    return out


# --------------------------------------------------------------------------- view rules
def _smooth(a, b, x):
    """0 at a, 1 at b (either order), smoothstep between."""
    if a == b:
        return 1.0 if x >= b else 0.0
    t = max(0.0, min(1.0, (x - a) / (b - a)))
    return t * t * (3 - 2 * t)


def facing(track, f, apex, ray):
    """+1 when the arrow points straight at the camera, -1 straight away, 0 across."""
    from mathutils import Vector
    if f not in track.at:
        f = min(track.at, key=lambda g: abs(g - f))
    C = track.at[f][0]
    to_cam = (C - Vector(apex))
    if to_cam.length < 1e-12:
        return 0.0
    return Vector(ray).normalized().dot(to_cam.normalized())


def view_fit_head_length(apex, ray, hl, base_d, track, f, max_vis_px=None, max_len=None,
                         min_px=VIEW_HEAD_MIN_PX, ratio=VIEW_HEAD_MIN_RATIO):
    """Head length (world) so that the cone, seen from this camera, shows a visible length of
    at least `ratio` x its visible base width and at least `min_px`. The tip (apex) is fixed:
    the cone grows backwards along -ray. Width (base_d, world) never changes.
    Ceilings: max_vis_px (e.g. half the arrow on screen) and max_len (world).
    Returns (length, dict(vis_px, base_px, met))."""
    from mathutils import Vector
    A, R = Vector(apex), Vector(ray).normalized()
    pa = Vector(track.project(f, A))

    def vis(h):
        return (Vector(track.project(f, A - R * h)) - pa).length

    def need(h):
        return max(min_px, ratio * track.px(f, A - R * h, base_d))

    def capped(h):
        if max_len is not None and h > max_len:
            return True
        return max_vis_px is not None and vis(h) > max_vis_px

    h = hl
    if vis(h) >= need(h):
        return h, dict(vis_px=vis(h), base_px=track.px(f, A - R * h, base_d), met=True, grew=1.0)
    lo, hi = h, h
    # grow geometrically until met or capped (the base must stay in front of the camera)
    for _ in range(40):
        nh = hi * 1.15
        if track.depth(f, A - R * nh) <= 1e-4 or capped(nh):
            break
        hi = nh
        if vis(hi) >= need(hi):
            break
    if vis(hi) >= need(hi):
        for _ in range(30):          # shortest length that meets the rule
            mid = 0.5 * (lo + hi)
            if vis(mid) >= need(mid):
                hi = mid
            else:
                lo = mid
    met = vis(hi) >= need(hi) - 1e-6
    return hi, dict(vis_px=vis(hi), base_px=track.px(f, A - R * hi, base_d), met=met, grew=hi / hl)


def capped_bloom(bloom, face, lo_hi=BLOOM_FACING, cap=BLOOM_FACING_CAP):
    """Ease glow down on heads pointing at the camera; never raises it."""
    if bloom is None:
        return None
    t = _smooth(lo_hi[0], lo_hi[1], face)
    return min(bloom, bloom + (min(bloom, cap) - bloom) * t)


def add_base_cap(head, darken=BASE_DARKEN, name=None, eps=0.01):
    """Darker disc on the back of a cone head (same hue). Child of `head` with identity local
    transform, so it follows every key of the head. The disc sits a hair behind the cone's own
    base (eps x cone length) so from behind it wins the depth test and from the side or front
    the cone hides it. Object colour follows the head through drivers (rgb x darken, same
    alpha) - simple expressions, no Python auto-run needed. For per-frame 'only when pointing
    away' use bake_base_cap afterwards (it replaces the drivers with keys)."""
    bpy = _bpy()
    me = head.data
    zs = [v.co.z for v in me.vertices] or [0.0, 1.0]   # baked 'tip' mesh: base z=0, apex z=1
    zmin, zmax = min(zs), max(zs)
    base = [v.co for v in me.vertices if abs(v.co.z - zmin) < 1e-6 * max(1.0, zmax - zmin)]
    r = max((c.x ** 2 + c.y ** 2) ** 0.5 for c in base) if base else 1.0
    n = SEGMENTS_3D
    z = zmin - eps * (zmax - zmin)
    verts = [(r * math.cos(2 * math.pi * i / n), r * math.sin(2 * math.pi * i / n), z) for i in range(n)]
    verts.append((0, 0, z))
    faces = [((i + 1) % n, i, n) for i in range(n)]
    cme = bpy.data.meshes.new((name or ('Arrow base | ' + head.name)))
    cme.from_pydata(verts, [], faces)
    cme.update()
    for m in me.materials:
        cme.materials.append(m)
    cap = bpy.data.objects.new(name or ('Arrow base | ' + head.name), cme)
    for col in head.users_collection:
        col.objects.link(cap)
    cap.parent = head
    cap.matrix_parent_inverse.identity()
    for k in ('flat', 'bloom'):
        if k in head:
            cap[k] = head[k]
    cap['flat'] = False
    cap['arrow_base_cap'] = darken
    for i in range(4):
        fc = cap.driver_add('color', i)
        d = fc.driver
        d.type = 'SCRIPTED'
        v = d.variables.new()
        v.name = 'c'
        v.targets[0].id = head
        v.targets[0].data_path = 'color[%d]' % i
        d.expression = 'c' if i == 3 else 'c*%.4f' % darken
    return cap


def bake_base_cap(head, cap, track, frames=None, darken=BASE_DARKEN, away=CAP_AWAY_FACING):
    """Per-frame cap colour: rgb = head rgb x darken; alpha = head alpha, faded in only while
    the head points away (facing from away[0] to away[1]). Replaces add_base_cap's drivers."""
    from mathutils import Quaternion, Vector
    rng = _key_range(head)
    frames = frames or (list(range(rng[0], rng[1] + 1)) if rng else list(track.at))
    for i in range(4):
        try:
            cap.driver_remove('color', i)
        except Exception:
            pass
    at_c, _ = _fc_eval(head, 'color', 4, list(head.color))
    at_l, _ = _fc_eval(head, 'location', 3, list(head.location))
    at_q, _ = _fc_eval(head, 'rotation_quaternion', 4, list(head.rotation_quaternion))
    at_s, _ = _fc_eval(head, 'scale', 3, list(head.scale))
    rows, shown = [], 0
    for f in frames:
        c = at_c(f)
        q = Quaternion(at_q(f)).normalized()
        ray = q @ Vector((0, 0, 1))
        apex = Vector(at_l(f)) + ray * at_s(f)[2]
        w = _smooth(-away[0], -away[1], -facing(track, f, apex, ray))
        shown += w > 0
        rows.append((c[0] * darken, c[1] * darken, c[2] * darken, c[3] * w))
    if cap.animation_data is None:
        cap.animation_data_create()
    if cap.animation_data.action is None:
        cap.animation_data.action = _bpy().data.actions.new(cap.name)
    _write_dense(cap, 'color', 4, rows, frames)
    return shown


def bake_bloom_cap(head, track, frames=None, objs=()):
    """Per-frame '["bloom"]' keys on the head (and objs, e.g. its base cap): glow eased down
    while it points at the camera (capped_bloom). Returns number of frames changed."""
    from mathutils import Quaternion, Vector
    if 'bloom' not in head:
        return 0
    b0 = float(head['bloom'])
    rng = _key_range(head)
    frames = frames or (list(range(rng[0], rng[1] + 1)) if rng else list(track.at))
    at_l, _ = _fc_eval(head, 'location', 3, list(head.location))
    at_q, _ = _fc_eval(head, 'rotation_quaternion', 4, list(head.rotation_quaternion))
    at_s, _ = _fc_eval(head, 'scale', 3, list(head.scale))
    vals = []
    for f in frames:
        q = Quaternion(at_q(f)).normalized()
        ray = q @ Vector((0, 0, 1))
        apex = Vector(at_l(f)) + ray * at_s(f)[2]
        vals.append(capped_bloom(b0, facing(track, f, apex, ray)))
    changed = sum(v < b0 - 1e-6 for v in vals)
    if not changed:
        return 0
    for o in (head, *objs):
        o['bloom'] = b0
        if o.animation_data is None:
            o.animation_data_create()
        if o.animation_data.action is None:
            o.animation_data.action = _bpy().data.actions.new(o.name)
        act = o.animation_data.action
        for fc in [fc for fc in act.fcurves if fc.data_path == '["bloom"]']:
            act.fcurves.remove(fc)
        fc = act.fcurves.new('["bloom"]')
        fc.keyframe_points.add(len(frames))
        for kp, f, v in zip(fc.keyframe_points, frames, vals):
            kp.co = (f, v)
            kp.interpolation = 'LINEAR'
        fc.update()
    return changed


def head_footprint(apex_px, base_px, base_w_px):
    """Screen footprint of a head as a circle: centre at the triangle's centroid, radius
    reaching the tip and the base corners. Returns (cx, cy, r)."""
    ax, ay = apex_px
    bx, by = base_px
    cx, cy = (ax + 2 * bx) / 3.0, (ay + 2 * by) / 3.0
    r = max(math.hypot(ax - cx, ay - cy), math.hypot(bx - cx, by - cy) + base_w_px / 2.0 * 0.85)
    return cx, cy, r


def overlap_factors(heads, min_base_px=MIN_HEAD_PX[1], pad_px=0.0):
    """heads: list of dict(apex=(x,y), base=(x,y), w=base width px). Where two footprints
    overlap, the smaller head is scaled about its own tip (length and width alike) until they
    at most touch, never below min_base_px wide. Returns one factor (<=1) per head."""
    fac = [1.0] * len(heads)

    def fp(i, s):
        h = heads[i]
        ax, ay = h['apex']
        bx, by = h['base']
        return head_footprint((ax, ay), (ax + (bx - ax) * s, ay + (by - ay) * s), h['w'] * s)

    for _ in range(3):
        moved = False
        for i in range(len(heads)):
            for j in range(i + 1, len(heads)):
                ci, cj = fp(i, fac[i]), fp(j, fac[j])
                if math.hypot(ci[0] - cj[0], ci[1] - cj[1]) >= ci[2] + cj[2] + pad_px:
                    continue
                k = i if ci[2] <= cj[2] else j       # the smaller one gives way
                o = j if k == i else i
                lo = max(min_base_px / max(1e-6, heads[k]['w']), 0.0)
                if lo >= fac[k]:
                    continue
                co = fp(o, fac[o])

                def gap(s):
                    c = fp(k, s)
                    return math.hypot(c[0] - co[0], c[1] - co[1]) - (c[2] + co[2] + pad_px)
                a, b = lo, fac[k]
                if gap(a) < 0:
                    fac[k] = a
                else:
                    for _ in range(30):
                        m = 0.5 * (a + b)
                        if gap(m) >= 0:
                            a = m
                        else:
                            b = m
                    fac[k] = a
                moved = True
        if not moved:
            break
    return fac


def separate_baked_heads(heads, track, frames=None, min_base_px=MIN_HEAD_PX[1],
                         pad_px=None, equal_ratio=None, merge=None, ramp=None):
    """Units 5/6, after upgrade_baked_arrow on a group: overlapping visible heads give way about
    their tips, STABLE IN TIME (see OVERLAP_* constants): overlap judged on true screen
    triangles (overlap_need), then one constant factor per head per overlap episode with eased
    ramps (stable_overlap_factors). Rewrites location/scale keys of heads that change; base caps
    (children) follow. Returns {head name: frames shrunk}.
    Replaces the per-frame 'smaller gives way' step that flickered between equal heads (Unit 6 v2)."""
    from mathutils import Quaternion, Vector
    ev = {}
    allf = set()
    for h in heads:
        rng = _key_range(h)
        if rng is None:
            continue
        ev[h] = (_fc_eval(h, 'location', 3, list(h.location))[0],
                 _fc_eval(h, 'rotation_quaternion', 4, list(h.rotation_quaternion))[0],
                 _fc_eval(h, 'scale', 3, list(h.scale))[0],
                 _fc_eval(h, 'color', 4, list(h.color))[0], rng)
        allf.update(range(rng[0], rng[1] + 1))
    frames = sorted(frames or allf)
    by_name = {h.name: h for h in ev}
    frames_rows = {}
    for f in frames:
        rows = {}
        for h, (L, Q, S, Cc, rng) in ev.items():
            if not (rng[0] <= f <= rng[1]):
                continue
            s = S(f)
            if s[2] <= 1e-7 or Cc(f)[3] <= 0.01:
                continue
            ray = Quaternion(Q(f)).normalized() @ Vector((0, 0, 1))
            base = Vector(L(f))
            apex = base + ray * s[2]
            rows[h.name] = dict(apex=track.project(f, apex), base=track.project(f, base),
                                w=track.px(f, base, 2 * s[0]))
        if len(rows) >= 2:
            frames_rows[f] = rows
    need = overlap_need(frames_rows, min_base_px, pad_px, equal_ratio)
    frames_of = {h.name: list(range(ev[h][4][0], ev[h][4][1] + 1)) for h in ev}
    kf = stable_overlap_factors(need, frames_of, merge, ramp)
    out = {}
    for name, kd in kf.items():
        h = by_name[name]
        L, Q, S, Cc, rng = ev[h]
        fr = list(range(rng[0], rng[1] + 1))
        Lr, Sr = [], []
        for f in fr:
            k = kd.get(f, 1.0)
            s = S(f)
            ray = Quaternion(Q(f)).normalized() @ Vector((0, 0, 1))
            apex = Vector(L(f)) + ray * s[2]
            ns = (s[0] * k, s[1] * k, s[2] * k)
            Lr.append(tuple(apex - ray * ns[2]))
            Sr.append(ns)
        _write_dense(h, 'location', 3, Lr, fr)
        _write_dense(h, 'scale', 3, Sr, fr)
        out[name] = sum(1 for k in kd.values() if k < 0.999)
    return out


def overlap_need(frames_rows, min_base_px=MIN_HEAD_PX[1], pad_px=None, equal_ratio=None):
    """Per-frame factor each head NEEDS so no two visible heads overlap (pure, no bpy).
    frames_rows: {frame: {name: dict(apex=(x,y), base=(x,y), w=base width px)}}, visible heads.
    Overlap = true screen triangles closer than pad_px. Heads whose lengths are within
    equal_ratio shrink TOGETHER by one factor (never below the base floor); otherwise the
    smaller gives way alone. Each pair is solved against the other head's full size and a head
    takes the smallest factor any pair needs. Returns {name: {frame: k}} (k<1 only where needed)."""
    pad = OVERLAP_PAD_PX if pad_px is None else pad_px
    eq = OVERLAP_EQUAL_RATIO if equal_ratio is None else equal_ratio

    def tri(r, k):
        return head_triangle_px(r['apex'], r['base'], r['w'], k)

    def solve(gapfn, lo):
        if gapfn(lo) < 0:
            return lo
        a, b = lo, 1.0
        for _ in range(30):
            m = (a + b) / 2
            if gapfn(m) >= 0:
                a = m
            else:
                b = m
        return a

    need = {}
    for f in sorted(frames_rows):
        rs = frames_rows[f]
        names = sorted(rs)
        for i in range(len(names)):
            for j in range(i + 1, len(names)):
                hi, hj = names[i], names[j]
                ri, rj = rs[hi], rs[hj]
                if poly_gap(tri(ri, 1), tri(rj, 1)) >= pad:
                    continue
                Li, Lj = math.dist(ri['apex'], ri['base']), math.dist(rj['apex'], rj['base'])
                if max(Li, Lj) / max(1e-6, min(Li, Lj)) <= eq:        # equal: shrink together
                    lo = min(1.0, max(min_base_px / max(1e-6, ri['w']), min_base_px / max(1e-6, rj['w'])))
                    k = solve(lambda s: poly_gap(tri(ri, s), tri(rj, s)) - pad, lo)
                    for h in (hi, hj):
                        need.setdefault(h, {})[f] = min(need.get(h, {}).get(f, 1.0), k)
                else:                                                  # smaller gives way alone
                    hs_, ro, rsm = (hi, rj, ri) if Li < Lj else (hj, ri, rj)
                    lo = min(1.0, min_base_px / max(1e-6, rsm['w']))
                    k = solve(lambda s: poly_gap(tri(rsm, s), tri(ro, 1)) - pad, lo)
                    need.setdefault(hs_, {})[f] = min(need.get(hs_, {}).get(f, 1.0), k)
    return need


def ramp_frames(kc, ramp=None, max_step=None):
    """Frames needed to ease a head from factor kc back to 1.0 (smoothstep) so no frame-to-frame
    size change exceeds max_step; never shorter than ramp (default OVERLAP_RAMP_FRAMES)."""
    r = OVERLAP_RAMP_FRAMES if ramp is None else ramp
    m = OVERLAP_RAMP_MAX_STEP if max_step is None else max_step
    if kc >= 0.999:
        return r

    def k(t):
        t = min(1.0, max(0.0, t))
        return 1.0 - (1.0 - kc) * (1.0 - t * t * (3 - 2 * t))
    while r < 600:
        if max(k((i + 1) / r) / k(i / r) - 1.0 for i in range(r)) <= m:
            return r
        r += 1
    return r


def stable_overlap_factors(need, frames_of, merge=None, ramp=None):
    """Turn per-frame needs into time-stable factors (pure, no bpy). For each head, frames that
    need shrinking form episodes (gaps <= merge frames are merged); the head holds the episode's
    smallest needed factor CONSTANT across it and eases (smoothstep) to 1.0 over ramp_frames()
    outside (>= ramp frames, longer for deep shrinks so no step exceeds OVERLAP_RAMP_MAX_STEP). frames_of: {name: [all frames of that head]}. Returns {name: {frame: k}} for heads
    that shrink anywhere (k=1.0 elsewhere in their range)."""
    mg = OVERLAP_MERGE_FRAMES if merge is None else merge
    rp0 = OVERLAP_RAMP_FRAMES if ramp is None else ramp

    def smooth(t):
        return t * t * (3 - 2 * t)

    out = {}
    for h, nk in need.items():
        fs = sorted(f for f, k in nk.items() if k < 0.999)
        if not fs:
            continue
        eps = []
        for f in fs:
            if eps and f - eps[-1][1] <= mg:
                eps[-1][1] = f
            else:
                eps.append([f, f])
        allf = sorted(frames_of.get(h) or nk)
        kf = {f: 1.0 for f in allf}
        for a, b in eps:
            kc = min(nk[f] for f in range(a, b + 1) if f in nk)
            rp = ramp_frames(kc, rp0)
            for f in allf:
                if a <= f <= b:
                    t = 1.0
                elif a - rp <= f < a:
                    t = smooth((f - (a - rp)) / rp)
                elif b < f <= b + rp:
                    t = smooth(((b + rp) - f) / rp)
                else:
                    continue
                kf[f] = min(kf[f], 1.0 - (1.0 - kc) * t)
        out[h] = kf
    return out


def size_jumps(shrunk, unshrunk, thr=None, min_px=1.0):
    """QA (pure): frame-to-frame jumps in a head's on-screen length that the unshrunk arrow does
    not have. shrunk/unshrunk: {name: {frame: dict(apex=(x,y), base=(x,y), visible=bool)}}.
    A step f-1 -> f counts when both frames are visible in both versions and
    |(Ls(f)/Ls(f-1)) / (Lu(f)/Lu(f-1)) - 1| > thr. Returns [(name, frame, step)] worst first."""
    t = SIZE_STEP_MAX if thr is None else thr
    out = []
    for h, rows in shrunk.items():
        ur = unshrunk.get(h)
        if not ur:
            continue
        for f in sorted(rows):
            p = f - 1
            if p not in rows or f not in ur or p not in ur:
                continue
            a, b, c, d = rows[p], rows[f], ur[p], ur[f]
            if not (a['visible'] and b['visible'] and c['visible'] and d['visible']):
                continue
            Ls0, Ls1 = math.dist(a['apex'], a['base']), math.dist(b['apex'], b['base'])
            Lu0, Lu1 = math.dist(c['apex'], c['base']), math.dist(d['apex'], d['base'])
            if min(Ls0, Ls1, Lu0, Lu1) < min_px:
                continue
            step = abs((Ls1 / Ls0) / (Lu1 / Lu0) - 1.0)
            if step > t:
                out.append((h, f, round(step, 4)))
    out.sort(key=lambda x: -x[2])
    return out


# --------------------------------------------------------------------------- tray overlap (Units 3/4)
# Review Dec 23 (proof a): on the Unit 3 map the houseboat and speedboat heads merge on a phone,
# kayak and canoe nearly touch. Tray cones are static meshes seen by a (mostly) top-down camera,
# so the test uses each head's TRUE screen triangle (tip + two base corners), not the round
# footprint used for Units 5/6 - side-by-side parallel heads would otherwise be shrunk for an
# overlap that is not there. Rule, same principle as Units 5/6: the tip never moves; where two
# heads overlap, the smaller gives way about its own tip until they at most touch; never below
# the 11 px floor. If the two heads are equal (within 10%), or the smaller one alone cannot
# clear at its floor, both give way by the same factor (still >= floor) - shrinking only one to a stub would
# make one boat's arrow look less important than its neighbour's. If they still overlap with
# both at the floor, nothing more is faked: the pair is reported 'unresolved' and needs a layout
# nudge in that scene.
TRAY_EQUAL_FRAC = 0.10      # heads within 10% of each other are 'equal': both give way alike, so a
                            # pair of boats compared in the narration never looks unequal
TRAY_TOUCH_PAD_PX = 3.3     # heads 'touch' = 1 phone pixel of tray between them (1280/390 px):
                            # 1 px at 720p vanishes on a phone and the heads still read as one blob


def head_triangle_px(apex, base, w, k=1.0):
    """Screen triangle (tip, base corner, base corner) of a head scaled by k about its tip."""
    ax, ay = apex
    bx, by = ax + (base[0] - ax) * k, ay + (base[1] - ay) * k
    dx, dy = bx - ax, by - ay
    L = math.hypot(dx, dy) or 1e-9
    nx, ny = -dy / L, dx / L
    h = w * k / 2.0
    return [(ax, ay), (bx + nx * h, by + ny * h), (bx - nx * h, by - ny * h)]


def poly_gap(P, Q):
    """Separating-axis gap between two convex polygons in px (>0 apart, <0 overlapping)."""
    best = -1e18
    for poly in (P, Q):
        n = len(poly)
        for i in range(n):
            x1, y1 = poly[i]; x2, y2 = poly[(i + 1) % n]
            ex, ey = x2 - x1, y2 - y1
            L = math.hypot(ex, ey)
            if L < 1e-9:
                continue
            ax, ay = -ey / L, ex / L
            pa = [x * ax + y * ay for x, y in P]
            qa = [x * ax + y * ay for x, y in Q]
            g = max(min(qa) - max(pa), min(pa) - max(qa))
            best = max(best, g)
    return best


def overlap_factors_tri(heads, min_base_px=MIN_HEAD_PX[1], pad_px=TRAY_TOUCH_PAD_PX):
    """heads: list of dict(apex, base, w) in screen px. Returns (factors<=1, unresolved pairs)."""
    fac = [1.0] * len(heads)
    unresolved = set()

    def T(i, k):
        h = heads[i]
        return head_triangle_px(h['apex'], h['base'], h['w'], k)

    def floor(i):
        return min(1.0, min_base_px / max(1e-6, heads[i]['w']))

    def bisect(gapf, lo, hi):
        if gapf(lo) < 0:
            return lo, False
        for _ in range(30):
            m = 0.5 * (lo + hi)
            if gapf(m) >= 0:
                lo = m
            else:
                hi = m
        return lo, True

    for _ in range(4):
        moved = False
        for i in range(len(heads)):
            for j in range(i + 1, len(heads)):
                if poly_gap(T(i, fac[i]), T(j, fac[j])) >= pad_px:
                    continue
                wi, wj = heads[i]['w'] * fac[i], heads[j]['w'] * fac[j]
                k = i if wi <= wj else j
                o = j if k == i else i
                lo = floor(k)
                equal = abs(wi - wj) <= TRAY_EQUAL_FRAC * max(wi, wj)
                if lo < fac[k] and not equal:
                    s, okk = bisect(lambda s: poly_gap(T(k, s), T(o, fac[o])) - pad_px, lo, fac[k])
                    if okk:
                        fac[k] = s; moved = True
                        continue
                # equal heads, or the smaller alone cannot clear: both give way together (>= floor)
                ki, kj = fac[i], fac[j]
                lo2 = max(floor(i) / ki, floor(j) / kj)
                if lo2 >= 1.0:
                    unresolved.add((i, j)); continue
                s, okk = bisect(lambda s: poly_gap(T(i, ki * s), T(j, kj * s)) - pad_px, lo2, 1.0)
                fac[i], fac[j] = ki * s, kj * s
                moved = True
                if not okk:
                    unresolved.add((i, j))
        if not moved:
            break
    return fac, sorted(unresolved)


def tray_head_screen(obj, track, f):
    """Screen dict(apex, base, w) of a tray cone (apex on mesh +Z) at frame f, or None when it
    is hidden (zero world scale) or off frame."""
    from mathutils import Vector
    m = obj.matrix_world
    if min(c.length for c in m.to_3x3().col) < 1e-4:
        return None
    zs = [v.co.z for v in obj.data.vertices]
    r = max((v.co.x ** 2 + v.co.y ** 2) ** 0.5 for v in obj.data.vertices)
    apex, base = m @ Vector((0, 0, max(zs))), m @ Vector((0, 0, min(zs)))
    if track.depth(f, apex) <= 0 or track.depth(f, base) <= 0:   # behind the camera
        return None
    a, b = track.project(f, apex), track.project(f, base)
    if abs(a[0]) > 700 or abs(a[1]) > 420:
        return None
    w = track.px(f, base, 2 * r * m.to_3x3().col[0].length)
    return dict(apex=a, base=b, w=w)


def shrink_head_about_tip(obj, k):
    """Scale a tray cone mesh about its apex (mesh +Z) by k. Same object, keys, material."""
    from mathutils import Vector
    if k >= 0.999:
        return False
    me = obj.data
    if me.users > 1:
        obj.data = me = me.copy()
    zmax = max(v.co.z for v in me.vertices)
    apex = Vector((0, 0, zmax))
    for v in me.vertices:
        v.co = apex + (v.co - apex) * k
    me.update()
    obj['arrow_overlap_k'] = round(float(k), 4)
    return True


def separate_tray_heads(heads, scene=None, frames=None, step=6, min_base_px=MIN_HEAD_PX[1]):
    """Units 3/4, after upgrade_rodcone_head: sample frames (every `step`), find the worst-case
    factor per head over all frames where it overlaps a visible neighbour on screen, and shrink
    the cone mesh once about its tip (tray heads are static; one factor keeps them stable in
    motion). Returns dict(factors={name: k}, unresolved=[(a, b, frame)])."""
    bpy = _bpy()
    scene = scene or bpy.context.scene
    fs = list(frames or range(scene.frame_start, scene.frame_end + 1, step))
    track = CameraTrack(scene, fs)
    worst = {h.name: 1.0 for h in heads}
    unres = []
    keep = scene.frame_current
    for f in fs:
        scene.frame_set(f)
        vis, data = [], []
        for h in heads:
            d = tray_head_screen(h, track, f)
            if d is not None:
                vis.append(h); data.append(d)
        if len(vis) < 2:
            continue
        fac, un = overlap_factors_tri(data, min_base_px)
        for h, k in zip(vis, fac):
            worst[h.name] = min(worst[h.name], k)
        for i, j in un:
            unres.append((vis[i].name, vis[j].name, f))
    scene.frame_set(keep)
    out = {}
    for h in heads:
        if shrink_head_about_tip(h, worst[h.name]):
            out[h.name] = round(worst[h.name], 3)
    return dict(factors=out, unresolved=unres)


# --------------------------------------------------------------------------- QA
def measure_arrow(head_pts_world, shaft_pts_world, project):
    """Screen numbers for QA: given world points sampled on the head and shaft and a
    project(p)->(x,y) function, return head length/width px and shaft width px."""
    from mathutils import Vector

    def extents(pts):
        P = [Vector(project(p)) for p in pts]
        c = sum(P, Vector((0, 0))) / len(P)
        best = max(((a - b).length, a, b) for a in P for b in P)
        ax = (best[1] - best[2]).normalized() if best[0] > 0 else Vector((1, 0))
        perp = Vector((-ax.y, ax.x))
        along = [(p - c).dot(ax) for p in P]
        across = [(p - c).dot(perp) for p in P]
        return max(along) - min(along), max(across) - min(across)
    hl, hw = extents(head_pts_world)
    sl, sw = extents(shaft_pts_world)
    return dict(head_len_px=hl, head_w_px=hw, shaft_len_px=sl, shaft_w_px=sw)
