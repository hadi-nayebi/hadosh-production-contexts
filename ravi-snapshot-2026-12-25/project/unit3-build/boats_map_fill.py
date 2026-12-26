"""U3-BOATS-MAP: derive boats_map.boats story rows (FIX-PATTERNS P5a).

Story source (no camera input, radial() deleted):
  - canoe/kayak/speedboat/houseboat/hovercraft: true_xy(angle, radius) in
    unit3-ravi-v3/work/project/opening/maproom.py (c1 true-map XY) --
    canoe (149, 1.01), kayak (141, 1.01), speedboat (-61, 0.80),
    houseboat (-69, 0.80), hovercraft (-31, 1.43). Equal where the story
    says equal: canoe==kayak radius, speedboat==houseboat radius.
  - galleon/yacht/runabout/coracle/longship/trireme/carrack: XY literals in
    the same maproom.py (never radial()-bent); angle = atan2(y, x),
    radius = hypot(x, y), XY relative to the hub.
Cross-check: evaluated v6 dump (unit3-build/dump/v6.mw.f32) Map pin / Head
world positions at settled frames must sit on the same angle from the hub
(0.1, -0.58) with pin radius == story radius.
Length: the arrow spec length (spec/arrows.json map_arrows.items) -- one
length, never two (kit/arrow_layer.plan_arrows refuses a differing
boats_map length). Story radius - spec length == 0.091 for every boat
(pin sits 0.091 beyond the arrow tip: head at radius-0.096, spec length
head+0.005, maproom.pointer).
Photo: no B033/photo row -- the photograph's world arrow is removed; the
12 rows are exactly the 12 map arrows (consumer refuses extras by name).

Writes unit3-build/spec-boats-map-fill.json (fill only; U3-SPEC-MERGE
copies `boats` into spec/boats_map.json) and proof/boats-map-proof.json.
Plain Python, no Blender.
"""
import copy
import hashlib
import json
import math
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
UB = os.path.join(ROOT, 'unit3-build')
sys.path.insert(0, os.path.join(ROOT, 'kit'))
sys.path.insert(0, os.path.expanduser(
    '~/workspace/goals/section-zero-blender-film/hidden_files/ops'))

HUB = (0.1, -0.58, 0.1442)
PIN_BEYOND_TIP = 0.091
SETTLED_FRAMES = (2600, 2900, 3200, 3600, 4084)

# story: boat -> (angle_deg, pin radius) ; XY-literal boats derived below
STORY_TRUE_XY = {'canoe': (149.0, 1.01), 'kayak': (141.0, 1.01),
                 'speedboat': (-61.0, 0.800), 'houseboat': (-69.0, 0.800),
                 'hovercraft': (-31.0, 1.43)}
STORY_XY = {'galleon': (1.30, 0.633), 'yacht': (1.30, -0.595),
            'runabout': (-1.12, -0.595), 'coracle': (-1.041, 0.19),
            'longship': (-0.389, 0.779), 'trireme': (0.348, 0.840),
            'carrack': (0.830, 0.748)}
EXPECTED_OVERLAP = {'canoe': 0.826, 'kayak': 0.826,
                    'houseboat': 0.627, 'speedboat': 0.627,
                    'hovercraft': None, 'yacht': None}


def story():
    out = dict(STORY_TRUE_XY)
    for k, (x, y) in STORY_XY.items():
        out[k] = (math.degrees(math.atan2(y, x)), math.hypot(x, y))
    return out


def load_arrows():
    with open(os.path.join(UB, 'spec', 'arrows.json')) as fh:
        return json.load(fh)


def derive(arrows):
    st = story()
    boats = []
    for e in arrows['map_arrows']['items']:
        bid = e['id']
        if bid not in st:
            raise ValueError('%s: map arrow with no story row' % bid)
        ang, radius = st[bid]
        boats.append({'boat': bid, 'angle_deg': ang, 'length': e['length']})
    extra = sorted(set(st) - {b['boat'] for b in boats})
    if extra:
        raise ValueError('story rows with no map arrow: %s' % extra)
    return boats


