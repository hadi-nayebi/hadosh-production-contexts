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

Look route and completeness (KIT-BUILD-ARROWS-GRID-2, after review REV-KIT-BUILD-ARROWS-GRID found a dropped galleon
leader, grey faceted arrows, a stretched grid passing and a silent missing hub fill):
  * every arrow entry declares material {shaft: name | [band names], head: name}; names resolve to exactly one material
    the assets library carries, checked for every arrow and leader BEFORE anything is built (preflight_problems);
    each boat owns its materials, the history-axis colour is reserved (material_owner_problems);
  * meshes follow the kit 3D standard (kit/arrows.py): SEGMENTS_3D=24 sides, smooth sides, flat caps, a separate
    cone cap ring; a banded shaft (speedboat sheen, 24 bands) gets one slot per band tail->head; verify_looks asserts
    materials, per-face slots and shading on the built meshes;
  * every key/list the layer reads is built, cross-checked, or refused by name (arrows.json, map_arrows, defaults,
    history_axis_placement, overlap_episodes, leaders items AND more_items); leaders.print is owned by the photo
    layer (U3-PHOTO-REEXPOSE); leader look comes from `material`, a declared `colour` is refused (no build route);
  * verify_grid requires one uniform grid scale == the planned size; a unit declaring arrows must have its reviewed
    spec-hub-fill.json (missing = refused by name).
  * audit corners (KIT-ARROW-LAYER-HARDEN): verify_grid refuses non-finite hub/grid matrix entries by name;
    leaders.defaults.keys (only "none"), defaults.seat.surface (only "tray"), extra keys in boats_map rows and
    history_axis_placement entries, and documentation keys carrying a list of items all refuse by name instead
    of being silently dropped.

