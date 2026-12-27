"""kit/arrow_layer.py -- builder layer for map arrows, history rods, the hub grid and leaders (KIT-BUILD-ARROWS-GRID,
Dec 25 2026; gap G1, Hadi's screenshots #5 #6 #7).

Why: kit/build_unit.py read no arrows/leaders/grid spec, so a GEN built from the Unit 3 spec would have carried the v6
arrows (oversized sunk heads, grid 0.058 u below the arrow tails) unchanged. The specs were consumed only by checks.

One source: every number the builder places comes from the SAME functions the gate judges with --
  arrow_pair.spec_problems  (spec entry filled, BOUND keys present: shaft_d, length, overlap)
  arrow_seat.plan_arrow      (head built once from the kit standard x declared static overlap; axis z by the seat rule)
  grid_asset.Occurrence      (one linked kit master grid, origin == Hub, translation only, world axes, constant scale)
  leader_rig.build_leader    (Stretch To rig, no parent scale, shadow off, kit fade)
so a built arrow cannot disagree with the check that judges it.

Hub rule (G1; Ravi 20:22 after the hub review): ONE hub point = sets.json grid.instance.origin, which must equal the
reviewed <unit>-build/spec-hub-fill.json hub.point read at build time (never hard-coded). Every map arrow's tail sits at
the hub and EVERY arrow -- boat arrows and the EARLIER/RECENT history axis on the grid's Y line -- has planned axis z ==
hub z (+/- arrow_seat.TOL_SEAT); a per-arrow height is refused by name, not loosened. arrows.json
map_arrows.defaults.seat.hub_z, when declared, must equal the grid origin z. History rods keep their own start/end XY
from the spec (they start 0.083 u off the hub along +/-Y); z is never a literal.

Direction: a map arrow points along its boat's story angle (boats_map.json boats[] {boat, angle_deg, length};
degrees counter-clockwise from world +X on the tray plane). Its length is the arrow spec length; a boats_map length
that differs is refused (one length, never two).

World-space rule (Hadi Dec 24 15:18): arrows are real 3D objects -- round shaft + cone head (Hadi Dec 23 arrow
standard), placed and sized in world units; nothing reads the camera. The grid's screen-width modifier is the kit
asset's own (same as Unit 1/2); placing it needs the camera object, so the grid layer runs after the camera layer.

Plain Python except the build_* / verify_* functions, which take bpy as an argument (tests drive them with a fake).
"""
import json
import math
import os
import sys

_KIT = os.path.dirname(os.path.abspath(__file__))
if _KIT not in sys.path:
    sys.path.insert(0, _KIT)
import arrow_seat as _S   # noqa: E402
import arrow_pair as _P   # noqa: E402

TODO = 'TODO'             # any string containing it (TODO_DUMP:...) is an unfilled spec value
SEGMENTS = 16             # round shaft/cone sides (kit leader cylinder count)
TOL_GEOM = 1e-6           # built mesh vs plan (world units); float32 storage error is ~1e-8 at these sizes
GRID_ENV = 'workshop'     # the tray sits in the workshop: Z spindle variant (kit grid look, identical film-wide)
HUB_NAME = 'Hub | tray'
COLL_NAME = 'U3 | arrows'


class LayerError(ValueError):
    """A spec problem the layer refuses by name (never a silent default)."""


def _todo(x, path):
    if isinstance(x, str):
        return [path] if TODO in x else []
    if isinstance(x, dict):
        return [p for k, v in x.items() for p in _todo(v, '%s.%s' % (path, k))]
    if isinstance(x, (list, tuple)):
        return [p for i, v in enumerate(x) for p in _todo(v, '%s[%d]' % (path, i))]
    return []


def _refuse_todo(x, path):
    t = _todo(x, path)
    if t:
        raise LayerError('%s not filled (%s still TODO; U3-SPEC-FILL owns it)' % (path, ', '.join(t[:6])))


def _vec(v, n, name):
    if not isinstance(v, (list, tuple)) or len(v) != n:
        raise LayerError('%s: expected %d numbers, got %r' % (name, n, v))
    try:
        return tuple(_S._num(c, name) for c in v)
    except ValueError as e:
        raise LayerError(str(e))


def _load(d, n):
    p = os.path.join(d, n + '.json')
    return json.load(open(p)) if os.path.exists(p) else None