def validate(boats, arrows):
    """Refuse by name anything that is not exactly the derived story rows
    matching the arrow plan. Returns True only on the exact rows."""
    if isinstance(boats, str) or not isinstance(boats, list):
        raise ValueError('boats_map.boats: not a list of rows: %r' % (boats,))
    items = {e['id']: e for e in arrows['map_arrows']['items']}
    st = story()
    seen = set()
    for b in boats:
        if not isinstance(b, dict):
            raise ValueError('boats_map.boats: row not a dict: %r' % (b,))
        if set(b) != {'boat', 'angle_deg', 'length'}:
            raise ValueError('boats_map.boats: row keys %s != {boat, angle_deg, length}: %r'
                             % (sorted(b), b))
        name = b['boat']
        if not isinstance(name, str) or 'TODO' in name:
            raise ValueError('boats_map.boats: bad boat name %r' % (name,))
        if name in seen:
            raise ValueError('boats_map.boats: duplicate boat %r' % name)
        seen.add(name)
        if name not in items:
            raise ValueError('boats_map.boats: %r has no map arrow '
                             '(photo/world-arrow rows are removed)' % name)
        for field in ('angle_deg', 'length'):
            v = b[field]
            if isinstance(v, bool) or not isinstance(v, (int, float)) \
                    or not math.isfinite(v):
                raise ValueError('%s %s: not a finite number: %r' % (name, field, v))
        want_ang, radius = st[name]
        if abs(b['angle_deg'] - want_ang) > 1e-9:
            raise ValueError('%s angle_deg %.9g != story angle %.9g'
                             % (name, b['angle_deg'], want_ang))
        if abs(b['length'] - items[name]['length']) > 1e-9:
            raise ValueError('%s length %.9g != arrow spec length %.9g '
                             '(one length, never two)'
                             % (name, b['length'], items[name]['length']))
        if abs(radius - b['length'] - PIN_BEYOND_TIP) > 1e-6:
            raise ValueError('%s story radius %.6g - length %.6g != %.3f pin offset'
                             % (name, radius, b['length'], PIN_BEYOND_TIP))
    missing = sorted(set(items) - seen)
    if missing:
        raise ValueError('boats_map.boats: missing boats %s' % missing)
    if len(boats) != 12:
        raise ValueError('boats_map.boats: %d rows, expected 12' % len(boats))
    # story-equal radii stay equal; declared overlap factors as briefed
    by = {b['boat']: b for b in boats}
    for a, c in (('canoe', 'kayak'), ('speedboat', 'houseboat')):
        if abs(by[a]['length'] - by[c]['length']) > 1e-6:
            raise ValueError('%s/%s story-equal lengths differ: %.6g vs %.6g'
                             % (a, c, by[a]['length'], by[c]['length']))
    for name, factor in EXPECTED_OVERLAP.items():
        ov = items[name].get('overlap')
        got = None if ov is None else ov.get('factor')
        if got != factor:
            raise ValueError('%s overlap factor %r != %r' % (name, got, factor))
    return True


