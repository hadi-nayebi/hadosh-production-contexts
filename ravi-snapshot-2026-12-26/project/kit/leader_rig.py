"""Staged kit addition (U3-KIT-STAGING, Dec 25 2026) -- FIX-PATTERNS P3 + P4.

A leader/tether is RIGGED, not keyed: two empties own its ends and the line
follows them every frame, so moving the word can never leave the line behind
(v6 B035 Copper line ended at a hard-coded world point, 0.24-0.36 u off).

Method source: Blender Manual, Stretch To constraint (constraints/tracking/
stretch_to.html -- owner's Y axis points at the target and scales to the
distance; Volume NONE keeps the cross-section; rest length 1.0 on a unit
+Y mesh makes length == distance); Child Of / parenting (relationship);
Object > Visibility > Ray Visibility > Shadow (Cycles visible_shadow) set
off for annotation geometry, kit precedent grid_asset.py:563/677/719,
origin_grid.py:599. Grow-in stays kit labels.animate_leader(mode='fade')
-- never length/scale keys, which would fight the constraint.

Round 2 (U3-KIT-STAGING-2, per REV-U3-KIT-STAGING): the line's WORLD
thickness is constant = its kit radius over its whole life, whatever the
scale or skew of the pin/word it hangs from. Round 1 parented the line to
Tether.A under the boat, so it inherited parent scale on X/Z (Stretch To
NO_VOLUME keeps inherited cross-section scale): a 0.3-scaled boat gave a
0.0015 u line. Right way (Blender Manual, Copy Location constraint: copies
the target's world location only, never rotation or scale; rigging practice
"helper follows position without inheriting scale"): the line has NO parent,
object scale 1, Copy Location (world->world, no offset, X/Y/Z) to Tether.A,
then Stretch To Tether.B. The ends (empties) still parent to their objects so
they follow them. Checks take world-radius evidence: the evaluated
matrix_world 3x3 columns (`basis`) and `mesh_radius`, statically and per
frame; X and Z world radius within 1% of the declared radius, cross-section
not skewed (X.Z) and perpendicular to the line (X.Y, Z.Y), not mirrored.

Round 3 (U3-KIT-STAGING-3, per REV-U3-KIT-STAGING-2 N2): BOTH ends are
judged. Static evidence carries each empty's parent and local offset
(tether_a/tether_b = {parent, local}) plus the spec ends (from/to = {obj,
local}); Tether.A must hang from the pin object and Tether.B from the word
object at their declared locals (1e-6). Per frame, the line start (evaluated
world origin of the line) must sit within 1e-4 of the pin point (pin object's
world matrix @ from.local) exactly as the end is judged against the word.
Missing evidence fails by name.

Plain Python; build_leader runs against real bpy or a recording fake.
Merge into kit/labels.py after the Unit 2 render frees kit/.
"""
import math
import re

LEADER_RADIUS = 0.005          # = kit/labels.py LEADER_RADIUS
SEGMENTS = 16                  # = kit leader_line cylinder
TOL_ATTACH = 1e-4              # FIX-PATTERNS P3 proof
TOL_RADIUS_REL = 0.01          # world radius within 1% of declared (well under 1 px at 1280x720)
TOL_SKEW_COS = 1e-3            # |cos| between cross-section axes / line axis
ALLOWED_KEYS = frozenset({'["sz_fade"]', 'hide_render'})   # fade + presence only
FORBIDDEN_KEYS = re.compile(r'^(scale|rotation_euler|rotation_quaternion|rotation_axis_angle|'
                            r'location|delta_scale|delta_location|delta_rotation_euler)$')
# Annotation class (P4), anchored grammar on v6/GEN names; the kit marker
# kit_annotation == 'leader' is identity too, never removes grammar identity.
ANNOTATION_NAME = re.compile(r'^(Leader( thread)?( \| .+)?|Tether\.[AB]( \| .+)?|'
                             r'B\d{3} \| Copper line|Tether( \| .+)?)$')


def _finite(v):
    """Finite real (not bool) or None -- guarded: huge ints never reach float()."""
    if isinstance(v, bool) or not isinstance(v, (int, float)):
        return None
    if isinstance(v, int) and abs(v) > 10 ** 6:
        return None
    f = float(v)
    return f if math.isfinite(f) else None