# ------------------------------------------------------------------ pure plan
def arrow_names(aid, kind):
    """Object names of one arrow rig (v6 rig grammar, so anim.json draw-on keys bind by name). Boat arrows keep the v6
    names Vector/Length/Shaft/Head | <boat> (the G9 shaft regex '^Shaft \\| ' finds boat arrows only); the cone is
    'Arrowhead | <boat>' (v6 'Arrowhead.0NN' is not reused: a v6 head can never be mistaken for a built one).
    History rods: 'History vector/length/head | <id>', shaft 'Rod | <id>'."""
    if kind == 'map':
        return {'root': 'Vector | %s' % aid, 'length': 'Length | %s' % aid, 'shaft': 'Shaft | %s' % aid,
                'headpivot': 'Head | %s' % aid, 'head': 'Arrowhead | %s' % aid}
    return {'root': 'History vector | %s' % aid, 'length': 'History length | %s' % aid, 'shaft': 'Rod | %s' % aid,
            'headpivot': 'History head | %s' % aid, 'head': 'Arrowhead | %s' % aid}


def _plan_entry(e, where):
    if not isinstance(e, dict):
        raise LayerError('%s: arrow entry is not a dict' % where)
    _refuse_todo(e, where)
    bad = _P.spec_problems(e)
    if bad:
        raise LayerError('%s: %s' % (where, '; '.join(bad)))
    return _S.plan_arrow(e)


def plan_arrows(arrows, boats_map, grid_origin):
    """-> list of arrow plans {id, kind, names, tail, dir, length, shaft_d, head_len, head_base_d, axis_z, overlap}."""
    _refuse_todo(arrows.get('map_arrows'), 'arrows.map_arrows')
    _refuse_todo(arrows.get('history_axis'), 'arrows.history_axis')
    _refuse_todo(arrows.get('history_axis_placement'), 'arrows.history_axis_placement')
    out, seen = [], set()
    hub = grid_origin
    ma = arrows['map_arrows']
    items = ma.get('items')
    if not isinstance(items, list) or not items:
        raise LayerError('arrows.map_arrows.items: must be a non-empty list of arrow entries')
    hz = ((ma.get('defaults') or {}).get('seat') or {}).get('hub_z')
    if hz is not None and abs(_S._num(hz, 'map_arrows.defaults.seat.hub_z') - hub[2]) > _S.TOL_SEAT:
        raise LayerError('map_arrows.defaults.seat.hub_z %.6g != grid origin z %.6g (grid not at the hub: one hub, '
                         'grid master instance at exactly the same point)' % (hz, hub[2]))
    if boats_map is None:
        raise LayerError('boats_map.json missing (map arrow directions come from the story angles)')
    _refuse_todo(boats_map.get('boats'), 'boats_map.boats')
    boats = {}
    for b in boats_map['boats']:
        if not isinstance(b, dict) or not isinstance(b.get('boat'), str):
            raise LayerError('boats_map.boats: entry without boat name: %r' % (b,))
        if b['boat'] in boats:
            raise LayerError('boats_map.boats: duplicate boat %r' % b['boat'])
        boats[b['boat']] = b
    for i, e in enumerate(items):
        p = _plan_entry(e, 'map_arrows.items[%d]' % i)
        aid = p['id']
        if aid in seen:
            raise LayerError('%s: duplicate arrow id' % aid)
        seen.add(aid)
        if abs(p['axis_z'] - hub[2]) > _S.TOL_SEAT:
            raise LayerError('%s: planned axis z %.6g != hub z %.6g (per-arrow hub height refused: every arrow whose '
                             'tail sits at the hub shares one height; fix surface_z/clearance in the spec)'
                             % (aid, p['axis_z'], hub[2]))
        b = boats.get(aid)
        if b is None:
            raise LayerError('%s: no boats_map entry (direction comes from the story angle)' % aid)
        ang = _S._num(b.get('angle_deg'), '%s angle_deg' % aid)
        if 'length' in b and abs(_S._num(b['length'], '%s boats_map length' % aid) - float(e['length'])) > TOL_GEOM:
            raise LayerError('%s: boats_map length %.6g != arrow length %.6g (one length, never two)'
                             % (aid, b['length'], e['length']))
        a = math.radians(ang)
        out.append(dict(p, spec=dict(e), kind='map', names=arrow_names(aid, 'map'), tail=(hub[0], hub[1], hub[2]),
                        dir=(math.cos(a), math.sin(a), 0.0), length=float(e['length']), shaft_d=float(e['shaft_d']),
                        overlap=e['overlap'], surface_z=float(e['surface_z']), clearance=float(e.get('clearance', 0.0))))
    extra = sorted(set(boats) - seen)
    if extra:
        raise LayerError('boats_map has boats with no map arrow: %s' % extra)
    pl = arrows.get('history_axis_placement') or {}
    for i, e in enumerate(arrows.get('history_axis') or []):
        p = _plan_entry(e, 'history_axis[%d]' % i)
        aid = p['id']
        if aid in seen:
            raise LayerError('%s: duplicate arrow id' % aid)
        seen.add(aid)
        if abs(p['axis_z'] - hub[2]) > _S.TOL_SEAT:
            raise LayerError('%s: planned axis z %.6g != hub z %.6g (the history axis lies on the grid Y line and rides '
                             'the SAME hub height as the boat arrows and the grid; fix shaft_d/surface_z/clearance in '
                             'the spec)' % (aid, p['axis_z'], hub[2]))
        se = pl.get(aid)
        if not isinstance(se, dict):
            raise LayerError('%s: history_axis_placement entry missing' % aid)
        s, t = se.get('start'), se.get('end')
        for nm, v in (('start', s), ('end', t)):
            if isinstance(v, (list, tuple)) and len(v) == 3 and abs(_S._num(v[2], aid + ' ' + nm) - p['axis_z']) > _S.TOL_SEAT:
                raise LayerError('%s: placement %s z %.6g is a literal that differs from the seat rule z %.6g '
                                 '(z comes from plan_arrow, never the spec)' % (aid, nm, v[2], p['axis_z']))
        s = _vec(list(s)[:2] if isinstance(s, (list, tuple)) else s, 2, aid + ' start')
        t = _vec(list(t)[:2] if isinstance(t, (list, tuple)) else t, 2, aid + ' end')
        L = math.hypot(t[0] - s[0], t[1] - s[1])
        if abs(L - float(e['length'])) > 1e-4:
            raise LayerError('%s: |end - start| %.6g != spec length %.6g' % (aid, L, e['length']))
        out.append(dict(p, spec=dict(e), kind='history', names=arrow_names(aid, 'history'), tail=(s[0], s[1], p['axis_z']),
                        dir=((t[0] - s[0]) / L, (t[1] - s[1]) / L, 0.0), length=float(e['length']),
                        shaft_d=float(e['shaft_d']), overlap=e['overlap'], surface_z=float(e['surface_z']),
                        clearance=float(e.get('clearance', 0.0))))
    return out