def dump_cross_check(boats):
    """Angles/radii from the evaluated v6 dump at settled frames."""
    import numpy as np
    with open(os.path.join(UB, 'dump', 'v6.json')) as fh:
        d = json.load(fh)
    keys = d['keys']
    ki = {k: i for i, k in enumerate(keys)}
    mw = np.memmap(os.path.join(UB, 'dump', 'v6.mw.f32'),
                   dtype=np.float32, mode='r').reshape(4084, len(keys), 12)
    pres = np.memmap(os.path.join(UB, 'dump', 'v6.pres.u8'),
                     dtype=np.uint8, mode='r').reshape(4084, len(keys))
    st = story()
    worst_ang = worst_r = 0.0
    for b in boats:
        name = b['boat']
        for pre, want_r in (('Map pin | ', st[name][1]),
                            ('Head | ', st[name][1] - 0.096)):
            n = pre + name
            if n not in ki:
                raise ValueError('dump: %s missing' % n)
            for f in SETTLED_FRAMES:
                if not pres[f - 1, ki[n]]:
                    raise ValueError('dump: %s not present at frame %d' % (n, f))
                m = np.asarray(mw[f - 1, ki[n]], dtype=np.float64).reshape(3, 4)
                dx, dy = m[0, 3] - HUB[0], m[1, 3] - HUB[1]
                ang = math.degrees(math.atan2(dy, dx))
                r = math.hypot(dx, dy)
                worst_ang = max(worst_ang, abs(ang - b['angle_deg']))
                worst_r = max(worst_r, abs(r - want_r))
                if abs(ang - b['angle_deg']) > 1e-3:
                    raise ValueError('dump %s f%d angle %.6f != story %.6f'
                                     % (n, f, ang, b['angle_deg']))
                if abs(r - want_r) > 1e-4:
                    raise ValueError('dump %s f%d radius %.6f != %.6f'
                                     % (n, f, r, want_r))
    return {'frames': list(SETTLED_FRAMES), 'worst_angle_deg': worst_ang,
            'worst_radius': worst_r, 'dump_sha256': d['sha256_before']}


def consumer_check(boats, arrows):
    """The real consumer: kit/arrow_layer.plan_arrows must accept the rows
    (tails at hub, dir = story angle) and refuse the known-bads by name."""
    import arrow_layer
    arrows = _with_material(arrows)
    plans = arrow_layer.plan_arrows(arrows, {'boats': boats}, HUB)
    by = {b['boat']: b for b in boats}
    n_map = 0
    for p in plans:
        if p['kind'] != 'map':
            continue
        n_map += 1
        if tuple(p['tail']) != HUB:
            raise ValueError('%s tail %r != hub %r' % (p['id'], p['tail'], HUB))
        want = math.radians(by[p['id']]['angle_deg'])
        got = math.atan2(p['dir'][1], p['dir'][0])
        if abs(got - want) > 1e-12 or abs(p['dir'][2]) > 0:
            raise ValueError('%s dir angle %.9g != story %.9g' % (p['id'], got, want))
        if abs(p['length'] - by[p['id']]['length']) > 1e-12:
            raise ValueError('%s plan length != boats_map length' % p['id'])
    if n_map != 12:
        raise ValueError('plan_arrows: %d map arrows, expected 12' % n_map)
    return n_map


def _with_material(arrows):
    # material declaration is the arrow redo/merge scope, not boats_map:
    # dummy material on a copy so plan_arrows reaches the boats rows.
    arrows = copy.deepcopy(arrows)
    if isinstance(arrows.get('overlap_episodes'), str):
        arrows['overlap_episodes'] = None  # TODO owned by taste Q4, not boats_map
    for e in arrows['map_arrows']['items']:
        e.setdefault('material', {'shaft': 'probe-' + e['id'], 'head': 'probe-' + e['id']})
    for e in arrows.get('history_axis', []):
        e.setdefault('material', {'shaft': 'probe-axis', 'head': 'probe-axis'})
    return arrows


def known_bads(boats, arrows):
    import arrow_layer
    arrows = _with_material(arrows)
    cases = []

    def mutated(fn):
        b = copy.deepcopy(boats)
        fn(b)
        return b

    def row(b, name):
        return next(r for r in b if r['boat'] == name)

    # plan_arrows takes angle as input (any angle plans); validate owns
    # angle-vs-story. The other cases must be refused by BOTH.
    cases.append(('angle off', mutated(
        lambda b: row(b, 'canoe').update(angle_deg=148.0))))
    cases.append(('length off', mutated(
        lambda b: row(b, 'galleon').update(length=1.30))))
    cases.append(('photo world arrow present', mutated(
        lambda b: b.append({'boat': 'photo', 'angle_deg': 0.0, 'length': 1.0}))))
    cases.append(('B033 row present', mutated(
        lambda b: b.append({'boat': 'B033', 'angle_deg': 0.0, 'length': 1.0}))))
    cases.append(('TODO string', 'TODO_DUMP:story values per boat'))
    cases.append(('duplicate boat', mutated(lambda b: b.append(dict(b[0])))))
    cases.append(('missing boat', mutated(lambda b: b.pop())))
    cases.append(('extra key', mutated(
        lambda b: row(b, 'yacht').update(shrink=0.9))))
    cases.append(('story-equal broken', mutated(
        lambda b: row(b, 'kayak').update(length=row(b, 'kayak')['length'] + 0.01))))
    results = []
    for label, bad in cases:
        checkers = [('validate', lambda x: validate(x, arrows))]
        if label not in ('angle off', 'extra key', 'story-equal broken'):
            checkers.append(('plan_arrows', lambda x: arrow_layer.plan_arrows(
                arrows, {'boats': x}, HUB)))
        for who, fn in checkers:
            try:
                fn(bad)
            except Exception as e:  # noqa: BLE001 - refusal by name is the proof
                results.append('%s/%s refused: %s' % (label, who, e))
            else:
                raise AssertionError('known-bad %s accepted by %s' % (label, who))
    return results


