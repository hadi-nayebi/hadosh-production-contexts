"""U2-FLIGHT-APEX + U2-FLIGHT-APEX-2: re-author the 7 Unit 2 flights that
miss the 80 px apex (INVENTORY-DRAFT U2-12, 38, 40, 41, 60, 62, 64; 2 corner
drops, 1 collision), with the whole element inside the frame.

Why they missed: apply_u2v1.design_arc solved kit.motion.solve_arc with a
fits() test that held the element's FULL-SIZE bounding-box corners inside the
frame top on every flight frame, even while it grows from a 3% dot. For the
long/tall flights that cap stopped the gravity search far below the 80 px
rise (measured rises 5.1-66.8 px; the corner drops also grew to full size in
3-4 frames instead of at the apex).

U2-FLIGHT-APEX re-solved the gravity from the same dictionary origin and
proved rise >= 80 px of the flight ORIGIN. REV-U2-FLIGHT-APEX (shortcut):
at the apex the card is full size and its top is head_px above the origin
(bound_box measured in Blender, unit2-ravi-v1/logs/apply_u2v1.txt FLY lines),
so 6 of 7 cards clipped the frame top (element top -6..-64 px). Rise >= 80
and element-in-frame cannot both hold from the old launch origins (Rank
galleon needs launch y_px >= head 197 + 6 + rise 80 = 283; it launched at
216.6), and lowering z alone cannot gain the screen height (camera overhead:
BOOK -> BOOK_LOW, dz -0.23, gains only ~9 px).

Fix (U2-FLIGHT-APEX-2), per asset, same grammar as the 4 flights that pass
and locked Unit 1: the origin is lowered to the low page-block height
(z 0.22, the kit/origins word_tall precedent) and out of the dictionary's
front page edge (world -Y, toward the tray) by the smallest per-asset amount
(step 0.005 u) that keeps the element top >= 8 px inside the frame on every
flight frame, element extent = head_px x grow factor, depth-corrected from
the landing frame where head_px was measured. Landing spot and frame
unchanged, bounce keys after landing untouched. Gravity is re-solved per
flight -- smallest g (kit.motion solve_arc, up = (0, 1, 0.3), the Unit 2
screen-up + height lift) whose apex rises >= 80 px above the new launch
through the spec camera -- and the grow is re-keyed 0.03 at launch -> 1.0 at
that apex (kit/sparse_keys grow_keys). Location keys are sparse arc_keys_1d
(X linear, Y/Z exact parabolas); the landing key keeps its old interpolation
and right handle, which encode the first bounce hop, so bounces are
byte-identical after landing. The launch key is the first location key, so
the pre-launch held position (CONSTANT extrapolation, scale ~0) moves with
the new origin explicitly; roundtrip A/B shift the FIX1 reference by the
recorded (origin_dy, origin_dz) on pre-launch frames, so every frame is
still proven, none excluded.

g/apex_i/origin below are the solved values (g step 0.0005, dy step 0.005);
roundtrip.py check I re-solves through the spec camera and asserts they
match, measures rise AND element top of the authored keys every flight
frame, and fails if a flight is dropped from the intended differences, its
landing moves, or the old origin-only arc is restored (known-bad).
extract_spec.py calls apply_anim() so a regeneration re-authors the same
channels; apply is idempotent because the launch location is the recorded
absolute origin_loc, never a delta added to the current key.

U2-FLIGHT-APEX-3 (REV-U2-FLIGHT-APEX-2, shortcut): U2-12's plaque is a
sibling companion of the print and must fly RIGID with it -- v1 fly() moved
the pair as one card, plaque = centre + rest_offset x grow factor. Giving
the plaque its own arc (same g/grow, own endpoints, as -2 did) lerps its
offset in time while grow reaches 1.0 at the apex, sliding it 23-25 px
against the print at f115-117. Companion location is therefore authored
directly as owner arc point + rest_offset x grow(t) on every flight frame.
Owner arc and grow are each quadratic (grow piecewise: ease-out to the
apex, then 1.0), so the companion law is piecewise quadratic with breaks
at launch/apex/land and sparse Bezier keys there (handles at the segment
thirds, degree-elevated quadratics) reproduce it exactly, well under the
1 px tolerance check I asserts. Landing key co/interpolation/right handle
and every bounce key after it stay byte-identical (the established
pattern: only the flight-side left handle follows the new law); origins,
gravity, grow, landing and the other six flights are unchanged.
"""
import os, sys