def plan_grid(sets):
    g = (sets or {}).get('grid')
    if g is None:
        return None
    _refuse_todo(g.get('instance'), 'sets.grid.instance')
    ins = g['instance']
    name = ins.get('name')
    if not isinstance(name, str) or not name.strip():
        raise LayerError('sets.grid.instance.name missing')
    origin = _vec(ins.get('origin'), 3, 'sets.grid.instance.origin')
    if isinstance(ins.get('size'), (list, tuple)):
        raise LayerError('sets.grid.instance.size %r: the kit master grid has ONE scale (unit grid x size, world axes, '
                         'square; grid_asset.Occurrence size = L) -- a v6 [width, height] rectangle is not the kit grid'
                         % (ins.get('size'),))
    size = _S._num(ins.get('size'), 'sets.grid.instance.size', positive=True)
    ap, lv = ins.get('appear'), ins.get('leave')
    for k, v in (('appear', ap), ('leave', lv)):
        if isinstance(v, bool) or not isinstance(v, int):
            raise LayerError('sets.grid.instance.%s must be an int frame, got %r' % (k, v))
    pulses = ins.get('pulses', [])
    if not isinstance(pulses, list) or any(isinstance(w, bool) or not isinstance(w, int) for w in pulses):
        raise LayerError('sets.grid.instance.pulses must be a list of int word frames (grid_asset.Occurrence pulses: '
                         'the ring peaks after each word), got %r' % (pulses[:3] if isinstance(pulses, list) else pulses,))
    for k in ins:
        if k not in ('name', 'origin', 'size', 'appear', 'leave', 'pulses', 'reason', 'level'):
            raise LayerError('sets.grid.instance: unknown key %r' % k)
    return dict(name=name, origin=origin, size=size, appear=ap, leave=lv, pulses=list(pulses),
                level=float(ins.get('level', 1.0)), reason=str(ins.get('reason', 'U3 hub grid (G1)')))


def plan_leaders(leaders):
    if leaders is None:
        return []
    _refuse_todo(leaders.get('items'), 'leaders.items')
    _refuse_todo(leaders.get('more_items', []), 'leaders.more_items')
    items = leaders.get('items')
    if not isinstance(items, list):
        raise LayerError('leaders.items must be a list')
    ids = [it.get('id') for it in items if isinstance(it, dict)]
    if len(ids) != len(set(ids)) or len(ids) != len(items):
        raise LayerError('leaders.items: missing or duplicate ids %r' % ids)
    return items


HUB_FILL = 'spec-hub-fill.json'    # the reviewed hub measurement (U3-HUB-HEIGHT[-2]) next to the spec dir