def main():
    arrows = load_arrows()
    boats = derive(arrows)
    validate(boats, arrows)
    dump = dump_cross_check(boats)
    n_map = consumer_check(boats, arrows)
    bads = known_bads(boats, arrows)

    def check(x):
        try:
            return validate(x, arrows)
        except Exception:  # noqa: BLE001
            return False

    from known_bad_shapes import assert_all_fail
    # not-applicable: no declared-evidence/proof fields, no dict-keyed
    # entries, no bools, no one-sided/identity/boundary/timestamp/matrix/
    # container/extent structure in a flat {boat, angle_deg, length} list
    report = assert_all_fail(check, boats, allow_not_applicable=[
        'declared_evidence_skipped', 'duplicate_keep_last',
        'bool_fraction_as_int', 'one_side_only',
        'identity_swap_count_preserving', 'boundary_and_span',
        'timestamp_value', 'matrix_improper', 'wrong_container',
        'extent_vs_origin'])
    n_mut = sum(v['mutants'] for v in report.values())
    print('catalogue: %d mutants, 0 surviving, 0 crashed' % n_mut)

    fill = {
        'job': 'U3-BOATS-MAP',
        'status': 'fill only; U3-SPEC-MERGE copies boats into spec/boats_map.json',
        'hub': list(HUB),
        'rule': 'XY = angle x length on the tray plane from story values; '
                'no camera input; radial() deleted (FIX-PATTERNS P5a)',
        'boats': boats,
        'derivation': {
            'true_xy_story': {k: list(v) for k, v in STORY_TRUE_XY.items()},
            'xy_literals': {k: list(v) for k, v in STORY_XY.items()},
            'source': 'unit3-ravi-v3/work/project/opening/maproom.py XY/true_xy',
            'length': 'spec/arrows.json map_arrows.items length (one length); '
                      'story pin radius = length + 0.091',
            'photo': 'no B033/photo row: photograph world arrow removed',
            'dump_cross_check': dump,
            'consumer': 'kit/arrow_layer.plan_arrows accepted %d map arrows, '
                        'tails at hub, dir = story angle' % n_map,
        },
    }
    out = os.path.join(UB, 'spec-boats-map-fill.json')
    with open(out, 'w') as fh:
        json.dump(fill, fh, indent=1)
        fh.write('\n')
    proof = {'boats': boats, 'dump_cross_check': dump,
             'known_bads_refused': bads, 'catalogue_mutants_killed': n_mut,
             'fill_sha256': hashlib.sha256(open(out, 'rb').read()).hexdigest()}
    pout = os.path.join(UB, 'proof', 'boats-map-proof.json')
    with open(pout, 'w') as fh:
        json.dump(proof, fh, indent=1)
        fh.write('\n')
    for b in boats:
        print('%-10s angle %12.6f  length %.9f' % (b['boat'], b['angle_deg'], b['length']))
    print('PASS boats=%d dump worst_ang=%.2e deg worst_r=%.2e known_bads=%d refused'
          % (len(boats), dump['worst_angle_deg'], dump['worst_radius'], len(bads)))
    print('wrote', out)


if __name__ == '__main__':
    main()