Plain Python except the build_* / verify_* functions, which take bpy as an argument (tests drive them with a fake).
"""
import json
import math
import os
import re
import sys

_KIT = os.path.dirname(os.path.abspath(__file__))
if _KIT not in sys.path:
    sys.path.insert(0, _KIT)
import arrow_seat as _S   # noqa: E402
import arrow_pair as _P   # noqa: E402

TODO = 'TODO'             # any string containing it (TODO_DUMP:...) is an unfilled spec value
SEGMENTS = 24             # round shaft/cone sides = kit/arrows.SEGMENTS_3D (kit 3D arrow standard; test asserts equal).
                          # Silhouette chord error of the 0.1224 head: r(1-cos(pi/24)) = 0.00052 u, sub-pixel at every
                          # v6 camera depth (<= 5.54 u: one 1280-px pixel there is 0.0045 u); sides smooth, caps flat.
TOL_GEOM = 1e-6           # built mesh vs plan (world units); float32 storage error is ~1e-8 at these sizes
GRID_ENV = 'workshop'     # the tray sits in the workshop: Z spindle variant when the grid has a Z axis (per grid, sets.grid.instance.z_axis)
HUB_NAME = 'Hub | tray'
COLL_NAME = 'U3 | arrows'


class LayerError(ValueError):
    """A spec problem the layer refuses by name (never a silent default)."""


def _todo(x, path):
    if isinstance(x, str):
        return [(path, x)] if TODO in x else []
    if isinstance(x, dict):
        return [p for k, v in x.items() for p in _todo(v, '%s.%s' % (path, k))]
    if isinstance(x, (list, tuple)):
        return [p for i, v in enumerate(x) for p in _todo(v, '%s[%d]' % (path, i))]
    return []


# A TODO marker's owner is data, never a job id hard-coded in the kit (the old
# refusal named U3-SPEC-FILL long after it was superseded): the marker text may
# declare 'owner <JOB-ID>', or the spec dir's TODO-FILL.tsv manifest row for
# the marker carries the owner in its third column (todo_owners). A marker
# with neither refuses naming that gap instead of inventing an owner.
OWNER_ID = re.compile(r'^[A-Z][A-Z0-9]*(?:-[A-Z0-9]+)*$')
_OWNER_DECL = re.compile(r'\bowner\s+(\S+)')


def todo_owners(spec_dir):
    """{normalised marker path: owner job id} from <spec_dir>/TODO-FILL.tsv.

    Rows are path<TAB>fill source[<TAB>owner]; the manifest path names the
    file (arrows.json.overlap_episodes), the layer path does not
    (arrows.overlap_episodes), so '.json.' normalises to '.'. Malformed rows,
    malformed owners and conflicting duplicate owners refuse by name."""
    path = os.path.join(spec_dir, 'TODO-FILL.tsv')
    if not os.path.exists(path):
        return {}
    owners = {}
    for n, line in enumerate(open(path), 1):
        if not line.strip():
            continue
        parts = line.rstrip('\n').split('\t')
        if len(parts) not in (2, 3) or not parts[0].strip():
            raise LayerError('TODO-FILL.tsv row %d malformed (path<TAB>source[<TAB>owner] required): %r'
                             % (n, line.rstrip('\n')[:120]))
        if len(parts) == 2:
            continue
        owner = parts[2].strip()
        if not OWNER_ID.match(owner):
            raise LayerError('TODO-FILL.tsv row %d: owner %r is not a job id' % (n, parts[2]))
        key = parts[0].strip().replace('.json.', '.')
        if key in owners and owners[key] != owner:
            raise LayerError('TODO-FILL.tsv: conflicting owners for %s (%s vs %s)' % (key, owners[key], owner))
        owners[key] = owner
    return owners


def _refuse_todo(x, path, owners=None):
    t = _todo(x, path)
    if not t:
        return
    found = []
    for pth, val in t:
        m = _OWNER_DECL.search(val)
        if m:
            if not OWNER_ID.match(m.group(1)):
                raise LayerError('%s not filled (%s still TODO; owner declaration %r is not a job id)'
                                 % (path, pth, m.group(1)))
            found.append(m.group(1))
        key = pth
        while owners and key:
            if key in owners:
                found.append(owners[key])
                break
            key = key.rsplit('.', 1)[0] if '.' in key else ''
    who = ('owner ' + ', '.join(sorted(set(found)))) if found else \
        'no owner declared in marker or TODO-FILL.tsv manifest'
    raise LayerError('%s not filled (%s still TODO; %s)' % (path, ', '.join(p for p, _ in t[:6]), who))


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


def _plan_entry(e, where, owners=None):
    if not isinstance(e, dict):
        raise LayerError('%s: arrow entry is not a dict' % where)
    _refuse_todo(e, where, owners)
    bad = _P.spec_problems(e)
    if bad:
        raise LayerError('%s: %s' % (where, '; '.join(bad)))
    return _S.plan_arrow(e)


MAT_KEYS = ('shaft', 'head')


def _name(v, where):
    if not isinstance(v, str) or not v.strip() or v != v.strip():
        raise LayerError('%s: material name must be a non-empty string without edge spaces, got %r' % (where, v))
    return v


def plan_material(e, where):
    """The arrow's look route (review REV-KIT-BUILD-ARROWS-GRID finding 2: GEN arrows were built with no material and
    would render default grey). Declared per arrow entry as
        material: {shaft: <name> | [<band 1 name>, ..., <band N name>], head: <name>}
    names of materials the assets library carries (v6 grammar: 'Map | <boat> | line', canoe/hovercraft heads
    'Map | <boat> | head honey W4b', speedboat shaft 24 sheen bands 'Map | speedboat | line | sheen shaft 01..24'
    that look.json animates). A list shaft is built as N equal bands along the shaft, tail to head, band k -> slot k.
    Missing, empty, unknown keys or duplicate band names are refused by name -- never a default colour."""
    m = e.get('material')
    if m is None:
        raise LayerError('%s: material missing (declare {shaft, head} material names carried by the assets library; '
                         'an arrow without one renders default grey)' % where)
    if not isinstance(m, dict):
        raise LayerError('%s: material must be {shaft, head}, got %r' % (where, m))
    unk = sorted(str(k) for k in m if k not in MAT_KEYS)
    miss = [k for k in MAT_KEYS if k not in m]
    if unk or miss:
        raise LayerError('%s: material keys must be exactly shaft, head (unknown %s, missing %s)' % (where, unk, miss))
    sh = m['shaft']
    bands = [_name(x, where + '.material.shaft[%d]' % i) for i, x in enumerate(sh)] if isinstance(sh, list) \
        else [_name(sh, where + '.material.shaft')]
    if not bands:
        raise LayerError('%s: material.shaft band list is empty' % where)
    if len(set(bands)) != len(bands):
        raise LayerError('%s: material.shaft band names repeat %r (one slot per band)' % (where, bands))
    return {'shaft': bands, 'head': _name(m['head'], where + '.material.head')}


def material_owner_problems(plans):
    """Each map arrow owns its materials (look.json keys emphasis per material: a shared one would light two boats);
    the history axis materials are the reserved axis colour and appear on no boat arrow (Hadi Dec 23 label/colour
    standard: axes in a colour reserved for axes). EARLIER/RECENT may share theirs (one axis)."""
    use = {}
    for p in plans:
        if p['kind'] == 'tip':
            continue   # U5-ARROW-3D: tip arrows share the unit's one object-colour material; identity is the
                       # keyed Object.color (anim.json), there is no per-boat material emphasis to leak
        for nm in set(p['material']['shaft'] + [p['material']['head']]):
            use.setdefault(nm, []).append(p)
    bad = []
    for nm, ps in sorted(use.items()):
        kinds = {p['kind'] for p in ps}
        maps = [p['id'] for p in ps if p['kind'] == 'map']
        if 'history' in kinds and maps:
            bad.append('material %r is the reserved history-axis colour and also on boat arrow(s) %s' % (nm, maps))
        elif len(maps) > 1:
            bad.append('material %r shared by boat arrows %s (each boat owns its look; emphasis would leak)' % (nm, maps))
    return bad


ARROWS_KEYS = {'map_arrows', 'history_axis', 'history_axis_placement', 'overlap_episodes', 'arrow_children',
               'tip_arrows', 'axis_dashes', 'arcs', 'dashes', 'glow_runs', 'mean_arrow', 'curve_arcs'}
# tip: U5-ARROW-3D; axis_dashes: U6-AXIS-DASH GN screen dashes; arcs/dashes/glow/mean: U5-ARCS-DASHES;
# curve_arcs: U6-ARCS static world-space curve tubes from declared points (no tip/hub tie)
BEND_KEYS = ('arcs', 'dashes', 'glow_runs', 'mean_arrow')


def declared_arrow_children(arrows, plans):
    """arrows.arrow_children (U3-BEAD-ON-ARROW): library props that belong to a built arrow
    (the shimmer bead rode Vector | speedboat in v6; the library cannot hold that parent
    because the arrow is built here). Each entry declares object, arrow id, parent (the
    arrow's root name), mpi (4x4, orthonormal basis, det > 0) and reason. The builder
    re-parents the object onto the built root with that mpi, basis untouched, so the prop
    rides the shaft at its authored local fraction. Malformed entries refuse by name:
    a declared child silently dropped is the bead staying off the shaft."""
    kids = arrows.get('arrow_children')
    if kids is None:
        return []
    if not isinstance(kids, list):
        raise LayerError('arrows.arrow_children: must be a list, got %r' % (kids,))
    by_id = {p['id']: p for p in plans}
    out, seen = [], set()
    for i, e in enumerate(kids):
        where = 'arrows.arrow_children[%d]' % i
        if not isinstance(e, dict):
            raise LayerError('%s: entry is not a dict' % where)
        _keys_problems(e, {'object', 'arrow', 'parent', 'mpi', 'reason'}, where)
        obj, aid = e.get('object'), e.get('arrow')
        if not isinstance(obj, str) or not obj:
            raise LayerError('%s: object must be a non-empty name, got %r' % (where, obj))
        if obj in seen:
            raise LayerError('%s: duplicate arrow child %r' % (where, obj))
        seen.add(obj)
        if aid not in by_id:
            raise LayerError('%s: arrow %r is not a planned arrow %s' % (where, aid, sorted(by_id)))
        want_parent = by_id[aid]['names']['root']
        if e.get('parent') != want_parent:
            raise LayerError('%s: parent %r != built root %r of arrow %r'
                             % (where, e.get('parent'), want_parent, aid))
        mpi = e.get('mpi')
        ok = (isinstance(mpi, list) and len(mpi) == 4 and
              all(isinstance(r, list) and len(r) == 4 and
                  all(isinstance(v, (int, float)) and not isinstance(v, bool)
                      and math.isfinite(v) for v in r) for r in mpi))
        if not ok:
            raise LayerError('%s: mpi must be a finite 4x4 matrix, got %r' % (where, mpi))
        cols = [[mpi[r][c] for r in range(3)] for c in range(3)]
        norms = [math.sqrt(sum(v * v for v in col)) for col in cols]
        dots = [abs(sum(cols[a][r] * cols[b][r] for r in range(3)))
                for a in range(3) for b in range(a + 1, 3)]
        det = (cols[0][0] * (cols[1][1] * cols[2][2] - cols[1][2] * cols[2][1])
               - cols[1][0] * (cols[0][1] * cols[2][2] - cols[0][2] * cols[2][1])
               + cols[2][0] * (cols[0][1] * cols[1][2] - cols[0][2] * cols[1][1]))
        if max(abs(n - 1.0) for n in norms) > 1e-4 or max(dots) > 1e-4 or det <= 0:
            raise LayerError('%s: mpi basis must be orthonormal with det > 0 '
                             '(norms %s, det %.6g); a pop-scale or reflected mpi '
                             'would shrink or mirror the child' % (where, norms, det))
        if mpi[3] != [0, 0, 0, 1] and mpi[3] != [0.0, 0.0, 0.0, 1.0]:
            raise LayerError('%s: mpi last row must be [0, 0, 0, 1], got %r' % (where, mpi[3]))
        if not isinstance(e.get('reason'), str) or not e['reason']:
            raise LayerError('%s: reason must say why the prop belongs to the arrow' % where)
        out.append(dict(e))
    return out
DOC_KEYS = {'_status', 'layer', 'patterns', 'kit', 'rules', 'known_bad'}   # prose the builder does not build
MAP_KEYS = {'defaults', 'items'}


def _keys_problems(d, allowed, where):
    if not isinstance(d, dict):
        raise LayerError('%s: must be an object, got %r' % (where, d))
    unk = sorted(str(k) for k in d if k not in allowed)
    if unk:
        raise LayerError('%s: unknown key(s) %s (the layer builds or cross-checks %s; anything else would be silently '
                         'dropped)' % (where, unk, sorted(allowed - DOC_KEYS)))


def _doc_problems(d, where):
    """DOC_KEYS carry prose the builder does not build -- and only prose: a string, a list of strings, or a
    dict of prose. A list of items (dicts) under a documentation key is a declared list nothing builds, so it
    refuses by name instead of being silently dropped (KIT-ARROW-LAYER-HARDEN)."""
    def prose(v):
        if isinstance(v, str):
            return True
        if isinstance(v, list):
            return all(isinstance(e, str) for e in v)
        if isinstance(v, dict):
            return all(isinstance(k, str) and prose(e) for k, e in v.items())
        return False
    for k in sorted(DOC_KEYS & set(d)):
        if not prose(d[k]):
            raise LayerError('%s.%s: documentation value must be prose (string, list of strings, or dict of '
                             'prose), got %r -- a list of items under a documentation key would be silently '
                             'dropped, never built' % (where, k, d[k]))


def chunk_zero_map_ok(scope, items, boats_map):
    """KIT-WIRE-ARROW-LAYER (C1, Dec 25): a chunk-scoped spec copy (kit/chunk_scope.py writes SCOPE.json beside it)
    may carry ZERO map arrows when none is drawn in its range (Unit 3 C1 = f1-842, boat arrows start ~f1376); the
    history rods, hub, grid and in-range leaders are still planned. Allowed only when SCOPE.json is a real scope
    (range [a, b]) that kept no map arrow and skipped at least one by name, and boats_map.boats is empty too. A full
    build (no SCOPE.json) or a scope that says it kept arrows still refuses an empty list."""
    if scope is None or items != []:
        return False
    rng = scope.get('range')
    if not (isinstance(rng, list) and len(rng) == 2 and all(isinstance(x, int) for x in rng)):
        raise LayerError('SCOPE.json range malformed %r (chunk scope written by kit/chunk_scope.py)' % (rng,))
    kept = scope.get('kept_map_arrows')
    if kept != []:
        raise LayerError('arrows.map_arrows.items empty but SCOPE.json kept_map_arrows=%r (scope and spec disagree)'
                         % (kept,))
    rows = [r.get('row') if isinstance(r, dict) else r for r in (scope.get('skipped') or [])]   # str or {row, ...}
    skipped = [r for r in rows if isinstance(r, str) and r.startswith('arrows.map_arrows.items[')]
    if not skipped:
        raise LayerError('arrows.map_arrows.items empty in chunk %r but SCOPE.json names no skipped map arrow' % (rng,))
    if boats_map is not None and (boats_map.get('boats') or []) != []:
        raise LayerError('chunk %r: zero map arrows but boats_map.boats still lists %d boats (scope must drop both)'
                         % (rng, len(boats_map['boats'])))
    return True


# ------------------------------------------------------------------ tip arrows (U5-ARROW-3D)
# A tip arrow is declared by where its tip is, not by a story angle: hub_spans [[first, last, hub], ...]
# (contiguous, covering the drawn life; the tail sits on the span hub by construction) and tip_keys
# {x, y, z} sparse F-curve keys in the film frame (the evaluated Head track, refit by the extractor).
# Direction and length are derived per frame: dir = (tip - hub)/|tip - hub|, length = |tip - hub| --
# true 3D (Unit 5's d4 has +Z), never the flat XY angle. The rig is keyed by the builder from the plan's
# anim_keys (root location CONSTANT per span, root quaternion + Length/Head x LINEAR, adaptively
# subdivided so the built tip stays within TIP_TOL of the declared track on every drawn frame).
TIP_TOL = 5e-5            # built tip vs declared tip track (known-bad: tail/tip off by > 1e-4 u)
TIP_ITEM_KEYS = {'id', 'shaft_d', 'material', 'hub_spans', 'tip_keys', 'drawn_runs', 'tail_slides',
                 'pin', 'edge', 'exit_shrink', 'screen_floor_px'}  # U6-ARROW-EXTRAS, all optional
PIN_KEYS = {'offset', 'radius', 'nucleus_offset', 'nucleus_radius', 'material', 'scale_keys'}
EDGE_KEYS = {'shaft_d', 'head_len', 'head_base_d', 'material', 'names', 'drawn_runs'}
SHAFT_FLOOR_MIN_PX = 1.5   # Hadi Dec 24 23:02 solid-line floor; standards shaft floor ~1.6px
TAIL_SLIDE_KEYS = {'first', 'last', 'keys'}
# U5-ARROW-3D-2 (REV-U5-ARROW-3D must-fix 1, Dec 26 2026): a tail may change hub only (a) while the arrow
# is hidden on both sides of the span edge, or (b) through a declared tail slide {first, last, keys {x,y,z}}
# that fills the frames between two spans: its sparse track starts on the previous span's hub at first-1
# and lands on the next span's hub at last+1 (the reference's own motion, refit). A hub change between two
# drawn frames with no slide is refused by name -- the one-frame jump is not a buildable state.
TIP_KEY_KEYS = {'co', 'hl', 'hr', 'ipo', 'h1', 'h2'}


def _frame(v, where):
    if isinstance(v, bool) or not isinstance(v, int) or v < 1:
        raise LayerError('%s: frame must be a positive int, got %r' % (where, v))
    return v


def _tip_curve(keys, where):
    """Validated sparse keys -> [(frame, value, hl, hr, ipo)] sorted; malformed shapes refuse by name."""
    if not isinstance(keys, list) or not keys:
        raise LayerError('%s: tip_keys component must be a non-empty list of keys, got %r' % (where, keys))
    out = []
    for i, k in enumerate(keys):
        w = '%s[%d]' % (where, i)
        if not isinstance(k, dict) or set(k) - TIP_KEY_KEYS or 'co' not in k:
            raise LayerError('%s: key must be {co, hl, hr, ipo, h1, h2}, got %r' % (w, k))
        co = _vec(k['co'], 2, w + '.co')
        hl = _vec(k.get('hl', k['co']), 2, w + '.hl')
        hr = _vec(k.get('hr', k['co']), 2, w + '.hr')
        ipo = k.get('ipo', 'BEZIER')
        if ipo not in ('BEZIER', 'LINEAR', 'CONSTANT'):
            raise LayerError('%s: ipo %r not BEZIER/LINEAR/CONSTANT' % (w, ipo))
        out.append((co[0], co[1], hl, hr, ipo))
    for a, b in zip(out, out[1:]):
        if not b[0] > a[0]:
            raise LayerError('%s: key frames not strictly increasing (%g then %g)' % (where, a[0], b[0]))
    return out


def _eval_tip_curve(curve, f):
    """Blender F-curve value at frame f (CONSTANT extrapolation; cubic Bezier solved on x)."""
    if f <= curve[0][0]:
        return curve[0][1]
    if f >= curve[-1][0]:
        return curve[-1][1]
    lo, hi = 0, len(curve) - 1
    while hi - lo > 1:
        mid = (lo + hi) // 2
        if curve[mid][0] <= f:
            lo = mid
        else:
            hi = mid
    (x0, y0, _hl0, hr0, ipo), (x1, y1, hl1, _hr1, _i1) = curve[lo], curve[hi]
    if ipo == 'CONSTANT' or x1 == x0:
        return y0
    if ipo == 'LINEAR':
        return y0 + (y1 - y0) * (f - x0) / (x1 - x0)
    # cubic Bezier (x0,y0) (hr0) (hl1) (x1,y1): bisect t on x(t) = f (x monotone for sane handles)
    t0, t1 = 0.0, 1.0
    for _ in range(60):
        t = 0.5 * (t0 + t1)
        u = 1.0 - t
        x = u ** 3 * x0 + 3 * u * u * t * hr0[0] + 3 * u * t * t * hl1[0] + t ** 3 * x1
        if x < f:
            t0 = t
        else:
            t1 = t
    t = 0.5 * (t0 + t1)
    u = 1.0 - t
    return u ** 3 * y0 + 3 * u * u * t * hr0[1] + 3 * u * t * t * hl1[1] + t ** 3 * y1


def tip_at(p, frame):
    return tuple(_eval_tip_curve(p['tip_curves'][c], frame) for c in 'xyz')


def hub_at(p, frame):
    """(hub name, tail point) at frame: the span hub, or ('slide', point on the declared tail slide track);
    outside spans and slides refuses by name."""
    for a, b, hn in p['hub_spans']:
        if a <= frame <= b:
            return hn, p['hub_points'][hn]
    for sl in p.get('tail_slides', ()):
        if sl['first'] <= frame <= sl['last']:
            return 'slide', tuple(_eval_tip_curve(sl['curves'][c], frame) for c in 'xyz')
    raise LayerError('%s: frame %d outside hub_spans %s and tail_slides (a hub switch outside a declared span edge)'
                     % (p['id'], frame, p['hub_spans']))


def tail_at(p, frame):
    return hub_at(p, frame)[1]


def _aim_quat(d):
    """Quaternion (w, x, y, z) rotating local +X onto unit dir d, up as close to world +Z as d allows."""
    up = (0.0, 0.0, 1.0) if abs(d[2]) < 0.9 else (0.0, 1.0, 0.0)
    y = (up[1] * d[2] - up[2] * d[1], up[2] * d[0] - up[0] * d[2], up[0] * d[1] - up[1] * d[0])
    n = math.sqrt(sum(c * c for c in y))
    y = tuple(c / n for c in y)
    z = (d[1] * y[2] - d[2] * y[1], d[2] * y[0] - d[0] * y[2], d[0] * y[1] - d[1] * y[0])
    m = ((d[0], y[0], z[0]), (d[1], y[1], z[1]), (d[2], y[2], z[2]))   # columns X=d, Y=y, Z=z
    tr = m[0][0] + m[1][1] + m[2][2]
    if tr > 0:
        s = math.sqrt(tr + 1.0) * 2
        q = (0.25 * s, (m[2][1] - m[1][2]) / s, (m[0][2] - m[2][0]) / s, (m[1][0] - m[0][1]) / s)
    elif m[0][0] > m[1][1] and m[0][0] > m[2][2]:
        s = math.sqrt(1.0 + m[0][0] - m[1][1] - m[2][2]) * 2
        q = ((m[2][1] - m[1][2]) / s, 0.25 * s, (m[0][1] + m[1][0]) / s, (m[0][2] + m[2][0]) / s)
    elif m[1][1] > m[2][2]:
        s = math.sqrt(1.0 + m[1][1] - m[0][0] - m[2][2]) * 2
        q = ((m[0][2] - m[2][0]) / s, (m[0][1] + m[1][0]) / s, 0.25 * s, (m[1][2] + m[2][1]) / s)
    else:
        s = math.sqrt(1.0 + m[2][2] - m[0][0] - m[1][1]) * 2
        q = ((m[1][0] - m[0][1]) / s, (m[0][2] + m[2][0]) / s, (m[1][2] + m[2][1]) / s, 0.25 * s)
    n = math.sqrt(sum(c * c for c in q))
    return tuple(c / n for c in q)


def _tip_state(p, frame):
    """(hub name, hub point, quat, length, tip) derived from the declared track at one frame."""
    hn, hub = hub_at(p, frame)
    tip = tip_at(p, frame)
    v = tuple(tip[i] - hub[i] for i in range(3))
    length = math.sqrt(sum(c * c for c in v))
    if length <= 0:
        raise LayerError('%s: tip on its hub %s at frame %d (zero-length arrow)' % (p['id'], hn, frame))
    return hn, hub, _aim_quat(tuple(c / length for c in v)), length, tip


def _tip_anim_keys(p):
    """Sparse rig keys [(frame, hub point, quat, length)] reproducing the tip track: union of tip key
    frames, span edges and drawn-run edges, adaptively subdivided (same span only) until linear
    interpolation of quat/length puts the built tip within TIP_TOL of the declared tip."""
    frames = set()
    for c in 'xyz':
        frames.update(int(round(k[0])) for k in p['tip_curves'][c])
    for a, b, _hn in p['hub_spans']:
        frames.update((a, b))
    for sl in p.get('tail_slides', ()):
        frames.update((sl['first'], sl['last']))
        for c in 'xyz':
            frames.update(int(round(k[0])) for k in sl['curves'][c])
    for a, b in p['drawn_runs']:
        frames.update((a, b))
    lo, hi = p['hub_spans'][0][0], p['hub_spans'][-1][1]
    frames = sorted(f for f in frames if lo <= f <= hi)
    state = {f: _tip_state(p, f) for f in frames}

    def interp_tip(fa, fb, f):
        _ha, hub_a, qa, la, _ta = state[fa]
        _hb, hub_b, qb, lb, _tb = state[fb]
        t = (f - fa) / (fb - fa)
        hub = tuple(hub_a[i] + t * (hub_b[i] - hub_a[i]) for i in range(3))   # LINEAR root location
        q = tuple(qa[i] + t * (qb[i] - qa[i]) for i in range(4))
        n = math.sqrt(sum(c * c for c in q)) or 1.0
        q = tuple(c / n for c in q)
        length = la + t * (lb - la)
        # local +X rotated by q
        d = (1 - 2 * (q[2] ** 2 + q[3] ** 2), 2 * (q[1] * q[2] + q[0] * q[3]), 2 * (q[1] * q[3] - q[0] * q[2]))
        return hub, tuple(hub[i] + length * d[i] for i in range(3))

    def jump(fa, fb):          # a hidden hub switch (no slide): location CONSTANT, never blended
        return state[fa][0] != state[fb][0] and 'slide' not in (state[fa][0], state[fb][0])

    stack = list(zip(frames, frames[1:]))
    while stack:
        fa, fb = stack.pop()
        if fb - fa <= 1 or jump(fa, fb):
            continue
        bad = False
        for f in {fa + (fb - fa) // 3, (fa + fb) // 2, fa + 2 * (fb - fa) // 3}:
            if not fa < f < fb:
                continue
            tl, tp = interp_tip(fa, fb, f)
            if math.dist(tp, tip_at(p, f)) > TIP_TOL or math.dist(tl, tail_at(p, f)) > TIP_TOL:
                bad = True
                break
        if bad:
            fm = (fa + fb) // 2
            state[fm] = _tip_state(p, fm)
            stack += [(fa, fm), (fm, fb)]
    out, prev_q = [], None
    fs = sorted(state)
    for i, f in enumerate(fs):
        _hn, hub, q, length, _tip = state[f]
        if prev_q is not None and sum(q[i2] * prev_q[i2] for i2 in range(4)) < 0:
            q = tuple(-c for c in q)          # same rotation, no long way round in the F-curve
        prev_q = q
        loc_ipo = 'CONSTANT' if i + 1 < len(fs) and jump(f, fs[i + 1]) else 'LINEAR'
        out.append((f, hub, q, length, loc_ipo))
    return out


# ------------------------------------------------------------------ head_z map arrows (U4-KIT-TIPZ)
# Head-origin datum rig, exactly as defined in unit4-build/spec-g11-fill.json geometry
# (work/u4-c1-g11-fix-redo/geometry.py DEFINITION, REV-U4-C1-G11-FIX-REDO2 right way):
#   H(t) = (hub.xy + dir*q(t)*(length-head_len), head_z(t)), shaft hub->H, cone base at H,
#   tip T = H + s_root*head_scale*head_len*u, u = normalize(H-hub) (tip is not the datum).
# q(t) is READ, not keyed: q = s_root(t)*HeadLocX_anim(t)/(length-head_len) from the anim
# Head location[0] channel, Length scale[0] evaluated-equal cross-check; both channels are
# INPUT-ONLY (stay in anim.json, plan input_only_anim, L4_anim skips exactly them, the
# builder writes replacement Length scale[0] / Head location[0] keys). Root at hub,
# rotation_mode QUATERNION, _aim_quat(u) roll, sign continuity, LINEAR normalised quat +
# Length/Head x, seed+midpoint subdivision to built Head within HEAD_Z_TOL_BUILT of H(t)
# at every integer frame of the builder span [render.frame_start, render.frame_end]
# (full unit span regardless of chunk scope). Rest pose = span-end state; the tray-seat
# gate does not apply to a head_z arrow (axis_z = H(span end).z). Items without head_z
# build exactly as before.
HEAD_Z_TOL_BUILT = 5e-5    # built Head origin vs H(t), every integer frame (TIP_TOL precedent)
HEAD_Z_TOL_PAIR = 1e-6     # Length scale[0] vs Head location[0] evaluated equality


def _finite_num(v):
    return isinstance(v, (int, float)) and not isinstance(v, bool) and math.isfinite(v)


def validate_head_z(value, span, where='head_z'):
    """Declared schema, executable: {interpolation: 'linear', keys: [[int frame, z], ...]}
    and no other subkey, frames strictly increasing and covering span -> [(frame, z)].
    Every other shape refuses by name (provenance belongs in the fill, not the spec item)."""
    if not isinstance(value, dict):
        raise LayerError('%s: must be an object {interpolation, keys}, got %r' % (where, value))
    if set(value) != {'interpolation', 'keys'}:
        raise LayerError('%s: subkeys %s != exactly [\'interpolation\', \'keys\'] '
                         '(provenance belongs in the fill derived table, not the spec item)'
                         % (where, sorted(str(k) for k in value)))
    if value['interpolation'] != 'linear':
        raise LayerError('%s.interpolation %r != \'linear\'' % (where, value['interpolation']))
    keys = value['keys']
    if not isinstance(keys, list) or not keys:
        raise LayerError('%s.keys: must be a non-empty list of [frame, z], got %r' % (where, keys))
    out = []
    for j, kv in enumerate(keys):
        w = '%s.keys[%d]' % (where, j)
        if not isinstance(kv, list) or len(kv) != 2:
            raise LayerError('%s: key must be [frame, z], got %r' % (w, kv))
        f, z = kv
        if isinstance(f, bool) or not isinstance(f, int) or f < 1:
            raise LayerError('%s: frame must be a JSON integer >= 1 (float/bool refused), got %r' % (w, f))
        if not _finite_num(z):
            raise LayerError('%s: z must be a finite number, got %r' % (w, z))
        if out and f <= out[-1][0]:
            raise LayerError('%s: key frames must strictly increase (%d then %d)' % (where, out[-1][0], f))
        out.append((f, float(z)))
    if out[0][0] > span[0] or out[-1][0] < span[1]:
        raise LayerError('%s: keys [%d, %d] do not cover builder span [%d, %d] '
                         '(no silent extrapolation)' % (where, out[0][0], out[-1][0], span[0], span[1]))
    return out


def _head_z_at(keys, f):
    """Piecewise-linear head_z(f), constant outside the key range."""
    if f <= keys[0][0]:
        return keys[0][1]
    if f >= keys[-1][0]:
        return keys[-1][1]
    lo, hi = 0, len(keys) - 1
    while hi - lo > 1:
        mid = (lo + hi) // 2
        if keys[mid][0] <= f:
            lo = mid
        else:
            hi = mid
    (f0, z0), (f1, z1) = keys[lo], keys[hi]
    return z0 + (z1 - z0) * (f - f0) / (f1 - f0)


def _channel_form(ch, where):
    """'keyed' or 'static' for one anim channel, refused by name on every other shape:
    keys=[]+value is neither (L4_anim write_keys refuses []), keyed+value is ambiguous."""
    keys = ch.get('keys')
    if keys is not None:
        if not isinstance(keys, list) or not keys:
            raise LayerError('%s: keys must be a non-empty list, or absent/null with a static '
                             'value, got %r' % (where, keys))
        if ch.get('value') is not None:
            raise LayerError('%s: keyed channel also carries value %r (one declaration, not two)'
                             % (where, ch.get('value')))
        return 'keyed'
    if not _finite_num(ch.get('value')):
        raise LayerError('%s: static channel value must be a finite number, got %r'
                         % (where, ch.get('value')))
    return 'static'


def _head_z_curve(ch, where, keyed_as_is=False):
    """Keyed anim channel -> _eval_tip_curve tuples, validated by name. keyed_as_is
    (Vector/Head scale, keyed by L4_anim write_keys) also requires hl/hr/ipo present,
    which write_keys dereferences; the input-only q pair defaults hl/hr=co, ipo=BEZIER
    (definition: _eval_tip_curve semantics, CONSTANT extrapolation)."""
    if _channel_form(ch, where) != 'keyed':
        raise LayerError('%s: must be a keyed channel (static refused), got value %r'
                         % (where, ch.get('value')))
    out = []
    for j, k in enumerate(ch['keys']):
        w = '%s.keys[%d]' % (where, j)
        if not isinstance(k, dict) or 'co' not in k:
            raise LayerError('%s: key must carry co, got %r' % (w, k))
        unk = sorted(str(x) for x in k if x not in ('co', 'hl', 'hr', 'ipo', 'h1', 'h2'))
        if unk:
            raise LayerError('%s: unknown key field(s) %s (nothing would build them)' % (w, unk))
        if keyed_as_is and not all(x in k for x in ('hl', 'hr', 'ipo')):
            raise LayerError('%s: scale channel keyed as-is by L4_anim needs hl, hr and ipo, got %s'
                             % (w, sorted(k)))
        co = k['co']
        if not (isinstance(co, list) and len(co) == 2 and all(_finite_num(c) for c in co)):
            raise LayerError('%s.co: must be [frame, value] finite numbers, got %r' % (w, co))
        hl, hr = k.get('hl', co), k.get('hr', co)
        for nm, h in (('hl', hl), ('hr', hr)):
            if not (isinstance(h, list) and len(h) == 2 and all(_finite_num(c) for c in h)):
                raise LayerError('%s.%s: must be [frame, value] finite numbers, got %r' % (w, nm, h))
        ipo = k.get('ipo', 'BEZIER')
        if ipo not in ('LINEAR', 'BEZIER', 'CONSTANT'):
            raise LayerError('%s.ipo %r not LINEAR/BEZIER/CONSTANT' % (w, ipo))
        if out and co[0] <= out[-1][0]:
            raise LayerError('%s: key frames must strictly increase (%g then %g)' % (where, out[-1][0], co[0]))
        out.append((float(co[0]), float(co[1]), [float(hl[0]), float(hl[1])],
                    [float(hr[0]), float(hr[1])], ipo))
    return out


def _head_z_disposition(channels, aid, span):
    """Declared channel disposition, executable. channels = anim channels+static.
    Head location[0] q source + Length scale[0] cross-check INPUT-ONLY (required exactly
    once, keyed, evaluated-equal <= HEAD_Z_TOL_PAIR every integer frame in span);
    Vector scale = s_root source, Head scale = head_scale source (optional, at most once
    each, keyed as-is by L4_anim, absent index = 1, uniform finite > 0 every frame);
    static-rest Head location[1,2] = 0 / Length scale[1,2] = 1 allowed as-is; every other
    rig channel (root location/rotation, any Shaft/Arrowhead channel incl. color/
    hide_render -- presence stays in the hide layer, colour in look/materials) and every
    near-miss rig owner spelling refused by name."""
    rig = {'Vector | %s' % aid: 'root', 'Length | %s' % aid: 'length',
           'Shaft | %s' % aid: 'shaft', 'Head | %s' % aid: 'headpivot',
           'Arrowhead | %s' % aid: 'head'}
    if not isinstance(channels, list):
        raise LayerError('%s head_z: anim channels must be a list (channels+static), got %r'
                         % (aid, channels))
    mine = []
    for c in channels:
        if not isinstance(c, dict):
            raise LayerError('%s head_z: anim channel entry is not an object: %r' % (aid, c))
        owner = c.get('owner')
        if owner in rig:
            mine.append(c)
        elif isinstance(owner, str):
            m = re.match(r'^(Vector|Length|Shaft|Head|Arrowhead)\s*\|\s*(.+?)\s*$', owner, re.I)
            if m and (m.group(2) == aid or m.group(2).startswith(aid + '.')):
                raise LayerError('%s: anim channel owner %r refused on a head_z arrow '
                                 '(near-miss rig owner; canonical names are %s)'
                                 % (aid, owner, sorted(rig)))
    seen = {}
    for c in mine:
        path, idx = c.get('path'), c.get('index')
        if not isinstance(path, str) or not path:
            raise LayerError('%s: anim channel %s path must be a string, got %r'
                             % (aid, c['owner'], path))
        if isinstance(idx, (list, dict)):
            raise LayerError('%s: anim channel %s %s index must be an integer, got %r'
                             % (aid, c['owner'], path, idx))
        key = (c['owner'], path, idx)
        if key in seen:
            raise LayerError('%s: duplicate anim channel %s %s[%r]' % (aid, key[0], key[1], key[2]))
        seen[key] = c
        if isinstance(idx, bool) or not isinstance(idx, int):
            raise LayerError('%s: anim channel %s %s index must be a JSON integer, got %r'
                             % (aid, c['owner'], path, idx))
        if c.get('owner_kind') is not None and c.get('owner_kind') != 'OBJECT':
            raise LayerError('%s: anim channel %s %s[%d] owner_kind %r refused on a head_z '
                             'arrow (rig objects are OBJECT)' % (aid, c['owner'], path, idx,
                                                                 c.get('owner_kind')))
        if c.get('extend') is not None and c.get('extend') != 'CONSTANT':
            raise LayerError('%s: anim channel %s %s[%d] extend %r refused on a head_z arrow '
                             '(evaluation is CONSTANT extrapolation)'
                             % (aid, c['owner'], path, idx, c.get('extend')))
    q_key = ('Head | %s' % aid, 'location', 0)
    l_key = ('Length | %s' % aid, 'scale', 0)
    for key, what in ((q_key, 'q source Head location[0]'),
                      (l_key, 'Length scale[0] cross-check')):
        if key not in seen:
            raise LayerError('%s: missing %s channel %s %s[%d] (head_z q is read from it; '
                             'a chunk scope dropping it refuses by name as missing q source)'
                             % (aid, what, key[0], key[1], key[2]))
    scale_src, static_rest = {}, []
    rest_static = {('Head | %s' % aid, 'location', 1): 0.0,
                   ('Head | %s' % aid, 'location', 2): 0.0,
                   ('Length | %s' % aid, 'scale', 1): 1.0,
                   ('Length | %s' % aid, 'scale', 2): 1.0}
    for c in mine:
        key = (c['owner'], c['path'], c['index'])
        if key in (q_key, l_key):
            continue
        role = rig[c['owner']]
        if role in ('root', 'headpivot') and c['path'] == 'scale' and c['index'] in (0, 1, 2):
            scale_src[key] = c
            continue
        if key in rest_static and _channel_form(c, '%s %s %s[%d]' % (aid, key[0], key[1], key[2])) == 'static' \
                and float(c['value']) == rest_static[key]:
            static_rest.append(key)
            continue
        raise LayerError('%s: anim channel %s %s[%d] refused on a head_z arrow '
                         '(only q-source pair input-only + Vector/Head scale keyed as-is + '
                         'static-rest Head location[1,2]=0 / Length scale[1,2]=1; presence in '
                         'hide layer, colour in look/materials)'
                         % (aid, key[0], key[1], key[2]))
    q_curve = _head_z_curve(seen[q_key], '%s Head location[0]' % aid)
    l_curve = _head_z_curve(seen[l_key], '%s Length scale[0]' % aid)
    pair_err = max(abs(_eval_tip_curve(q_curve, f) - _eval_tip_curve(l_curve, f))
                   for f in range(span[0], span[1] + 1))
    if pair_err > HEAD_Z_TOL_PAIR:
        raise LayerError('%s: Length scale[0] != Head location[0] evaluated '
                         '(max diff %.6g u > %.6g; head off the shaft end)'
                         % (aid, pair_err, HEAD_Z_TOL_PAIR))

    def scale_eval(owner):
        curves = {}
        for idx in (0, 1, 2):
            c = scale_src.get((owner, 'scale', idx))
            if c is None:
                curves[idx] = None
            elif _channel_form(c, '%s scale[%d]' % (owner, idx)) == 'keyed':
                curves[idx] = _head_z_curve(c, '%s scale[%d]' % (owner, idx), keyed_as_is=True)
            else:
                curves[idx] = float(c['value'])

        def vals_at(f):
            return [1.0 if curves[i] is None else curves[i] if isinstance(curves[i], float)
                    else _eval_tip_curve(curves[i], f) for i in (0, 1, 2)]

        def check(vals, f):
            if not all(math.isfinite(v) and v > 0 for v in vals) or max(vals) - min(vals) > 1e-9:
                raise LayerError('%s: scale %s at f%d not uniform finite > 0 '
                                 '(s_root/head_scale is one scalar)' % (owner, vals, f))
            return vals[0]
        if all(not isinstance(curves[i], list) for i in (0, 1, 2)):
            const = check(vals_at(span[0]), span[0])
            return (lambda f: const), curves
        return (lambda f: check(vals_at(f), f)), curves
    s_root, s_curves = scale_eval('Vector | %s' % aid)
    head_scale, h_curves = scale_eval('Head | %s' % aid)
    for f in range(span[0], span[1] + 1):   # uniform finite > 0 over the whole span, by name
        s_root(f)
        head_scale(f)
    seed = [int(round(k[0])) for curves in (s_curves, h_curves)
            for cv in curves.values() if isinstance(cv, list) for k in cv]
    return {'q_curve': q_curve, 'length_curve': l_curve, 'pair_max_err': pair_err,
            's_root': s_root, 'head_scale': head_scale,
            'input_only': {q_key, l_key}, 'keyed_as_is': sorted(scale_src),
            'static_rest': sorted(static_rest), 'seed_frames': seed,
            'census': {'rig_channels': len(mine), 'input_only': 2,
                       'scale_sources': len(scale_src), 'static_rest': len(static_rest)}}


def _head_z_builder_keys(hub, heads, s_roots, span, seed_frames):
    """Declared builder keying, executable: -> ([(frame, quat, x)], max_err, worst_f)
    LINEAR keys, sign-continuous, seed+midpoint subdivided until the built Head origin
    (hub + s_root(t)*x_interp(t)*R(q_interp(t))*+X, quat components LINEAR-interpolated
    then normalised) is within HEAD_Z_TOL_BUILT of H(t) at every integer frame in span.
    heads/s_roots are per-frame lists indexed f - span[0]."""
    def state(f):
        H = heads[f - span[0]]
        v = tuple(H[i] - hub[i] for i in range(3))
        dist = math.sqrt(sum(c * c for c in v))
        return H, _aim_quat(tuple(c / dist for c in v)), dist / s_roots[f - span[0]]

    frames = sorted({span[0], span[1]} | {int(f) for f in seed_frames if span[0] <= f <= span[1]})
    st = {f: state(f) for f in frames}

    def built(fa, fb, f):
        _Ha, qa, xa = st[fa]
        _Hb, qb, xb = st[fb]
        if sum(qa[i] * qb[i] for i in range(4)) < 0:
            qb = tuple(-c for c in qb)
        t = (f - fa) / (fb - fa)
        q = [qa[i] + t * (qb[i] - qa[i]) for i in range(4)]
        n = math.sqrt(sum(c * c for c in q)) or 1.0
        q = [c / n for c in q]
        d = (1 - 2 * (q[2] ** 2 + q[3] ** 2), 2 * (q[1] * q[2] + q[0] * q[3]),
             2 * (q[1] * q[3] - q[0] * q[2]))          # R(q) * +X
        x = xa + t * (xb - xa)
        return tuple(hub[i] + s_roots[f - span[0]] * x * d[i] for i in range(3))

    stack = list(zip(frames, frames[1:]))
    while stack:
        fa, fb = stack.pop()
        if fb - fa <= 1:
            continue
        if any(math.dist(built(fa, fb, f), heads[f - span[0]]) > HEAD_Z_TOL_BUILT
               for f in range(fa + 1, fb)):
            fm = (fa + fb) // 2
            st[fm] = state(fm)
            stack += [(fa, fm), (fm, fb)]
    out, prev_q = [], None
    for f in sorted(st):
        _H, q, x = st[f]
        if prev_q is not None and sum(q[i] * prev_q[i] for i in range(4)) < 0:
            q = tuple(-c for c in q)
        prev_q = q
        out.append((f, q, x))
    max_err, worst_f = 0.0, span[0]
    for (fa, qa, xa), (fb, qb, xb) in zip(out, out[1:]):
        st[fa], st[fb] = (heads[fa - span[0]], qa, xa), (heads[fb - span[0]], qb, xb)
        for f in range(fa, fb + 1):
            err = math.dist(built(fa, fb, f), heads[f - span[0]]) if fb > fa else 0.0
            if err > max_err:
                max_err, worst_f = err, f
    return out, max_err, worst_f


def _apply_head_z(p, raw, anim, span):
    """Validate + plan one head_z map arrow in place (p from plan_arrows, head_z stripped
    from p['spec'] before arrow_seat.plan_arrow / arrow_pair.spec_problems)."""
    aid = p['id']
    if anim is None or span is None:
        raise LayerError('%s head_z: anim channels and frame span must be supplied to the '
                         'plan (plan_layer passes anim.json channels+static and render span); '
                         'got anim=%s span=%s' % (aid, 'supplied' if anim is not None else None, span))
    if not (isinstance(span, (list, tuple)) and len(span) == 2
            and all(isinstance(x, int) and not isinstance(x, bool) for x in span)
            and 1 <= span[0] <= span[1]):
        raise LayerError('%s head_z: builder span must be [frame_start, frame_end] ints, got %r'
                         % (aid, span))
    span = (int(span[0]), int(span[1]))
    keys = validate_head_z(raw, span, where='%s head_z' % aid)
    disp = _head_z_disposition(anim, aid, span)
    denom = p['length'] - p['head_len']
    if denom <= 0:
        raise LayerError('%s head_z: length-head_len %.6g <= 0 (q undefined)' % (aid, denom))
    hub, dirxy = p['tail'], p['dir']
    heads, s_roots, head_scales = [], [], []
    for f in range(span[0], span[1] + 1):
        sr, hs = disp['s_root'](f), disp['head_scale'](f)
        q = sr * _eval_tip_curve(disp['q_curve'], f) / denom
        H = (hub[0] + dirxy[0] * q * denom, hub[1] + dirxy[1] * q * denom, _head_z_at(keys, f))
        dist = math.dist(H, hub)
        if not math.isfinite(dist) or dist <= 0:
            raise LayerError('%s head_z: |H-hub| = %r at f%d (u undefined)' % (aid, dist, f))
        heads.append(H)
        s_roots.append(sr)
        head_scales.append(hs)
    seed = [k[0] for k in keys] + [int(round(k[0])) for k in disp['q_curve']] + disp['seed_frames']
    bkeys, max_err, worst_f = _head_z_builder_keys(hub, heads, s_roots, span, seed)
    if max_err > HEAD_Z_TOL_BUILT:
        raise LayerError('%s head_z: built Head origin %.6g u from H(t) at f%d (> %.6g)'
                         % (aid, max_err, worst_f, HEAD_Z_TOL_BUILT))
    H_end = heads[-1]
    v = tuple(H_end[i] - hub[i] for i in range(3))
    dist_end = math.sqrt(sum(c * c for c in v))
    p.update(head_z=keys, head_z_span=span, input_only_anim=disp['input_only'],
             head_z_anim_keys=bkeys, head_z_max_err=max_err,
             quat=_aim_quat(tuple(c / dist_end for c in v)),
             axis_z=H_end[2], rest_x=dist_end / s_roots[-1],
             s_root_end=s_roots[-1], head_scale_end=head_scales[-1],
             rest_frame=span[1], rest_dir=tuple(c / dist_end for c in v))
    return p


def _factor_keys(raw, where, lo_exclusive=0.0, hi=None):
    """[[frame, factor], ...] sparse LINEAR factor keys, frames strictly increasing."""
    if not isinstance(raw, list) or not raw:
        raise LayerError('%s: must be a non-empty list of [frame, factor]' % where)
    out = []
    for j, kv in enumerate(raw):
        w = '%s[%d]' % (where, j)
        if not isinstance(kv, list) or len(kv) != 2:
            raise LayerError('%s: key must be [frame, factor], got %r' % (w, kv))
        f = _frame(kv[0], w)
        v = _S._num(kv[1], w + ' factor', positive=True)
        if v <= lo_exclusive or (hi is not None and v > hi):
            raise LayerError('%s: factor %.6g outside (%g, %s]' % (w, v, lo_exclusive, hi))
        if out and f <= out[-1][0]:
            raise LayerError('%s: frames must strictly increase' % where)
        out.append((f, float(v)))
    return out


def _factor_at(keys, frame):
    if frame <= keys[0][0]:
        return keys[0][1]
    for (fa, va), (fb, vb) in zip(keys, keys[1:]):
        if frame <= fb:
            return va + (vb - va) * (frame - fa) / (fb - fa)
    return keys[-1][1]


def _plan_tip_extras(e, aid, where, spans, runs):
    """U6-ARROW-EXTRAS optional tip extras, each refused by name on a malformed shape:
    pin {offset/radius/nucleus_offset/nucleus_radius/material/scale_keys} -- target ball +
    nucleus beyond the tip on the arrow axis (v5g Pin/Nucleus), scale_keys = screen-size
    factor over time; edge {shaft_d/head_len/head_base_d/material/names/drawn_runs} -- dark
    outline shaft+head slightly larger than the arrow (Mean shaft/tip edge, MF6 fade in
    anim colour); exit_shrink {keys} -- radius/head shrink factor exit (house mean);
    screen_floor_px -- shaft diameter floor on screen by driver (MF12)."""
    out = {}
    lo, hi = spans[0][0], spans[-1][1]
    if 'screen_floor_px' in e:
        v = _S._num(e.get('screen_floor_px'), aid + ' screen_floor_px', positive=True)
        if v < SHAFT_FLOOR_MIN_PX or v > 4.0:
            raise LayerError('%s screen_floor_px %.6g outside [%.3g, 4] px floor band'
                             % (aid, v, SHAFT_FLOOR_MIN_PX))
        out['screen_floor_px'] = float(v)
    if 'pin' in e:
        pin = e['pin']
        if not isinstance(pin, dict):
            raise LayerError('%s.pin: must be an object, got %r' % (aid, pin))
        _keys_problems(pin, PIN_KEYS, aid + '.pin')
        if set(pin) != PIN_KEYS:
            raise LayerError('%s.pin: keys %s != %s' % (aid, sorted(pin), sorted(PIN_KEYS)))
        q = {k: float(_S._num(pin.get(k), '%s pin %s' % (aid, k), positive=True))
             for k in ('offset', 'radius', 'nucleus_offset', 'nucleus_radius')}
        if q['nucleus_radius'] >= q['radius']:
            raise LayerError('%s pin: nucleus_radius %.6g not smaller than radius %.6g'
                             % (aid, q['nucleus_radius'], q['radius']))
        if q['nucleus_offset'] <= q['offset']:
            raise LayerError('%s pin: nucleus_offset %.6g not beyond offset %.6g'
                             % (aid, q['nucleus_offset'], q['offset']))
        q['material'] = _name(pin.get('material'), aid + ' pin')
        q['scale_keys'] = _factor_keys(pin.get('scale_keys'), aid + '.pin.scale_keys')
        if q['scale_keys'][0][0] > runs[0][0] or q['scale_keys'][-1][0] < runs[-1][1]:
            raise LayerError('%s pin scale_keys [%d, %d] do not cover drawn runs [%d, %d]'
                             % (aid, q['scale_keys'][0][0], q['scale_keys'][-1][0],
                                runs[0][0], runs[-1][1]))
        out['pin'] = q
    if 'edge' in e:
        edge = e['edge']
        if not isinstance(edge, dict):
            raise LayerError('%s.edge: must be an object, got %r' % (aid, edge))
        _keys_problems(edge, EDGE_KEYS, aid + '.edge')
        if set(edge) != EDGE_KEYS:
            raise LayerError('%s.edge: keys %s != %s' % (aid, sorted(edge), sorted(EDGE_KEYS)))
        q = {k: float(_S._num(edge.get(k), '%s edge %s' % (aid, k), positive=True))
             for k in ('shaft_d', 'head_len', 'head_base_d')}
        q['material'] = _name(edge.get('material'), aid + ' edge')
        nm = edge.get('names')
        if not isinstance(nm, dict) or set(nm) != {'shaft', 'head'}:
            raise LayerError('%s.edge.names: must be {shaft, head}, got %r' % (aid, nm))
        q['names'] = {k: _name(nm.get(k), '%s edge %s' % (aid, k)) for k in ('shaft', 'head')}
        if q['names']['shaft'] == q['names']['head']:
            raise LayerError('%s edge: shaft and head names identical %r' % (aid, q['names']['shaft']))
        eruns = []
        raw = edge.get('drawn_runs')
        if not isinstance(raw, list) or not raw:
            raise LayerError('%s.edge.drawn_runs: non-empty list of [first, last]' % aid)
        for j, r in enumerate(raw):
            w = '%s.edge.drawn_runs[%d]' % (aid, j)
            if not isinstance(r, list) or len(r) != 2:
                raise LayerError('%s: run must be [first, last]' % w)
            a, b = _frame(r[0], w), _frame(r[1], w)
            if b < a or a < lo or b > hi:
                raise LayerError('%s: run [%d, %d] outside hub_spans [%d, %d]' % (w, a, b, lo, hi))
            if eruns and a <= eruns[-1][1]:
                raise LayerError('%s: runs overlap or out of order' % w)
            eruns.append((a, b))
        q['drawn_runs'] = eruns
        out['edge'] = q
    if 'exit_shrink' in e:
        ex = e['exit_shrink']
        if not isinstance(ex, dict) or set(ex) != {'keys'}:
            raise LayerError('%s.exit_shrink: must be {keys: [[frame, factor], ...]}, got %r' % (aid, ex))
        keys = _factor_keys(ex.get('keys'), aid + '.exit_shrink.keys', hi=1.0)
        if keys[0][1] != 1.0:
            raise LayerError('%s exit_shrink: first factor %.6g != 1 (shrink starts at full size)'
                             % (aid, keys[0][1]))
        if any(b > a for (_f, a), (_g, b) in zip(keys, keys[1:])):
            raise LayerError('%s exit_shrink: factors must not increase' % aid)
        if keys[-1][1] >= 1.0 or keys[-1][0] > runs[-1][1] or keys[0][0] < runs[0][0]:
            raise LayerError('%s exit_shrink keys [%d, %d] must shrink inside drawn runs [%d, %d]'
                             % (aid, keys[0][0], keys[-1][0], runs[0][0], runs[-1][1]))
        out['exit_shrink'] = {'keys': keys}
    return out


def _plan_tip_item(e, hubs, where, owners=None, names=None, head_dims=None, extra_keys=frozenset()):
    """One tip-arrow item -> plan (shared by tip_arrows and the mean arrow, U5-ARCS-DASHES)."""
    if not isinstance(e, dict):
        raise LayerError('%s: tip arrow entry is not a dict' % where)
    if 'head_z' in e:
        raise LayerError('%s %s: head_z on a tip arrow refused (head_z is a map_arrows '
                         'head-origin datum; a tip arrow declares tip_keys)' % (where, e.get('id')))
    _keys_problems(e, TIP_ITEM_KEYS | set(extra_keys), where)
    aid = e.get('id')
    if not isinstance(aid, str) or not aid.strip():
        raise LayerError('%s: id missing' % where)
    shaft_d = _S._num(e.get('shaft_d'), aid + ' shaft_d', positive=True)
    spans_raw = e.get('hub_spans')
    if not isinstance(spans_raw, list) or not spans_raw:
        raise LayerError('%s: hub_spans must be a non-empty list of [first, last, hub]' % aid)
    spans = []
    for j, sp in enumerate(spans_raw):
        w = '%s.hub_spans[%d]' % (aid, j)
        if not isinstance(sp, list) or len(sp) != 3:
            raise LayerError('%s: span must be [first, last, hub], got %r' % (w, sp))
        a, b = _frame(sp[0], w), _frame(sp[1], w)
        if b < a:
            raise LayerError('%s: span last %d before first %d' % (w, b, a))
        if not isinstance(sp[2], str) or sp[2] not in hubs:
            raise LayerError('%s: hub %r is not declared in sets.hubs %s' % (w, sp[2], sorted(hubs)))
        spans.append((a, b, sp[2]))
    slides = []
    sl_raw = e.get('tail_slides', [])
    if not isinstance(sl_raw, list):
        raise LayerError('%s: tail_slides must be a list of {first, last, keys}, got %r' % (aid, sl_raw))
    for j, sl in enumerate(sl_raw):
        w = '%s.tail_slides[%d]' % (aid, j)
        if not isinstance(sl, dict):
            raise LayerError('%s: slide must be {first, last, keys}, got %r' % (w, sl))
        _keys_problems(sl, TAIL_SLIDE_KEYS, w)
        a, b = _frame(sl.get('first'), w + '.first'), _frame(sl.get('last'), w + '.last')
        if b < a:
            raise LayerError('%s: slide last %d before first %d' % (w, b, a))
        k = sl.get('keys')
        if not isinstance(k, dict) or set(k) != {'x', 'y', 'z'}:
            raise LayerError('%s: keys must be {x, y, z} sparse key lists, got %r'
                             % (w, sorted(k) if isinstance(k, dict) else k))
        slides.append({'first': a, 'last': b,
                       'curves': {c: _tip_curve(k[c], '%s.keys.%s' % (w, c)) for c in 'xyz'}})
    # spans and slides tile the life contiguously; a slide sits exactly between two spans
    pieces = sorted([(a, b, 'span', hn) for a, b, hn in spans] + [(s_['first'], s_['last'], 'slide', s_)
                                                                 for s_ in slides], key=lambda t: t[0])
    for (a0, b0, k0, v0), (a1, b1, k1, v1) in zip(pieces, pieces[1:]):
        if a1 != b0 + 1:
            raise LayerError('%s: hub_spans/tail_slides must be contiguous (piece ends %d, next starts %d; '
                             'a gap or overlap leaves the tail hub undefined)' % (aid, b0, a1))
        if k0 == 'slide' and k1 == 'slide':
            raise LayerError('%s: two tail slides [%d, %d] and [%d, %d] back to back (a slide runs from one '
                             'span hub to the next)' % (aid, a0, b0, a1, b1))
    spans = sorted(spans)
    if pieces[0][2] == 'slide' or pieces[-1][2] == 'slide':
        raise LayerError('%s: a tail slide must sit between two hub spans (life starts/ends on a hub)' % aid)
    for i2, (a, b, k, v) in enumerate(pieces):
        if k != 'slide':
            continue
        prev_hn, next_hn = pieces[i2 - 1][3], pieces[i2 + 1][3]
        for c_i, c in enumerate('xyz'):
            cv = v['curves'][c]
            for which, fr, want in (('first', a - 1, hubs[prev_hn][c_i]), ('last', b + 1, hubs[next_hn][c_i])):
                key = cv[0] if which == 'first' else cv[-1]
                if key[0] != fr or abs(key[1] - want) > 1e-6:
                    raise LayerError('%s.tail_slides[%d].keys.%s: %s key must sit on %s at frame %d (%.9g), '
                                     'got (%g, %.9g) -- the slide leaves/lands exactly on the span hub'
                                     % (aid, slides.index(v), c, which, prev_hn if which == 'first' else next_hn,
                                        fr, want, key[0], key[1]))
                if not all(a - 1 <= kk[0] <= b + 1 for kk in cv):
                    raise LayerError('%s.tail_slides[%d].keys.%s: key outside [%d, %d]'
                                     % (aid, slides.index(v), c, a - 1, b + 1))
    runs_raw = e.get('drawn_runs')
    if not isinstance(runs_raw, list) or not runs_raw:
        raise LayerError('%s: drawn_runs must be a non-empty list of [first, last]' % aid)
    runs = []
    for j, r in enumerate(runs_raw):
        w = '%s.drawn_runs[%d]' % (aid, j)
        if not isinstance(r, list) or len(r) != 2:
            raise LayerError('%s: run must be [first, last], got %r' % (w, r))
        a, b = _frame(r[0], w), _frame(r[1], w)
        if b < a or a < min(x[0] for x in spans) or b > max(x[1] for x in spans):
            raise LayerError('%s: drawn run [%d, %d] outside hub_spans coverage [%d, %d]'
                             % (w, a, b, spans[0][0], spans[-1][1]))
        if runs and a <= runs[-1][1]:
            raise LayerError('%s: drawn_runs overlap or out of order' % w)
        runs.append((a, b))
    tk = e.get('tip_keys')
    if not isinstance(tk, dict) or set(tk) != {'x', 'y', 'z'}:
        raise LayerError('%s: tip_keys must be {x, y, z} sparse key lists, got %r'
                         % (aid, sorted(tk) if isinstance(tk, dict) else tk))
    curves = {c: _tip_curve(tk[c], '%s.tip_keys.%s' % (aid, c)) for c in 'xyz'}
    drawn = lambda f: any(ra <= f <= rb for ra, rb in runs)   # noqa: E731
    for (a0, b0, hn0), (a1, b1, hn1) in zip(spans, spans[1:]):
        if a1 == b0 + 1 and hn0 != hn1 and drawn(b0) and drawn(a1):
            raise LayerError('%s: tail hub changes %s -> %s between drawn frames %d and %d with no declared '
                             'tail_slides entry (the tail would jump %.4g u in one frame; slide it as the '
                             'reference does, or switch while hidden)'
                             % (aid, hn0, hn1, b0, a1, math.dist(hubs[hn0], hubs[hn1])))
    p = {'id': aid, 'kind': 'tip', 'shaft_d': shaft_d, 'hub_spans': spans, 'drawn_runs': runs,
         'tail_slides': slides,
         'tip_curves': curves, 'hub_points': {hn: tuple(hubs[hn]) for _a, _b, hn in spans},
         'material': plan_material(e, where + ' ' + aid),
         'names': names or {'root': 'Vector | %s' % aid, 'length': 'Length | %s' % aid,
                   'shaft': 'Shaft | %s' % aid, 'headpivot': 'Headpivot | %s' % aid,
                   'head': 'Head | %s' % aid},
         'spec': dict(e), 'overlap': None}
    # head from the kit standard, capped by the shortest drawn length (head_dims' 35% rule), so the
    # cone is one world size for the whole unit and never longer than its arrow on a drawn frame
    min_len = min(_tip_state(p, f)[3] for a, b in runs for f in range(a, b + 1))
    if head_dims is not None:   # declared measured head (mean arrow): both dims or neither, checked by caller
        p['head_len'], p['head_base_d'] = head_dims
    else:
        p['head_len'], p['head_base_d'] = _S.standard_head(shaft_d, min_len)
    p['min_drawn_length'] = min_len
    extras = _plan_tip_extras(e, aid, where, spans, runs)
    p.update(extras)
    if 'pin' in extras:
        p['names']['pin'] = 'Pin | %s' % aid
        p['names']['nucleus'] = 'Nucleus | %s' % aid
    if 'edge' in extras:
        if extras['edge']['shaft_d'] <= shaft_d:
            raise LayerError('%s edge shaft_d %.6g not larger than shaft_d %.6g (edge must outline it)'
                             % (aid, extras['edge']['shaft_d'], shaft_d))
        p['names']['edge_shaft'] = extras['edge']['names']['shaft']
        p['names']['edge_head'] = extras['edge']['names']['head']
    rest = runs[-1][1]
    hn, hub, q, length, tip = _tip_state(p, rest)
    p.update(hub=hn, tail=hub, quat=q, length=length, rest_frame=rest,
             dir=tuple((tip[i] - hub[i]) / length for i in range(3)),
             axis_z=hub[2], surface_z=hub[2], clearance=0.0)
    p['anim_keys'] = _tip_anim_keys(p)
    return p


def plan_tip_arrows(arrows, hubs, owners=None):
    """arrows.tip_arrows.items -> tip plans. Multi-hub units only: hub_spans name declared hubs."""
    ta = arrows['tip_arrows'] if 'tip_arrows' in arrows else None
    if ta is None:
        return []
    if hubs is None:
        raise LayerError('arrows.tip_arrows: hub_spans need named hubs (sets.hubs); a single-hub unit '
                         'declares map_arrows with story angles')
    _refuse_todo(ta, 'arrows.tip_arrows', owners)
    _keys_problems(ta, {'items'}, 'arrows.tip_arrows')
    items = ta.get('items')
    if not isinstance(items, list) or not items:
        raise LayerError('arrows.tip_arrows.items: must be a non-empty list of tip arrow entries')
    return [_plan_tip_item(e, hubs, 'tip_arrows.items[%d]' % i, owners) for i, e in enumerate(items)]

AXIS_DASH_ITEM_KEYS = {'id', 'start', 'end', 'dash_px', 'gap_px', 'phase_px', 'width_px',
                       'material', 'color', 'alpha_keys', 'drawn_runs'}
AXIS_DASH_FLOOR_PX = 1.5   # Hadi Dec 24 23:02: solid lines never below ~1.5 px


def plan_axis_dashes(arrows, owners=None):
    """arrows.axis_dashes.items -> GN screen-dash plans (U6-AXIS-DASH, MF13).

    One object per dashed axis line, FA-J32 'SZ Screen Dash' group
    (origin-grid/stability/dashes/gn_screen_dash.py): dash/gap constant ON
    SCREEN, more dashes as the camera nears, no long breaks. NOT kit/ink_dash
    (object-space ink for printed surfaces). Width is screen-constant too,
    floored at AXIS_DASH_FLOOR_PX by the radius driver at build time.
    Every declared key is consumed or refused by name."""
    ad = arrows.get('axis_dashes') if isinstance(arrows, dict) else None
    if ad is None:
        return []
    _refuse_todo(ad, 'arrows.axis_dashes', owners)
    _keys_problems(ad, {'items'}, 'arrows.axis_dashes')
    items = ad.get('items')
    if not isinstance(items, list) or not items:
        raise LayerError('arrows.axis_dashes.items: must be a non-empty list of axis dash entries')
    out, seen = [], set()
    for i, e in enumerate(items):
        where = 'axis_dashes.items[%d]' % i
        if not isinstance(e, dict):
            raise LayerError('%s: axis dash entry is not a dict' % where)
        _keys_problems(e, AXIS_DASH_ITEM_KEYS, where)
        aid = e.get('id')
        if not isinstance(aid, str) or not aid.strip() or aid in seen:
            raise LayerError('%s: id missing or duplicate %r' % (where, aid))
        seen.add(aid)
        start, end = _vec(e.get('start'), 3, where + '.start'), _vec(e.get('end'), 3, where + '.end')
        if math.dist(start, end) <= 0:
            raise LayerError('%s %s: start == end (zero-length axis)' % (where, aid))
        nums = {}
        try:
            for k in ('dash_px', 'gap_px', 'width_px'):
                nums[k] = _S._num(e.get(k), '%s %s' % (aid, k), positive=True)
            nums['phase_px'] = _S._num(e.get('phase_px'), aid + ' phase_px')
        except ValueError as ex:
            raise LayerError(str(ex))
        color = _vec(e.get('color'), 4, where + '.color')
        if any(c < 0 or c > 1 for c in color):
            raise LayerError('%s %s: color %r outside 0..1' % (where, aid, color))
        runs_raw = e.get('drawn_runs')
        if not isinstance(runs_raw, list) or not runs_raw:
            raise LayerError('%s %s: drawn_runs must be a non-empty list of [first, last]' % (where, aid))
        runs = []
        for r in runs_raw:
            if not isinstance(r, list) or len(r) != 2:
                raise LayerError('%s %s: drawn run must be [first, last], got %r' % (where, aid, r))
            a, b = _frame(r[0], where), _frame(r[1], where)
            if b < a or (runs and a <= runs[-1][1]):
                raise LayerError('%s %s: drawn_runs overlap/out of order at [%d, %d]' % (where, aid, a, b))
            runs.append((a, b))
        ak_raw = e.get('alpha_keys')
        if not isinstance(ak_raw, list) or not ak_raw:
            raise LayerError('%s %s: alpha_keys must be a non-empty list of [frame, alpha]' % (where, aid))
        ak = []
        for k in ak_raw:
            if not isinstance(k, list) or len(k) != 2:
                raise LayerError('%s %s: alpha key must be [frame, alpha], got %r' % (where, aid, k))
            f = _frame(k[0], where)
            try:
                v = _S._num(k[1], aid + ' alpha')
            except ValueError as ex:
                raise LayerError(str(ex))
            if v < 0 or v > 1 or (ak and f <= ak[-1][0]):
                raise LayerError('%s %s: alpha key [%r, %r] out of range/order' % (where, aid, k[0], k[1]))
            ak.append((f, v))
        out.append(dict(id=aid, kind='axis_dash', start=start, end=end, material=_name(e.get('material'), where),
                        color=color, alpha_keys=ak, drawn_runs=runs,
                        names={'line': 'Axis dash | %s' % aid, 'start': 'Axis dash | %s | start' % aid,
                               'end': 'Axis dash | %s | end' % aid, 'mid': 'Axis dash | %s | mid' % aid},
                        spec=dict(e), **nums))
    return out

# ------------------------------------------------------------------ bend passage (U5-ARCS-DASHES)
# arcs: one quadratic-Bezier GN curve per tip arrow, from_hub -> control -> tip. The control
# point morphs from the from-tip midpoint (curve == the straight shaft: invisible hand-off)
# to control_hub over bend_keys [[frame, s]] (s 0 -> 1 monotone), so the curve leaves the
# distant hub along the common direction and arrives at the tip along the local direction.
# dashes: straight from_hub -> tip GN screen-constant dash sets (FA-J32 group, moving end
# empty keyed on the tip track). glow_runs: a short tube segment travelling a declared
# centre track, aimed at the tip. mean_arrow: a tip-rig arrow with declared measured head
# dims and builder-keyed colours. common: the from->to hub tube growing with grow_keys.
ARC_ITEM_KEYS = {'id', 'from_hub', 'control_hub', 'bend_keys', 'drawn_runs', 'material', 'color_keys'}
COMMON_KEYS = {'from_hub', 'to_hub', 'radius', 'material', 'grow_keys', 'color_keys', 'drawn_runs'}
DASH_ITEM_KEYS = {'id', 'from_hub', 'dash_px', 'gap_px', 'phase_px', 'width_px', 'material',
                  'color_keys', 'alpha_keys', 'drawn_runs'}
GLOW_ITEM_KEYS = {'id', 'from_hub', 'length', 'material', 'center_keys', 'color_keys', 'drawn_runs'}
MEAN_KEYS = {'id', 'shaft_d', 'head_len', 'head_base_d', 'material', 'hub_spans', 'tip_keys',
             'drawn_runs', 'shaft_color_keys', 'head_color_keys',
             'pin', 'edge', 'exit_shrink', 'screen_floor_px'}


def _runs(raw, where):
    if not isinstance(raw, list) or not raw:
        raise LayerError('%s: drawn_runs must be a non-empty list of [first, last]' % where)
    runs = []
    for r in raw:
        if not isinstance(r, list) or len(r) != 2:
            raise LayerError('%s: run must be [first, last], got %r' % (where, r))
        a, b = _frame(r[0], where), _frame(r[1], where)
        if b < a or (runs and a <= runs[-1][1]):
            raise LayerError('%s: drawn_runs overlap/out of order at [%d, %d]' % (where, a, b))
        runs.append((a, b))
    return runs


def _color_keys(raw, where):
    if not isinstance(raw, list) or not raw:
        raise LayerError('%s: color_keys must be a non-empty list of [frame, [r, g, b, a]]' % where)
    out = []
    for k in raw:
        if not isinstance(k, list) or len(k) != 2:
            raise LayerError('%s: color key must be [frame, [r, g, b, a]], got %r' % (where, k))
        f = _frame(k[0], where)
        c = _vec(k[1], 4, where + '.color')
        if any(v < 0 or v > 4 for v in c[:3]) or not 0 <= c[3] <= 1:
            raise LayerError('%s: color %r outside rgb 0..4 / alpha 0..1 (v7 emission colours exceed 1)'
                             % (where, c))
        if out and f <= out[-1][0]:
            raise LayerError('%s: color key frames not strictly increasing (%d then %d)' % (where, out[-1][0], f))
        out.append((f, c))
    return out


def _alpha_keys(raw, where):
    if not isinstance(raw, list) or not raw:
        raise LayerError('%s: alpha_keys must be a non-empty list of [frame, alpha]' % where)
    out = []
    for k in raw:
        if not isinstance(k, list) or len(k) != 2:
            raise LayerError('%s: alpha key must be [frame, alpha], got %r' % (where, k))
        f = _frame(k[0], where)
        try:
            v = _S._num(k[1], where + ' alpha')
        except ValueError as ex:
            raise LayerError(str(ex))
        if v < 0 or v > 1 or (out and f <= out[-1][0]):
            raise LayerError('%s: alpha key %r out of range/order' % (where, k))
        out.append((f, v))
    return out


CURVE_ARC_ITEM_KEYS = {'id', 'points', 'radius', 'material', 'drawn_runs', 'color_keys'}


def plan_curve_arcs(arrows, owners=None):
    """arrows.curve_arcs.items -> static curve-tube plans (U6-ARCS): one Blender CURVE object
    per item, POLY spline through the declared world points (identity transform, world space),
    bevel radius, Object.color sparse keys, CONSTANT hide_render outside drawn_runs. For arcs
    that are neither tip-tied bend curves (arcs) nor screen dashes: Unit 6's 48 baked chord
    segments are 4 static groups of 12, so 4 curve objects replace them (intended entries
    declare the 48 removed + 4 gen_only). Every declared key is consumed or refused by name."""
    sec = arrows.get('curve_arcs') if isinstance(arrows, dict) else None
    if sec is None:
        return []
    _refuse_todo(sec, 'arrows.curve_arcs', owners)
    _keys_problems(sec, {'items'}, 'arrows.curve_arcs')
    items = sec.get('items')
    if not isinstance(items, list) or not items:
        raise LayerError('arrows.curve_arcs.items: must be a non-empty list of curve arc entries')
    out, seen = [], set()
    for i, e in enumerate(items):
        where = 'curve_arcs.items[%d]' % i
        if not isinstance(e, dict):
            raise LayerError('%s: curve arc entry is not a dict' % where)
        _keys_problems(e, CURVE_ARC_ITEM_KEYS, where)
        aid = e.get('id')
        if not isinstance(aid, str) or not aid.strip() or aid in seen:
            raise LayerError('%s: id missing or duplicate %r' % (where, aid))
        seen.add(aid)
        raw_pts = e.get('points')
        if not isinstance(raw_pts, list) or len(raw_pts) < 2:
            raise LayerError('%s %s: points must be a list of at least 2 world points' % (where, aid))
        pts = [_vec(q, 3, '%s %s points[%d]' % (where, aid, j)) for j, q in enumerate(raw_pts)]
        for a, b in zip(pts, pts[1:]):
            if math.dist(a, b) <= 0:
                raise LayerError('%s %s: consecutive points coincide %r (zero-length segment)'
                                 % (where, aid, list(a)))
        try:
            radius = _S._num(e.get('radius'), aid + ' radius', positive=True)
        except ValueError as ex:
            raise LayerError(str(ex))
        out.append(dict(id=aid, kind='curve_arc', points=pts, radius=radius,
                        material=_name(e.get('material'), where),
                        drawn_runs=_runs(e.get('drawn_runs'), where + ' ' + aid),
                        color_keys=_color_keys(e.get('color_keys'), where + ' ' + aid),
                        names={'line': 'Arc | %s' % aid}, spec=dict(e)))
    return out


def _bend_keys(raw, where, runs):
    if not isinstance(raw, list) or len(raw) < 2:
        raise LayerError('%s: bend_keys must be [[frame, s], ...] with at least the two ends' % where)
    out = []
    for k in raw:
        if not isinstance(k, list) or len(k) != 2:
            raise LayerError('%s: bend key must be [frame, s], got %r' % (where, k))
        f = _frame(k[0], where)
        try:
            s = _S._num(k[1], where + ' bend s')
        except ValueError as ex:
            raise LayerError(str(ex))
        if s < 0 or s > 1 or (out and (f <= out[-1][0] or s < out[-1][1])):
            raise LayerError('%s: bend key %r out of range/order (s monotone 0 -> 1)' % (where, k))
        out.append((f, s))
    if out[0][1] != 0.0 or out[-1][1] != 1.0:
        raise LayerError('%s: bend_keys must start at s=0 (straight) and land at s=1, got %r..%r'
                         % (where, out[0], out[-1]))
    if not any(a <= out[0][0] and out[-1][0] <= b for a, b in runs):
        raise LayerError('%s: bend [%d, %d] outside drawn_runs %s (the bend happens while drawn)'
                         % (where, out[0][0], out[-1][0], runs))
    return out


def _hub_name(v, hubs, where):
    if not isinstance(v, str) or v not in hubs:
        raise LayerError('%s: hub %r is not declared in sets.hubs %s' % (where, v, sorted(hubs)))
    return v


def _bend_items(arrows, key, owners):
    sec = arrows.get(key)
    if sec is None:
        return None
    _refuse_todo(sec, 'arrows.' + key, owners)
    if not isinstance(sec, dict):
        raise LayerError('arrows.%s must be an object {items: [...]}, got %r' % (key, sec))
    return sec


def plan_bend(arrows, hubs, tip_plans, owners=None):
    """arrows.arcs/dashes/glow_runs/mean_arrow -> bend plans. Multi-hub tip units only: every
    arc/dash/glow id names a tip arrow (its tip track and shaft_d are the single source);
    a declared piece with no tip arrow, a duplicate, or a malformed value refuses by name."""
    out = dict(arcs=[], common=None, dashes=[], glow=[], mean=None)
    if not any(k in arrows for k in BEND_KEYS):
        return out
    if hubs is None:
        raise LayerError('arrows.%s: bend pieces need named hubs (sets.hubs) and tip_arrows'
                         % [k for k in BEND_KEYS if k in arrows])
    by_id = {p['id']: p for p in tip_plans}
    sec = _bend_items(arrows, 'arcs', owners)
    if sec is not None:
        _keys_problems(sec, {'items', 'common'}, 'arrows.arcs')
        items = sec.get('items')
        if not isinstance(items, list) or not items:
            raise LayerError('arrows.arcs.items: must be a non-empty list of arc entries')
        seen = set()
        for i, e in enumerate(items):
            where = 'arcs.items[%d]' % i
            if not isinstance(e, dict):
                raise LayerError('%s: arc entry is not a dict' % where)
            _keys_problems(e, ARC_ITEM_KEYS, where)
            aid = e.get('id')
            if aid not in by_id or aid in seen:
                raise LayerError('%s: id %r is not a tip arrow id or is duplicate (tips %s)'
                                 % (where, aid, sorted(by_id)))
            seen.add(aid)
            runs = _runs(e.get('drawn_runs'), where + ' ' + aid)
            out['arcs'].append(dict(
                id=aid, kind='arc', tip=by_id[aid],
                from_hub=_hub_name(e.get('from_hub'), hubs, where),
                control_hub=_hub_name(e.get('control_hub'), hubs, where),
                bend_keys=_bend_keys(e.get('bend_keys'), where + ' ' + aid, runs),
                drawn_runs=runs, material=_name(e.get('material'), where),
                color_keys=_color_keys(e.get('color_keys'), where + ' ' + aid),
                names={'line': 'Arc | %s' % aid, 'start': 'Arc | %s | start' % aid,
                       'mid': 'Arc | %s | mid' % aid, 'end': 'Arc | %s | end' % aid},
                spec=dict(e)))
        com = sec.get('common')
        if com is not None:
            if not isinstance(com, dict):
                raise LayerError('arrows.arcs.common: must be an object, got %r' % (com,))
            _keys_problems(com, COMMON_KEYS, 'arrows.arcs.common')
            runs = _runs(com.get('drawn_runs'), 'arcs.common')
            try:
                radius = _S._num(com.get('radius'), 'common radius', positive=True)
            except ValueError as ex:
                raise LayerError(str(ex))
            out['common'] = dict(
                kind='common', from_hub=_hub_name(com.get('from_hub'), hubs, 'arcs.common'),
                to_hub=_hub_name(com.get('to_hub'), hubs, 'arcs.common'), radius=radius,
                grow_keys=_bend_keys(com.get('grow_keys'), 'arcs.common', runs),
                drawn_runs=runs, material=_name(com.get('material'), 'arcs.common'),
                color_keys=_color_keys(com.get('color_keys'), 'arcs.common'),
                names={'line': 'Common run', 'root': 'Common run | root'}, spec=dict(com))
    sec = _bend_items(arrows, 'dashes', owners)
    if sec is not None:
        _keys_problems(sec, {'items'}, 'arrows.dashes')
        items = sec.get('items')
        if not isinstance(items, list) or not items:
            raise LayerError('arrows.dashes.items: must be a non-empty list of dash entries')
        seen = set()
        for i, e in enumerate(items):
            where = 'dashes.items[%d]' % i
            if not isinstance(e, dict):
                raise LayerError('%s: dash entry is not a dict' % where)
            _keys_problems(e, DASH_ITEM_KEYS, where)
            aid = e.get('id')
            if aid not in by_id or aid in seen:
                raise LayerError('%s: id %r is not a tip arrow id or is duplicate' % (where, aid))
            seen.add(aid)
            nums = {}
            try:
                for k in ('dash_px', 'gap_px', 'width_px'):
                    nums[k] = _S._num(e.get(k), '%s %s' % (aid, k), positive=True)
                nums['phase_px'] = _S._num(e.get('phase_px'), aid + ' phase_px')
            except ValueError as ex:
                raise LayerError(str(ex))
            if nums['width_px'] < AXIS_DASH_FLOOR_PX:
                raise LayerError('%s %s: width_px %.3g below the %.3g px solid-line floor (Hadi Dec 24 23:02)'
                                 % (where, aid, nums['width_px'], AXIS_DASH_FLOOR_PX))
            out['dashes'].append(dict(
                id=aid, kind='dash', tip=by_id[aid],
                from_hub=_hub_name(e.get('from_hub'), hubs, where),
                drawn_runs=_runs(e.get('drawn_runs'), where + ' ' + aid),
                material=_name(e.get('material'), where),
                color_keys=_color_keys(e.get('color_keys'), where + ' ' + aid),
                alpha_keys=_alpha_keys(e.get('alpha_keys'), where + ' ' + aid),
                names={'line': 'Dash | %s' % aid, 'start': 'Dash | %s | start' % aid,
                       'end': 'Dash | %s | end' % aid, 'mid': 'Dash | %s | mid' % aid},
                spec=dict(e), **nums))
    sec = _bend_items(arrows, 'glow_runs', owners)
    if sec is not None:
        _keys_problems(sec, {'items'}, 'arrows.glow_runs')
        items = sec.get('items')
        if not isinstance(items, list) or not items:
            raise LayerError('arrows.glow_runs.items: must be a non-empty list of glow entries')
        seen = set()
        for i, e in enumerate(items):
            where = 'glow_runs.items[%d]' % i
            if not isinstance(e, dict):
                raise LayerError('%s: glow entry is not a dict' % where)
            _keys_problems(e, GLOW_ITEM_KEYS, where)
            aid = e.get('id')
            if aid not in by_id or aid in seen:
                raise LayerError('%s: id %r is not a tip arrow id or is duplicate' % (where, aid))
            seen.add(aid)
            ck = e.get('center_keys')
            if not isinstance(ck, dict) or set(ck) != {'x', 'y', 'z'}:
                raise LayerError('%s %s: center_keys must be {x, y, z} sparse key lists' % (where, aid))
            try:
                length = _S._num(e.get('length'), aid + ' glow length', positive=True)
            except ValueError as ex:
                raise LayerError(str(ex))
            out['glow'].append(dict(
                id=aid, kind='glow', tip=by_id[aid], length=length,
                from_hub=_hub_name(e.get('from_hub'), hubs, where),
                center_curves={c: _tip_curve(ck[c], '%s.center_keys.%s' % (where, c)) for c in 'xyz'},
                drawn_runs=_runs(e.get('drawn_runs'), where + ' ' + aid),
                material=_name(e.get('material'), where),
                color_keys=_color_keys(e.get('color_keys'), where + ' ' + aid),
                names={'line': 'Glow run | %s' % aid, 'root': 'Glow run | %s | root' % aid},
                spec=dict(e)))
    mean = arrows.get('mean_arrow')
    if mean is not None:
        _refuse_todo(mean, 'arrows.mean_arrow', owners)
        if not isinstance(mean, dict):
            raise LayerError('arrows.mean_arrow must be an object, got %r' % (mean,))
        _keys_problems(mean, MEAN_KEYS, 'arrows.mean_arrow')
        if mean.get('id') in by_id or not isinstance(mean.get('id'), str) or not mean['id'].strip():
            raise LayerError('arrows.mean_arrow: id %r missing or already a tip arrow id' % (mean.get('id'),))
        try:
            head_dims = (_S._num(mean.get('head_len'), 'mean head_len', positive=True),
                         _S._num(mean.get('head_base_d'), 'mean head_base_d', positive=True))
        except ValueError as ex:
            raise LayerError(str(ex))
        p = _plan_tip_item(mean, hubs, 'mean_arrow', owners,
                           names={'root': 'Vector | mean', 'length': 'Length | mean',
                                  'shaft': 'Mean • shaft', 'headpivot': 'Headpivot | mean',
                                  'head': 'Mean • head'},
                           head_dims=head_dims,
                           extra_keys={'head_len', 'head_base_d', 'shaft_color_keys', 'head_color_keys'})
        p['shaft_color_keys'] = _color_keys(mean.get('shaft_color_keys'), 'mean_arrow shaft')
        p['head_color_keys'] = _color_keys(mean.get('head_color_keys'), 'mean_arrow head')
        out['mean'] = p
    return out


def bend_s(bend_keys, frame):
    """Bend/grow profile s at frame (LINEAR between keys, CONSTANT outside)."""
    if frame <= bend_keys[0][0]:
        return bend_keys[0][1]
    if frame >= bend_keys[-1][0]:
        return bend_keys[-1][1]
    for (fa, sa), (fb, sb) in zip(bend_keys, bend_keys[1:]):
        if fa <= frame <= fb:
            return sa + (sb - sa) * (frame - fa) / (fb - fa)
    return bend_keys[-1][1]


def arc_points(p, hubs, frame):
    """(start, control, end) world points of an arc plan at frame: start on from_hub, end on
    the tip track, control morphing from the start-end midpoint to control_hub by bend s."""
    start = tuple(hubs[p['from_hub']])
    end = tip_at(p['tip'], frame)
    s = bend_s(p['bend_keys'], frame)
    mid = tuple((start[i] + end[i]) / 2 for i in range(3))
    ctrl = tuple(hubs[p['control_hub']])
    return start, tuple(mid[i] + s * (ctrl[i] - mid[i]) for i in range(3)), end


def arc_curve_point(p, hubs, frame, t):
    """Quadratic Bezier point of an arc plan at frame, parameter t in [0, 1]."""
    a, c, b = arc_points(p, hubs, frame)
    u = 1 - t
    return tuple(u * u * a[i] + 2 * u * t * c[i] + t * t * b[i] for i in range(3))


def plan_arrows(arrows, boats_map, grid_origin, scope=None, owners=None, hubs=None, anim=None, span=None):
    """-> list of arrow plans {id, kind, names, tail, dir, length, shaft_d, head_len, head_base_d, axis_z, overlap}.
    scope: the chunk's SCOPE.json (None for a full build); see chunk_zero_map_ok.
    hubs (KIT-MULTI-HUB): None = single hub at grid_origin ('Hub | tray'; behaviour unchanged). {name: point} = named
    hubs: each entry's "hub" names its hub (may be omitted only when one hub is declared); "hub" is taken off the
    entry before the world_sizing/arrow_pair entry rules (they know no hub) and the plan carries it as plan["hub"].
    head_z (U4-KIT-TIPZ): a map item may declare head_z; it is stripped before plan_arrow/spec_problems
    (plan['spec'] without it, plan['head_z'] the validated keys) and needs anim (anim.json
    channels+static, the q source) and span ([render.frame_start, render.frame_end]) supplied --
    head_z without them refuses by name. plan_layer passes both."""
    if not isinstance(arrows, dict):
        raise LayerError('arrows.json must be an object, got %r' % (arrows,))
    _refuse_todo(arrows.get('map_arrows'), 'arrows.map_arrows', owners)
    _refuse_todo(arrows.get('history_axis'), 'arrows.history_axis', owners)
    _refuse_todo(arrows.get('history_axis_placement'), 'arrows.history_axis_placement', owners)
    _keys_problems(arrows, ARROWS_KEYS | DOC_KEYS, 'arrows.json')
    _doc_problems(arrows, 'arrows.json')
    out, seen = [], set()
    hub = grid_origin
    ma = arrows.get('map_arrows')
    plan_axis_dashes(arrows, owners)   # validated here too: a malformed axis_dashes never rides along silently
    plan_curve_arcs(arrows, owners)    # same for curve_arcs (U6-ARCS)
    if ma is None and 'tip_arrows' not in arrows and arrows.get('axis_dashes') is not None:
        if arrows.get('history_axis') or arrows.get('history_axis_placement'):
            raise LayerError('arrows.history_axis without map_arrows: history rods seat on the tray hub')
        episode_problems(arrows.get('overlap_episodes', None), [], owners)
        declared_arrow_children(arrows, [])
        return []
    if ma is None and 'tip_arrows' in arrows:
        if arrows.get('history_axis') or arrows.get('history_axis_placement'):
            raise LayerError('arrows.history_axis without map_arrows: history rods seat on the tray hub; '
                             'a tip-only unit declares no history axis')
        out = plan_tip_arrows(arrows, hubs, owners)
        bend = plan_bend(arrows, hubs, out, owners)   # validated here; _plan_multi carries the plans
        if bend['mean'] is not None:
            out = out + [bend['mean']]
        bad = material_owner_problems(out)
        if bad:
            raise LayerError('; '.join(bad))
        episode_problems(arrows.get('overlap_episodes', None), out, owners)
        declared_arrow_children(arrows, out)
        return out
    if not isinstance(ma, dict):
        raise LayerError('arrows.map_arrows missing (arrows.json declares the layer)')
    _keys_problems(ma, MAP_KEYS, 'arrows.map_arrows')
    dfl = ma.get('defaults') or {}
    _keys_problems(dfl, {'seat', 'sizing'}, 'arrows.map_arrows.defaults')
    _keys_problems(dfl.get('seat') or {}, {'surface', 'surface_z', 'hub_z'}, 'arrows.map_arrows.defaults.seat')
    surf = (dfl.get('seat') or {}).get('surface')
    if surf is not None and surf != 'tray':
        raise LayerError('arrows.map_arrows.defaults.seat.surface %r: the kit seats heads on the tray floor '
                         '(surface_z) and builds no other surface; another name would be silently dropped' % (surf,))
    items = ma.get('items')
    zero_map = chunk_zero_map_ok(scope, items, boats_map)
    if not isinstance(items, list) or (not items and not zero_map):
        raise LayerError('arrows.map_arrows.items: must be a non-empty list of arrow entries')
    hz = ((ma.get('defaults') or {}).get('seat') or {}).get('hub_z')
    if hubs is None and hz is not None and abs(_S._num(hz, 'map_arrows.defaults.seat.hub_z') - hub[2]) > _S.TOL_SEAT:
        raise LayerError('map_arrows.defaults.seat.hub_z %.6g != grid origin z %.6g (grid not at the hub: one hub, '
                         'grid master instance at exactly the same point)' % (hz, hub[2]))
    if boats_map is None and not zero_map:
        raise LayerError('boats_map.json missing (map arrow directions come from the story angles)')
    if not zero_map and not isinstance(boats_map, dict):
        raise LayerError('boats_map.json must be an object, got %r' % (boats_map,))
    if not zero_map:
        _refuse_todo(boats_map.get('boats'), 'boats_map.boats', owners)
        if not isinstance(boats_map.get('boats'), list):
            raise LayerError('boats_map.boats must be a list, got %r' % (boats_map.get('boats'),))
    boats = {}
    for b in ([] if zero_map else boats_map['boats']):
        if not isinstance(b, dict) or not isinstance(b.get('boat'), str):
            raise LayerError('boats_map.boats: entry without boat name: %r' % (b,))
        _keys_problems(b, {'boat', 'angle_deg', 'length'}, 'boats_map.boats[%s]' % b['boat'])
        if b['boat'] in boats:
            raise LayerError('boats_map.boats: duplicate boat %r' % b['boat'])
        boats[b['boat']] = b
    for i, e0 in enumerate(items):
        e = _entry_wo_hub(e0, hubs)
        has_head_z = isinstance(e, dict) and 'head_z' in e
        head_z_raw = e['head_z'] if has_head_z else None
        if has_head_z:   # strip before plan_arrow/spec_problems (hub-strip precedent)
            e = {k: e[k] for k in e if k != 'head_z'}
        p = _plan_entry(e, 'map_arrows.items[%d]' % i, owners)
        aid = p['id']
        if aid in seen:
            raise LayerError('%s: duplicate arrow id' % aid)
        seen.add(aid)
        hub, hx = _arrow_hub(e0, aid, hubs, grid_origin)
        if hubs is not None and hz is not None and abs(_S._num(hz, 'map_arrows.defaults.seat.hub_z') - hub[2]) > _S.TOL_SEAT:
            raise LayerError('%s: map_arrows.defaults.seat.hub_z %.6g != %s z %.6g (one hub_z default cannot seat '
                             'arrows on hubs at different heights; drop it, each arrow rides its own hub)'
                             % (aid, hz, hx['hub'], hub[2]))
        if not has_head_z and abs(p['axis_z'] - hub[2]) > _S.TOL_SEAT:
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
        dsz = (dfl.get('seat') or {}).get('surface_z')
        if dsz is not None and abs(_S._num(dsz, 'defaults.seat.surface_z') - float(e['surface_z'])) > TOL_GEOM:
            raise LayerError('%s: surface_z %.6g != map_arrows.defaults.seat.surface_z %.6g (one tray floor)'
                             % (aid, e['surface_z'], dsz))
        if dfl.get('sizing') is not None and dfl['sizing'] != e.get('sizing'):
            raise LayerError('%s: sizing %r != map_arrows.defaults.sizing %r' % (aid, e.get('sizing'), dfl['sizing']))
        a = math.radians(ang)
        plan = dict(p, **hx, spec=dict(e), kind='map', material=plan_material(e, 'map_arrows.items[%d] %s' % (i, aid)), names=arrow_names(aid, 'map'), tail=(hub[0], hub[1], hub[2]),
                    dir=(math.cos(a), math.sin(a), 0.0), length=float(e['length']), shaft_d=float(e['shaft_d']),
                    overlap=e['overlap'], surface_z=float(e['surface_z']), clearance=float(e.get('clearance', 0.0)))
        if has_head_z:
            _apply_head_z(plan, head_z_raw, anim, span)
        out.append(plan)
    extra = sorted(set(boats) - seen)
    if extra:
        raise LayerError('boats_map has boats with no map arrow: %s' % extra)
    pl = arrows.get('history_axis_placement') or {}
    hist = arrows.get('history_axis') or []
    if not isinstance(hist, list) or not isinstance(pl, dict):
        raise LayerError('arrows.history_axis must be a list and history_axis_placement a dict')
    hid = [e.get('id') for e in hist if isinstance(e, dict)]
    extra_pl = sorted(str(k) for k in pl if k not in hid)
    if extra_pl:
        raise LayerError('history_axis_placement has entries with no history_axis arrow: %s (nothing would build them)'
                         % extra_pl)
    for i, e0 in enumerate(hist):
        if isinstance(e0, dict) and 'head_z' in e0:
            raise LayerError('history_axis[%d] %s: head_z on a history arrow refused '
                             '(head_z is a map_arrows head-origin datum)' % (i, e0.get('id')))
        e = _entry_wo_hub(e0, hubs)
        p = _plan_entry(e, 'history_axis[%d]' % i, owners)
        aid = p['id']
        if aid in seen:
            raise LayerError('%s: duplicate arrow id' % aid)
        seen.add(aid)
        hub, hx = _arrow_hub(e0, aid, hubs, grid_origin)
        if abs(p['axis_z'] - hub[2]) > _S.TOL_SEAT:
            raise LayerError('%s: planned axis z %.6g != hub z %.6g (the history axis lies on the grid Y line and rides '
                             'the SAME hub height as the boat arrows and the grid; fix shaft_d/surface_z/clearance in '
                             'the spec)' % (aid, p['axis_z'], hub[2]))
        se = pl.get(aid)
        if not isinstance(se, dict):
            raise LayerError('%s: history_axis_placement entry missing' % aid)
        _keys_problems(se, {'start', 'end'}, 'arrows.history_axis_placement[%s]' % aid)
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
        out.append(dict(p, **hx, spec=dict(e), kind='history', material=plan_material(e, 'history_axis[%d] %s' % (i, aid)),
                        names=arrow_names(aid, 'history'), tail=(s[0], s[1], p['axis_z']),
                        dir=((t[0] - s[0]) / L, (t[1] - s[1]) / L, 0.0), length=float(e['length']),
                        shaft_d=float(e['shaft_d']), overlap=e['overlap'], surface_z=float(e['surface_z']),
                        clearance=float(e.get('clearance', 0.0))))
    tips = plan_tip_arrows(arrows, hubs, owners)
    for p in tips:
        if p['id'] in seen:
            raise LayerError('%s: duplicate arrow id' % p['id'])
        seen.add(p['id'])
        out.append(p)
    bend = plan_bend(arrows, hubs, tips, owners)
    if bend['mean'] is not None:
        if bend['mean']['id'] in seen:
            raise LayerError('%s: duplicate arrow id' % bend['mean']['id'])
        out.append(bend['mean'])
    bad = material_owner_problems(out)
    if bad:
        raise LayerError('; '.join(bad))
    episode_problems(arrows.get('overlap_episodes', None), out, owners)
    declared_arrow_children(arrows, out)   # refuse malformed arrow children at plan time
    return out


def _entry_wo_hub(e, hubs):
    """Multi mode: the entry without "hub" (world_sizing.plan_arrow and arrow_pair.spec_problems refuse unknown keys,
    and plan['spec'] feeds arrow_pair.check_unit_arrows). Single mode: the entry itself, untouched."""
    if hubs is None or not isinstance(e, dict) or 'hub' not in e:
        return e
    return {k: e[k] for k in e if k != 'hub'}


def _arrow_hub(e, aid, hubs, grid_origin):
    """-> (hub point, extra plan keys). Single mode: the one hub, the plan gains no key (byte-identical). Multi mode:
    the named hub (e is the raw entry, "hub" still in it)."""
    if hubs is None:      # single mode untouched: a declared "hub" is refused by world_sizing (unknown arrow spec key)
        return grid_origin, {}
    hn = e['hub'] if 'hub' in e else None
    if hn is None:
        if len(hubs) != 1:
            raise LayerError('%s: no "hub" -- this unit declares hubs %s, every arrow names the hub its tail sits on'
                             % (aid, sorted(hubs)))
        hn = next(iter(hubs))
    if not isinstance(hn, str) or hn not in hubs:
        raise LayerError('%s: hub %r is not declared in sets.hubs %s' % (aid, hn, sorted(hubs)))
    return hubs[hn], {'hub': hn}


def episode_problems(eps, plans, owners=None):
    """arrows.overlap_episodes is a declared list the layer itself does not build (an episode shrink is keyed in
    anim.json and judged by world_sizing): when present it must be filled and each entry must name a boat arrow whose
    overlap timing is 'episode' -- a declared episode with no such arrow would be silently dropped."""
    if eps is None:
        return
    _refuse_todo(eps, 'arrows.overlap_episodes', owners)
    if not isinstance(eps, list):
        raise LayerError('arrows.overlap_episodes must be a list of {id, ...}, got %r' % (eps,))
    by = {p['id']: p for p in plans if p['kind'] == 'map'}
    for k, ep in enumerate(eps):
        aid = ep.get('id') if isinstance(ep, dict) else None
        p = by.get(aid)
        if p is None or not isinstance(p.get('overlap'), dict) or p['overlap'].get('timing') != 'episode':
            raise LayerError('arrows.overlap_episodes[%d] %r: no boat arrow with overlap timing "episode" '
                             '(declare it in that arrow\'s overlap, or remove the episode)' % (k, aid))


def plan_grid(sets, owners=None):
    g = (sets or {}).get('grid')
    if g is None:
        return None
    _refuse_todo(g.get('instance'), 'sets.grid.instance', owners)
    ins = g['instance']
    origin = _vec(ins.get('origin'), 3, 'sets.grid.instance.origin') if isinstance(ins.get('name'), str) and ins.get('name').strip() else None
    return _grid_entry(ins, 'sets.grid.instance', origin, GRID_KEYS_SINGLE, 'U3 hub grid (G1)')


GRID_KEYS_SINGLE = ('name', 'origin', 'size', 'appear', 'leave', 'pulses', 'reason', 'level', 'z_axis', 'z_axis_reason',
                    'axes')
GRID_KEYS_MULTI = ('name', 'hub', 'size', 'appear', 'leave', 'pulses', 'reason', 'level', 'z_axis', 'z_axis_reason', 'env',
                   'axes')
# 'axes' (U4-KIT-GRID-AXES, Dec 26 2026, Unit 4 NE-1): optional {leave, exit: "shrink", exit_len, reason} -- the grid's two
# principal (axis) lines get their own lifetime and a shrink exit, drawn by a second object from the same linked master
# (grid_asset AXES window). Absent: the plan dict has no 'axes' key and the build is exactly as before.


def _grid_entry(ins, where, origin, keys, default_reason, hub=None, env=None):
    """One grid window -> plan dict. Single mode (sets.grid.instance): origin read from the entry, kit hub HUB_NAME,
    env GRID_ENV -- messages and result exactly as before KIT-MULTI-HUB. Multi mode (sets.grids[k]): origin = the named
    hub's point (never a second copy), env declared per grid."""
    name = ins.get('name')
    if not isinstance(name, str) or not name.strip():
        raise LayerError('%s.name missing' % where)
    if isinstance(ins.get('size'), (list, tuple)):
        raise LayerError('%s.size %r: the kit master grid has ONE scale (unit grid x size, world axes, '
                         'square; grid_asset.Occurrence size = L) -- a v6 [width, height] rectangle is not the kit grid'
                         % (where, ins.get('size'),))
    size = _S._num(ins.get('size'), '%s.size' % where, positive=True)
    ap, lv = ins.get('appear'), ins.get('leave')
    for k, v in (('appear', ap), ('leave', lv)):
        if isinstance(v, bool) or not isinstance(v, int):
            raise LayerError('%s.%s must be an int frame, got %r' % (where, k, v))
    pulses = ins.get('pulses', [])
    if not isinstance(pulses, list) or any(isinstance(w, bool) or not isinstance(w, int) for w in pulses):
        raise LayerError('%s.pulses must be a list of int word frames (grid_asset.Occurrence pulses: '
                         'the ring peaks after each word), got %r' % (where, pulses[:3] if isinstance(pulses, list) else pulses,))
    for k in ins:
        if k not in keys:
            raise LayerError('%s: unknown key %r' % (where, k))
    level = _S._num(ins.get('level', 1.0), '%s.level' % where, positive=True)
    if level > 1.0:
        raise LayerError('%s.level %.6g > 1 (level is the calm alpha cap, 0 < level <= 1)' % (where, level))
    if not ap < lv:
        raise LayerError('%s: appear %d must be before leave %d' % (where, ap, lv))
    # Story order (Hadi, Dec 26 2026 01:02, "We haven't started the z axis"): whether this grid draws a Z
    # axis is decided per grid by where the narration introduces the third direction -- never a kit default.
    za = ins.get('z_axis')
    if not isinstance(za, bool):
        raise LayerError('%s.z_axis must be true or false (does the story introduce the Z axis '
                         'while this grid is on screen? a kit default never decides it), got %r' % (where, za,))
    zr = ins.get('z_axis_reason')
    if not isinstance(zr, str) or not zr.strip():
        raise LayerError('%s.z_axis_reason missing: name the narration line that introduces '
                         '(or has not yet introduced) the Z axis' % where)
    g = dict(name=name, origin=origin, size=size, appear=ap, leave=lv, pulses=list(pulses), level=level,
             z_axis=za, reason=str(ins.get('reason', default_reason)))
    if hub is not None:
        g['hub'], g['env'] = hub, env
    if 'axes' in ins:
        ax = ins['axes']
        if not isinstance(ax, dict):
            raise LayerError('%s.axes must be an object {leave, exit, exit_len, reason}, got %r' % (where, ax))
        g['axes'] = dict(ax)
    try:                       # the kit's own event rules (open+exit fit, every pulse inside the event) at plan time
        _occurrence(g, hub or HUB_NAME, env or GRID_ENV)
    except AssertionError as e:
        raise LayerError('%s fails the kit grid event rules: %s' % (where, e))
    return g


# ---- KIT-MULTI-HUB (Dec 26, 2026): named hubs, one kit master grid instance per window on its hub ----
# Unit 5 (inside the computer) has two origins: 'Hub | local' (O) and 'Hub | distant' (FAR). sets.json declares
#   "hubs":  {"Hub | local": [x, y, z], "Hub | distant": [x, y, z]}
#   "grids": [{name, hub, size, appear, leave, pulses, level, env, z_axis, z_axis_reason, reason}, ...]
#   "z_story_frame": <first GEN frame the narration has introduced the Z axis> | null (never, while these grids show)
# One grid entry = one window = one grid_asset.Occurrence on its hub (unique name). Windows on the SAME hub never
# overlap; windows on different hubs may (a slide between spaces). No mid-window Z pop-in: a grid's z_axis is for its
# whole window and only allowed when the window opens at/after z_story_frame (story order); a Z axis that must appear
# mid-window is the scene's own axis asset growing, with the grid keeping z_axis false (Unit 4 precedent).
# Absent "hubs"/"grids": single mode (sets.grid, the one 'Hub | tray'), byte-identical to before.
MULTI_KEYS = ('hubs', 'grids', 'z_story_frame')


def is_multi(sets):
    return isinstance(sets, dict) and any(k in sets for k in MULTI_KEYS)


def _dup_keys(path, where):
    """json.load keeps the LAST of two equal keys silently: a duplicated hub name would vanish. Refuse by name."""
    def hook(pairs):
        seen = set()
        for k, _ in pairs:
            if k in seen:
                raise LayerError('%s: duplicate key %r in %s (json keeps only the last; one name, one hub)'
                                 % (where, k, path))
            seen.add(k)
        return dict(pairs)
    if os.path.exists(path):
        json.load(open(path), object_pairs_hook=hook)


def plan_hubs(sets, owners=None):
    """sets.hubs -> {name: point} in spec order. Refuses by name: grid and hubs/grids together, missing/empty/non-object
    hubs, a name not 'Hub | <space>', a non-finite point, two hubs at one point."""
    if 'grid' in sets:
        raise LayerError('sets.json declares both "grid" (single hub) and %s (named hubs): one hub model per unit'
                         % sorted(k for k in MULTI_KEYS if k in sets))
    _refuse_todo(sets.get('hubs'), 'sets.hubs', owners)
    hubs = sets.get('hubs')
    if not isinstance(hubs, dict) or not hubs:
        raise LayerError('sets.hubs must be a non-empty object {"Hub | <space>": [x, y, z]} (sets.grids/z_story_frame '
                         'declare named hubs), got %r' % (hubs,))
    out = {}
    for name, pt in hubs.items():
        if not isinstance(name, str) or not name.startswith('Hub | ') or not name[6:].strip():
            raise LayerError('sets.hubs: hub name %r must be "Hub | <space>"' % (name,))
        out[name] = _vec(pt, 3, 'sets.hubs[%s]' % name)
    names = list(out)
    for i, a in enumerate(names):
        for b in names[i + 1:]:
            if math.dist(out[a], out[b]) <= 1e-6:
                raise LayerError('sets.hubs: %r and %r are the same point %s (two names, one origin)'
                                 % (a, b, list(out[a])))
    return out


def plan_grids(sets, hubs, owners=None):
    import grid_asset as G
    _refuse_todo(sets.get('grids'), 'sets.grids', owners)
    gl = sets.get('grids')
    if not isinstance(gl, list) or not gl:
        raise LayerError('sets.grids must be a non-empty list of grid windows (one per window, each on its hub), got %r'
                         % (gl,))
    if 'z_story_frame' not in sets:
        raise LayerError('sets.z_story_frame missing: the first GEN frame the narration has introduced the Z axis, '
                         'or null if it is never introduced while these grids show (story order, per unit)')
    zs = sets['z_story_frame']
    if zs is not None and (isinstance(zs, bool) or not isinstance(zs, int)):
        raise LayerError('sets.z_story_frame must be an int frame or null, got %r' % (zs,))
    out = []
    for k, ins in enumerate(gl):
        where = 'sets.grids[%d]' % k
        if not isinstance(ins, dict):
            raise LayerError('%s: grid window is not an object' % where)
        if 'origin' in ins:
            raise LayerError('%s: "origin" refused -- a grid sits on its hub; the origin is sets.hubs[hub] (one copy)'
                             % where)
        hub = ins.get('hub')
        if not isinstance(hub, str) or hub not in hubs:
            raise LayerError('%s: hub %r is not declared in sets.hubs %s' % (where, hub, sorted(hubs)))
        env = ins.get('env')
        if not isinstance(env, str) or env not in G.ENVS:
            raise LayerError('%s: env %r must be one of %s (picks base alphas and the Z variant per grid)'
                             % (where, env, list(G.ENVS)))
        reason = ins.get('reason')
        if not isinstance(reason, str) or not reason.strip():
            raise LayerError('%s: reason missing (why this grid shows in this window)' % where)
        g = _grid_entry(ins, where, hubs[hub], GRID_KEYS_MULTI, reason, hub=hub, env=env)
        if g['z_axis'] and (zs is None or g['appear'] < zs):
            raise LayerError('%s %s: z_axis true but the window opens at %d, before the story introduces the Z axis '
                             '(z_story_frame %r): nothing appears before the story introduces it -- keep z_axis false '
                             'and let the scene\'s axis asset grow Z' % (where, g['name'], g['appear'], zs))
        out.append(g)
    names = [g['name'] for g in out]
    dup = sorted({n for n in names if names.count(n) > 1})
    if dup:
        raise LayerError('sets.grids: duplicate grid names %s (each window is its own Occurrence object)' % dup)
    for i, a in enumerate(out):
        for b in out[i + 1:]:
            ea = max(a['leave'], a.get('axes', {}).get('leave', a['leave']))   # an AXES window extends the drawn span
            eb = max(b['leave'], b.get('axes', {}).get('leave', b['leave']))
            if a['hub'] == b['hub'] and a['appear'] <= eb and b['appear'] <= ea:
                raise LayerError('sets.grids: %s [%d-%d] and %s [%d-%d] overlap on %s (one grid per hub at a time; '
                                 'overlap only across hubs, at a slide)' % (a['name'], a['appear'], ea,
                                                                            b['name'], b['appear'], eb, a['hub']))
    return out


def hubs_fill_problems(d, hubs):
    """Multi mode: spec-hub-fill.json "hubs" == sets.hubs exactly (same names, same points within 1e-6)."""
    p = os.path.join(os.path.dirname(os.path.abspath(d)), HUB_FILL)
    if not os.path.exists(p):
        raise LayerError('%s missing next to the spec dir (%s): named hubs are read from the reviewed hub fill at '
                         'build time, never from sets.json alone' % (HUB_FILL, p))
    _dup_keys(p, HUB_FILL)
    try:
        fh = json.load(open(p))['hubs']
    except (KeyError, TypeError, ValueError) as e:
        raise LayerError('%s: "hubs" unreadable (%s)' % (p, e))
    if not isinstance(fh, dict):
        raise LayerError('%s: "hubs" must be an object {name: point}, got %r' % (HUB_FILL, fh))
    if set(fh) != set(hubs):
        raise LayerError('%s hubs %s != sets.hubs %s (one set of named hubs)' % (HUB_FILL, sorted(fh), sorted(hubs)))
    for n, pt in hubs.items():
        q = _vec(fh[n], 3, '%s hubs[%s]' % (HUB_FILL, n))
        if math.dist(q, pt) > 1e-6:
            raise LayerError('sets.hubs[%s] %s != %s hubs[%s] %s (hub not at the reviewed point)'
                             % (n, list(pt), HUB_FILL, n, list(q)))


def _anim_and_span(d):
    """(anim channels+static, [frame_start, frame_end]) for head_z planning, from the spec
    dir's anim.json/render.json. Missing/malformed -> (None/malformed, None) so a head_z
    item refuses by name naming the missing input; units without head_z are unaffected
    (their anim/render are judged by their own layers, as before)."""
    anim = _load(d, 'anim')
    if anim is None:
        channels = None
    elif isinstance(anim, dict) and isinstance(anim.get('channels', []), list) \
            and isinstance(anim.get('static', []), list):
        channels = anim.get('channels', []) + anim.get('static', [])
    else:
        channels = anim
    render = _load(d, 'render')
    span = None
    if isinstance(render, dict):
        fs, fe = render.get('frame_start'), render.get('frame_end')
        if isinstance(fs, int) and not isinstance(fs, bool) and isinstance(fe, int) and not isinstance(fe, bool):
            span = (fs, fe)
    return channels, span


def _layer_input_only(plans):
    out = set()
    for p in plans:
        out |= p.get('input_only_anim', set())
    return out


def _plan_multi(d, sets, arrows, owners):
    _dup_keys(os.path.join(d, 'sets.json'), 'sets.json')
    hubs = plan_hubs(sets, owners)
    grids = plan_grids(sets, hubs, owners)
    hubs_fill_problems(d, hubs)
    if arrows is None:          # grid-only unit: the grids still build on their hubs (no arrows, no leaders)
        if _load(d, 'leaders') is not None:
            raise LayerError('leaders.json without arrows.json: the layer is declared by arrows.json')
        plans, children, leaders, axis, curve_arcs = [], [], [], [], []
        bend = dict(arcs=[], common=None, dashes=[], glow=[], mean=None)
    else:
        anim_ch, span = _anim_and_span(d)
        plans = plan_arrows(arrows, _load(d, 'boats_map'), None, scope=_load(d, 'SCOPE'), owners=owners, hubs=hubs, anim=anim_ch, span=span)
        children = declared_arrow_children(arrows, plans)
        leaders = plan_leaders(_load(d, 'leaders'), owners)
        axis = plan_axis_dashes(arrows, owners)
        curve_arcs = plan_curve_arcs(arrows, owners)
        bend = plan_bend(arrows, hubs, [p for p in plans if p['kind'] == 'tip'
                                       and 'shaft_color_keys' not in p], owners)
    used = {g['hub'] for g in grids} | {p['hub'] for p in plans} | \
        {hn for p in plans for _a, _b, hn in p.get('hub_spans', [])} | \
        {p[k] for p in bend['arcs'] + bend['dashes'] + bend['glow'] for k in ('from_hub', 'control_hub') if k in p} | \
        ({bend['common']['from_hub'], bend['common']['to_hub']} if bend['common'] else set())
    unused = [h for h in hubs if h not in used]
    if unused:
        raise LayerError('sets.hubs %s: no grid window and no arrow on it (a declared hub nothing builds on)' % unused)
    return dict(hub=None, grid=None, hubs=hubs, grids=grids, arrows=plans, arrow_children=children,
                leaders=leaders, axis_dashes=axis, bend=bend, curve_arcs=curve_arcs,
                input_only_anim=_layer_input_only(plans))
# ---- end KIT-MULTI-HUB plan ----


LEADER_LISTS = ('items', 'more_items')          # every list here is BUILT (review finding 1: more_items was dropped)
LEADER_OWNED_ELSEWHERE = {'print': 'the B033 photo print (P5b) -- U3-PHOTO-REEXPOSE, not a leader'}
LEADER_ITEM_KEYS = {'id', 'from', 'to', 'radius', 'shadow', 'enter', 'exit', 'material'}   # leader_rig fields + look route (exit: U4-KIT-LEADER-EXIT)


def plan_leaders(leaders, owners=None):
    """-> every leader to build, items then more_items (the galleon leader lives in more_items). Refuses by name: an
    unknown top-level key (would be silently dropped), duplicate ids across both lists, an item key the builder does
    not consume ('colour' included: leader_rig never read it -- the look route is `material`, a name the assets library
    carries, v6 e.g. 'Map | carrack | line'), a missing material, defaults the kit rig cannot honour."""
    if leaders is None:
        return []
    if not isinstance(leaders, dict):
        raise LayerError('leaders.json must be an object')
    _keys_problems(leaders, set(LEADER_LISTS) | set(LEADER_OWNED_ELSEWHERE) | DOC_KEYS | {'defaults'}, 'leaders.json')
    _doc_problems(leaders, 'leaders.json')
    dfl = leaders.get('defaults') or {}
    _keys_problems(dfl, {'shadow', 'constraint', 'keys'}, 'leaders.defaults')
    dkeys = dfl.get('keys')
    if dkeys is not None and not (isinstance(dkeys, str)
                                  and (dkeys == 'none' or dkeys.startswith('none ') or dkeys.startswith('none ('))):
        raise LayerError('leaders.defaults.keys %r: the kit leader rig keys nothing (Stretch To, shadow off); '
                         'only "none" (with its reason) can be honoured, anything else would be silently '
                         'dropped' % (dkeys,))
    if dfl.get('shadow', False) is not False or dfl.get('constraint', 'STRETCH_TO') != 'STRETCH_TO':
        raise LayerError('leaders.defaults %r: the kit leader rig is Stretch To with shadow off (P4); other defaults '
                         'cannot be built' % ({k: dfl.get(k) for k in ('shadow', 'constraint')},))
    out = []
    for lst in LEADER_LISTS:
        v = leaders.get(lst, [])
        _refuse_todo(v, 'leaders.' + lst, owners)
        if not isinstance(v, list):
            raise LayerError('leaders.%s must be a list' % lst)
        for k, it in enumerate(v):
            where = 'leaders.%s[%d]' % (lst, k)
            if not isinstance(it, dict) or not isinstance(it.get('id'), str) or not it['id'].strip():
                raise LayerError('%s: leader without id' % where)
            unk = sorted(str(x) for x in it if x not in LEADER_ITEM_KEYS)
            if unk:
                raise LayerError('%s %s: key(s) %s not consumed by the leader builder (look comes from `material`; a '
                                 'declared value with no build route is refused, never dropped)' % (where, it['id'], unk))
            if 'material' not in it:
                raise LayerError('%s %s: material missing (a leader without one renders default grey and its fade has '
                                 'no material to act on)' % (where, it['id']))
            _name(it['material'], '%s %s.material' % (where, it['id']))
            out.append(it)
    ids = [it['id'] for it in out]
    dup = sorted({i for i in ids if ids.count(i) > 1})
    if dup:
        raise LayerError('leaders: duplicate ids across items/more_items %s' % dup)
    return out


HUB_FILL = 'spec-hub-fill.json'    # the reviewed hub measurement (U3-HUB-HEIGHT[-2]) next to the spec dir


def hub_fill_problems(d, origin):
    """The hub is read at build time from the unit's reviewed hub fill (<unit>-build/spec-hub-fill.json hub.point),
    never hard-coded: the grid origin the spec carries must equal it (two copies that disagree are refused by name).
    Called only for a unit that declares arrows (Unit 1/2 have no arrows layer); for such a unit a MISSING fill is
    refused by name (review finding 4: the cross-check used to vanish silently and a shifted hub planned)."""
    p = os.path.join(os.path.dirname(os.path.abspath(d)), HUB_FILL)
    if not os.path.exists(p):
        raise LayerError('%s missing next to the spec dir (%s): a unit declaring arrows reads its hub from the '
                         'reviewed hub fill at build time, never from sets.json alone' % (HUB_FILL, p))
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
    if arrows is None and is_multi(_load(d, 'sets')):
        return _plan_multi(d, _load(d, 'sets'), None, todo_owners(d))
    if arrows is None:
        if _load(d, 'leaders') is not None:
            raise LayerError('leaders.json without arrows.json: the layer is declared by arrows.json')
        return None
    owners = todo_owners(d)
    sets = _load(d, 'sets')
    if is_multi(sets):
        return _plan_multi(d, sets, arrows, owners)
    grid = plan_grid(sets, owners)
    if grid is None:
        raise LayerError('arrows.json declares map arrows but sets.json has no grid (the hub is the grid origin)')
    hub_fill_problems(d, grid['origin'])
    anim_ch, span = _anim_and_span(d)
    plans = plan_arrows(arrows, _load(d, 'boats_map'), grid['origin'], scope=_load(d, 'SCOPE'), owners=owners, anim=anim_ch, span=span)
    return dict(hub=grid['origin'], grid=grid, arrows=plans,
                arrow_children=declared_arrow_children(arrows, plans),
                leaders=plan_leaders(_load(d, 'leaders'), owners),
                axis_dashes=plan_axis_dashes(arrows, owners),
                curve_arcs=plan_curve_arcs(arrows, owners),
                input_only_anim=_layer_input_only(plans))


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
    if 'head_z' in p:    # rest Length scale[0] = Head location[0] = |H(span end)-hub|/s_root(end)
        if p['rest_x'] <= 0:
            raise LayerError('%s head_z: rest_x %.4g <= 0' % (p['id'], p['rest_x']))
        return p['rest_x']
    x1 = p['length'] - p['head_len']
    if x1 <= 0:
        raise LayerError('%s: head %.4g longer than the arrow %.4g' % (p['id'], p['head_len'], p['length']))
    return x1


def _ring(x, r, n=None):
    n = SEGMENTS if n is None else n
    return [(x, r * math.cos(2 * math.pi * k / n), r * math.sin(2 * math.pi * k / n)) for k in range(n)]


def _bands(p):
    return len(p['material']['shaft']) if 'material' in p else 1


def shaft_mesh(p):
    """Unit round shaft along local +X 0..1 (kit tube grammar, arrows.tube_mesh_data): SEGMENTS sides, one ring per
    material band boundary (B bands -> B+1 rings, equal spacing tail->head), side quads smooth, end caps flat."""
    r, n, B = p['shaft_d'] / 2.0, SEGMENTS, _bands(p)
    v = [c for b in range(B + 1) for c in _ring(b / float(B), r)]
    f = [(b * n + k, b * n + (k + 1) % n, (b + 1) * n + (k + 1) % n, (b + 1) * n + k) for b in range(B) for k in range(n)]
    f += [tuple(range(n - 1, -1, -1)), tuple(range(B * n, (B + 1) * n))]
    return v, f


def head_mesh(p):
    """Cone along local +X (kit arrows.cone_mesh_data grammar): base ring, apex, then a SEPARATE base-cap ring and centre
    so the smooth side does not smear into the flat cap (the cap is seen on arrows pointing away)."""
    n = SEGMENTS
    ring = _ring(0.0, p['head_base_d'] / 2.0)
    v = ring + [(p['head_len'], 0.0, 0.0)] + ring + [(0.0, 0.0, 0.0)]
    apex, c0, cc = n, n + 1, 2 * n + 1
    f = [(k, (k + 1) % n, apex) for k in range(n)] + [(c0 + (k + 1) % n, c0 + k, cc) for k in range(n)]
    return v, f


def sphere_mesh(radius, seg=16, rings=10):
    """UV sphere centred at origin (pin/nucleus ball), smooth sides, pole fans."""
    v = [(0.0, 0.0, radius), (0.0, 0.0, -radius)]
    for i in range(1, rings):
        ph = math.pi * i / rings
        for k in range(seg):
            th = 2 * math.pi * k / seg
            v.append((radius * math.sin(ph) * math.cos(th),
                      radius * math.sin(ph) * math.sin(th), radius * math.cos(ph)))
    f = []
    for k in range(seg):
        f.append((0, 2 + (k + 1) % seg, 2 + k))
    for i in range(rings - 2):
        a0, b0 = 2 + i * seg, 2 + (i + 1) * seg
        for k in range(seg):
            f.append((a0 + k, a0 + (k + 1) % seg, b0 + (k + 1) % seg, b0 + k))
    last = 2 + (rings - 2) * seg
    for k in range(seg):
        f.append((1, last + k, last + (k + 1) % seg))
    return v, f


def mesh_look(p, which):
    """-> (material names in slot order, material index per face, use_smooth per face), the look the builder assigns
    and verify asserts. Shaft: B bands -> face (b, k) slot b, sides smooth, 2 caps flat (slot 0 tail, slot B-1 head
    end). Head: one slot, the SEGMENTS side faces smooth, the SEGMENTS cap faces flat."""
    n = SEGMENTS
    if which == 'shaft':
        B = _bands(p)
        return (list(p['material']['shaft']), [b for b in range(B) for _ in range(n)] + [0, B - 1],
                [True] * (B * n) + [False, False])
    if which in ('pin', 'nucleus'):
        nf = len(sphere_mesh(1.0)[1])
        return [p['pin']['material']], [0] * nf, [True] * nf
    if which in ('edge_shaft', 'edge_head'):
        nf = len(shaft_mesh({'shaft_d': 1.0})[1]) if which == 'edge_shaft' else 2 * n
        return [p['edge']['material']], [0] * nf, [True] * (nf - 2) + [False, False] \
            if which == 'edge_shaft' else [True] * n + [False] * n
    return [p['material']['head']], [0] * (2 * n), [True] * n + [False] * n


def rest_pose(p):
    """Rest (settled) values of the rig channels anim.json may key; verify ties the settled keys to these.
    head_z: rest = span-end state (root scale s_root(end), Head scale head_scale(end), Length/Head x rest_x)."""
    x1 = shaft_len(p)
    n = p['names']
    sr = p['s_root_end'] if 'head_z' in p else 1.0
    hs = p['head_scale_end'] if 'head_z' in p else 1.0
    return {(n['root'], 'scale', 0): sr, (n['root'], 'scale', 1): sr, (n['root'], 'scale', 2): sr,
            (n['length'], 'scale', 0): x1, (n['length'], 'scale', 1): 1.0, (n['length'], 'scale', 2): 1.0,
            (n['headpivot'], 'location', 0): x1, (n['headpivot'], 'location', 1): 0.0,
            (n['headpivot'], 'location', 2): 0.0, (n['headpivot'], 'scale', 0): hs,
            (n['headpivot'], 'scale', 1): hs, (n['headpivot'], 'scale', 2): hs}


def root_matrix(p):
    """4x4 world matrix (row-major lists) of the Vector root at rest: translation = tail; map/history
    arrows rotate about world Z only (story angle), tip arrows carry their rest quaternion (true 3D)."""
    tx, ty, tz = p['tail']
    if 'quat' in p:
        w, x, y, z = p['quat']
        sr = p['s_root_end'] if 'head_z' in p else 1.0   # head_z root scale source at rest
        return [[sr * (1 - 2 * (y * y + z * z)), sr * 2 * (x * y - w * z), sr * 2 * (x * z + w * y), tx],
                [sr * 2 * (x * y + w * z), sr * (1 - 2 * (x * x + z * z)), sr * 2 * (y * z - w * x), ty],
                [sr * 2 * (x * z - w * y), sr * 2 * (y * z + w * x), sr * (1 - 2 * (x * x + y * y)), tz],
                [0.0, 0.0, 0.0, 1.0]]
    c, s = p['dir'][0], p['dir'][1]
    return [[c, -s, 0.0, tx], [s, c, 0.0, ty], [0.0, 0.0, 1.0, tz], [0.0, 0.0, 0.0, 1.0]]


def world_points(p, which):
    """Settled world vertices: shaft = Vector @ Length(scale x1) @ unit mesh; head = Vector @ Head(x1) @ cone."""
    m = root_matrix(p)
    x1 = shaft_len(p)
    if which == 'shaft':
        v = [(x * x1, y, z) for x, y, z in shaft_mesh(p)[0]]
    elif 'head_z' in p:   # cone base at H(span end), scaled by head_scale(end) under Head
        hs = p['head_scale_end']
        v = [(x1 + hs * x, hs * y, hs * z) for x, y, z in head_mesh(p)[0]]
    else:
        v = [(x + x1, y, z) for x, y, z in head_mesh(p)[0]]
    return [tuple(m[i][0] * x + m[i][1] * y + m[i][2] * z + m[i][3] for i in range(3)) for x, y, z in v]


ANIM_ALLOWED = {'root': {'scale', 'rotation_euler'}, 'length': {'scale'}, 'headpivot': {'location', 'scale'}}
# head_z arrows: root rotation is builder-keyed (_aim_quat), never anim; the q pair is input-only
# (exempt from double-keying/rest checks, judged by _head_z_disposition); Vector/Head scale keyed as-is.
ANIM_ALLOWED_HEAD_Z = {'root': {'scale'}, 'length': {'scale'}, 'headpivot': {'location', 'scale'}}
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
    head_z arrows (U4-KIT-TIPZ): judged by _head_z_disposition instead -- the input-only q pair
    (Head location[0] + Length scale[0]) is exempt from double-keying/rest checks exactly, Vector/Head
    scale sources keyed as-is, static-rest Head location[1,2]/Length scale[1,2] as-is, every other
    rig channel refused by name (root rotation, Shaft/Arrowhead color/hide_render included).
    """
    bad = []
    if channels is not None and not isinstance(channels, list):
        return ['anim channels must be a list, got %r' % (channels,)]
    for p in plan['arrows']:
        if 'head_z' in p:
            try:
                _head_z_disposition(channels or [], p['id'], p['head_z_span'])
            except LayerError as e:
                bad.append(str(e))
    curve_owners = {p['names']['line']: p['id'] for p in plan.get('curve_arcs') or []}
    for ch in channels or []:
        if isinstance(ch, dict) and ch.get('owner') in curve_owners:
            bad.append('%s: %s keyed in anim.json -- a curve arc is keyed by the builder from '
                       'curve_arcs color_keys/drawn_runs; anim.json may not double-key it'
                       % (curve_owners[ch['owner']], ch['owner']))
    owner = {}
    for p in plan['arrows']:
        if 'head_z' in p:
            continue   # disposition above is its whole anim judge; no double-keying/rest pass
        for role, nm in p['names'].items():
            owner[nm] = (p, role)
    seen = {}
    for ch in channels or []:
        if not isinstance(ch, dict) or ch.get('owner') not in owner:
            continue
        p, role = owner[ch['owner']]
        path, idx = ch.get('path'), ch.get('index')
        tag = '%s: %s %s[%s]' % (p['id'], ch['owner'], path, idx)
        if p['kind'] == 'tip':
            # the builder keys the tip rig itself (root loc/quat, Length/Head x, hide_render); anim.json
            # carries only the Object.color identity/fade on the shaft and head meshes
            if not (role in ('shaft', 'head', 'pin', 'nucleus', 'edge_shaft', 'edge_head') and path == 'color' and idx in (0, 1, 2, 3)):
                bad.append('%s keyed -- a tip arrow rig is keyed by the builder from hub_spans/tip_keys; '
                           'anim.json may key only shaft/head/pin/nucleus/edge color' % tag)
            continue
        if path not in ANIM_ALLOWED.get(role, set()):
            bad.append('%s keyed -- only the draw-on/heading channels %s may be keyed on the arrow rig (tail fixed '
                       'at the hub in world space)' % (tag, {k: sorted(v) for k, v in ANIM_ALLOWED.items()}))
            continue
        try:
            kv = _kv(ch['keys']) if ch.get('keys') else ([(None, float(ch['value']))] if 'value' in ch else [])
        except (KeyError, TypeError, ValueError, IndexError):
            bad.append('%s: malformed keys/value %r' % (tag, ch.get('keys') or ch.get('value')))
            continue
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
        rest = rest_pose(p)
        if (ch['owner'], path, idx) not in rest:
            bad.append('%s: index refused (rig rest channels are %s)' % (tag, sorted(rest)))
            continue
        want = rest[(ch['owner'], path, idx)]
        last = kv[-1][1]
        if abs(last - want) <= TOL_GEOM:
            continue
        is_dot = path == 'scale' or (role == 'headpivot' and path == 'location' and idx == 0)
        if is_dot and abs(last) <= EXIT_DOT * abs(want) + 1e-9 and any(abs(v - want) <= TOL_GEOM for _, v in kv):
            continue
        bad.append('%s: settles at %.6g, plan rest %.6g (key values from v6 geometry? derive them from the plan)'
                   % (tag, last, want))
    for p in plan['arrows']:
        if 'head_z' in p:
            continue   # pair equality judged evaluated, every frame, in _head_z_disposition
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
    tip = head_world[SEGMENTS]           # head_mesh layout: ring[0:n], apex n, cap ring, cap centre
    base = head_world[:SEGMENTS]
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
        if nm == 'shaft' and p.get('kind') == 'tip' and p.get('screen_floor_px'):
            continue  # judged by the floor-driver branch below (radial scale >= 1)
        want = world_points(p, nm)
        if len(got) != len(want):
            bad.append('%s %s: %d verts vs plan %d' % (p['id'], nm, len(got), len(want)))
            continue
        e = max(math.dist(a, b) for a, b in zip(got, want))
        if e > TOL_GEOM:
            bad.append('%s %s: built geometry off the plan by %.3g u' % (p['id'], nm, e))
    if bad:
        return bad
    if p['kind'] == 'tip' and p.get('screen_floor_px'):
        # shaft verts may be radially enlarged by the MF12 floor driver (scale >= 1 on the
        # shaft object y/z): judge x exactly and radial scale uniform >= 1, head exact.
        want_s, want_h = world_points(p, 'shaft'), world_points(p, 'head')
        if len(shaft_world) != len(want_s) or len(head_world) != len(want_h):
            return ['%s: built vert counts shaft %d head %d vs plan %d/%d'
                    % (p['id'], len(shaft_world), len(head_world), len(want_s), len(want_h))]
        bad = []
        e = max(math.dist(a, b) for a, b in zip(head_world, want_h))
        if e > TOL_GEOM:
            bad.append('%s head: built geometry off the plan by %.3g u' % (p['id'], e))
        tail, d = p['tail'], p['dir']
        ratios = []
        for got, want in zip(shaft_world, want_s):
            vg = tuple(got[i] - tail[i] for i in range(3))
            vw = tuple(want[i] - tail[i] for i in range(3))
            ag = sum(vg[i] * d[i] for i in range(3)); aw = sum(vw[i] * d[i] for i in range(3))
            if abs(ag - aw) > TOL_GEOM:
                bad.append('%s shaft: built length off the plan by %.3g u' % (p['id'], abs(ag - aw)))
                break
            rg = math.sqrt(max(0.0, sum(c * c for c in vg) - ag * ag))
            rw = math.sqrt(max(0.0, sum(c * c for c in vw) - aw * aw))
            if rw > 1e-9:
                ratios.append(rg / rw)
        if ratios and (min(ratios) < 1.0 - 1e-4 or max(ratios) - min(ratios) > 1e-3):
            bad.append('%s shaft: floor-driver radial scale %.6g..%.6g not uniform >= 1'
                       % (p['id'], min(ratios), max(ratios)))
        return bad
    if p['kind'] == 'tip':
        # no tray seat/world_sizing gate: the head is standard_head(shaft_d, min drawn length) by
        # construction and the tail is the span hub by construction; geometry vs plan above is the judge
        return bad
    if 'head_z' in p:
        # no tray-seat gate (definition): axis_z is H(span end).z, the head rides head_z, not the
        # tray floor; built-vs-plan geometry above (shaft hub->H, cone base H) is the judge
        return bad
    seat, world = gate_records(p, shaft_world, head_world, frame)
    return _P.check_unit_arrows([spec_entry or p['spec']], [seat], [world])


# ------------------------------------------------------------------ Blender (bpy passed in)
def _mesh_obj(bpy, name, vf, coll, parent, look=None):
    me = bpy.data.meshes.new(name)
    me.from_pydata(vf[0], [], vf[1])
    if look is not None:
        mats, idx, smooth = look
        for m in mats:
            me.materials.append(m)
        polys = list(me.polygons)
        if len(polys) != len(idx):
            raise LayerError('%s: %d faces built vs %d planned' % (name, len(polys), len(idx)))
        for poly, i, sm in zip(polys, idx, smooth):
            poly.material_index = i
            poly.use_smooth = sm
    ob = bpy.data.objects.new(name, me)
    ob.parent = parent
    coll.objects.link(ob)
    return ob


def _empty(bpy, name, coll, parent, loc=(0.0, 0.0, 0.0), rz=0.0, scale=(1.0, 1.0, 1.0), quat=None):
    e = bpy.data.objects.new(name, None)
    coll.objects.link(e)
    e.parent = parent
    e.location = loc
    if quat is not None:
        e.rotation_mode = 'QUATERNION'
        e.rotation_quaternion = quat
    else:
        e.rotation_mode = 'XYZ'
        e.rotation_euler = (0.0, 0.0, rz)
    e.scale = scale
    return e


def _write_keys(bpy, ob, path, index, keys, action_name):
    """keys = [(frame, value, ipo)] -> one F-curve, exact co/handles (build_unit.write_keys grammar;
    add+assign, never keyframe_insert, whose 0.01 replace threshold eats close keys)."""
    keys = list({f: (f, v, ipo) for f, v, ipo in keys}.values())   # one key per frame (last wins);
    keys.sort()          # fc.update() dedupes within 0.01 and would shift a duplicate-frame key list
    ad = ob.animation_data or ob.animation_data_create()
    if ad.action is None:
        ad.action = bpy.data.actions.new(action_name)
    fc = ad.action.fcurves.find(path, index=index) or ad.action.fcurves.new(path, index=index)
    kp = fc.keyframe_points
    kp.clear()
    kp.add(len(keys))
    for pt, (f, v, ipo) in zip(kp, keys):
        pt.co = (float(f), float(v))
        pt.interpolation = ipo
        pt.handle_left_type = 'FREE'
        pt.handle_right_type = 'FREE'
        pt.handle_left = (float(f), float(v))
        pt.handle_right = (float(f), float(v))
    fc.extrapolation = 'CONSTANT'
    fc.update()
    for pt, (f, v, ipo) in zip(kp, keys):       # update() must not move stored keys
        pt.co = (float(f), float(v))
        pt.interpolation = ipo
        pt.handle_left = (float(f), float(v))
        pt.handle_right = (float(f), float(v))
    return fc


def _key_tip_rig(bpy, p, made):
    """Key a tip arrow from its plan anim_keys: root location per key ipo (CONSTANT across a hidden hub
    switch, LINEAR elsewhere -- flat on a span, the subdivided slide track inside a declared tail slide),
    root quaternion and Length/Head x LINEAR (subdivided
    in the plan so the built tip tracks the declared tip), hide_render CONSTANT from drawn_runs
    (absence is visibility, never scale 0)."""
    act = 'Vector | %s | GEN' % p['id']
    for idx in range(3):
        _write_keys(bpy, made['root'], 'location', idx,
                    [(f, hub[idx], ipo) for f, hub, _q, _l, ipo in p['anim_keys']], act)
    for idx in range(4):
        _write_keys(bpy, made['root'], 'rotation_quaternion', idx,
                    [(f, q[idx], 'LINEAR') for f, _h, q, _l, _i in p['anim_keys']], act)
    x1 = [(f, max(length - p['head_len'], 1e-4), 'LINEAR') for f, _h, _q, length, _i in p['anim_keys']]
    _write_keys(bpy, made['length'], 'scale', 0, x1, 'Length | %s | GEN' % p['id'])
    _write_keys(bpy, made['headpivot'], 'location', 0, x1, 'Headpivot | %s | GEN' % p['id'])
    if p.get('exit_shrink'):
        ks = [(f, v, 'LINEAR') for f, v in p['exit_shrink']['keys']]
        for idx in (1, 2):
            _write_keys(bpy, made['length'], 'scale', idx, ks, 'Length | %s | GEN' % p['id'])
        for idx in range(3):
            _write_keys(bpy, made['headpivot'], 'scale', idx, ks, 'Headpivot | %s | GEN' % p['id'])
    if p.get('pin'):
        pin = p['pin']
        frames = sorted({f for f, _h, _q, _l, _i in p['anim_keys']}
                        | {f for f, _v in pin['scale_keys']})
        length_at = {f: l for f, _h, _q, l, _i in p['anim_keys']}
        def _len(f):
            ks = sorted(length_at)
            if f in length_at: return length_at[f]
            lo = max([k for k in ks if k < f], default=ks[0]); hi = min([k for k in ks if k > f], default=ks[-1])
            return length_at[lo] if hi == lo else length_at[lo] + (length_at[hi] - length_at[lo]) * (f - lo) / (hi - lo)
        for role, off in (('pin', pin['offset']), ('nucleus', pin['nucleus_offset'])):
            _write_keys(bpy, made[role], 'location', 0,
                        [(f, _len(f) + off, 'LINEAR') for f in frames], '%s | GEN' % p['names'][role])
            for idx in range(3):
                _write_keys(bpy, made[role], 'scale', idx,
                            [(f, _factor_at(pin['scale_keys'], f), 'LINEAR') for f in frames],
                            '%s | GEN' % p['names'][role])
    hide = []
    cursor = 1
    for a, b in p['drawn_runs']:
        if a > cursor:
            hide.append((cursor, 1.0, 'CONSTANT'))
        hide.append((a, 0.0, 'CONSTANT'))
        cursor = b + 1
    if cursor <= p['hub_spans'][-1][1]:
        hide.append((cursor, 1.0, 'CONSTANT'))
    for role in ('shaft', 'head', 'pin', 'nucleus'):
        if role in made:
            _write_keys(bpy, made[role], 'hide_render', 0, hide, '%s | GEN' % p['names'][role])
    if p.get('edge'):
        ehide, cursor = [], 1
        for a, b in p['edge']['drawn_runs']:
            if a > cursor:
                ehide.append((cursor, 1.0, 'CONSTANT'))
            ehide.append((a, 0.0, 'CONSTANT')); cursor = b + 1
        if cursor <= p['hub_spans'][-1][1]:
            ehide.append((cursor, 1.0, 'CONSTANT'))
        for role in ('edge_shaft', 'edge_head'):
            _write_keys(bpy, made[role], 'hide_render', 0, ehide, '%s | GEN' % p['names'][role])


def _key_head_z_rig(bpy, p, made):
    """Key a head_z map arrow from its plan head_z_anim_keys: root rotation_quaternion LINEAR
    (sign-continuous _aim_quat(u(t)) roll; root location stays hub, unkeyed), Length scale[0] and
    Head location[0] identical LINEAR x keys. Builder never writes root/Head scale (anim sources,
    keyed as-is by L4_anim) nor Head location[1,2] / Length scale[1,2] (static-rest as-is)."""
    for idx in range(4):
        _write_keys(bpy, made['root'], 'rotation_quaternion', idx,
                    [(f, q[idx], 'LINEAR') for f, q, _x in p['head_z_anim_keys']],
                    'Vector | %s | GEN' % p['id'])
    xs = [(f, x, 'LINEAR') for f, _q, x in p['head_z_anim_keys']]
    _write_keys(bpy, made['length'], 'scale', 0, xs, 'Length | %s | GEN' % p['id'])
    _write_keys(bpy, made['headpivot'], 'location', 0, xs, 'Head | %s | GEN' % p['id'])


def resolve_material(bpy, name, who):
    """Exactly one material of that name in the shot (carried by the assets library), or refused by name."""
    hit = [m for m in bpy.data.materials if m.name == name]
    if not hit:
        raise LayerError('%s: material %r not in the shot (the assets library must carry it; U3-ASSETS)' % (who, name))
    if len(hit) > 1:
        raise LayerError('%s: material %r is ambiguous (%d datablocks of that name from different libraries)'
                         % (who, name, len(hit)))
    return hit[0]


def build_arrows(bpy, plan, coll):
    """Make every planned arrow rig at its rest pose, with its declared materials (shaft bands + head) and kit shading
    (smooth sides, flat caps). Refuses by name if an object of the same name already exists (a v6 arrow carried in by
    the assets library: the layer builds it, never stacks a second one) or a declared material is not in the shot.
    Every material is resolved BEFORE any object is made, so a refusal leaves the shot untouched."""
    mats = {}
    for p in plan['arrows']:
        extra = ([p['pin']['material']] if p.get('pin') else []) + \
                ([p['edge']['material']] if p.get('edge') else [])
        for nm in p['material']['shaft'] + [p['material']['head']] + extra:
            mats[nm] = resolve_material(bpy, nm, p['id'])
    made = {}
    for p in plan['arrows']:
        for n in p['names'].values():
            if bpy.data.objects.get(n) is not None:
                raise LayerError('%s: object %r already in the shot (v6 arrow carried in? exclude it from the '
                                 'assets extraction; the arrows layer builds it)' % (p['id'], n))
        n, x1 = p['names'], shaft_len(p)
        root = _empty(bpy, n['root'], coll, None, p['tail'], math.atan2(p['dir'][1], p['dir'][0]),
                      quat=p.get('quat'))
        root['kit_arrow'] = json.dumps({k: p[k] for k in ('id', 'kind', 'length', 'shaft_d', 'head_len',
                                                          'head_base_d', 'axis_z')})
        ln = _empty(bpy, n['length'], coll, root, scale=(x1, 1.0, 1.0))
        hp = _empty(bpy, n['headpivot'], coll, root, loc=(x1, 0.0, 0.0))
        ls, lh = mesh_look(p, 'shaft'), mesh_look(p, 'head')
        sh = _mesh_obj(bpy, n['shaft'], shaft_mesh(p), coll, ln, ([mats[x] for x in ls[0]], ls[1], ls[2]))
        hd = _mesh_obj(bpy, n['head'], head_mesh(p), coll, hp, ([mats[x] for x in lh[0]], lh[1], lh[2]))
        made[p['id']] = dict(root=root, length=ln, headpivot=hp, shaft=sh, head=hd)
        if p.get('pin'):
            for role, rad in (('pin', p['pin']['radius']), ('nucleus', p['pin']['nucleus_radius'])):
                lk = mesh_look(p, role)
                made[p['id']][role] = _mesh_obj(bpy, n[role], sphere_mesh(rad), coll, root,
                                                ([mats[x] for x in lk[0]], lk[1], lk[2]))
        if p.get('edge'):
            ed = p['edge']
            lk = mesh_look(p, 'edge_shaft')
            es = _mesh_obj(bpy, n['edge_shaft'], shaft_mesh({'shaft_d': ed['shaft_d']}), coll, ln,
                           ([mats[x] for x in lk[0]], lk[1], lk[2]))
            lk = mesh_look(p, 'edge_head')
            eh = _mesh_obj(bpy, n['edge_head'],
                           head_mesh({'head_len': ed['head_len'], 'head_base_d': ed['head_base_d']}),
                           coll, hp, ([mats[x] for x in lk[0]], lk[1], lk[2]))
            eh.location = (p['head_len'] - ed['head_len'], 0.0, 0.0)  # apexes coincide at the tip
            made[p['id']]['edge_shaft'], made[p['id']]['edge_head'] = es, eh
        if 'head_z' in p:
            _key_head_z_rig(bpy, p, made[p['id']])
        if p['kind'] == 'tip':
            _key_tip_rig(bpy, p, made[p['id']])
            if 'shaft_color_keys' in p:   # mean arrow: builder-keyed colours (no anim.json rows)
                _key_color(bpy, sh, p['shaft_color_keys'], '%s | GEN' % n['shaft'])
                _key_color(bpy, hd, p['head_color_keys'], '%s | GEN' % n['head'])
    return made


def look_problems(p, which, mat_names, mat_index, smooth):
    """Built mesh look (slot material names, per-face material index, per-face use_smooth) == mesh_look plan."""
    want = mesh_look(p, which)
    bad = []
    if list(mat_names) != want[0]:
        bad.append('%s %s: materials %s != declared %s' % (p['id'], which, list(mat_names)[:4], want[0][:4]))
    if list(mat_index) != want[1]:
        bad.append('%s %s: per-face material index differs from the declared bands' % (p['id'], which))
    if [bool(x) for x in smooth] != want[2]:
        bad.append('%s %s: shading differs from the kit standard (smooth sides, flat caps; %d/%d faces smooth, '
                   'plan %d)' % (p['id'], which, sum(map(bool, smooth)), len(smooth), sum(want[2])))
    return bad


def built_look(ob):
    """(material names, material_index per face, use_smooth per face) of a built mesh object (bpy or fake)."""
    me = ob.data
    return ([m.name if m is not None else None for m in me.materials], [q.material_index for q in me.polygons],
            [q.use_smooth for q in me.polygons])


def verify_looks(plan, made):
    # grid-only plan (multi-hub sets, no arrows.json yet): no arrows planned and none built is
    # correct, not empty evidence (U6 crude fault 2: the assert stopped the build, nothing saved).
    # Empty evidence is planned arrows with nothing built; built-but-unplanned also fails by name.
    bad = []
    if plan['arrows'] and not made:
        return ['arrows: no built objects (empty evidence)']
    for aid in sorted(set(made) - {p['id'] for p in plan['arrows']}):
        bad.append('%s: built but not planned' % aid)
    for p in plan['arrows']:
        m = made.get(p['id'])
        if m is None:
            bad.append('%s: not built' % p['id'])
            continue
        for which in ('shaft', 'head', 'pin', 'nucleus', 'edge_shaft', 'edge_head'):
            if which in ('pin', 'nucleus') and not p.get('pin'):
                continue
            if which in ('edge_shaft', 'edge_head') and not p.get('edge'):
                continue
            if which not in m:
                bad.append('%s %s: not built' % (p['id'], which)); continue
            bad += look_problems(p, which, *built_look(m[which]))
    return bad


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
    return _occurrence(plan['grid'], HUB_NAME, GRID_ENV)


def _occurrence(g, hub, env):
    import grid_asset as G
    return G.Occurrence(g['name'], hub, g['origin'], g['size'], g['appear'], g['leave'], pulses=g['pulses'],
                        level=g['level'], env=env, z_axis=g['z_axis'], reason=g['reason'], axes=g.get('axes'))


def verify_grid(plan, hub_world, grid_world, arrows_eval=None):
    """hub_world / grid_world = 4x4 evaluated matrices (row-major). Grid origin == hub point == every map arrow
    tail; grid axes world and ONE uniform scale == the planned size; hub translation only, scale 1."""
    bad = []
    def finite(v):
        try:
            return isinstance(v, (int, float)) and not isinstance(v, bool) and math.isfinite(v)
        except OverflowError:      # huge int: not a finite float entry
            return False
    hp = plan['hub']
    if not (isinstance(hp, (list, tuple)) and len(hp) == 3 and all(finite(v) for v in hp)):
        bad.append('hub plan point %r is not a finite 3-vector' % (hp,))
    size = plan['grid']['size']
    if not finite(size):
        bad.append('grid planned size %r is not finite' % (size,))
    for nm, m in (('hub', hub_world), ('grid', grid_world)):
        if not (isinstance(m, (list, tuple)) and len(m) == 4
                and all(isinstance(row, (list, tuple)) and len(row) == 4 for row in m)):
            bad.append('%s matrix %r is not a finite 4x4 matrix' % (nm, m))
            continue
        nonfinite = ['[%d][%d]=%r' % (r, c, m[r][c]) for r in range(4) for c in range(4)
                     if not finite(m[r][c])]
        if nonfinite:
            bad.append('%s matrix entries not finite numbers: %s (a NaN/inf entry compares false against '
                       'every tolerance and would pass silently)' % (nm, nonfinite))
            continue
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
        if nm == 'grid':          # review finding 3: one uniform scale equal to the planned size (Occurrence size)
            want = float(plan['grid']['size'])
            if any(abs(x - want) > 1e-6 * max(1.0, want) for x in s):
                bad.append('grid scale %s != uniform planned size %.6g (kit grid: one scale, square, world axes)'
                           % ([round(x, 6) for x in s], want))
    for p in plan['arrows']:
        if p['kind'] == 'map' and math.dist(p['tail'], hp) > 1e-4:
            bad.append('%s tail off the hub' % p['id'])
    return bad


def verify_grids(plan, hub_worlds, grid_worlds, linked_ok=None):
    """KIT-MULTI-HUB: every planned grid window built once, on its own hub (verify_grid per window: origin == its hub
    point, world axes, one uniform scale == size, hub translation only); every arrow tail on its own hub; no grid built
    that the plan lacks; each grid's width node group is the linked kit asset."""
    bad = []
    names = [g['name'] for g in plan['grids']]
    for n in sorted(set(grid_worlds) - set(names)):
        bad.append('grid %s built but not planned' % n)
    for g in plan['grids']:
        if g['name'] not in grid_worlds:
            bad.append('grid %s (%s) planned but not built' % (g['name'], g['hub']))
            continue
        if linked_ok is not None and not linked_ok.get(g['name']):
            bad.append('grid %s: screen-width node group is not the linked kit asset (one master grid, linked)' % g['name'])
        sub = dict(hub=plan['hubs'][g['hub']], grid=g, arrows=[p for p in plan['arrows'] if p.get('hub') == g['hub']])
        bad += ['%s: %s' % (g['name'], b) for b in verify_grid(sub, hub_worlds.get(g['hub']), grid_worlds[g['name']])]
    for p in plan['arrows']:
        if p['kind'] == 'map' and math.dist(p['tail'], plan['hubs'][p['hub']]) > 1e-4:
            bad.append('%s tail off its hub %s' % (p['id'], p['hub']))
        if p['kind'] == 'tip':
            for a, b, hn in p['hub_spans']:
                if math.dist(p['hub_points'][hn], plan['hubs'][hn]) > 1e-4:
                    bad.append('%s span [%d, %d] tail off its hub %s' % (p['id'], a, b, hn))
    return bad


# ------------------------------------------------------------------ leaders (kit/leader_rig, one rig per spec item)
def build_leaders(bpy, plan, coll, fade=None):
    """Each leaders.json item -> leader_rig.build_leader (Copy Location + Stretch To, no parent scale, shadow off),
    then kit labels.animate_leader(mode='fade') with the item's enter frame/frames, and key_leader_exit when the item
    declares an exit (absent exit = unchanged). Ends must already exist (pin/word
    objects come from the assets layer or the arrows layer) -- validate_leader_spec refuses a missing end by name."""
    import leader_rig as LR
    if not plan['leaders']:
        return []
    # U3-GEN-BUILD (Dec 25 2026): the shot holds BOTH the linked library original and its editable override under
    # the same name. A plain name dict keeps whichever comes last -- the library original, whose evaluated matrix
    # is its rest pose at the hub -- so the tether empties parented to it and the leader line collapsed to a point
    # (invisible in the C1 draft; verify_leader_looks never evaluates the ends). Ends must be the editable object.
    objects = {}
    for o in bpy.data.objects:
        if o.library is None:
            objects[o.name] = o
    mats = {it['id']: resolve_material(bpy, it['material'], it['id']) for it in plan['leaders']}
    for it in plan['leaders']:                   # validate every leader before building any (no half-built shot)
        try:
            LR.validate_leader_spec(it, objects)
        except ValueError as e:
            raise LayerError(str(e))
    out = []
    for it in plan['leaders']:
        line, a, b, req = LR.build_leader(bpy, it, objects, coll)
        line.data.materials.append(mats[it['id']])    # before the fade: animate_leader fades the line's material
        if fade is None:
            import labels
            labels.animate_leader(line, req['frame'], req['frames'], req['mode'])
            if 'exit' in req:
                key_leader_exit(line, req['exit'])
        else:
            fade(line, req)
        out.append((it['id'], line, a, b))
    return out


def key_leader_exit(line, ex):
    """U4-KIT-LEADER-EXIT (Dec 26 2026): a leader leaves with its label. The line is stretched by Stretch To, so its
    scale/length cannot take keys (P3); the label's shrink is mirrored as a fade on the line's own sz_fade over the
    same frames (0 -> 1), and presence hides it from frame + frames + 1 (fades.key_fade exit, hide_after=True,
    presence merged through asset_place.add_presence, so the enter fade's keys are kept). ex comes from
    leader_rig.leader_exit (validated: ints, frames >= 1, after the enter fade)."""
    import fades
    return fades.key_fade(line, ex['frame'], ex['frame'] + ex['frames'], 'exit', hide_after=True, carriers=[line])


def verify_leader_looks(plan, built):
    """Every planned leader (items AND more_items) built exactly once, carrying its declared material."""
    bad = []
    got = {}
    for rec in built:
        got.setdefault(rec[0], []).append(rec[1])
    for it in plan['leaders']:
        lines = got.get(it['id'], [])
        if len(lines) != 1:
            bad.append('leader %s: built %d times (planned once)' % (it['id'], len(lines)))
            continue
        names = [m.name if m is not None else None for m in lines[0].data.materials]
        if names != [it['material']]:
            bad.append('leader %s: materials %s != declared [%r]' % (it['id'], names, it['material']))
    extra = sorted(set(got) - {it['id'] for it in plan['leaders']})
    if extra:
        bad.append('leaders built but not planned: %s' % extra)
    return bad


# ------------------------------------------------------------------ grid (kit/grid_asset: one linked master instance)
def build_hub(bpy, plan, coll):
    """The ONE hub: an empty at the hub point, translation only (grid_asset.place asserts it), scale 1."""
    if bpy.data.objects.get(HUB_NAME) is not None:
        raise LayerError('%r already in the shot (v6 hub/grid carried in? the arrows layer owns it)' % HUB_NAME)
    return _empty(bpy, HUB_NAME, coll, None, plan['hub'])


def build_hubs(bpy, plan, coll):
    """KIT-MULTI-HUB: one empty per named hub at its point, translation only, scale 1 (refuses a name already in
    the shot -- a carried-in hub would make two origins with one name)."""
    have = [n for n in plan['hubs'] if bpy.data.objects.get(n) is not None]
    if have:
        raise LayerError('%s already in the shot (the arrows layer owns the hubs)' % have)
    return {n: _empty(bpy, n, coll, None, pt) for n, pt in plan['hubs'].items()}


def grid_occurrences(plan):
    """KIT-MULTI-HUB: one kit Occurrence per grid window, on its named hub."""
    return [_occurrence(g, g['hub'], g['env']) for g in plan['grids']]


def build_grids(bpy, plan, hub_objs, camera, out_coll=None):
    import grid_asset as G
    linked = G.link_asset()
    occs = grid_occurrences(plan)
    bad = []
    for o in occs:
        bad += G.check_occurrences([o], {o.hub: tuple(plan['hubs'][o.hub])}, range(o.appear, o.leave + 1))
    if bad:
        raise LayerError('grid occurrences fail the kit proof: %s' % bad[:5])
    return {o.name: G.place(o, hub_objs[o.hub], linked, camera, out_coll) for o in occs}


def build_grid(bpy, plan, hub_obj, camera, out_coll=None):
    import grid_asset as G
    linked = G.link_asset()
    occ = grid_occurrence(plan)
    bad = G.check_occurrences([occ], {HUB_NAME: tuple(plan['hub'])}, range(occ.appear, occ.leave + 1))
    if bad:
        raise LayerError('grid occurrence fails the kit proof: %s' % bad[:5])
    return G.place(occ, hub_obj, linked, camera, out_coll)



# ------------------------------------------------------------------ bend build (U5-ARCS-DASHES)
def _hide_keys(runs, last):
    hide, cursor = [], 1
    for a, b in runs:
        if a > cursor:
            hide.append((cursor, 1.0, 'CONSTANT'))
        hide.append((a, 0.0, 'CONSTANT'))
        cursor = b + 1
    hide.append((cursor, 1.0, 'CONSTANT'))   # always: absence after the last run (axis-dash precedent)
    return hide


def _key_color(bpy, ob, color_keys, action):
    for idx in range(4):
        _write_keys(bpy, ob, 'color', idx,
                    [(f, c[idx], 'LINEAR') for f, c in color_keys], action)
    ob.color = color_keys[0][1]


def _key_track(bpy, ob, frames_pts, action):
    """LINEAR location keys [(frame, point)] on an empty (adaptive frames from the plan)."""
    for idx in range(3):
        _write_keys(bpy, ob, 'location', idx,
                    [(f, pt[idx], 'LINEAR') for f, pt in frames_pts], action)


def _adaptive_frames(fn, frames, tol=TIP_TOL):
    """Subdivide key frames until LINEAR interpolation of fn(frame)->point stays within tol
    of fn at the third-points (same judge as _tip_anim_keys). Returns [(frame, point)]."""
    state = {f: fn(f) for f in frames}
    stack = list(zip(frames, frames[1:]))
    while stack:
        fa, fb = stack.pop()
        if fb - fa <= 1:
            continue
        bad = False
        for f in {fa + (fb - fa) // 3, (fa + fb) // 2, fa + 2 * (fb - fa) // 3}:
            if not fa < f < fb:
                continue
            t = (f - fa) / (fb - fa)
            lin = tuple(state[fa][i] + t * (state[fb][i] - state[fa][i]) for i in range(3))
            if math.dist(lin, fn(f)) > tol:
                bad = True
                break
        if bad:
            fm = (fa + fb) // 2
            state[fm] = fn(fm)
            stack += [(fa, fm), (fm, fb)]
    return sorted(state.items())


def _arc_group(bpy):
    """'SZ Arc' GN group: quadratic Bezier Start/Middle/End (objects, RELATIVE Object Info so
    the arc object itself sits at identity in world space) tubed at Radius, Set Material."""
    name = 'SZ Arc'
    if name in bpy.data.node_groups:
        return bpy.data.node_groups[name]
    nt = bpy.data.node_groups.new(name, 'GeometryNodeTree')
    nt.interface.new_socket('Geometry', in_out='OUTPUT', socket_type='NodeSocketGeometry')
    for nm, typ in (('Geometry', 'NodeSocketGeometry'), ('Start', 'NodeSocketObject'),
                    ('Middle', 'NodeSocketObject'), ('End', 'NodeSocketObject'),
                    ('Radius', 'NodeSocketFloat'), ('Material', 'NodeSocketMaterial')):
        nt.interface.new_socket(nm, in_out='INPUT', socket_type=typ)
    N, L = nt.nodes, nt.links
    gi, go = N.new('NodeGroupInput'), N.new('NodeGroupOutput')
    # quadratic Bezier by formula on a resampled line (no QuadraticBezier primitive node
    # in Blender 4.3.2 -- measured: node type undefined in the proof session):
    # pos(t) = (1-t)^2 Start + 2t(1-t) Middle + t^2 End, t = spline parameter factor.
    loc = {}
    for sock in ('Start', 'Middle', 'End'):
        o = N.new('GeometryNodeObjectInfo'); o.transform_space = 'RELATIVE'
        L.new(gi.outputs[sock], o.inputs['Object'])
        loc[sock] = o.outputs['Location']
    line = N.new('GeometryNodeCurvePrimitiveLine')
    L.new(loc['Start'], line.inputs['Start']); L.new(loc['End'], line.inputs['End'])
    res = N.new('GeometryNodeResampleCurve'); res.mode = 'COUNT'
    res.inputs['Count'].default_value = 33
    L.new(line.outputs[0], res.inputs['Curve'])
    t = N.new('GeometryNodeSplineParameter').outputs['Factor']
    def math(op, a, b=None):
        m = N.new('ShaderNodeMath'); m.operation = op
        L.new(a, m.inputs[0]) if not isinstance(a, (int, float)) else setattr(m.inputs[0], 'default_value', a)
        if b is not None:
            L.new(b, m.inputs[1]) if not isinstance(b, (int, float)) else setattr(m.inputs[1], 'default_value', b)
        return m.outputs[0]
    def vscale(vec, s):
        m = N.new('ShaderNodeVectorMath'); m.operation = 'SCALE'
        L.new(vec, m.inputs[0]); L.new(s, m.inputs['Scale'])
        return m.outputs[0]
    def vadd(a, b):
        m = N.new('ShaderNodeVectorMath'); m.operation = 'ADD'
        L.new(a, m.inputs[0]); L.new(b, m.inputs[1])
        return m.outputs[0]
    u = math('SUBTRACT', 1.0, t)
    pos = vadd(vadd(vscale(loc['Start'], math('MULTIPLY', u, u)),
                    vscale(loc['Middle'], math('MULTIPLY', math('MULTIPLY', 2.0, t), u))),
               vscale(loc['End'], math('MULTIPLY', t, t)))
    bez = N.new('GeometryNodeSetPosition')
    L.new(res.outputs[0], bez.inputs['Geometry'])
    L.new(pos, bez.inputs['Position'])
    circ = N.new('GeometryNodeCurvePrimitiveCircle'); circ.inputs['Resolution'].default_value = 10
    L.new(gi.outputs['Radius'], circ.inputs['Radius'])
    tube = N.new('GeometryNodeCurveToMesh')
    L.new(bez.outputs[0], tube.inputs['Curve'])
    L.new(circ.outputs['Curve'], tube.inputs['Profile Curve'])
    if 'Fill Caps' in tube.inputs:
        tube.inputs['Fill Caps'].default_value = True
    sm = N.new('GeometryNodeSetMaterial')
    L.new(tube.outputs[0], sm.inputs['Geometry'])
    L.new(gi.outputs['Material'], sm.inputs['Material'])
    L.new(sm.outputs[0], go.inputs[0])
    return nt


def _group_ident(nt, name):
    for it in nt.interface.items_tree:
        if getattr(it, 'in_out', None) == 'INPUT' and it.name == name:
            return it.identifier
    raise LayerError('node group %s: no input %r' % (nt.name, name))


def _tube_mesh(radius):
    """Unit tube along +X, 0..1, radius baked (object scale x owns length only)."""
    n = SEGMENTS
    verts = [(x, radius * math.cos(2 * math.pi * k / n), radius * math.sin(2 * math.pi * k / n))
             for x in (0.0, 1.0) for k in range(n)]
    faces = [(k, (k + 1) % n, n + (k + 1) % n, n + k) for k in range(n)]
    faces += [tuple(range(n - 1, -1, -1)), tuple(range(n, 2 * n))]
    smooth = [True] * n + [False, False]
    return verts, faces, smooth


def build_bend(bpy, plan, coll):
    """Arcs + common run + glow runs (grid phase builds the straight dashes: they read the
    camera). Every object world-space at identity; motion is keyed empties only."""
    bend = plan.get('bend') or {}
    arcs, glow, common = bend.get('arcs') or [], bend.get('glow') or [], bend.get('common')
    if not arcs and not glow and not common:
        return {}
    hubs = plan['hubs']
    mats = {}
    for p in arcs + glow + ([common] if common else []):
        mats[p['material']] = resolve_material(bpy, p['material'], p.get('id', 'common'))
    for p in arcs + glow + ([common] if common else []):
        for n in p['names'].values():
            if bpy.data.objects.get(n) is not None:
                raise LayerError('%s: object %r already in the shot (the arrows layer builds it)'
                                 % (p.get('id', 'common'), n))
    made = {}
    if arcs:
        nt = _arc_group(bpy)
    for p in arcs:
        n = p['names']
        a, b = p['drawn_runs'][0][0], p['drawn_runs'][-1][1]
        frames = sorted({a, b} | {f for f, _s in p['bend_keys']} |
                        {int(round(k[0])) for c in 'xyz' for k in p['tip']['tip_curves'][c]
                         if a <= k[0] <= b})
        start = _empty(bpy, n['start'], coll, None, tuple(hubs[p['from_hub']]))
        mid = _empty(bpy, n['mid'], coll, None, arc_points(p, hubs, a)[1])
        end = _empty(bpy, n['end'], coll, None, tip_at(p['tip'], a))
        _key_track(bpy, mid, _adaptive_frames(lambda f: arc_points(p, hubs, f)[1], frames),
                   '%s | GEN' % n['mid'])
        _key_track(bpy, end, _adaptive_frames(lambda f: tip_at(p['tip'], f), frames),
                   '%s | GEN' % n['end'])
        me = bpy.data.meshes.new(n['line'] + ' base')
        line = bpy.data.objects.new(n['line'], me)
        coll.objects.link(line)
        md = line.modifiers.new('Arc', 'NODES'); md.node_group = nt
        for sock, val in (('Start', start), ('Middle', mid), ('End', end),
                          ('Radius', p['tip']['shaft_d'] / 2), ('Material', mats[p['material']])):
            md[_group_ident(nt, sock)] = val
        line['arc'] = json.dumps({'id': p['id'], 'from_hub': p['from_hub'],
                                  'control_hub': p['control_hub'], 'bend_keys': p['bend_keys']})
        line.visible_shadow = False
        _key_color(bpy, line, p['color_keys'], '%s | GEN' % n['line'])
        _write_keys(bpy, line, 'hide_render', 0, _hide_keys(p['drawn_runs'], b), '%s | GEN' % n['line'])
        made[p['id']] = line
    if common:
        p, n = common, common['names']
        a, b = p['drawn_runs'][0][0], p['drawn_runs'][-1][1]
        frm, to = tuple(hubs[p['from_hub']]), tuple(hubs[p['to_hub']])
        d = tuple(to[i] - frm[i] for i in range(3))
        dist = math.sqrt(sum(c * c for c in d))
        root = _empty(bpy, n['root'], coll, None, frm,
                      quat=_aim_quat(tuple(c / dist for c in d)))
        verts, faces, smooth = _tube_mesh(p['radius'])
        line = _mesh_obj(bpy, n['line'], (verts, faces), coll, root,
                         ([mats[p['material']]], [0] * len(faces), smooth))
        _write_keys(bpy, root, 'scale', 0,
                    [(f, max(bend_s(p['grow_keys'], f), 1e-4) * dist, 'LINEAR')
                     for f in sorted({a, b} | {f for f, _s in p['grow_keys']})],
                    '%s | GEN' % n['root'])
        _key_color(bpy, line, p['color_keys'], '%s | GEN' % n['line'])
        _write_keys(bpy, line, 'hide_render', 0, _hide_keys(p['drawn_runs'], b), '%s | GEN' % n['line'])
        line.visible_shadow = False
        made['common'] = line
    for p in glow:
        n = p['names']
        a, b = p['drawn_runs'][0][0], p['drawn_runs'][-1][1]
        centre = lambda f: tuple(_eval_tip_curve(p['center_curves'][c], f) for c in 'xyz')  # noqa: E731
        frames = sorted({a, b} | {int(round(k[0])) for c in 'xyz' for k in p['center_curves'][c]
                                  if a <= k[0] <= b} |
                        {int(round(k[0])) for c in 'xyz' for k in p['tip']['tip_curves'][c]
                         if a <= k[0] <= b})
        root = _empty(bpy, n['root'], coll, None, centre(a), quat=(1.0, 0.0, 0.0, 0.0))
        verts, faces, smooth = _tube_mesh(p['tip']['shaft_d'] / 2)
        line = _mesh_obj(bpy, n['line'], (verts, faces), coll, root,
                         ([mats[p['material']]], [0] * len(faces), smooth))
        line.location = (-0.5, 0.0, 0.0)   # segment centred on the root track
        keys = _adaptive_frames(centre, frames)
        _key_track(bpy, root, keys, '%s | GEN' % n['root'])
        quats = []
        for f, cpt in keys:
            tip = tip_at(p['tip'], f)
            d = tuple(tip[i] - cpt[i] for i in range(3))
            ln = math.sqrt(sum(c * c for c in d)) or 1.0
            quats.append((f, _aim_quat(tuple(c / ln for c in d))))
        fixed, prev = [], None
        for f, q in quats:
            if prev is not None and sum(q[i] * prev[i] for i in range(4)) < 0:
                q = tuple(-c for c in q)
            prev = q
            fixed.append((f, q))
        for idx in range(4):
            _write_keys(bpy, root, 'rotation_quaternion', idx,
                        [(f, q[idx], 'LINEAR') for f, q in fixed], '%s | GEN' % n['root'])
        _write_keys(bpy, root, 'scale', 0, [(a, p['length'], 'CONSTANT')], '%s | GEN' % n['root'])
        _key_color(bpy, line, p['color_keys'], '%s | GEN' % n['line'])
        _write_keys(bpy, line, 'hide_render', 0, _hide_keys(p['drawn_runs'], b), '%s | GEN' % n['line'])
        line.visible_shadow = False
        made['glow:' + p['id']] = line
    return made


def build_curve_arcs(bpy, plan, coll, frame_end):
    """Curve arcs (U6-ARCS): one CURVE object per plan at identity in world space, POLY spline
    through the declared points, bevel tube at the declared radius with caps, material slot,
    Object.color sparse LINEAR keys, CONSTANT hide_render outside drawn_runs (hide key after
    the last run too: an arc ending mid-film must not stay drawn)."""
    made = {}
    for p in plan.get('curve_arcs') or []:
        n = p['names']['line']
        if bpy.data.objects.get(n) is not None:
            raise LayerError('%s: object %r already in the shot (the arrows layer builds it)' % (p['id'], n))
        cu = bpy.data.curves.new(n + ' base', 'CURVE')
        cu.dimensions = '3D'
        cu.bevel_depth = p['radius']
        cu.bevel_resolution = 2
        cu.fill_mode = 'FULL'
        cu.use_fill_caps = True
        sp = cu.splines.new('POLY')
        sp.points.add(len(p['points']) - 1)
        for pt, q in zip(sp.points, p['points']):
            pt.co = (q[0], q[1], q[2], 1.0)
            pt.radius = 1.0
        cu.materials.append(resolve_material(bpy, p['material'], p['id']))
        line = bpy.data.objects.new(n, cu)
        coll.objects.link(line)
        line['curve_arc'] = json.dumps({'id': p['id'], 'radius': p['radius'],
                                        'drawn_runs': p['drawn_runs']})
        line.visible_shadow = False
        _key_color(bpy, line, p['color_keys'], '%s | GEN' % n)
        _write_keys(bpy, line, 'hide_render', 0,
                    _hide_keys(p['drawn_runs'], max(frame_end, p['drawn_runs'][-1][1])),
                    '%s | GEN' % n)
        made[p['id']] = line
    return made


def build_dashes(bpy, plan, camera, coll):
    """Straight FAR->tip dash sets (U5-ARCS-DASHES F6): FA-J32 GN screen-constant dashes,
    start empty on the hub, end empty keyed on the tip track, mid empty keyed halfway for
    the screen-width radius driver (same floor as axis dashes). Alpha = color_keys alpha x
    alpha_keys (fade in/out), keyed on the line object colour."""
    bend = plan.get('bend') or {}
    dashes = bend.get('dashes') or []
    if not dashes:
        return {}
    import grid_asset as G
    if G.DASH_DIR not in sys.path:
        sys.path.insert(0, G.DASH_DIR)
    import gn_screen_dash as gd
    mats = {p['material']: resolve_material(bpy, p['material'], p['id']) for p in dashes}
    for p in dashes:
        for n in p['names'].values():
            if bpy.data.objects.get(n) is not None:
                raise LayerError('%s: object %r already in the shot (the arrows layer builds the GN line)'
                                 % (p['id'], n))
    sc = bpy.context.scene
    rx = sc.render.resolution_x * sc.render.resolution_percentage / 100.
    hubs = plan['hubs']
    made = {}
    for p in dashes:
        n = p['names']
        a, b = p['drawn_runs'][0][0], p['drawn_runs'][-1][1]
        start_pt = tuple(hubs[p['from_hub']])
        frames = sorted({a, b} | {int(round(k[0])) for c in 'xyz' for k in p['tip']['tip_curves'][c]
                                  if a <= k[0] <= b})
        start = _empty(bpy, n['start'], coll, None, start_pt)
        end = _empty(bpy, n['end'], coll, None, tip_at(p['tip'], a))
        mid = _empty(bpy, n['mid'], coll, None,
                     tuple((start_pt[i] + tip_at(p['tip'], a)[i]) / 2 for i in range(3)))
        _key_track(bpy, end, _adaptive_frames(lambda f: tip_at(p['tip'], f), frames),
                   '%s | GEN' % n['end'])
        _key_track(bpy, mid,
                   _adaptive_frames(lambda f: tuple((start_pt[i] + tip_at(p['tip'], f)[i]) / 2
                                                    for i in range(3)), frames),
                   '%s | GEN' % n['mid'])
        line = gd.make_dash_line(n['line'], start=start, end=end, camera=camera,
                                 dash_px=p['dash_px'], gap_px=p['gap_px'], phase_px=p['phase_px'],
                                 radius=0.001, material=mats[p['material']],
                                 color=p['color_keys'][0][1], collection=coll, res_x=rx)
        line['dash'] = json.dumps({k: p[k] for k in ('id', 'dash_px', 'gap_px', 'phase_px', 'width_px')})
        line.visible_shadow = False
        md = line.modifiers['Screen dash']
        rid = _group_ident(md.node_group, 'Radius')
        half_px = max(p['width_px'], AXIS_DASH_FLOOR_PX) / 2
        fc = line.driver_add('modifiers["Screen dash"]["%s"]' % rid)
        fc.driver.expression = '%r*d/(lens/%r*%r)' % (half_px, float(camera.data.sensor_width), float(rx))
        var = fc.driver.variables.new(); var.name = 'd'; var.type = 'LOC_DIFF'
        var.targets[0].id = camera; var.targets[1].id = mid
        var = fc.driver.variables.new(); var.name = 'lens'; var.type = 'SINGLE_PROP'
        var.targets[0].id_type = 'CAMERA'; var.targets[0].id = camera.data
        var.targets[0].data_path = 'lens'
        # colour rgb from color_keys; alpha = color alpha x fade alpha, sampled at both key sets
        fade = lambda f: bend_s([(fr, v) for fr, v in p['alpha_keys']], f) \
            if f >= p['alpha_keys'][0][0] else p['alpha_keys'][0][1]  # noqa: E731
        calpha = lambda f: _eval_tip_curve(  # noqa: E731
            [(fr, c[3], (fr, c[3]), (fr, c[3]), 'LINEAR') for fr, c in p['color_keys']], f)
        for idx in range(3):
            _write_keys(bpy, line, 'color', idx,
                        [(f, c[idx], 'LINEAR') for f, c in p['color_keys']], '%s | GEN' % n['line'])
        aframes = sorted({f for f, _c in p['color_keys']} | {f for f, _v in p['alpha_keys']})
        _write_keys(bpy, line, 'color', 3,
                    [(f, calpha(f) * fade(f), 'LINEAR') for f in aframes], '%s | GEN' % n['line'])
        _write_keys(bpy, line, 'hide_render', 0, _hide_keys(p['drawn_runs'], b), '%s | GEN' % n['line'])
        made[p['id']] = line
    return made

def build_axis_dashes(bpy, plan, camera, coll):
    """Axis dash lines (U6-AXIS-DASH): one GN screen-dash object per axis, built in the
    grid phase (the group reads the camera). Radius driver keeps width screen-constant
    at max(width_px, 1.5px floor); alpha sparse LINEAR keys; absence CONSTANT hide_render."""
    axis = plan.get('axis_dashes') or []
    if not axis:
        return {}
    import grid_asset as G
    if G.DASH_DIR not in sys.path:
        sys.path.insert(0, G.DASH_DIR)
    import gn_screen_dash as gd
    mats = {p['material']: resolve_material(bpy, p['material'], p['id']) for p in axis}
    for p in axis:
        for n in p['names'].values():
            if bpy.data.objects.get(n) is not None:
                raise LayerError('%s: object %r already in the shot (baked axis piece carried in? '
                                 'exclude it; the layer builds the GN line)' % (p['id'], n))
    sc = bpy.context.scene
    rx = sc.render.resolution_x * sc.render.resolution_percentage / 100.
    made = {}
    for p in axis:
        n = p['names']
        start = _empty(bpy, n['start'], coll, None, p['start'])
        end = _empty(bpy, n['end'], coll, None, p['end'])
        mid = _empty(bpy, n['mid'], coll, None,
                     tuple((p['start'][i] + p['end'][i]) / 2 for i in range(3)))
        line = gd.make_dash_line(n['line'], start=start, end=end, camera=camera,
                                 dash_px=p['dash_px'], gap_px=p['gap_px'], phase_px=p['phase_px'],
                                 radius=0.001, material=mats[p['material']],
                                 color=p['color'], collection=coll, res_x=rx)
        line['axis_dash'] = json.dumps({k: p[k] for k in ('id', 'dash_px', 'gap_px', 'phase_px', 'width_px')})
        line.visible_shadow = False
        md = line.modifiers['Screen dash']
        rid = [it.identifier for it in md.node_group.interface.items_tree
               if getattr(it, 'in_out', '') == 'INPUT' and it.name == 'Radius'][0]
        half_px = max(p['width_px'], AXIS_DASH_FLOOR_PX) / 2
        fc = line.driver_add('modifiers["Screen dash"]["%s"]' % rid)
        fc.driver.expression = '%r*d/(lens/%r*%r)' % (half_px, float(camera.data.sensor_width), float(rx))
        var = fc.driver.variables.new(); var.name = 'd'; var.type = 'LOC_DIFF'
        var.targets[0].id = camera; var.targets[1].id = mid
        var = fc.driver.variables.new(); var.name = 'lens'; var.type = 'SINGLE_PROP'
        var.targets[0].id_type = 'CAMERA'; var.targets[0].id = camera.data
        var.targets[0].data_path = 'lens'
        _write_keys(bpy, line, 'color', 3,
                    [(f, v, 'LINEAR') for f, v in p['alpha_keys']], '%s | GEN' % n['line'])
        hide, cursor = [], 1
        for a, b in p['drawn_runs']:
            if a > cursor:
                hide.append((cursor, 1.0, 'CONSTANT'))
            hide.append((a, 0.0, 'CONSTANT'))
            cursor = b + 1
        hide.append((cursor, 1.0, 'CONSTANT'))
        _write_keys(bpy, line, 'hide_render', 0, hide, '%s | GEN' % n['line'])
        made[p['id']] = line
    return made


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


def preflight_problems(bpy, plan):
    """Everything the layer needs from the shot, checked BEFORE any object is made (a refusal leaves the shot
    untouched): every declared material (arrows: shaft bands + head; leaders) resolves to exactly one datablock, and
    every leader end is an object already in the shot or one this layer builds (Head | <boat> etc.)."""
    bad = []
    for p in plan['arrows']:
        extra = ([p['pin']['material']] if p.get('pin') else []) + \
                ([p['edge']['material']] if p.get('edge') else [])
        for nm in p['material']['shaft'] + [p['material']['head']] + extra:
            try:
                resolve_material(bpy, nm, p['id'])
            except LayerError as e:
                bad.append(str(e))
    for p in plan.get('axis_dashes') or []:
        try:
            resolve_material(bpy, p['material'], p['id'])
        except LayerError as e:
            bad.append(str(e))
    for p in plan.get('curve_arcs') or []:
        try:
            resolve_material(bpy, p['material'], p['id'])
        except LayerError as e:
            bad.append(str(e))
    bend = plan.get('bend') or {}
    for p in (bend.get('arcs') or []) + (bend.get('dashes') or []) + (bend.get('glow') or []) + \
            ([bend['common']] if bend.get('common') else []):
        try:
            resolve_material(bpy, p['material'], p.get('id', 'common'))
        except LayerError as e:
            bad.append(str(e))
    have = {o.name for o in bpy.data.objects} | {n for p in plan['arrows'] for n in p['names'].values()}
    for it in plan['leaders']:
        try:
            resolve_material(bpy, it['material'], it['id'])
        except LayerError as e:
            bad.append(str(e))
        for k in ('from', 'to'):
            on = (it.get(k) or {}).get('obj')
            if on not in have:
                bad.append('%s: %s object %r not found (not in the shot, not built by this layer)' % (it['id'], k, on))
    return bad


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
    pre = preflight_problems(bpy, plan)
    if pre:
        raise LayerError('arrows layer preflight (nothing built): %s' % pre[:8])
    coll = bpy.data.collections.new(COLL_NAME)
    sc.collection.children.link(coll)
    if plan.get('hubs') is not None:                  # KIT-MULTI-HUB
        hubs = build_hubs(bpy, plan, coll)
        made = build_arrows(bpy, plan, coll)
        curve_made = build_curve_arcs(bpy, plan, coll, sc.frame_end)
        bend_made = build_bend(bpy, plan, coll)
        lead = build_leaders(bpy, plan, coll)
        log('L2c arrows ok: hubs', {n: list(v) for n, v in plan['hubs'].items()}, 'arrows', len(made),
            'leaders', len(lead), 'bend', len(bend_made), 'curve_arcs', len(curve_made))
        return dict(plan=plan, hub=None, hubs=hubs, made=made, leaders=lead, coll=coll, bend=bend_made,
                    curve_arcs=curve_made,
                    anim=[c for c in ch if isinstance(c, dict) and c.get('owner') in rig_names])
    hub = build_hub(bpy, plan, coll)
    made = build_arrows(bpy, plan, coll)
    curve_made = build_curve_arcs(bpy, plan, coll, sc.frame_end)
    lead = build_leaders(bpy, plan, coll)
    log('L2c arrows ok: hub', plan['hub'], 'arrows', len(made), 'leaders', len(lead),
        'curve_arcs', len(curve_made))
    return dict(plan=plan, hub=hub, made=made, leaders=lead, coll=coll, curve_arcs=curve_made,
                anim=[c for c in ch if isinstance(c, dict) and c.get('owner') in rig_names])


def apply_shaft_floor(bpy, plan, made, camera):
    """MF12 shaft screen floor (U6-ARROW-EXTRAS): driver on each declared tip shaft's
    object scale y/z = max(1, floor_px * dist(camera, root) / (lens/sensor*res_x) / shaft_d),
    so the shaft diameter never reads under floor_px on screen and is untouched (scale 1)
    when already wider. Root distance stands for the shaft (hub end); axis-dash driver
    pattern. Returns ids floored."""
    floored = []
    sc = bpy.context.scene
    rx = sc.render.resolution_x * sc.render.resolution_percentage / 100.
    for p in plan['arrows']:
        if p.get('kind') != 'tip' or not p.get('screen_floor_px'):
            continue
        m = made[p['id']]
        for idx in (1, 2):
            fc = m['shaft'].driver_add('scale', idx)
            fc.driver.expression = 'max(1.0, %r*d/(lens/%r*%r)/%r)' % (
                p['screen_floor_px'], float(camera.data.sensor_width), float(rx), p['shaft_d'])
            var = fc.driver.variables.new(); var.name = 'd'; var.type = 'LOC_DIFF'
            var.targets[0].id = camera; var.targets[1].id = m['root']
            var = fc.driver.variables.new(); var.name = 'lens'; var.type = 'SINGLE_PROP'
            var.targets[0].id_type = 'CAMERA'; var.targets[0].id = camera.data
            var.targets[0].data_path = 'lens'
        floored.append(p['id'])
    return floored


def layer_grid(bpy, sc, ap, camera, log=print):
    """L6c (after L6_camera: the kit grid's screen-width modifier reads the camera object)."""
    if ap is None:
        log('L6c grid: no arrows layer (no-op)')
        return None
    if ap['plan'].get('hubs') is not None:            # KIT-MULTI-HUB
        gs = build_grids(bpy, ap['plan'], ap['hubs'], camera)
        ap['grids'] = gs
        ap['axis_dashes'] = build_axis_dashes(bpy, ap['plan'], camera, ap['coll'])
        ap['dashes'] = build_dashes(bpy, ap['plan'], camera, ap['coll'])
        if ap['dashes']:
            log('L6c dashes ok:', sorted(ap['dashes']))
        for gp in ap['plan']['grids']:
            log('L6c grid ok:', gs[gp['name']]['grid'].name, 'on', gp['hub'], '[%d-%d]' % (gp['appear'], gp['leave']),
                'z_axis', gp['z_axis'])
        if ap['axis_dashes']:
            log('L6c axis dashes ok:', sorted(ap['axis_dashes']))
        floored = apply_shaft_floor(bpy, ap['plan'], ap['made'], camera)
        if floored:
            log('L6c shaft screen floor ok:', floored)
        return gs
    g = build_grid(bpy, ap['plan'], ap['hub'], camera)
    ap['grid'] = g
    ap['axis_dashes'] = build_axis_dashes(bpy, ap['plan'], camera, ap['coll'])
    floored = apply_shaft_floor(bpy, ap['plan'], ap['made'], camera)
    if floored:
        log('L6c shaft screen floor ok:', floored)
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
    for p in plan['arrows']:            # tip arrows: evaluated geometry at the rest (last drawn) frame
        if p['kind'] != 'tip':
            continue
        sc.frame_set(p['rest_frame'])
        dg = bpy.context.evaluated_depsgraph_get()
        bad += geometry_problems(p, *grab(dg, ap['made'][p['id']]), frame=p['rest_frame'])
        ev[p['id']] = p['rest_frame']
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
    if plan['arrows']:
        bad += verify_looks(plan, ap['made'])
    bend = plan.get('bend') or {}
    for p in bend.get('arcs') or []:
        line = (ap.get('bend') or {}).get(p['id'])
        if line is None:
            bad.append('%s: arc line not built' % p['id'])
        elif not [m for m in line.modifiers if m.type == 'NODES' and m.node_group is not None
                  and m.node_group.name == 'SZ Arc']:
            bad.append('%s: arc line lacks the SZ Arc GN modifier' % p['id'])
    for p in bend.get('dashes') or []:
        line = (ap.get('dashes') or {}).get(p['id'])
        if line is None:
            bad.append('%s: dash line not built' % p['id'])
        elif not [m for m in line.modifiers if m.type == 'NODES' and m.node_group is not None
                  and m.node_group.name == 'SZ Screen Dash']:
            bad.append('%s: dash line lacks the SZ Screen Dash GN modifier' % p['id'])
    for p in bend.get('glow') or []:
        if (ap.get('bend') or {}).get('glow:' + p['id']) is None:
            bad.append('%s: glow run not built' % p['id'])
    if bend.get('common') and (ap.get('bend') or {}).get('common') is None:
        bad.append('common run not built')
    for p in plan.get('curve_arcs') or []:
        line = (ap.get('curve_arcs') or {}).get(p['id'])
        if line is None:
            bad.append('%s: curve arc not built' % p['id'])
        elif line.type != 'CURVE' or abs(line.data.bevel_depth - p['radius']) > 1e-9:
            bad.append('%s: curve arc is not a CURVE tube at radius %.6g' % (p['id'], p['radius']))
        elif len(line.data.splines) != 1 or len(line.data.splines[0].points) != len(p['points']):
            bad.append('%s: curve arc spline points != declared %d' % (p['id'], len(p['points'])))
    for p in plan.get('axis_dashes') or []:
        line = (ap.get('axis_dashes') or {}).get(p['id'])
        if line is None:
            bad.append('%s: axis dash line not built' % p['id'])
        elif not [m for m in line.modifiers if m.type == 'NODES' and m.node_group is not None
                  and m.node_group.name == 'SZ Screen Dash']:
            bad.append('%s: axis dash line lacks the SZ Screen Dash GN modifier' % p['id'])
    bad += verify_leader_looks(plan, ap.get('leaders') or [])
    # U3-GEN-BUILD (Dec 25 2026): a leader whose ends hang from the linked library original (same name as the
    # override) evaluates at the hub with zero length and renders nothing, and no look check saw it. Judge the
    # EVALUATED ends: at the leader's enter frame + frames, each tether empty sits at its anchor object's
    # evaluated world matrix @ declared local, and the line has length.
    for it in plan['leaders']:
        rec = [r for r in (ap.get('leaders') or []) if r[0] == it['id']]
        if len(rec) != 1:
            continue
        line, ta, tb = rec[0][1], rec[0][2], rec[0][3]
        fr = min(sc.frame_end, int(it['enter']['frame']) + int(it['enter']['frames']) + 30)
        sc.frame_set(fr); dg = bpy.context.evaluated_depsgraph_get()
        for tag, empty, end in (('A', ta, it['from']), ('B', tb, it['to'])):
            anchor = [o for o in bpy.data.objects if o.name == end['obj'] and o.library is None]
            if len(anchor) != 1:
                bad.append('leader %s tether %s: anchor %r editable objects %d' % (it['id'], tag, end['obj'], len(anchor)))
                continue
            from mathutils import Vector
            want = anchor[0].evaluated_get(dg).matrix_world @ Vector(end['local'])
            got = empty.evaluated_get(dg).matrix_world.translation
            if (got - want).length > 1e-3:
                bad.append('leader %s tether %s at f%d: evaluated %s, anchor point %s (%.3f off)'
                           % (it['id'], tag, fr, tuple(round(x, 3) for x in got), tuple(round(x, 3) for x in want),
                              (got - want).length))
        lw = line.evaluated_get(dg).matrix_world
        if max(lw.col[i].xyz.length for i in range(3)) <= 1e-6:
            bad.append('leader %s at f%d: line evaluates to zero length (invisible)' % (it['id'], fr))
    sc.frame_set(sc.frame_end)
    dg = bpy.context.evaluated_depsgraph_get()
    if plan.get('hubs') is not None:                  # KIT-MULTI-HUB
        hub_ms = {n: _m4(o.evaluated_get(dg).matrix_world) for n, o in ap['hubs'].items()}
        made_g = ap.get('grids') or {}
        grid_ms, linked_ok = {}, {}
        for gp in plan['grids']:
            m = made_g.get(gp['name'])
            if m is None:
                continue
            md = [x for x in m['grid'].modifiers if x.type == 'NODES']
            linked_ok[gp['name']] = bool(md and md[0].node_group is not None and md[0].node_group.library is not None)
            grid_ms[gp['name']] = _m4(m['grid'].evaluated_get(dg).matrix_world)
        if not made_g:
            bad.append('grids: none built (layer_grid not run on this layer)')
        bad += verify_grids(plan, hub_ms, grid_ms, linked_ok)
        log('VERIFY arrows layer: %d arrows at f%d, problems %d %s' % (len(ev), sc.frame_end, len(bad), bad[:6]))
        assert not bad, ('arrows layer differs from plan', bad)
        return {'arrows': len(ev), 'frame': sc.frame_end, 'problems': 0}
    hub_m = _m4(ap['hub'].evaluated_get(dg).matrix_world)
    if ap.get('grid'):
        md = [m for m in ap['grid']['grid'].modifiers if m.type == 'NODES']
        if not md or md[0].node_group is None or md[0].node_group.library is None:
            bad.append('grid: screen-width node group is not the linked kit asset (one master grid, linked)')
        bad += verify_grid(ap['plan'], hub_m, _m4(ap['grid']['grid'].evaluated_get(dg).matrix_world))
    log('VERIFY arrows layer: %d arrows at f%d, problems %d %s' % (len(ev), sc.frame_end, len(bad), bad[:6]))
    assert not bad, ('arrows layer differs from plan', bad)
    return {'arrows': len(ev), 'frame': sc.frame_end, 'problems': 0}