def hub_fill_problems(d, origin):
    """The hub is read at build time from the unit's reviewed hub fill (<unit>-build/spec-hub-fill.json hub.point),
    never hard-coded: when the fill exists, the grid origin the spec carries must equal it (two copies that disagree
    are refused by name). A unit with no hub fill (Unit 1/2 have no arrows layer) is not affected."""
    p = os.path.join(os.path.dirname(os.path.abspath(d)), HUB_FILL)
    if not os.path.exists(p):
        return
    try:
        hub = json.load(open(p))['hub']['point']
    except (KeyError, TypeError, ValueError) as e:
        raise LayerError('%s: hub.point unreadable (%s)' % (p, e))
    hub = _vec(hub, 3, HUB_FILL + ' hub.point')
    if math.dist(hub, origin) > 1e-6:
        raise LayerError('sets.grid.instance.origin %s != %s hub.point %s (grid not at the reviewed hub)'
                         % (list(origin), HUB_FILL, list(hub)))


def plan_layer(d):
    try:
        return _plan_layer(d)
    except LayerError:
        raise
    except (ValueError, KeyError, TypeError) as e:     # a malformed value from a kit validator: named, never a crash
        raise LayerError('%s: %s' % (type(e).__name__, e))


def _plan_layer(d):
    """Unit spec dir -> layer plan, or None when the unit declares no arrows layer (Unit 1/2: no-op).
    Refuses by name: unfilled TODO, missing grid when arrows exist, grid not at hub, per-arrow hub height."""
    arrows = _load(d, 'arrows')
    if arrows is None:
        if _load(d, 'leaders') is not None:
            raise LayerError('leaders.json without arrows.json: the layer is declared by arrows.json')
        return None
    grid = plan_grid(_load(d, 'sets'))
    if grid is None:
        raise LayerError('arrows.json declares map arrows but sets.json has no grid (the hub is the grid origin)')
    hub_fill_problems(d, grid['origin'])
    return dict(hub=grid['origin'], grid=grid, arrows=plan_arrows(arrows, _load(d, 'boats_map'), grid['origin']),
                leaders=plan_leaders(_load(d, 'leaders')))


# ------------------------------------------------------------------ rig + mesh data (pure; verify compares against it)
# Rig grammar = the v6 Unit 3 arrow rig (dump-v6: Vector | <boat> -> Length | <boat> -> Shaft, Vector -> Head -> Arrowhead),
# so the draw-on timing keys anim.json carries (Vector scale pop, Length scale x, Head location x + scale) bind by name;
# the geometry under it is rebuilt from the plan (round shaft, standard cone, seated at the hub).
#   Vector | id   root empty: location = tail (hub), rotation about world Z only = story angle, scale 1 at rest
#   Length | id   child empty: scale x = shaft length (length - head_len) at rest; y, z stay 1 (radius never scaled)
#   Shaft | id    unit round shaft, local +X 0..1, radius shaft_d/2, under Length
#   Head | id     child empty of Vector: location x = length - head_len (head base) at rest
#   Arrowhead | id  cone, base circle at local 0 (diameter head_base_d), tip at +head_len, under Head
def shaft_len(p):
    x1 = p['length'] - p['head_len']
    if x1 <= 0:
        raise LayerError('%s: head %.4g longer than the arrow %.4g' % (p['id'], p['head_len'], p['length']))
    return x1


def _ring(x, r, n=SEGMENTS):
    return [(x, r * math.cos(2 * math.pi * k / n), r * math.sin(2 * math.pi * k / n)) for k in range(n)]


def shaft_mesh(p):
    r, n = p['shaft_d'] / 2.0, SEGMENTS
    v = _ring(0.0, r) + _ring(1.0, r)
    f = [(k, (k + 1) % n, n + (k + 1) % n, n + k) for k in range(n)]
    f += [tuple(range(n - 1, -1, -1)), tuple(range(n, 2 * n))]
    return v, f


def head_mesh(p):
    n = SEGMENTS
    v = _ring(0.0, p['head_base_d'] / 2.0) + [(p['head_len'], 0.0, 0.0)]
    f = [(k, (k + 1) % n, n) for k in range(n)] + [tuple(range(n - 1, -1, -1))]
    return v, f


def rest_pose(p):
    """Rest (settled) values of the rig channels anim.json may key; verify ties the settled keys to these."""
    x1 = shaft_len(p)
    n = p['names']
    return {(n['root'], 'scale', 0): 1.0, (n['root'], 'scale', 1): 1.0, (n['root'], 'scale', 2): 1.0,
            (n['length'], 'scale', 0): x1, (n['length'], 'scale', 1): 1.0, (n['length'], 'scale', 2): 1.0,
            (n['headpivot'], 'location', 0): x1, (n['headpivot'], 'location', 1): 0.0,
            (n['headpivot'], 'location', 2): 0.0, (n['headpivot'], 'scale', 0): 1.0,
            (n['headpivot'], 'scale', 1): 1.0, (n['headpivot'], 'scale', 2): 1.0}


def root_matrix(p):
    """4x4 world matrix (row-major lists) of the Vector root: translation = tail, rotation about world Z only."""
    c, s = p['dir'][0], p['dir'][1]
    tx, ty, tz = p['tail']
    return [[c, -s, 0.0, tx], [s, c, 0.0, ty], [0.0, 0.0, 1.0, tz], [0.0, 0.0, 0.0, 1.0]]


