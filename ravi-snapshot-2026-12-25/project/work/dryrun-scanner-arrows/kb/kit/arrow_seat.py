"""Staged kit addition (U3-KIT-STAGING, Dec 25 2026) -- FIX-PATTERNS P1/P2.

Arrow head built ONCE from the kit standard and seated on its surface by a
geometry rule, never a nudge and never a blanket upgrade.

Method source: kit/arrows.py head_dims / needs_upgrade (Hadi's Dec 23 arrow
standard: head length = 8.5 x shaft diameter, base = 0.80 x length, <= 35%
of arrow length); seat rule = rigging practice "an attached element is
positioned by its relationship to the surface it rests on" (FIX-PATTERNS
P1: lift the whole arrow so axis z = surface z + head base radius; the rod
rides at that height, so the head never needs its own offset).

Round 2 (U3-KIT-STAGING-2, per REV-U3-KIT-STAGING): the KEPT world-space
overlap shrink is a DECLARED per-arrow input, never decided here. An arrow
whose head gives way to a neighbour declares
    overlap = {'factor': f, 'mode': 'shrink' | 'thinner', 'source': 'world_overlap'}
  shrink  = length and base x f about the tip (kit stable_overlap_factors /
            separate_tray_heads: "scaled about its own tip, length and width alike");
  thinner = base x f only, length standard (Hadi's open alternative for
            houseboat/speedboat -- both stay expressible; the spec chooses).
Unit 3 keep list (INVENTORY-GEN): canoe/kayak x0.904, houseboat/speedboat x0.612.
The factor is constant per arrow (stable in time, kit OVERLAP rule) and from
WORLD overlap only: a screen/camera-derived source is refused (world-space
rule, Hadi Dec 24 15:18). Undeclared arrows are judged at the standard, so an
undeclared x0.612 head fails. Unknown spec keys are refused by name; a record
key that looks like an overlap declaration but is not `overlap` is refused by
name (a misspelt declaration never silently reads as standard).

Round 5 (U3-KIT-STAGING-5, per REV-U3-KIT-STAGING-4): ONE meaning per declared
factor. overlap.timing is required:
  static  = the head is permanently standard x factor (kit separate_tray_heads,
            Units 3/4: cone mesh shrunk once about its tip); arrow_seat expects
            standard x factor and world_sizing refuses any overlap span;
  episode = the head is built at the standard size and shrinks only during a
            declared overlap episode (kit stable_overlap_factors); arrow_seat
            expects the STANDARD head and world_sizing ties the settled size to
            the standard head and judges the episode down to standard x factor.
The two checks read the same field with the same meaning, so a factor can never
be applied twice (review probe case A: x0.612 built then x0.612 episode =
x0.375 of standard). Missing or misspelt timing is refused by name. Which timing
each Unit 3 arrow uses comes from the v6 dump, never a guess.

Plain Python. Merge into kit/arrows.py after the Unit 2 render frees kit/.
"""
import re
import math
import os
import sys

_KIT = os.path.dirname(os.path.abspath(__file__))
if _KIT not in sys.path:
    sys.path.insert(0, _KIT)
import arrows as _A  # noqa: E402  (plain-Python safe: math/os/sys only)

TOL_RATIO = 0.02      # proportion tolerance (FIX-PATTERNS P1 proof: 8.5 +/- 2%)
TOL_SEAT = 1e-4       # world units (FIX-PATTERNS P1 proof)
MAX_ABS = 1e6         # any world value beyond this is corrupt input
OVERLAP_MODES = ('shrink', 'thinner')
OVERLAP_SOURCES = ('world_overlap',)
OVERLAP_TIMINGS = ('static', 'episode')
OVERLAP_KEYS = frozenset({'factor', 'mode', 'source', 'timing'})
SPEC_KEYS = frozenset({'id', 'shaft_d', 'length', 'surface_z', 'clearance', 'head', 'sizing', 'overlap',
                       'material'})
# 'material' (KIT-BUILD-ARROWS-GRID-2) is look, not geometry: arrow_seat never reads it; kit/arrow_layer.plan_material
# validates it ({shaft: name | [band names], head: name}, missing refused by name) and the builder assigns it.
_OVERLAPISH = re.compile(r'overlap|shrink|factor|thinner', re.I)


def _num(v, name, positive=False):
    """Finite real number or ValueError naming the field. Bools refused;
    huge ints refused without float overflow (guarded conversion)."""
    if isinstance(v, bool) or not isinstance(v, (int, float)):
        raise ValueError('%s: not a number (%s)' % (name, type(v).__name__))
    if isinstance(v, int) and abs(v) > MAX_ABS:
        raise ValueError('%s: out of range (int with %d digits)'
                         % (name, len(str(abs(v))) if abs(v) < 10 ** 4000 else 4000))
    f = float(v)
    if not math.isfinite(f) or abs(f) > MAX_ABS:
        raise ValueError('%s: non-finite or out of range' % name)
    if positive and f <= 0:
        raise ValueError('%s: must be > 0' % name)
    return f


