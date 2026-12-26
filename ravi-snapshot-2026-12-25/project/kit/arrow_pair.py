"""Staged kit addition (U3-KIT-STAGING-6, Dec 25 2026) -- one source per arrow.

REV-U3-KIT-STAGING-5 hole: arrow_seat.check_arrow and world_sizing.check_world_sizing
each derive "the standard head" from the shaft_d / length / overlap carried in THEIR
OWN record, so two records that disagree (seat static x0.612 + world episode with
shaft_d x0.612; world length capping head_dims) could each pass while the real
smallest head is x0.375 of standard.

Rule (Ravi rescope 16:49): per arrow, the SPEC ENTRY (unit3-build/spec/arrows.json,
filled from the fresh v6 dump) is the only source of the head-defining fields
BOUND = shaft_d, length, overlap {factor, mode, source, timing}; the seat record's
surface_z and clearance (SEAT_BOUND, read by arrow_seat only) are single-sourced the same way. The arrow_seat record
and the world_sizing record must each carry exactly those values (key present, equal
value); any difference or absence is refused by name. A spec entry still holding a
TODO_DUMP marker is refused by name (fail closed until spec fill). Only after the
binding holds are the two module checks run, so they judge one shared arrow.

Method source: single source of truth / "derive, don't duplicate" (build-system
practice: one declared input, every consumer reads it; mismatched copies are an
error, not a tolerance) -- the same principle as kit build_unit reading the spec.

Which fields are head-defining is not hand-picked: test_staging.py ast-scans both
modules for every record field that reaches expected_head / standard_head /
parse_overlap / overlap_timing and asserts that set == BOUND, so a new derivation
input cannot appear without this binding being extended.

U3-KIT-STAGING-7: the measured heads are tied too -- check_arrow ties the seat head and
head_tie_problems ties the world settled head to the spec's expected_head for every arrow,
including overlap null (REV-U3-KIT-STAGING-6 Q1/Q1b/Q1c).

Gate entry point: check_unit_arrows(specs, seat_recs, world_recs) -- the ONLY arrow entry point
for gate and builder; arrow_seat.check_arrow/check_arrows and world_sizing.check_world_sizing are
never called directly outside kit-staging tests (test_staging K7 scan enforces). Plain Python.
"""
import math

import arrow_seat as _S
import world_sizing as _W

BOUND = ('shaft_d', 'length', 'overlap')
# read by arrow_seat only (no cross-record disagreement possible), still single-sourced from the spec;
# clearance defaults to 0.0 in both plan_arrow and check_arrow, so absence == 0.0 on either side
SEAT_BOUND = (('surface_z', None), ('clearance', 0.0))
REL_TOL = 1e-6           # float32 round trip of a spec value through Blender is ~6e-8
TODO = 'TODO_DUMP'


def _lab(v):
    return _S._key_label(v)


def _todo_paths(x, path=''):
    if isinstance(x, str):
        return [path or '<value>'] if TODO in x else []
    if isinstance(x, dict):
        return [p for k, v in x.items() for p in _todo_paths(v, '%s.%s' % (path, k) if path else str(k))]
    if isinstance(x, (list, tuple)):
        return [p for i, v in enumerate(x) for p in _todo_paths(v, '%s[%d]' % (path, i))]
    return []


def _same_num(a, b, field):
    a = _S._num(a, field, positive=True)
    b = _S._num(b, field, positive=True)
    return math.isclose(a, b, rel_tol=REL_TOL, abs_tol=0.0)


def _overlap_diff(a, b, aid):
    """None when equal (both None, or same keys, same strings, same factor); else the differing part."""
    if a is None or b is None:
        return None if (a is None and b is None) else 'declared in one, None in the other'
    _S.parse_overlap(a, aid)
    _S.parse_overlap(b, aid)
    if set(a) != set(b):
        return 'keys %s vs %s' % (sorted(map(str, a)), sorted(map(str, b)))
    for k in sorted(a, key=str):
        same = _same_num(a[k], b[k], 'overlap.factor') if k == 'factor' else \
            (type(a[k]) is type(b[k]) and a[k] == b[k])
        if not same:
            return '%s %s vs spec %s' % (k, _lab(a[k]), _lab(b[k]))
    return None


def spec_problems(spec):
    """The spec entry itself: identity, filled (no TODO_DUMP), every BOUND key present and valid."""
    if not isinstance(spec, dict):
        return ['arrow spec entry: not a dict']
    aid = spec.get('id')
    if not isinstance(aid, str) or not aid.strip():
        return ['arrow spec entry: id missing']
    todo = _todo_paths(spec)
    if todo:
        return ['%s: spec entry not filled from the v6 dump (%s still %s)' % (aid, ', '.join(todo[:6]), TODO)]
    bad = []
    for f in BOUND:
        if f not in spec:
            bad.append('%s: spec entry has no %s (the spec is the only source; declare it, overlap: null for none)'
                       % (aid, f))
    if bad:
        return bad
    try:
        _S._num(spec['shaft_d'], 'shaft_d', positive=True)
        _S._num(spec['length'], 'length', positive=True)
        if spec['overlap'] is not None:
            _S.parse_overlap(spec['overlap'], aid)
        _S.plan_arrow(spec)          # the whole entry is the builder's input: head/sizing/surface/clearance valid
    except ValueError as e:
        bad.append('%s: spec entry %s' % (aid, str(e)[:200]))
    return bad