def world_points(p, which):
    """Settled world vertices: shaft = Vector @ Length(scale x1) @ unit mesh; head = Vector @ Head(x1) @ cone."""
    m = root_matrix(p)
    x1 = shaft_len(p)
    if which == 'shaft':
        v = [(x * x1, y, z) for x, y, z in shaft_mesh(p)[0]]
    else:
        v = [(x + x1, y, z) for x, y, z in head_mesh(p)[0]]
    return [tuple(m[i][0] * x + m[i][1] * y + m[i][2] * z + m[i][3] for i in range(3)) for x, y, z in v]


ANIM_ALLOWED = {'root': {'scale', 'rotation_euler'}, 'length': {'scale'}, 'headpivot': {'location', 'scale'}}
EXIT_DOT = 0.05           # an exit/entrance end value is a dot: <= 5% of rest (world_sizing entrance rule)


def _kv(keys):
    ks = sorted(keys, key=lambda k: k['co'][0])
    return [(float(k['co'][0]), float(k['co'][1])) for k in ks]


def anim_problems(plan, channels):
    """anim.json channels on the rig objects (dump-v6: draw-on = Vector scale pop + Length scale x + Head location x +
    Head scale; speedboat f3704-3849 heading/length episode = Vector rotation z + Length/Head x).
      * only ANIM_ALLOWED channels; never root location (tail fixed at the hub), never the mesh objects;
      * root rotation only about world Z: rotation_euler[0], [1] keys must all be 0; rotation_euler[2] first and last
        key == the story angle (an episode may turn the arrow and must return to its story heading);
      * every keyed channel ends at its plan rest value, or (scale/draw-on channels) at a dot <= 5% of rest = exit,
        with the rest value held at some key (the v6 keys carry v6 lengths 0.919/0.914...: refused by name, so the
        spec fill re-derives the values from the plan, never keeps two lengths);
      * Head location x == Length scale x at every frame both are keyed (the head rides the shaft end).
    """
    bad = []
    owner = {}
    for p in plan['arrows']:
        for role, nm in p['names'].items():
            owner[nm] = (p, role)
    seen = {}
    for ch in channels or []:
        if not isinstance(ch, dict) or ch.get('owner') not in owner:
            continue
        p, role = owner[ch['owner']]
        path, idx = ch.get('path'), ch.get('index')
        tag = '%s: %s %s[%s]' % (p['id'], ch['owner'], path, idx)
        if path not in ANIM_ALLOWED.get(role, set()):
            bad.append('%s keyed -- only the draw-on/heading channels %s may be keyed on the arrow rig (tail fixed '
                       'at the hub in world space)' % (tag, {k: sorted(v) for k, v in ANIM_ALLOWED.items()}))
            continue
        kv = _kv(ch['keys']) if ch.get('keys') else ([(None, float(ch['value']))] if 'value' in ch else [])
        if not kv:
            bad.append('%s: no keys and no value' % tag)
            continue
        seen[(ch['owner'], path, idx)] = kv
        if path == 'rotation_euler':
            if idx in (0, 1):
                if any(abs(v) > TOL_GEOM for _, v in kv):
                    bad.append('%s: rotation off the world Z axis (tilts the arrow out of the tray plane)' % tag)
                continue
            want = math.atan2(p['dir'][1], p['dir'][0])
            for which, v in (('first', kv[0][1]), ('last', kv[-1][1])):
                dv = (v - want + math.pi) % (2 * math.pi) - math.pi
                if abs(dv) > 1e-5:
                    bad.append('%s: %s heading %.5f rad != story angle %.5f rad (boats_map)' % (tag, which, v, want))
            continue
        want = rest_pose(p)[(ch['owner'], path, idx)]
        last = kv[-1][1]
        if abs(last - want) <= TOL_GEOM:
            continue
        is_dot = path == 'scale' or (role == 'headpivot' and path == 'location' and idx == 0)
        if is_dot and abs(last) <= EXIT_DOT * abs(want) + 1e-9 and any(abs(v - want) <= TOL_GEOM for _, v in kv):
            continue
        bad.append('%s: settles at %.6g, plan rest %.6g (key values from v6 geometry? derive them from the plan)'
                   % (tag, last, want))
    for p in plan['arrows']:
        n = p['names']
        L, H = seen.get((n['length'], 'scale', 0)), seen.get((n['headpivot'], 'location', 0))
        if L and H and L[0][0] is not None and H[0][0] is not None:
            hd = dict(H)
            off = [(f, v, hd[f]) for f, v in L if f in hd and abs(v - hd[f]) > TOL_GEOM]
            if off:
                f, a, b = off[0]
                bad.append('%s: head off the shaft end at f%d (Length x %.6g vs Head x %.6g; %d frames)'
                           % (p['id'], f, a, b, len(off)))
        elif bool(L) != bool(H):
            bad.append('%s: draw-on keys %s without %s (head would detach from the shaft end)'
                       % (p['id'], 'Length scale x' if L else 'Head location x', 'Head location x' if L else 'Length scale x'))
    return bad