def standard_head(shaft_d, length=None):
    """(head_len, head_base_d) from the kit standard -- the only source of head numbers."""
    shaft_d = _num(shaft_d, 'shaft_d', positive=True)
    if length is not None:
        length = _num(length, 'length', positive=True)
    return _A.head_dims(shaft_d, length)


def seat_axis_z(surface_z, head_base_d, clearance=0.0):
    """Axis height that puts the cone's lowest point exactly on the surface."""
    surface_z = _num(surface_z, 'surface_z')
    head_base_d = _num(head_base_d, 'head_base_d', positive=True)
    clearance = _num(clearance, 'clearance')
    if clearance < 0:
        raise ValueError('clearance: must be >= 0 (a negative clearance sinks the head)')
    return surface_z + head_base_d / 2.0 + clearance


def _key_label(k):
    if isinstance(k, int) and not isinstance(k, bool) and abs(k) > 10 ** 6:
        return 'int(%d bits)' % k.bit_length()
    try:
        r = repr(k)
    except ValueError:
        return '<%s, unprintable>' % type(k).__name__
    return r if len(r) <= 60 else r[:57] + '...'


def parse_overlap(ov, aid):
    """None (undeclared) -> (1.0, 1.0). Declared -> (len_factor, base_factor).
    Every malformed shape raises ValueError naming the field."""
    if ov is None:
        return 1.0, 1.0
    if not isinstance(ov, dict):
        raise ValueError('%s: overlap must be a dict {factor, mode, source, timing}, got %s'
                         % (aid, type(ov).__name__))
    unk = sorted(_key_label(k) for k in ov if k not in OVERLAP_KEYS)
    if unk:
        raise ValueError('%s: overlap has unknown keys %s (allowed factor, mode, source, timing)'
                         % (aid, ', '.join(unk)))
    f = _num(ov.get('factor'), 'overlap.factor', positive=True)
    if not f < 1.0:
        raise ValueError('%s: overlap.factor %.4g must be < 1 (declare nothing for an unshrunk head)'
                         % (aid, f))
    mode = ov.get('mode')
    if mode not in OVERLAP_MODES:
        raise ValueError('%s: overlap.mode must be one of %s, got %s'
                         % (aid, OVERLAP_MODES, _key_label(mode)))
    src = ov.get('source')
    if src not in OVERLAP_SOURCES:
        raise ValueError('%s: overlap.source must be %s (world overlap only, never camera/screen), got %s'
                         % (aid, OVERLAP_SOURCES[0], _key_label(src)))
    tm = ov.get('timing')
    if tm not in OVERLAP_TIMINGS:
        raise ValueError('%s: overlap.timing must be one of %s (static = head built once at standard x factor; '
                         'episode = standard head shrinking only inside a declared overlap span), got %s'
                         % (aid, OVERLAP_TIMINGS, _key_label(tm)))
    return (f, f) if mode == 'shrink' else (1.0, f)


def overlap_timing(ov, aid='arrow'):
    """None (undeclared) or the validated 'static' / 'episode' (ValueError naming the field)."""
    if ov is None:
        return None
    parse_overlap(ov, aid)
    return ov['timing']


def rest_factors(ov, aid='arrow'):
    """(len_factor, base_factor) of the head at REST (outside any overlap episode):
    static -> the declared factor (built once); episode / undeclared -> (1, 1) standard."""
    lf, bf = parse_overlap(ov, aid)
    return (lf, bf) if overlap_timing(ov, aid) == 'static' else (1.0, 1.0)


def expected_head(shaft_d, length=None, overlap=None, aid='arrow'):
    """(head_len, head_base_d) the arrow must have at rest: standard x declared factor
    for a static overlap, the standard head for an episode overlap (shrink judged by world_sizing)."""
    hl, hb = standard_head(shaft_d, length)
    lf, bf = rest_factors(overlap, aid)
    return hl * lf, hb * bf


