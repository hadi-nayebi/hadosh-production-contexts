#!/usr/bin/env python3
"""U4-C1-COMPARE-TRIAGE final classification table (asserts sum = recorded 49,311).
From PROJ: render-slot/cpulock --job U4-C1-COMPARE-TRIAGE-REDO -- nice -n 15 python3 work/u4-c1-compare-triage/table.py
Reconciliation of recorded vs rebuilt GEN: see classify.py header.

Redo (REV-U4-C1-COMPARE-TRIAGE must-fixes): every family rule is an explicit
object set (kind + named objects; the boat shaft/head pair additionally
partitions on axis error), each row must match exactly one rule, and there
are no catch-all / substring / prefix rules -- an unseen family refuses by
name instead of being silently mislabelled. Focus ring.002#2/.003#2 rows
(presence 134 + matrix 32 = 166) are SO-1 speed-grid shift duplicates, not
OG-4 hub rings; class counts unchanged 23669/5433/20209.
"""
import collections, json, os, re
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))

BOATS = ('canoe', 'carrack', 'coracle', 'cutter', 'galleon', 'houseboat',
         'hovercraft', 'kayak', 'longship', 'runabout', 'speedboat',
         'trireme', 'yacht')

def numbered(base, last, first=0):
    """Explicit set {base, base.001, ..., base.<last>} (first>0 skips base)."""
    out = {base} if first == 0 else set()
    out |= {'%s.%03d' % (base, i) for i in range(max(first, 1), last + 1)}
    return frozenset(out)

def look_channels(materials, nodes):
    return frozenset('look|%s|%s|0|%d' % (m, n, i)
                     for m in materials for n in nodes for i in range(3))

SHAFTS = frozenset('Shaft | ' + b for b in BOATS)
HEADS = frozenset({'Arrowhead.002', 'Arrowhead.003', 'Arrowhead.004',
                   'Arrowhead.005', 'Arrowhead.006', 'Arrowhead.007',
                   'Arrowhead.008', 'Arrowhead.009', 'Arrowhead.010',
                   'Arrowhead.011', 'Arrowhead.012', 'Arrowhead.013',
                   'Arrowhead.015'})
# SO-1 speed grid: parallels/principal (matrix basis unjudged, presence is
# the +67 shift) plus drops/pivot/stud/pin and the Focus ring duplicates.
PARALLELS = (numbered('B037 | Parallel to history', 21)
             | numbered('B037 | Parallel to size', 13)
             | {'Principal measure', 'Principal measure.001'})
SPEED_SHIFT = (numbered('Drop | warm core', 20) | numbered('Drop | warm edge', 20)
               | {'B037 | Brass stud', 'B037 | Pivot', 'Porcelain pin.002',
                  'Focus ring.002', 'Focus ring.003',
                  'Focus ring.002#2', 'Focus ring.003#2'})
HUB = frozenset({'Focus ring', 'Focus ring#2', 'Focus ring.001',
                 'Focus ring.001#2', 'B037 | Radial light',
                 'B037 | Radial light.001'})
NOTCHES = numbered('Scale notch', 7) | numbered('Time notch', 7)
RIGHT_ANGLE = frozenset({'Right angle', 'Right angle#2', 'Right angle.001',
                         'Right angle.001#2'})
TABLET_LOOK = look_channels(
    ['Map | %s | tablet' % b for b in BOATS]
    + ['Map | houseboat | edge', 'Map | houseboat | line',
       'Map | speedboat | edge', 'Map | speedboat | line'],
    ('Body', 'Bounce'))
GLOW_LOOK = look_channels(
    ['Speed grid | Grid'] + ['Speed grid | Grid.%03d' % i for i in range(1, 18)]
    + ['Speed grid | History axis', 'Speed grid | Principal axes',
       'Speed grid | Passing light 153', 'Speed grid | Passing light 452'],
    ('Glow',))
SHEEN_LOOK = look_channels(
    ['Map | speedboat | line | sheen head']
    + ['Map | speedboat | line | sheen shaft %02d' % i for i in range(1, 25)],
    ('Body', 'Bounce'))