def _measure(p, shaft_world, head_world):
    tip = head_world[-1]
    base = head_world[:-1]
    cx = [sum(c[i] for c in base) / len(base) for i in range(3)]
    hl = math.dist(cx, tip)
    hb = 2 * max(math.dist(cx, c) for c in base)
    return hl, hb, cx[2]


def gate_records(p, shaft_world, head_world, frame):
    """The two records the gate's ONE arrow entry point (arrow_pair.check_unit_arrows) judges, from measured
    evaluated geometry: arrow_seat record and a settled world_sizing record at `frame`."""
    hl, hb, z = _measure(p, shaft_world, head_world)
    seat = {'id': p['id'], 'shaft_d': p['shaft_d'], 'length': p['length'], 'overlap': p['overlap'],
            'head_len': hl, 'head_base_d': hb, 'axis_z': z, 'surface_z': p['surface_z'],
            'clearance': p.get('clearance', 0.0)}
    world = {'name': p['id'], 'shaft_d': p['shaft_d'], 'length': p['length'], 'overlap': p['overlap'],
             'sizing': 'world', 'life': (frame, frame), 'fcurves': [], 'dims': {frame: [hl, hb, hb]}}
    return seat, world


def geometry_problems(p, shaft_world, head_world, spec_entry=None, frame=1):
    """Built (evaluated settled world vertices) vs plan, then the gate's own entry point on the measured records."""
    bad = []
    for nm, got in (('shaft', shaft_world), ('head', head_world)):
        want = world_points(p, nm)
        if len(got) != len(want):
            bad.append('%s %s: %d verts vs plan %d' % (p['id'], nm, len(got), len(want)))
            continue
        e = max(math.dist(a, b) for a, b in zip(got, want))
        if e > TOL_GEOM:
            bad.append('%s %s: built geometry off the plan by %.3g u' % (p['id'], nm, e))
    if bad:
        return bad
    seat, world = gate_records(p, shaft_world, head_world, frame)
    return _P.check_unit_arrows([spec_entry or p['spec']], [seat], [world])


# ------------------------------------------------------------------ Blender (bpy passed in)
def _mesh_obj(bpy, name, vf, coll, parent):
    me = bpy.data.meshes.new(name)
    me.from_pydata(vf[0], [], vf[1])
    ob = bpy.data.objects.new(name, me)
    ob.parent = parent
    coll.objects.link(ob)
    return ob


def _empty(bpy, name, coll, parent, loc=(0.0, 0.0, 0.0), rz=0.0, scale=(1.0, 1.0, 1.0)):
    e = bpy.data.objects.new(name, None)
    coll.objects.link(e)
    e.parent = parent
    e.rotation_mode = 'XYZ'
    e.location = loc
    e.rotation_euler = (0.0, 0.0, rz)
    e.scale = scale
    return e


def build_arrows(bpy, plan, coll, mat=None):
    """Make every planned arrow rig at its rest pose. Refuses by name if an object of the same name already exists
    (a v6 arrow carried in by the assets library: the layer builds it, never stacks a second one)."""
    made = {}
    for p in plan['arrows']:
        for n in p['names'].values():
            if bpy.data.objects.get(n) is not None:
                raise LayerError('%s: object %r already in the shot (v6 arrow carried in? exclude it from the '
                                 'assets extraction; the arrows layer builds it)' % (p['id'], n))
        n, x1 = p['names'], shaft_len(p)
        root = _empty(bpy, n['root'], coll, None, p['tail'], math.atan2(p['dir'][1], p['dir'][0]))
        root['kit_arrow'] = json.dumps({k: p[k] for k in ('id', 'kind', 'length', 'shaft_d', 'head_len',
                                                          'head_base_d', 'axis_z')})
        ln = _empty(bpy, n['length'], coll, root, scale=(x1, 1.0, 1.0))
        hp = _empty(bpy, n['headpivot'], coll, root, loc=(x1, 0.0, 0.0))
        sh = _mesh_obj(bpy, n['shaft'], shaft_mesh(p), coll, ln)
        hd = _mesh_obj(bpy, n['head'], head_mesh(p), coll, hp)
        for ob in (sh, hd):
            if mat is not None:
                ob.data.materials.append(mat)
        made[p['id']] = dict(root=root, length=ln, headpivot=hp, shaft=sh, head=hd)
    return made