def plan_arrow(spec):
    """Spec entry -> built numbers. spec = {id, shaft_d, length?, surface_z,
    clearance?, head: 'standard', sizing: 'world'}. Refuses literal head numbers
    (head built once from the standard) and camera sizing (P5c)."""
    if not isinstance(spec, dict):
        raise ValueError('arrow spec: not a dict')
    aid = spec.get('id')
    if not isinstance(aid, str) or not aid.strip():
        raise ValueError('arrow spec: id missing')
    unk = sorted(_key_label(k) for k in spec if k not in SPEC_KEYS)
    if unk:
        raise ValueError('%s: unknown arrow spec keys %s (allowed %s)'
                         % (aid, ', '.join(unk), ', '.join(sorted(SPEC_KEYS))))
    if spec.get('head') != 'standard':
        raise ValueError('%s: head must be "standard" (computed once from head_dims), got %s'
                         % (aid, _key_label(spec.get('head'))))
    if spec.get('sizing', 'world') != 'world':
        raise ValueError('%s: sizing must be "world" (no camera-derived size), got %r'
                         % (aid, spec.get('sizing')))
    hl, hb = expected_head(spec.get('shaft_d'), spec.get('length'), spec.get('overlap'), aid)
    z = seat_axis_z(spec.get('surface_z'), hb, spec.get('clearance', 0.0))
    out = {'id': aid, 'head_len': hl, 'head_base_d': hb, 'axis_z': z,
           'rod_z': z, 'sizing': 'world'}
    if spec.get('overlap') is not None:
        out['overlap'] = dict(spec['overlap'])
    return out


def check_arrow(rec):
    """Judge one built/dumped arrow: rec = {id, shaft_d, length?, head_len,
    head_base_d, axis_z, surface_z, clearance?}. Returns list of named problems ([] = PASS).
    Head-once: head_len within 2% of the standard (a doubled head fails even
    though kit needs_upgrade() says it 'meets' the standard). Seat: cone min z
    >= surface z - 1e-4 and sits exactly on surface + declared clearance
    (+/- 1e-4): the seat is a rule, so a floating head fails too."""
    if not isinstance(rec, dict):
        return ['arrow record: not a dict']
    aid = rec.get('id')
    if not isinstance(aid, str) or not aid.strip():
        return ['arrow record: id missing (identity required)']
    odd = sorted(_key_label(k) for k in rec
                 if k != 'overlap' and isinstance(k, str) and _OVERLAPISH.search(k))
    if odd:
        return ['%s: overlap-like keys %s -- the declaration field is `overlap`' % (aid, ', '.join(odd))]
    try:
        hl_std, hb_std = expected_head(rec.get('shaft_d'), rec.get('length'), rec.get('overlap'), aid)
        hl = _num(rec.get('head_len'), 'head_len', positive=True)
        hb = _num(rec.get('head_base_d'), 'head_base_d', positive=True)
        z = _num(rec.get('axis_z'), 'axis_z')
        sz = _num(rec.get('surface_z'), 'surface_z')
        cl = _num(rec.get('clearance', 0.0), 'clearance')
        if cl < 0:
            raise ValueError('clearance: must be >= 0')
    except ValueError as e:
        return ['%s: %s' % (aid, e)]
    bad = []
    if abs(hl / hl_std - 1.0) > TOL_RATIO:
        bad.append('%s: head length %.4g vs expected %.4g (x%.3g) -- head not built once from standard x declared overlap (static) / standard (episode)'
                   % (aid, hl, hl_std, hl / hl_std))
    if abs(hb / hb_std - 1.0) > TOL_RATIO:
        bad.append('%s: head base %.4g vs expected %.4g (standard x declared static overlap / standard for episode)' % (aid, hb, hb_std))
    dip = sz - (z - hb / 2.0)
    if dip > TOL_SEAT:
        bad.append('%s: head dips %.4g u below the surface' % (aid, dip))
    elif abs((z - hb / 2.0) - (sz + cl)) > TOL_SEAT:
        bad.append('%s: head floats %.4g u off its declared seat (surface + clearance %.4g)'
                   % (aid, (z - hb / 2.0) - (sz + cl), cl))
    return bad


def check_arrows(recs, expected):
    """All arrows against the spec's expected id set (set equality both ways);
    empty evidence fails, duplicate ids fail."""
    if not isinstance(expected, (list, tuple, set)) or not expected or \
            any(not isinstance(e, str) or not e.strip() for e in expected):
        return ['arrows: expected id set missing or malformed']
    if not isinstance(recs, list) or not recs:
        return ['arrows: no records (empty evidence)']
    bad, seen = [], set()
    got = {r.get('id') for r in recs if isinstance(r, dict) and isinstance(r.get('id'), str)}
    miss, extra = sorted(set(expected) - got), sorted(got - set(expected))
    if miss:
        bad.append('arrows: expected arrows missing %s' % miss)
    if extra:
        bad.append('arrows: unexpected arrows %s' % extra)
    if len(set(expected)) != len(list(expected)):
        bad.append('arrows: expected set has duplicates')
    for r in recs:
        rid = r.get('id') if isinstance(r, dict) else None
        if isinstance(rid, str) and rid in seen:
            bad.append('%s: duplicate record' % rid)
        seen.add(rid if isinstance(rid, str) else id(r))
        bad += check_arrow(r)
    return bad