def unit_cylinder_y(radius=LEADER_RADIUS, n=SEGMENTS):
    """Unit-length cylinder along +Y, radius baked into the mesh (object scale
    stays 1 so Stretch To owns length and nothing else scales)."""
    v = [(radius * math.cos(2 * math.pi * i / n), y, radius * math.sin(2 * math.pi * i / n))
         for y in (0.0, 1.0) for i in range(n)]
    f = [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)] + \
        [tuple(range(n - 1, -1, -1)), tuple(range(n, 2 * n))]
    return v, f


def _vec3(v, name):
    if not isinstance(v, (list, tuple)) or len(v) != 3:
        raise ValueError('%s: need 3 numbers' % name)
    out = []
    for i, c in enumerate(v):
        if isinstance(c, bool) or not isinstance(c, (int, float)):
            raise ValueError('%s[%d]: not a number' % (name, i))
        if isinstance(c, int) and abs(c) > 10 ** 6:
            raise ValueError('%s[%d]: out of range' % (name, i))
        c = float(c)
        if not math.isfinite(c) or abs(c) > 1e6:
            raise ValueError('%s[%d]: non-finite or out of range' % (name, i))
        out.append(c)
    return tuple(out)


def validate_leader_spec(spec, objects):
    """spec = {id, from: {obj, local:[3]}, to: {obj, local:[3]}, radius?,
    colour?, shadow: false, enter: {frame, frames, mode: 'fade'}, exit?: {frame, frames, mode?: 'fade'}}.
    objects = name -> object that must already exist (pin/word)."""
    if not isinstance(spec, dict):
        raise ValueError('leader spec: not a dict')
    lid = spec.get('id')
    if not isinstance(lid, str) or not lid.strip():
        raise ValueError('leader spec: id missing')
    ends = {}
    for k in ('from', 'to'):
        e = spec.get(k)
        if not isinstance(e, dict):
            raise ValueError('%s: %s end missing (a leader end is an object, never a world literal)' % (lid, k))
        if 'world' in e:
            raise ValueError('%s: %s end is a hard-coded world point -- attach to an object' % (lid, k))
        on = e.get('obj')
        if not isinstance(on, str) or on not in objects:
            raise ValueError('%s: %s object %r not found' % (lid, k, on))
        ends[k] = (on, _vec3(e.get('local'), '%s.%s.local' % (lid, k)))
    if ends['from'][0] == ends['to'][0]:
        raise ValueError('%s: both ends on the same object (zero-length rig)' % lid)
    if spec.get('shadow', False) is not False:
        raise ValueError('%s: shadow must be false (annotation geometry, P4)' % lid)
    r = spec.get('radius', LEADER_RADIUS)
    if _finite(r) is None or not 0 < _finite(r) < 0.1:
        raise ValueError('%s: radius must be a finite number in (0, 0.1)' % lid)
    ent = spec.get('enter')
    if not isinstance(ent, dict):
        raise ValueError('%s: enter missing' % lid)
    if ent.get('mode') != 'fade':
        raise ValueError('%s: enter.mode must be "fade" (length keys fight Stretch To), got %r'
                         % (lid, ent.get('mode')))
    for k in ('frame', 'frames'):
        v = ent.get(k)
        if isinstance(v, bool) or not isinstance(v, int) or not 0 <= v <= 100000:
            raise ValueError('%s: enter.%s must be an int frame' % (lid, k))
    if ent['frames'] < 1:
        raise ValueError('%s: enter.frames must be >= 1' % lid)
    leader_exit(spec, lid, ent)          # optional exit; refuses bad values by name (U4-KIT-LEADER-EXIT)
    return lid, ends, float(r), ent