def verify_arrows(plan, evaluated, frame=1):
    """evaluated: id -> (shaft world verts, head world verts) at a settled frame (Blender evaluated depsgraph)."""
    bad = []
    ids = {p['id'] for p in plan['arrows']}
    if not evaluated:
        return ['arrows: no evaluated geometry (empty evidence)']
    if set(evaluated) != ids:
        bad.append('arrows built %s vs planned %s' % (sorted(evaluated), sorted(ids)))
    for p in plan['arrows']:
        if p['id'] in evaluated:
            bad += geometry_problems(p, *evaluated[p['id']], frame=frame)
    return bad


def grid_occurrence(plan):
    import grid_asset as G
    g = plan['grid']
    return G.Occurrence(g['name'], HUB_NAME, g['origin'], g['size'], g['appear'], g['leave'], pulses=g['pulses'],
                        level=g['level'], env=GRID_ENV, z_axis=True, reason=g['reason'])


def verify_grid(plan, hub_world, grid_world, arrows_eval=None):
    """hub_world / grid_world = 4x4 evaluated matrices (row-major). Grid origin == hub point == every map arrow
    tail; grid axes world; hub translation only."""
    bad = []
    hp = plan['hub']
    for nm, m in (('hub', hub_world), ('grid', grid_world)):
        o = (m[0][3], m[1][3], m[2][3])
        if math.dist(o, hp) > 1e-4:
            bad.append('%s origin %s off the hub %s by %.3g u' % (nm, o, hp, math.dist(o, hp)))
        cols = [[m[r][c] for r in range(3)] for c in range(3)]
        s = [math.sqrt(sum(x * x for x in col)) for col in cols]
        for c in range(3):
            for r in range(3):
                want = (1.0 if r == c else 0.0) * (s[c] if nm == 'grid' else 1.0)
                if abs(cols[c][r] - want) > 1e-6:
                    bad.append('%s rotation/scale not world-aligned (col %d)' % (nm, c)); break
    for p in plan['arrows']:
        if p['kind'] == 'map' and math.dist(p['tail'], hp) > 1e-4:
            bad.append('%s tail off the hub' % p['id'])
    return bad


# ------------------------------------------------------------------ leaders (kit/leader_rig, one rig per spec item)
def build_leaders(bpy, plan, coll, fade=None):
    """Each leaders.json item -> leader_rig.build_leader (Copy Location + Stretch To, no parent scale, shadow off),
    then kit labels.animate_leader(mode='fade') with the item's enter frame/frames. Ends must already exist (pin/word
    objects come from the assets layer or the arrows layer) -- validate_leader_spec refuses a missing end by name."""
    import leader_rig as LR
    if not plan['leaders']:
        return []
    objects = {o.name: o for o in bpy.data.objects}
    out = []
    for it in plan['leaders']:
        line, a, b, req = LR.build_leader(bpy, it, objects, coll)
        if fade is None:
            import labels
            labels.animate_leader(line, req['frame'], req['frames'], req['mode'])
        else:
            fade(line, req)
        out.append((it['id'], line, a, b))
    return out


# ------------------------------------------------------------------ grid (kit/grid_asset: one linked master instance)
def build_hub(bpy, plan, coll):
    """The ONE hub: an empty at the hub point, translation only (grid_asset.place asserts it), scale 1."""
    if bpy.data.objects.get(HUB_NAME) is not None:
        raise LayerError('%r already in the shot (v6 hub/grid carried in? the arrows layer owns it)' % HUB_NAME)
    return _empty(bpy, HUB_NAME, coll, None, plan['hub'])


def build_grid(bpy, plan, hub_obj, camera, out_coll=None):
    import grid_asset as G
    linked = G.link_asset()
    occ = grid_occurrence(plan)
    bad = G.check_occurrences([occ], {HUB_NAME: tuple(plan['hub'])}, range(occ.appear, occ.leave + 1))
    if bad:
        raise LayerError('grid occurrence fails the kit proof: %s' % bad[:5])
    return G.place(occ, hub_obj, linked, camera, out_coll)


# ------------------------------------------------------------------ build_unit entry points
V6_GRID_ROOTS = ('Grid \u2022 divisions', 'Grid \u2022 size and history')


def v6_grid_carried(bpy):
    """Names of v6 grid objects in the shot: the v6 grid roots and anything parented (at any depth) under them."""
    out = []
    for o in bpy.data.objects:
        q = o
        while q is not None:
            if q.name.split('.')[0] in V6_GRID_ROOTS or q.name in V6_GRID_ROOTS:
                out.append(o.name)
                break
            q = q.parent
    return sorted(out)


