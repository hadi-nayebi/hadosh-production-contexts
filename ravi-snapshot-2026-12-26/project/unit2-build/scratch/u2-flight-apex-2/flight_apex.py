"""U2-FLIGHT-APEX: re-author the 7 Unit 2 flights that miss the 80 px apex
(INVENTORY-DRAFT U2-12, 38, 40, 41, 60, 62, 64; 2 corner drops, 1 collision).

Why they missed: apply_u2v1.design_arc solved kit.motion.solve_arc with a
fits() test that held the element's FULL-SIZE bounding-box corners inside the
frame top on every flight frame, even while it grows from a 3% dot. For the
long/tall flights that cap stopped the gravity search far below the 80 px
rise (measured rises 5.1-66.8 px; the corner drops also grew to full size in
3-4 frames instead of at the apex).

Fix, per asset, same grammar as the 4 flights that pass and locked Unit 1:
origin unchanged (kit/origins PRECEDENT unit2 word / word_tall: closed
dictionary front page edge, tall galleon cards lower in the page block),
landing spot and frame unchanged, bounce keys after landing untouched.
Only the arc gravity is re-solved per flight -- smallest g (kit.motion
solve_arc, up = (0, 1, 0.3), the Unit 2 screen-up + height lift) whose apex
rises >= 80 px above launch through the spec camera -- and the grow is
re-keyed 0.03 at launch -> 1.0 at that apex (kit/sparse_keys grow_keys).
Location keys are sparse arc_keys_1d (X linear, Y/Z exact parabolas); the
landing key keeps its old interpolation and right handle, which encode the
first bounce hop, so bounces are byte-identical after landing.

g/apex_i below are the solved values (step 0.0005); roundtrip.py check I
re-solves through the spec camera and asserts they match, measures the rise
of the authored keys, and fails if a flight is dropped from the intended
differences or its landing moves. extract_spec.py calls apply_anim() so a
regeneration re-authors the same channels; apply is idempotent.
"""
import os, sys

ROOT = os.path.expanduser('~/workspace/projects/section-zero-blender')
sys.path.insert(0, os.path.join(ROOT, 'kit'))
import sparse_keys as S  # noqa: E402

UP = (0.0, 1.0, 0.3)   # Unit 2: screen-up = world +Y, plus height lift +Z
T = 16                 # kit.motion.FLIGHT_FRAMES

# row, owner, launch frame, landing frame, origin (kit/origins PRECEDENT key),
# solved gravity, apex offset, rise before (INVENTORY-DRAFT, px)
FLIGHTS = [
    dict(row='U2-12', owner='ID | print galleon', launch=110, land=126,
         origin='unit2 word: closed dictionary, front page edge',
         g=0.015, apex_i=7, rise_before_px=54.7),
    dict(row='U2-38', owner='B013 | Card galleon', launch=721, land=737,
         origin='unit2 word_tall: closed dictionary, lower in the page block',
         g=0.019, apex_i=6, rise_before_px=9.8),
    dict(row='U2-40', owner='B013 | Card yacht', launch=751, land=767,
         origin='unit2 word: closed dictionary, front page edge',
         g=0.019, apex_i=6, rise_before_px=49.0),
    dict(row='U2-41', owner='B013 | Card canoe', launch=806, land=822,
         origin='unit2 word: closed dictionary, front page edge',
         g=0.019, apex_i=6, rise_before_px=56.0),
    dict(row='U2-60', owner='Rank | canoe', launch=1517, land=1533,
         origin='unit2 word: closed dictionary, front page edge',
         g=0.019, apex_i=6, rise_before_px=66.8),
    dict(row='U2-62', owner='Rank | yacht', launch=1539, land=1555,
         origin='unit2 word: closed dictionary, front page edge',
         g=0.019, apex_i=6, rise_before_px=45.5),
    dict(row='U2-64', owner='Rank | galleon', launch=1561, land=1577,
         origin='unit2 word_tall: closed dictionary, lower in the page block',
         g=0.019, apex_i=6, rise_before_px=5.1),
]


def _key_at(keys, frame):
    for k in keys:
        if abs(k['co'][0] - frame) < 1e-6:
            return k
    raise AssertionError('no key at frame %s' % frame)


def apply_anim(anim):
    """Re-author the 7 flights' location+scale channels in the spec anim layer.
    Returns the list of (owner, path, index) channels changed. Idempotent:
    launch/landing values are read from the keys at those frames, which the
    re-authoring preserves exactly."""
    changed = []
    by_owner = {}
    for c in anim['channels']:
        by_owner.setdefault(c['owner'], []).append(c)
    for fl in FLIGHTS:
        L, C = fl['launch'], fl['land']
        assert C - L == T, fl
        chans = {(c['path'], c['index']): c for c in by_owner[fl['owner']]}
        for axis in range(3):
            c = chans[('location', axis)]
            p0 = _key_at(c['keys'], L)['co'][1]
            land_key = _key_at(c['keys'], C)
            p1 = land_key['co'][1]
            new = S.arc_keys_1d(L, T, p0, p1, fl['g'] * UP[axis])
            # landing key: keep old interpolation + right handle (first bounce hop)
            new[-1]['ipo'] = land_key['ipo']
            new[-1]['hr'] = list(land_key['hr'])
            c['keys'] = S.splice(c['keys'], new, L, C)
            c.update(source='U2-FLIGHT-APEX', fix='U2-FLIGHT-APEX')
            changed.append((fl['owner'], 'location', axis))
            c = chans[('scale', axis)]
            apex_f = L + fl['apex_i']
            old_full = max(k['co'][0] for k in c['keys']
                           if L <= k['co'][0] <= C and k['co'][1] >= 0.999)
            hi = max(old_full, apex_f)
            c['keys'] = S.splice(c['keys'], S.grow_keys(L, fl['apex_i']), L - 1, hi)
            c.update(source='U2-FLIGHT-APEX', fix='U2-FLIGHT-APEX')
            changed.append((fl['owner'], 'scale', axis))
    return changed


def intended_entry():
    return dict(
        id='U2-FLIGHT-APEX', status='applied', jobs=['U2-FLIGHT-APEX'],
        flights=[dict(row=f['row'], owner=f['owner'], launch=f['launch'],
                      land=f['land'], origin=f['origin'], g=f['g'],
                      apex_i=f['apex_i'], rise_before_px=f['rise_before_px'])
                 for f in FLIGHTS],
        what='7 of 11 flights missed the 80 px apex (INVENTORY-DRAFT; v1 fits() '
             'held full-size corners in frame while growing from a dot, capping '
             'the gravity search; 2 corner drops grew full in 3-4 f). Re-authored '
             'per flight from the same dictionary origin, same landing spot/frame, '
             'bounces untouched: smallest gravity (kit.motion.solve_arc, up '
             '(0,1,0.3)) rising >=80 px above launch through the spec camera, '
             'sparse arc_keys_1d location + grow_keys 0.03->1.0 at the apex '
             '(unit2-build/flight_apex.py; roundtrip I re-solves and measures). '
             'Difference window per flight: location launch..land, scale '
             'launch-1..apex; outside it channels match FIX1 as before')