ROOT = os.path.expanduser('~/workspace/projects/section-zero-blender')
sys.path.insert(0, os.path.join(ROOT, 'kit'))
import sparse_keys as S  # noqa: E402

UP = (0.0, 1.0, 0.3)   # Unit 2: screen-up = world +Y, plus height lift +Z
T = 16                 # kit.motion.FLIGHT_FRAMES
HEAD_SOURCE = ('bound_box head px measured in Blender at the landing pose, '
               'unit2-ravi-v1/logs/apply_u2v1.txt FLY lines')
ORIGIN = ('closed dictionary, lower in the page block (z 0.22, kit/origins '
          'word_tall precedent), out of the front page edge toward the tray')

# row, owner, launch frame, landing frame, head_px (element top above origin
# at full size, landing depth), origin shift from the old launch key
# (world = local axes for these chains; dy out of the front edge, dz down to
# the low page-block height), absolute local launch location, world launch
# point, solved gravity, apex offset, rise before (INVENTORY-DRAFT, px)
FLIGHTS = [
    dict(row='U2-12', owner='ID | print galleon', launch=110, land=126,
         head_px=137, origin_dy=-0.09, origin_dz=-0.23,
         origin_loc=[-3.76, 0.542715, 0.136015],
         origin_world=[-2.36, -0.0373, 0.22],
         # sticker + plaque fly as one rigid card (v1 fly() centre +
         # rest_offset x grow, U2-FLIGHT-APEX-3): the plaque is a sibling
         # object in the same parent frame; rest_offset is its landing
         # location minus the owner's, and its launch origin is the owner
         # origin + rest_offset x 0.03 (the grow dot), both asserted in
         # apply_anim against the spec keys
         companions=[dict(owner='ID | galleon plaque',
                          origin_loc=[-3.76, 0.537285, 0.135985],
                          rest_offset=[0.0, -0.181, -0.001])],
         g=0.014, apex_i=7, rise_before_px=54.7),
    dict(row='U2-38', owner='B013 | Card galleon', launch=721, land=737,
         head_px=192, origin_dy=-0.31, origin_dz=0.0,
         origin_loc=[-2.4, 0.31, 0.136],
         origin_world=[-2.3, -0.27, 0.22],
         g=0.015, apex_i=7, rise_before_px=9.8),
    dict(row='U2-40', owner='B013 | Card yacht', launch=751, land=767,
         head_px=140, origin_dy=-0.105, origin_dz=-0.23,
         origin_loc=[-2.46, 0.525, 0.136],
         origin_world=[-2.36, -0.055, 0.22],
         g=0.018, apex_i=6, rise_before_px=49.0),
    dict(row='U2-41', owner='B013 | Card canoe', launch=806, land=822,
         head_px=132, origin_dy=-0.065, origin_dz=-0.23,
         origin_loc=[-2.46, 0.565, 0.136],
         origin_world=[-2.36, -0.015, 0.22],
         g=0.018, apex_i=6, rise_before_px=56.0),
    dict(row='U2-60', owner='Rank | canoe', launch=1517, land=1533,
         head_px=121, origin_dy=-0.02, origin_dz=-0.23,
         origin_loc=[-2.46, 0.61, 0.136],
         origin_world=[-2.36, 0.03, 0.22],
         g=0.0185, apex_i=6, rise_before_px=66.8),
    dict(row='U2-62', owner='Rank | yacht', launch=1539, land=1555,
         head_px=142, origin_dy=-0.11, origin_dz=-0.23,
         origin_loc=[-2.46, 0.52, 0.136],
         origin_world=[-2.36, -0.06, 0.22],
         g=0.0175, apex_i=6, rise_before_px=45.5),
    dict(row='U2-64', owner='Rank | galleon', launch=1561, land=1577,
         head_px=197, origin_dy=-0.35, origin_dz=0.0,
         origin_loc=[-2.4, 0.27, 0.136],
         origin_world=[-2.3, -0.31, 0.22],
         g=0.0145, apex_i=7, rise_before_px=5.1),
]


def _key_at(keys, frame):
    for k in keys:
        if abs(k['co'][0] - frame) < 1e-6:
            return k
    raise AssertionError('no key at frame %s' % frame)