def leader_exit(spec, lid, ent):
    """Optional `exit: {frame, frames, mode?: 'fade'}` (U4-KIT-LEADER-EXIT, Dec 26 2026; Hadi's story rule: a leader
    leaves with its label). Absent -> None (behaviour identical to before the option existed). The line is
    stretched by Stretch To, so its length/scale cannot carry keys (P3): the exit is a fade on sz_fade over the
    label's shrink frames, keyed by the caller through fades.key_fade(line, frame, frame + frames, 'exit').
    Refused by name: non-dict, unknown key, mode other than 'fade', frame/frames not an int (bool, float, str
    refused), frames <= 0, an exit that starts before the enter fade has ended (key_fade refuses overlapping
    events on one control; frame must be > enter.frame + enter.frames)."""
    if 'exit' not in spec or spec.get('exit') is None:
        return None
    ex = spec['exit']
    if not isinstance(ex, dict):
        raise ValueError('%s: exit must be {frame, frames, mode: "fade"}, got %r' % (lid, ex))
    unk = sorted(str(k) for k in ex if k not in ('frame', 'frames', 'mode'))
    if unk:
        raise ValueError('%s: exit key(s) %s not consumed (exit takes frame, frames, mode)' % (lid, unk))
    if ex.get('mode', 'fade') != 'fade':
        raise ValueError('%s: exit.mode must be "fade" (length/scale keys fight Stretch To), got %r'
                         % (lid, ex.get('mode')))
    for k in ('frame', 'frames'):
        v = ex.get(k)
        if isinstance(v, bool) or not isinstance(v, int) or not 0 <= v <= 100000:
            raise ValueError('%s: exit.%s must be an int frame, got %r' % (lid, k, v))
    if ex['frames'] < 1:
        raise ValueError('%s: exit.frames must be >= 1, got %r' % (lid, ex['frames']))
    if ex['frame'] <= ent['frame'] + ent['frames']:
        raise ValueError('%s: exit.frame %d must be after the enter fade ends (enter %d+%d = %d); one control cannot '
                         'carry overlapping fades' % (lid, ex['frame'], ent['frame'], ent['frames'],
                                                       ent['frame'] + ent['frames']))
    return {'frame': ex['frame'], 'frames': ex['frames'], 'mode': 'fade'}


def leader_object_names(lid):
    """Every object build_leader creates for leader `lid` (single source: build_leader names its objects from this,
    kit/chunk_scope.py reads it to know what a chunk that skips the leader does not build)."""
    return {'line': lid, 'A': 'Tether.A | %s' % lid, 'B': 'Tether.B | %s' % lid}


def build_leader(bpy, spec, objects, collection):
    """Build the rig. Returns (line, empty_a, empty_b, fade_request); the caller
    passes fade_request to kit labels.animate_leader(line, frame, frames, 'fade').
    Writes NO keys on the line."""
    lid, ends, radius, ent = validate_leader_spec(spec, objects)
    empties = []
    names = leader_object_names(lid)
    for tag, (on, local) in (('A', ends['from']), ('B', ends['to'])):
        e = bpy.data.objects.new(names[tag], None)
        e.empty_display_type = 'PLAIN_AXES'
        e.empty_display_size = 0.02
        e.parent = objects[on]
        e.location = local
        e['kit_annotation'] = 'leader_end'
        collection.objects.link(e)
        empties.append(e)
    a, b = empties
    v, f = unit_cylinder_y(radius)
    me = bpy.data.meshes.new(lid)
    me.from_pydata(v, [], f)
    line = bpy.data.objects.new(names['line'], me)
    line.parent = None                  # never inherit the pin/word scale
    line.location = (0.0, 0.0, 0.0)
    line.scale = (1.0, 1.0, 1.0)
    cl = line.constraints.new('COPY_LOCATION')   # world location of Tether.A only
    cl.target = a
    cl.use_x = cl.use_y = cl.use_z = True
    cl.use_offset = False
    cl.target_space = 'WORLD'
    cl.owner_space = 'WORLD'
    c = line.constraints.new('STRETCH_TO')
    c.target = b
    c.volume = 'NO_VOLUME'
    c.keep_axis = 'PLANE_X'
    c.rest_length = 1.0
    line.visible_shadow = False
    line['kit_annotation'] = 'leader'
    line['kit_leader_radius'] = radius
    collection.objects.link(line)
    req = {'frame': ent['frame'], 'frames': ent['frames'], 'mode': 'fade'}
    ex = leader_exit(spec, lid, ent)
    if ex is not None:                  # absent exit: request identical to before U4-KIT-LEADER-EXIT
        req['exit'] = ex
    return line, a, b, req


def _cols(basis, where):
    """basis = 3 columns [X, Y, Z] of evaluated matrix_world 3x3 -> tuples."""
    if not isinstance(basis, (list, tuple)) or len(basis) != 3:
        raise ValueError('%s: basis must be 3 world columns [X, Y, Z]' % where)
    return [_vec3(c, '%s basis[%d]' % (where, i)) for i, c in enumerate(basis)]


def _norm(v):
    return math.sqrt(sum(c * c for c in v))


def _cos(a, b):
    na, nb = _norm(a), _norm(b)
    return abs(sum(x * y for x, y in zip(a, b))) / (na * nb)