# (class, family, kinds, explicit object set, axis side or None, expected n)
RULES = [
 ('DEFECT', 'boat shaft/head axis beyond continuity (lift missing)',
  frozenset({'boat-shaft-geometry', 'head-geometry'}), SHAFTS | HEADS, 'gt', 4074),
 ('DECLARED', 'boat shaft/head standard dims + continuity angle/length',
  frozenset({'boat-shaft-geometry', 'head-geometry'}), SHAFTS | HEADS, 'le', 9386),
 ('UNJUDGED', 'head-geometry-refused (axis head, no judge)',
  frozenset({'head-geometry-refused'}), frozenset({'Arrowhead'}), None, 1),
 ('DECLARED', 'presence: speed grid +67 shift (SO-1)',
  frozenset({'presence'}), PARALLELS | SPEED_SHIFT, None, 5829),
 ('DECLARED', 'presence: sign drawn in GEN, hidden in v3',
  frozenset({'presence'}), frozenset({'B007 | LANGUAGE MODELS#2'}), None, 680),
 ('DECLARED', 'presence: cutter arrow from f1 (continuity)',
  frozenset({'presence'}), frozenset({'Shaft | cutter', 'Arrowhead.015'}), None, 1130),
 ('DECLARED', 'presence: right-angle early marks dropped (SO-6)',
  frozenset({'presence'}), RIGHT_ANGLE, None, 200),
 ('DEFECT', 'presence: leader thread carrack 1 frame late (f17)',
  frozenset({'presence'}), frozenset({'Leader thread | carrack'}), None, 1),
 ('DECLARED', 'presence: leaders exit with labels (SO-5)',
  frozenset({'presence'}),
  frozenset({'Leader thread | houseboat', 'B035 | Copper line'}), None, 58),
 ('DECLARED', 'presence: hub focus rings / radial light timing (OG-4)',
  frozenset({'presence'}), HUB, None, 306),
 ('UNJUDGED', 'matrix: speed-grid parallels/principal basis 0.459 vs 1',
  frozenset({'matrix'}), PARALLELS, None, 20056),
 ('DECLARED', 'matrix: speed-grid drops/pivot/stud/pin +67 shift (SO-1)',
  frozenset({'matrix'}), SPEED_SHIFT, None, 5006),
 ('DEFECT', 'matrix: porcelain pins .090/.091 do not rise',
  frozenset({'matrix'}), frozenset({'Porcelain pin.090', 'Porcelain pin.091'}), None, 1358),
 ('DECLARED', 'matrix: scale/time notches, grid dissolve vs squash',
  frozenset({'matrix'}), NOTCHES, None, 640),
 ('DECLARED', 'matrix: hub focus rings / radial light pulse',
  frozenset({'matrix'}), HUB, None, 168),
 ('DECLARED', 'matrix: spindle inlay small offset (z-axis)',
  frozenset({'matrix'}), frozenset({'Spindle | inlay'}), None, 29),
 ('DECLARED', 'matrix: speedboat card rim/glaze/ink entrance',
  frozenset({'matrix'}),
  frozenset({'Glaze | speedboat', 'Ink | SPEEDBOAT', 'Ink | SPEEDBOAT#2',
             'Rim | speedboat'}), None, 56),
 ('DECLARED', 'look: speed-grid glow shift/constant (SO-1/OG-5)',
  frozenset({'look-channel'}), GLOW_LOOK, None, 66),
 ('DECLARED', 'look: map tablet body/bounce timing (spec-rows-A)',
  frozenset({'look-channel'}), TABLET_LOOK, None, 102),
 ('UNJUDGED', 'look-channel-missing: GEN-only sheen materials',
  frozenset({'look-channel-missing'}), SHEEN_LOOK, None, 150),
 ('DECLARED', 'missing-in-gen: filaments replaced by B039 fine leaders',
  frozenset({'missing-in-gen'}),
  frozenset('Filament | ' + b for b in BOATS), None, 13),
 ('UNJUDGED', 'replacement-missing: Origin grid axes object absent',
  frozenset({'replacement-missing'}),
  frozenset({'Major axis', 'Major axis.001'}), None, 2),
]

# No two rules may claim the same (kind, object), except the boat pair whose
# axis sides are complementary.
for i, a in enumerate(RULES):
    for b in RULES[i + 1:]:
        if a[2] & b[2] and a[3] & b[3]:
            assert {a[4], b[4]} == {'gt', 'le'}, (a[1], b[1])

def axis_err(x):
    d = dict(re.findall(r"'(\w+)': ([\d.eE+-]+)", x[3]))
    return float(d.get('shaft_axis', d.get('head_axis', 0)))

def classify(x):
    """Exactly one explicit rule, or refuse the row by name."""
    hit = [(c, f) for c, f, kinds, objects, side, _n in RULES
           if x[2] in kinds and x[1] in objects
           and (side is None
                or (side == 'gt' and axis_err(x) > 0.06)
                or (side == 'le' and axis_err(x) <= 0.06))]
    if len(hit) != 1:
        raise ValueError('unclassified fail row (matched %d rules): %r'
                         % (len(hit), x))
    return hit[0]