def binding_problems(spec, seat, world):
    """BOUND fields of both records == the spec entry's; identity seat.id == world.name == spec.id."""
    bad = spec_problems(spec)
    if bad:
        return bad
    aid = spec['id']
    recs = (('arrow_seat record', seat, 'id'), ('world_sizing record', world, 'name'))
    for what, rec, idk in recs:
        if not isinstance(rec, dict):
            bad.append('%s: %s missing or not a dict' % (aid, what))
            continue
        if rec.get(idk) != aid:
            bad.append('%s: %s %s %s does not name this spec arrow' % (aid, what, idk, _lab(rec.get(idk))))
            continue
        for f in BOUND:
            if f not in rec:
                bad.append('%s: %s has no %s (must carry the spec value)' % (aid, what, f))
                continue
            try:
                if f == 'overlap':
                    diff = _overlap_diff(rec[f], spec[f], aid)
                else:
                    diff = None if _same_num(rec[f], spec[f], f) else '%s vs spec %s' % (_lab(rec[f]), _lab(spec[f]))
            except ValueError as e:
                bad.append('%s: %s %s malformed -- %s' % (aid, what, f, str(e)[:160]))
                continue
            if diff:
                bad.append('%s: %s %s differs from the spec entry (%s; spec is the only source)'
                           % (aid, what, f, diff))
    if bad or not isinstance(seat, dict) or seat.get('id') != aid:
        return bad
    # seat-only inputs of the seat rule also come from the spec (surface the head rests on, clearance)
    for f, dflt in SEAT_BOUND:
        try:
            a = _S._num(seat.get(f, dflt), f)
            b = _S._num(spec.get(f, dflt), f)
        except ValueError as e:
            bad.append('%s: arrow_seat record %s malformed -- %s' % (aid, f, str(e)[:160]))
            continue
        if not math.isclose(a, b, rel_tol=REL_TOL, abs_tol=1e-9):
            bad.append('%s: arrow_seat record %s differs from the spec entry (%s vs spec %s; spec is the only source)'
                       % (aid, f, _lab(seat.get(f, dflt)), _lab(spec.get(f, dflt))))
    return bad


def head_tie_problems(spec, world):
    """U3-KIT-STAGING-7 (REV-U3-KIT-STAGING-6 hole Q1/Q1b/Q1c): for EVERY arrow -- overlap null,
    static or episode -- the world record's settled head (world_sizing.settled_dims) must equal
    arrow_seat.expected_head of the SPEC entry: sorted world dims == sorted (base, base, length)
    within arrow_seat.TOL_RATIO. arrow_seat.check_arrow already ties the seat head to the same
    expected_head, so both measured heads are tied to one expected head from one source.
    (world_sizing._tie_overlap returns early for overlap None; this closes that path.)"""
    aid = spec['id']
    try:
        hl, hb = _S.expected_head(spec['shaft_d'], spec['length'], spec['overlap'], aid)
    except ValueError as e:
        return ['%s: expected head not derivable from the spec entry -- %s' % (aid, str(e)[:160])]
    got = _W.settled_dims(world)
    if got is None:
        return ['%s: world_sizing record has no settled head size (constant dims outside the declared '
                'spans) to tie to the expected head' % aid]
    want = sorted((hb, hb, hl))
    got = sorted(got)
    if any(abs(g / w - 1.0) > _S.TOL_RATIO for g, w in zip(got, want)):
        return ['%s: world_sizing record settled head %s vs expected head %s (arrow_seat.expected_head of '
                'the spec entry, x%s) -- world head not tied to the expected head'
                % (aid, '/'.join('%.4g' % x for x in got), '/'.join('%.4g' % x for x in want),
                   '/'.join('%.3g' % (g / w) for g, w in zip(got, want)))]
    return []


def check_arrow_pair(spec, seat, world):
    """Binding first; the two module checks run only on a bound pair (one shared arrow); then the
    world record's settled head is tied to the spec's expected head for every arrow."""
    bad = binding_problems(spec, seat, world)
    if bad:
        return bad
    return _S.check_arrow(seat) + _W.check_world_sizing(world) + head_tie_problems(spec, world)


def check_unit_arrows(specs, seats, worlds):
    """Every spec arrow has exactly one seat and one world record and vice versa (set equality
    both ways, duplicates refused, empty evidence refused); each pair judged by check_arrow_pair."""
    if not isinstance(specs, list) or not specs:
        return ['arrow pairs: no spec entries (empty evidence)']
    bad = []
    if not isinstance(seats, list) or not isinstance(worlds, list):
        return ['arrow pairs: seat/world records must be lists']

    def index(items, key, what):
        out = {}
        for it in items:
            k = it.get(key) if isinstance(it, dict) else None
            if not isinstance(k, str) or not k.strip():
                bad.append('arrow pairs: %s entry without %s' % (what, key))
                continue
            if k in out:
                bad.append('%s: duplicate %s' % (k, what))
            out[k] = it
        return out
    S = index(specs, 'id', 'spec entry')
    A = index(seats, 'id', 'arrow_seat record')
    W = index(worlds, 'name', 'world_sizing record')
    for what, got in (('arrow_seat record', A), ('world_sizing record', W)):
        for k in sorted(set(S) - set(got)):
            bad.append('%s: no %s' % (k, what))
        for k in sorted(set(got) - set(S)):
            bad.append('%s: %s for an arrow not in the spec' % (k, what))
    for k in sorted(S):
        if k in A and k in W:
            bad += check_arrow_pair(S[k], A[k], W[k])
    return bad