def _rigid_keys(L, apex_i, p0, p1, g_up, rest, land_key):
    """Sparse keys for ONE axis of a companion: owner arc + rest x grow(t).

    Owner arc p(t) is quadratic (kit.motion flight, t = frames since
    launch); grow(t) is the kit.motion.grow_profile quadratic ease-out
    0.03 -> 1.0 at the apex, then 1.0. Their sum is piecewise quadratic
    with breaks at launch/apex/land, so Bezier keys at those frames with
    handles at the segment thirds (degree elevation) reproduce the law
    exactly. The landing key keeps its co, interpolation and right handle
    byte-identical (first bounce hop); only its flight-side left handle
    follows the rigid law."""
    s0 = (p1 - p0) / T + 0.5 * g_up * T
    dot = 0.03

    def q(t):
        grow = dot + (1 - dot) * (1 - (1 - min(t, apex_i) / apex_i) ** 2)
        return p0 + s0 * t - 0.5 * g_up * t * t + rest * grow

    def dq(t):
        dgrow = (1 - dot) * 2 * (1 - t / apex_i) / apex_i if t < apex_i else 0.0
        return s0 - g_up * t + rest * dgrow

    breaks = [0, apex_i, T]
    ks = []
    for i, t in enumerate(breaks):
        k = S.key(L + t, q(t), 'BEZIER')
        if i > 0:
            a = breaks[i - 1]
            k['hl'] = [S.f32(L + t - (t - a) / 3), S.f32(q(t) - dq(t) * (t - a) / 3)]
        if i < len(breaks) - 1:
            b = breaks[i + 1]
            k['hr'] = [S.f32(L + t + (b - t) / 3), S.f32(q(t) + dq(t) * (b - t) / 3)]
        ks.append(k)
    ks[0]['hl'] = [S.f32(L - apex_i / 3), S.f32(q(0) - dq(0) * apex_i / 3)]
    ks[-1]['co'] = list(land_key['co'])
    ks[-1]['ipo'] = land_key['ipo']
    ks[-1]['hr'] = list(land_key['hr'])
    return ks


def apply_anim(anim):
    """Re-author the 7 flights' location+scale channels in the spec anim layer.
    Returns the list of (owner, path, index) channels changed. Idempotent:
    the launch location is the recorded absolute origin_loc (the pre-launch
    held position moves with it), the landing value is read from the key at
    the landing frame, which the re-authoring preserves exactly."""
    changed = []
    by_owner = {}
    for c in anim['channels']:
        by_owner.setdefault(c['owner'], []).append(c)
    for fl in FLIGHTS:
        L, C = fl['launch'], fl['land']
        assert C - L == T, fl
        movers = [dict(owner=fl['owner'], origin_loc=fl['origin_loc'])]
        movers += fl.get('companions', [])
        owner_land = None
        for mv in movers:
            chans = {(c['path'], c['index']): c for c in by_owner[mv['owner']]}
            for axis in range(3):
                c = chans[('location', axis)]
                p0 = mv['origin_loc'][axis]
                land_key = _key_at(c['keys'], C)
                p1 = land_key['co'][1]
                if mv['owner'] == fl['owner']:
                    if owner_land is None:
                        owner_land = [None] * 3
                    owner_land[axis] = p1
                    new = S.arc_keys_1d(L, T, p0, p1, fl['g'] * UP[axis])
                else:
                    # companion: rigid with the owner card (U2-FLIGHT-APEX-3),
                    # never its own arc. rest_offset is recorded data; assert
                    # it against the landing keys and the launch origin so a
                    # stale record fails instead of authoring a sliding card.
                    rest = mv['rest_offset'][axis]
                    assert abs((p1 - owner_land[axis]) - rest) < 1e-6, \
                        (mv['owner'], axis, p1 - owner_land[axis], rest)
                    assert abs(p0 - (fl['origin_loc'][axis] + rest * 0.03)) < 1e-6, \
                        (mv['owner'], axis, p0, fl['origin_loc'][axis], rest)
                    if rest == 0.0:
                        new = S.arc_keys_1d(L, T, p0, p1, fl['g'] * UP[axis])
                    else:
                        new = _rigid_keys(L, fl['apex_i'], fl['origin_loc'][axis],
                                          owner_land[axis], fl['g'] * UP[axis],
                                          rest, land_key)
                # landing key: keep old interpolation + right handle (first bounce hop)
                new[-1]['ipo'] = land_key['ipo']
                new[-1]['hr'] = list(land_key['hr'])
                c['keys'] = S.splice(c['keys'], new, L, C)
                c.update(source='U2-FLIGHT-APEX', fix='U2-FLIGHT-APEX')
                changed.append((mv['owner'], 'location', axis))
                c = chans[('scale', axis)]
                apex_f = L + fl['apex_i']
                old_full = max(k['co'][0] for k in c['keys']
                               if L <= k['co'][0] <= C and k['co'][1] >= 0.999)
                hi = max(old_full, apex_f)
                c['keys'] = S.splice(c['keys'], S.grow_keys(L, fl['apex_i']), L - 1, hi)
                c.update(source='U2-FLIGHT-APEX', fix='U2-FLIGHT-APEX')
                changed.append((mv['owner'], 'scale', axis))
    return changed