def main():
    p = json.load(open(os.path.join(HERE, 'compare-c01-680-full.json')))
    ref = json.load(open(os.path.join(ROOT, 'work', 'u4-compare-fix',
                                      'compare-c01-680.json')))
    fails = [tuple(x) for x in p['fails']]
    DELTA = {'SIZE | enamel', 'Ink | SIZE', 'EARLIER | enamel', 'Ink | EARLIER',
             'RECENT | enamel', 'Ink | RECENT', 'Ink | SIZE#2',
             'Ink | EARLIER#2', 'Ink | RECENT#2'}
    fails = [x for x in fails
             if not (x[1] in DELTA and x[2] in ('presence', 'matrix'))]
    fails += [(1, 'Major axis', 'replacement-missing',
               'Origin grid | Grid • size and history | axes'),
              (1, 'Major axis.001', 'replacement-missing',
               'Origin grid | Grid • size and history | axes')]
    assert len(fails) == ref['n_fails'] == 49311
    assert dict(collections.Counter(x[2] for x in fails)) == ref['fails_by_kind']

    counts = collections.Counter(classify(x) for x in fails)
    for cls, fam, _k, _o, _s, expected in RULES:
        assert counts[(cls, fam)] == expected, (fam, counts[(cls, fam)], expected)
    total = collections.Counter()
    for (cls, fam), n in counts.items():
        total[cls] += n
        print('%-9s %-58s %6d' % (cls, fam, n))
    print('%-9s %-58s %6d' % ('', 'TOTAL', sum(total.values())))
    for cls in ('DECLARED', 'DEFECT', 'UNJUDGED'):
        print(cls, total[cls])
    assert dict(total) == {'DECLARED': 23669, 'DEFECT': 5433, 'UNJUDGED': 20209}
    assert sum(total.values()) == 49311
    print('count_outside', 0, 'unmatched fail rows')
    print('rules', len(RULES), 'explicit object-set, exactly-one asserted per row')
    # Mislabel proof: the #2 duplicates are SO-1, never OG-4 hub.
    dup = [x for x in fails if x[1] in ('Focus ring.002#2', 'Focus ring.003#2')]
    by_kind = collections.Counter(x[2] for x in dup)
    assert by_kind == {'presence': 134, 'matrix': 32}, by_kind
    assert all('SO-1' in classify(x)[1]
               for x in dup)
    print('Focus ring.002#2/.003#2 rows', len(dup),
          'presence', by_kind['presence'], 'matrix', by_kind['matrix'],
          'all SO-1 speed-grid, none OG-4 hub')
    for kind in ('boat-shaft-geometry', 'head-geometry'):
        rows = [x for x in fails if x[2] == kind]
        print(kind, 'defect(axis>0.06)', sum(1 for x in rows if axis_err(x) > 0.06),
              'declared', sum(1 for x in rows if axis_err(x) <= 0.06),
              'defect frames', min(x[0] for x in rows if axis_err(x) > 0.06),
              '-', max(x[0] for x in rows if axis_err(x) > 0.06))
    # Unseen-family plants: refused by name, never mislabelled.
    plants = [
        (100, 'Focus ring.004#2', 'presence', ''),
        (100, 'Focus ring.002#3', 'matrix', ''),
        (100, 'Bogus object', 'presence', ''),
        (100, 'Scale notch.999', 'matrix', ''),
        (100, 'B037 | Parallel to size.999', 'matrix', ''),
        (100, 'Right angle.999', 'presence', ''),
        (100, 'look|Speed grid | Bogus|Glow|0|0', 'look-channel', ''),
        (1, 'look|Map | speedboat | line | sheen shaft 25|Body|0|0',
         'look-channel-missing', ''),
        (574, 'Filament | bogusboat', 'missing-in-gen', ''),
        (100, 'Shaft | bogusboat', 'boat-shaft-geometry', "{'shaft_axis': 0.5}"),
        (100, 'Focus ring', 'bogus-kind', ''),
    ]
    for plant in plants:
        try:
            got = classify(plant)
        except ValueError as e:
            assert plant[1] in str(e)
            print('plant refused by name:', plant[2], plant[1])
        else:
            raise AssertionError('plant mislabelled %r as %r' % (plant, got))
    print('plants', len(plants), 'of', len(plants), 'refused by name')
    json.dump({'by_class': dict(total),
               'families': [{'class': c, 'family': f, 'n': n}
                            for (c, f), n in counts.items()]},
              open(os.path.join(HERE, 'table.json'), 'w'), indent=1)

if __name__ == '__main__':
    main()