def world_radius_problems(where, basis, mesh_radius, want):
    """[] when the line's world cross-section is a circle of radius `want`
    (within 1%), unskewed, perpendicular to its axis and not mirrored."""
    try:
        cx, cy, cz = _cols(basis, where)
    except ValueError as e:
        return ['%s (world-radius evidence)' % e]
    mr = _finite(mesh_radius)
    if mr is None or mr <= 0:
        return ['%s: mesh_radius %s not a positive number (world-radius evidence)'
                % (where, _lab(mesh_radius))]
    if any(_norm(c) <= 1e-12 for c in (cx, cy, cz)):
        return ['%s: degenerate world basis (zero-length axis)' % where]
    bad = []
    for ax, col in (('X', cx), ('Z', cz)):
        r = mr * _norm(col)
        if abs(r / want - 1.0) > TOL_RADIUS_REL:
            bad.append('%s: world radius along %s %.4g u vs %.4g (x%.3g)' % (where, ax, r, want, r / want))
    if _cos(cx, cz) > TOL_SKEW_COS:
        bad.append('%s: cross-section skewed (X.Z cos %.3g)' % (where, _cos(cx, cz)))
    for ax, col in (('X', cx), ('Z', cz)):
        if _cos(col, cy) > TOL_SKEW_COS:
            bad.append('%s: cross-section not perpendicular to the line (%s.Y cos %.3g)'
                       % (where, ax, _cos(col, cy)))
    det = (cx[0] * (cy[1] * cz[2] - cy[2] * cz[1]) - cy[0] * (cx[1] * cz[2] - cx[2] * cz[1])
           + cz[0] * (cx[1] * cy[2] - cx[2] * cy[1]))
    if det <= 0:
        bad.append('%s: mirrored world basis (det %.3g)' % (where, det))
    return bad


def _lab(v):
    if isinstance(v, int) and not isinstance(v, bool) and abs(v) > 10 ** 6:
        return 'int(%d bits)' % v.bit_length()
    r = repr(v)
    return r if len(r) <= 40 else r[:37] + '...'


def _declared_radius(rec, n):
    r = rec.get('radius', LEADER_RADIUS)
    f = _finite(r)
    if f is None or not 0 < f < 0.1:
        return None, '%s: declared radius %s must be a finite number in (0, 0.1)' % (n, _lab(r))
    return f, None


TOL_LOCAL = 1e-6


def _ends_problems(rec, n):
    """Both rig ends hang from their declared objects at their declared locals."""
    bad = []
    for tag, ek, sk in (('A', 'tether_a', 'from'), ('B', 'tether_b', 'to')):
        ev, sp = rec.get(ek), rec.get(sk)
        if not isinstance(sp, dict) or not isinstance(sp.get('obj'), str) or not sp.get('obj'):
            bad.append('%s: declared %s end missing (spec {obj, local} required as evidence)' % (n, sk))
            continue
        if not isinstance(ev, dict):
            bad.append('%s: Tether.%s evidence missing ({parent, local} required)' % (n, tag))
            continue
        if 'parent' not in ev:
            bad.append('%s: Tether.%s parent field missing (evidence required)' % (n, tag))
        elif ev.get('parent') != sp['obj']:
            bad.append('%s: Tether.%s parent %s, expected %r (the %s object)'
                       % (n, tag, _lab(ev.get('parent')), sp['obj'], 'pin' if tag == 'A' else 'word'))
        try:
            lv = _vec3(ev.get('local'), '%s Tether.%s local' % (n, tag))
            dv = _vec3(sp.get('local'), '%s declared %s local' % (n, sk))
        except ValueError as e:
            bad.append('%s (end evidence)' % e)
            continue
        dd = math.dist(lv, dv)
        if dd > TOL_LOCAL:
            bad.append('%s: Tether.%s local offset %.4g u from the declared local' % (n, tag, dd))
    return bad