def intended_entry():
    return dict(
        id='U2-FLIGHT-APEX', status='applied',
        jobs=['U2-FLIGHT-APEX', 'U2-FLIGHT-APEX-2', 'U2-FLIGHT-APEX-3'],
        flights=[dict(row=f['row'], owner=f['owner'], launch=f['launch'],
                      land=f['land'], origin=ORIGIN, head_px=f['head_px'],
                      head_source=HEAD_SOURCE, origin_dy=f['origin_dy'],
                      origin_dz=f['origin_dz'], origin_loc=f['origin_loc'],
                      origin_world=f['origin_world'],
                      companions=f.get('companions', []), g=f['g'],
                      apex_i=f['apex_i'], rise_before_px=f['rise_before_px'])
                 for f in FLIGHTS],
        what='7 of 11 flights missed the 80 px apex (INVENTORY-DRAFT; v1 fits() '
             'held full-size corners in frame while growing from a dot, capping '
             'the gravity search; 2 corner drops grew full in 3-4 f). '
             'U2-FLIGHT-APEX re-solved gravity from the dictionary origin '
             '(rise >=80 px of the origin); REV-U2-FLIGHT-APEX: the full-size '
             'card at apex clipped the frame top on 6 of 7 (element top '
             '-6..-64 px, head_px above the origin). U2-FLIGHT-APEX-2 lowers '
             'each origin per asset to the low page-block height (z 0.22) and '
             'out of the front page edge (origin_dy) by the smallest amount '
             'keeping element top >=8 px inside the frame every flight frame '
             '(extent head_px x grow, depth-corrected from landing), same '
             'landing spot/frame, bounces untouched: smallest gravity '
             '(kit.motion.solve_arc, up (0,1,0.3)) rising >=80 px above the '
             'new launch through the spec camera, sparse arc_keys_1d '
             'location + grow_keys 0.03->1.0 at the apex '
             '(unit2-build/flight_apex.py; roundtrip I re-solves and '
             'measures rise and element top; old origin-only arc is the '
             'known-bad). Difference window per flight: location launch..land '
             'plus pre-launch held origin shifted by (origin_dy, origin_dz) '
             '(reference shifted by the same amount in roundtrip A/B), scale '
             'launch-1..apex; outside it channels match FIX1 as before. '
             'U2-FLIGHT-APEX-3 (REV-U2-FLIGHT-APEX-2): the U2-12 plaque is '
             'a sibling companion and flies rigid with the print -- '
             'companion location = owner arc point + rest_offset x grow(t) '
             'every flight frame (v1 fly() law; rest_offset [0,-0.181,'
             '-0.001] local, same parent frame), authored as sparse '
             'launch/apex/land Bezier keys exact for that piecewise-'
             'quadratic law; the independent-arc version slid the plaque '
             '23-25 px against the print at the apex. Landing key '
             'co/interpolation/right handle and bounce keys byte-identical; '
             'roundtrip check I asserts companion rigidity (offset = '
             'rest x grow, tol 1 px) every flight frame with the '
             'independent arc as known-bad. '
             'U2-103 flag: rise>=80 + element top>=6 + clearing the Rank '
             'yacht box are mutually impossible to the fixed landing '
             '(measured grid search, roundtrip check I); the galleon passes '
             'above the yacht card in Z and overlaps its top edge on screen '
             'for ~2-3 frames, flagged for the preview daily')