def layer_arrows(bpy, sc, d, log=print):
    """L2c (after L2_assets, before L4_anim so anim.json draw-on keys bind to the rig). None = unit declares no
    arrows layer (Unit 1/2) -> builds nothing, touches nothing."""
    plan = plan_layer(d)
    if plan is None:
        log('L2c arrows: unit declares no arrows layer (no-op)')
        return None
    anim = _load(d, 'anim') or {}
    ch = anim.get('channels') if isinstance(anim.get('channels'), list) else []
    st = anim.get('static') if isinstance(anim.get('static'), list) else []
    bad = anim_problems(plan, ch + st)
    rig_names = {n for p in plan['arrows'] for n in p['names'].values()}
    if bad:
        raise LayerError('anim.json keys on the arrow rig disagree with the plan: %s' % bad[:8])
    v6 = v6_grid_carried(bpy)
    if v6:
        raise LayerError('v6 grid objects carried into the shot %s: the kit master grid instance at the hub replaces '
                         'them (their v6 offsets above the old grid origin -- axis bars +0.008 +/-0.004 -- would cut '
                         'the boat shafts at the new hub; exclude them from the assets extraction)' % v6[:8])
    coll = bpy.data.collections.new(COLL_NAME)
    sc.collection.children.link(coll)
    hub = build_hub(bpy, plan, coll)
    made = build_arrows(bpy, plan, coll)
    lead = build_leaders(bpy, plan, coll)
    log('L2c arrows ok: hub', plan['hub'], 'arrows', len(made), 'leaders', len(lead))
    return dict(plan=plan, hub=hub, made=made, leaders=lead, coll=coll,
                anim=[c for c in ch if isinstance(c, dict) and c.get('owner') in rig_names])


def layer_grid(bpy, sc, ap, camera, log=print):
    """L6c (after L6_camera: the kit grid's screen-width modifier reads the camera object)."""
    if ap is None:
        log('L6c grid: no arrows layer (no-op)')
        return None
    g = build_grid(bpy, ap['plan'], ap['hub'], camera)
    ap['grid'] = g
    log('L6c grid ok:', g['grid'].name, 'on', ap['hub'].name)
    return g


def _m4(m):
    return [[float(m[r][c]) for c in range(4)] for r in range(4)]


def verify_layer(bpy, sc, ap, log=print):
    """Blender's own evaluation at the settled frame (scene end: every map arrow drawn, no episode): built world
    vertices == plan and the gate's entry point (arrow_pair.check_unit_arrows) passes on the measured records;
    hub and grid at the hub, world axes."""
    if ap is None:
        return {'arrows': 'no layer'}
    def grab(dg, m):
        pts = []
        for k in ('shaft', 'head'):
            ob = m[k].evaluated_get(dg)
            mw = ob.matrix_world
            pts.append([tuple(mw @ v.co) for v in ob.data.vertices])
        return tuple(pts)
    sc.frame_set(sc.frame_end)
    dg = bpy.context.evaluated_depsgraph_get()
    plan = ap['plan']
    maps = dict(plan, arrows=[p for p in plan['arrows'] if p['kind'] == 'map'])
    ev = {p['id']: grab(dg, ap['made'][p['id']]) for p in maps['arrows']}
    bad = verify_arrows(maps, ev, frame=sc.frame_end) if maps['arrows'] else []
    # history rods exit before the end: judged at their rest pose = the first of their key frames where the built
    # rod equals the plan (none -> refused by name)
    for p in plan['arrows']:
        if p['kind'] != 'history':
            continue
        frames = sorted({int(k['co'][0]) for ch in ap.get('anim', []) if ch.get('owner') in p['names'].values()
                         for k in (ch.get('keys') or [])}) or [sc.frame_end]
        hit = None
        for fr in frames:
            sc.frame_set(fr)
            dg = bpy.context.evaluated_depsgraph_get()
            got = grab(dg, ap['made'][p['id']])
            if not geometry_problems(p, *got, frame=fr):
                hit = fr
                break
        if hit is None:
            bad.append('%s: built rod never equals the plan at any of its key frames %s' % (p['id'], frames[:8]))
        ev[p['id']] = hit
    sc.frame_set(sc.frame_end)
    dg = bpy.context.evaluated_depsgraph_get()
    hub_m = _m4(ap['hub'].evaluated_get(dg).matrix_world)
    if ap.get('grid'):
        md = [m for m in ap['grid']['grid'].modifiers if m.type == 'NODES']
        if not md or md[0].node_group is None or md[0].node_group.library is None:
            bad.append('grid: screen-width node group is not the linked kit asset (one master grid, linked)')
        bad += verify_grid(ap['plan'], hub_m, _m4(ap['grid']['grid'].evaluated_get(dg).matrix_world))
    log('VERIFY arrows layer: %d arrows at f%d, problems %d %s' % (len(ev), sc.frame_end, len(bad), bad[:6]))
    assert not bad, ('arrows layer differs from plan', bad)
    return {'arrows': len(ev), 'frame': sc.frame_end, 'problems': 0}