def check_leader_obj(rec):
    """Static judgement of a built/dumped leader. rec = {name, parent (None),
    constraints: [COPY_LOCATION {target, use_offset, use_x/y/z, target_space,
    owner_space}, STRETCH_TO {target, volume, rest_length}] in that order,
    fcurves: [data_path], visible_shadow, mesh_axis, mesh_len, mesh_radius,
    basis: evaluated matrix_world 3x3 columns, radius? (declared, default kit),
    tether_a/tether_b: {parent, local} (the empties), from/to: {obj, local}
    (the spec ends)}. [] = PASS."""
    if not isinstance(rec, dict):
        return ['leader record: not a dict']
    n = rec.get('name') if isinstance(rec.get('name'), str) and rec.get('name') else 'unnamed leader'
    bad = []
    want, err = _declared_radius(rec, n)
    if err:
        bad.append(err)
    cons = rec.get('constraints')
    if not isinstance(cons, list):
        return bad + ['%s: constraints missing' % n]
    types = [c.get('type') if isinstance(c, dict) else None for c in cons]
    if types != ['COPY_LOCATION', 'STRETCH_TO']:
        bad.append('%s: constraint stack %s, expected [COPY_LOCATION, STRETCH_TO]'
                   % (n, [_lab(t) for t in types]))
    for c in cons:
        if not isinstance(c, dict):
            continue
        if c.get('type') == 'COPY_LOCATION':
            if c.get('target') != 'Tether.A | ' + n:
                bad.append('%s: Copy Location target %s, expected its Tether.A empty' % (n, _lab(c.get('target'))))
            if c.get('use_offset') is not False:
                bad.append('%s: Copy Location use_offset %s (must be False)' % (n, _lab(c.get('use_offset'))))
            for ax in ('use_x', 'use_y', 'use_z'):
                if c.get(ax) is not True:
                    bad.append('%s: Copy Location %s %s (all axes required)' % (n, ax, _lab(c.get(ax))))
            for sp in ('target_space', 'owner_space'):
                if c.get(sp) != 'WORLD':
                    bad.append('%s: Copy Location %s %s (WORLD required)' % (n, sp, _lab(c.get(sp))))
        elif c.get('type') == 'STRETCH_TO':
            want_b = 'Tether.B | ' + n
            if c.get('target') != want_b:
                bad.append('%s: Stretch To target %s, expected %r' % (n, _lab(c.get('target')), want_b))
            if c.get('volume') != 'NO_VOLUME':
                bad.append('%s: Stretch To volume %s changes the line radius' % (n, _lab(c.get('volume'))))
            rl = c.get('rest_length')
            if _finite(rl) is None or abs(_finite(rl) - 1.0) > 1e-9:
                bad.append('%s: rest_length %s, expected 1.0 on the unit mesh' % (n, _lab(rl)))
    if 'parent' not in rec:
        bad.append('%s: parent field missing (evidence required; must be None)' % n)
    elif rec.get('parent') is not None:
        bad.append('%s: parent %s -- a leader line never inherits its pin/word scale (Copy Location instead)'
                   % (n, _lab(rec.get('parent'))))
    fc = rec.get('fcurves')
    if not isinstance(fc, list):
        bad.append('%s: fcurves missing' % n)
    else:
        keyed = sorted({p for p in fc if isinstance(p, str) and FORBIDDEN_KEYS.match(p)})
        if keyed:
            bad.append('%s: transform keys %s fight the rig' % (n, keyed))
        if any(not isinstance(p, str) for p in fc):
            bad.append('%s: malformed fcurve entry' % n)
        other = sorted({p for p in fc if isinstance(p, str) and p not in ALLOWED_KEYS
                        and not FORBIDDEN_KEYS.match(p)})
        if other:
            bad.append('%s: unexpected keyed channels %s (leader keys only fade + presence)' % (n, other))
    bad += _ends_problems(rec, n)
    if rec.get('visible_shadow') is not False:
        bad.append('%s: visible_shadow %s (annotation casts a second line)' % (n, _lab(rec.get('visible_shadow'))))
    if rec.get('mesh_axis') != 'Y':
        bad.append('%s: mesh axis %s, Stretch To stretches +Y' % (n, _lab(rec.get('mesh_axis'))))
    ml = rec.get('mesh_len')
    if _finite(ml) is None or abs(_finite(ml) - 1.0) > 1e-6:
        bad.append('%s: mesh length %s, expected unit' % (n, _lab(ml)))
    if want is not None:
        mr = _finite(rec.get('mesh_radius'))
        if mr is None or abs(mr / want - 1.0) > 1e-6:
            bad.append('%s: mesh radius %s, expected the declared %.4g baked in (object scale 1)'
                       % (n, _lab(rec.get('mesh_radius')), want))
        bad += world_radius_problems(n, rec.get('basis'), rec.get('mesh_radius'), want)
    return bad


def check_leader_track(track, life, mesh_radius=LEADER_RADIUS, want=LEADER_RADIUS):
    """Evaluated judgement over the leader's whole life. track = list of
    {f, end:[3], attach:[3], basis:[[3],[3],[3]]} (end = line tip in world
    from the evaluated depsgraph, attach = word attach point in world, basis
    = evaluated matrix_world 3x3 columns). life = (first, last) inclusive.
    Every frame in life present exactly once, start-pin and end-attach
    distance <= 1e-4 (missing start/pin fails by name), and world
    radius = want (1%) unskewed every frame (missing basis fails by name)."""
    mr, wr = _finite(mesh_radius), _finite(want)
    if mr is None or mr <= 0 or wr is None or not 0 < wr < 0.1:
        return ['leader track: mesh_radius/want must be positive finite numbers (got %s, %s)'
                % (_lab(mesh_radius), _lab(want))]
    if not isinstance(life, (list, tuple)) or len(life) != 2 or \
            any(isinstance(x, bool) or not isinstance(x, int) for x in life) or life[0] > life[1]:
        return ['leader track: life must be (first, last) int frames']
    if not isinstance(track, list) or not track:
        return ['leader track: no frames (empty evidence)']
    bad, seen = [], set()
    for row in track:
        if not isinstance(row, dict):
            bad.append('leader track: malformed row'); continue
        f = row.get('f')
        if isinstance(f, bool) or not isinstance(f, int):
            bad.append('leader track: frame %r not an int' % (f,)); continue
        if f in seen:
            bad.append('leader track: frame %d twice' % f)
        seen.add(f)
        try:
            e = _vec3(row.get('end'), 'f%d end' % f)
            a = _vec3(row.get('attach'), 'f%d attach' % f)
        except ValueError as ex:
            bad.append('leader track: %s' % ex); continue
        d = math.dist(e, a)
        if d > TOL_ATTACH:
            bad.append('leader track: f%d end %.4g u off the word' % (f, d))
        try:
            s0 = _vec3(row.get('start'), 'f%d start' % f)
            pn = _vec3(row.get('pin'), 'f%d pin' % f)
        except ValueError as ex:
            bad.append('leader track: %s (start-vs-pin evidence)' % ex)
        else:
            d = math.dist(s0, pn)
            if d > TOL_ATTACH:
                bad.append('leader track: f%d start %.4g u off the pin' % (f, d))
        bad += ['leader track: ' + x for x in world_radius_problems('f%d' % f, row.get('basis'), mr, wr)]
    want = set(range(life[0], life[1] + 1))
    miss, extra = sorted(want - seen), sorted(seen - want)
    if miss:
        bad.append('leader track: %d life frames missing (first f%d)' % (len(miss), miss[0]))
    if extra:
        bad.append('leader track: %d frames outside life (first f%d)' % (len(extra), extra[0]))
    return bad


def is_annotation(name, props=None):
    if isinstance(props, dict) and props.get('kit_annotation') in ('leader', 'leader_end'):
        return True
    return isinstance(name, str) and bool(ANNOTATION_NAME.match(name))


def check_annotation_shadows(objs, expected):
    """P4: objs = [{name, visible_shadow, props?, type?}] (all scene objects);
    expected = annotation mesh names the spec builds (set equality both ways
    against what the grammar/marker finds). Every annotation mesh casts no
    shadow; names unique; empty evidence fails."""
    if not isinstance(objs, list):
        return ['annotation shadows: objects missing']
    if not isinstance(expected, (list, tuple)) or not expected or \
            any(not isinstance(e, str) or not e for e in expected):
        return ['annotation shadows: expected annotation set missing or malformed']
    bad, found, names, ann = [], 0, set(), set()
    for o in objs:
        if not isinstance(o, dict):
            bad.append('annotation shadows: malformed object'); continue
        nm = o.get('name')
        if not isinstance(nm, str) or not nm:
            bad.append('annotation shadows: object without a name'); continue
        if nm in names:
            bad.append('annotation shadows: duplicate object %r' % nm)
        names.add(nm)
        if not is_annotation(nm, o.get('props')):
            continue
        if o.get('type', 'MESH') == 'EMPTY':
            continue
        found += 1
        ann.add(nm)
        if o.get('visible_shadow') is not False:
            bad.append('%s: visible_shadow %r on annotation' % (o.get('name'), o.get('visible_shadow')))
    if not found:
        bad.append('annotation shadows: no annotation meshes found (empty evidence)')
    miss, extra = sorted(set(expected) - ann), sorted(ann - set(expected))
    if miss:
        bad.append('annotation shadows: expected annotations not found as annotations %s' % miss)
    if extra:
        bad.append('annotation shadows: undeclared annotations %s' % extra)
    return bad
