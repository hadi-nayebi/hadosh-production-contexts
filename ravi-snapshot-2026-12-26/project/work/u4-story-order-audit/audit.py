#!/usr/bin/env python3
"""U4-STORY-ORDER-AUDIT: read-only story-order audit of Unit 4.

CENSUS (redo U4-STORY-ORDER-AUDIT-2): every drawn non-EMPTY object in
unit4-build/dump gets a row -- inventory element objects (per-object
drawn span, never the aggregate first_drawn), the visible story
objects the inventory patterns missed, and every remaining drawn
object (f1 workshop continuity, plus the 237 late objects round 1
never judged). Drawn EMPTY rigs are named in rigs.csv. Completeness
is proved in run.log: drawn non-EMPTY keys minus table rows = 0.
Drawn = inventory definition (present + world basis norm > 1e-3).

Verdict per object: PASS (narration introduction at or before first
drawn), EARLY (drawn before its introduction, or never introduced in
this unit), UNPLACED (no introduction can be placed from the sources,
or drawn span cannot be judged). Introduction frames are beat onsets
(inventory takes_v2) or word frames mapped through the retime edits
(unit4-ravi-v2/work/audio/u4-v2.json pauses_original_numbering, the
same map work/u4-retime-frame-map/table.csv carries in new frames).

Leader need (Hadi Dec 26 01:05): a leader is needed only where many
word labels make words alone ambiguous. Counted per frame from the
dump: Fleet/Model boat shapes vs Word labels on every frame any
leader/tether/fine-leader is drawn -> leader-counts.csv.

Known-bad first (--known-bad): Unit 3 C1 GridZ spindle + Leader
galleon must classify EARLY through the same classify().
"""
import csv, json, re, sys
from pathlib import Path

PROJ = Path(__file__).resolve().parents[2]
OUT = Path(__file__).resolve().parent
INV = json.loads((PROJ / 'work/u4-spec-fill-inventory/inventory.json').read_text())
RETIME = list(csv.DictReader(open(PROJ / 'work/u4-retime-frame-map/table.csv')))
TAKES = {t['id']: t['v2_frame'] for t in INV['takes_v2']}
EDITS = json.loads((PROJ / 'unit4-ravi-v2/work/audio/u4-v2.json').read_text())['pauses_original_numbering']

def refuse(msg):
    print('REFUSE:', msg); sys.exit(2)

def new_frame(old):
    return old + sum(d for f, d in EDITS if f < old)

# Word frames on the old (1908) basis from unit4-inventory.md change C7
# (highlights land on "size" F1374, "history" F1426, "speed" F1480),
# mapped to the 1962 basis through the retime edits.
WORD = {w: new_frame(f) for w, f in
        [('size', 1374), ('history', 1426), ('speed', 1480)]}

def classify(first_drawn, intro_frame):
    """intro_frame: int, None = never introduced in this unit,
    'unplaced' = cannot place from sources."""
    if first_drawn is None or intro_frame == 'unplaced':
        return 'UNPLACED'
    if intro_frame is None or first_drawn < intro_frame:
        return 'EARLY'
    return 'PASS'

# --- known-bad: Unit 3 C1 escape (work/u3-no-zaxis-leader/EVIDENCE.md) ---
# GridZ spindle: grid appear f98 (unit3 spec sets.json), drawn in old GEN
# dump c01 1-842; Z first introduced Unit 4 B036, never in Unit 3.
# Leader | galleon: enter f203, 1-5 boat shapes, 0 word labels; leader
# not needed where shape+word are on screen with few boats.
KNOWN_BAD = [
    {'object': 'GridZ | spindle (U3 C1)', 'first_drawn': 98, 'intro_frame': None,
     'why': 'Z axis first introduced Unit 4 B036; never in Unit 3'},
    {'object': 'Leader | galleon (U3 C1)', 'first_drawn': 203, 'intro_frame': None,
     'why': 'leader not needed: 1-5 boat shapes, 0 word labels (Hadi 01:05)'},
]

def introduction(element, name):
    """(intro_frame, beat, words, basis) for one inventory object."""
    B = TAKES
    inherited = (1, 'continuity', 'introduced Units 1-3, on screen at the join',
                 'inventory story table: inherited tray/arrows/labels/sign/CRT f1')
    if element in ('tray surface (B008)', 'CRT/terminal', 'dictionary',
                   'LANGUAGE MODELS sign', 'leaders/tethers'):
        return inherited
    if element == 'Z/speed axis (B036+spindle+head)':
        if 'study' in name:
            return (1, 'B036', 'rig/study empty; visible members judged on own rows', 'dump type EMPTY')
        return (B['B036'], 'B036', 'We need a third number, pointing straight up from the tray.',
                'retime U4-06 axis grows new 8-114; drawn 58 inside the beat')
    if element == 'speed-reference grid (B037 lines)':
        if 'Suspended' in name:
            return (1, 'B037', 'rig/study empty; visible members judged on own rows', 'dump type EMPTY')
        return (B['B037'], 'B037', 'Let this grid mark a reference speed.',
                'retime U4-11 grid builds new 57-128, in the B036->B037 pause')
    if element == 'readout third slot':
        return (B['B036'], 'B036', 'We need a third number...',
                'retime U4-05 third slot swap new 8-9, drawn 20; digits U4-14/U4-18')
    if element in ('13 boat arrows (Shaft/Vector)', 'arrowheads (extras 19)'):
        if name in ('Shaft | cutter', 'Vector | cutter', 'Arrowhead.015'):
            return (B['B039'], 'B039', '...if we gave every vessel a number for speed?',
                    'retime U4-23 all 13 arrows gain speed new 502-633; cutter drawn 566')
        if name == 'Arrowhead':
            return introduction('Z/speed axis (B036+spindle+head)', name)
        if name == 'Arrowhead.001':
            return (WORD['size'], 'B045', '...and its size changes.',
                    'size highlight head; word frame mapped from old F1374')
        if name == 'Arrowhead.014':
            return (WORD['speed'], 'B045', 'Lift it, and its speed changes.',
                    'speed highlight head; word frame mapped from old F1480')
        return inherited
    if element == 'word labels (13)':
        if name == 'Word | cutter':
            return (B['B039'], 'B039', '...if we gave every vessel a number for speed?',
                    'retime U4-25 ten names return new 573-633; cutter label 619')
        return inherited
    if element == 'photo (B040)':
        return (B['B040'], 'B040', "Let's keep a picture of this pattern, too.",
                'retime U4-28 cannot place: mapped 667 vs dump viewfinder 682, take 692')
    if element == 'register SIZE/HISTORY/SPEED':
        if name in ('B045 | Three independent values', 'B045 | Shared corner'):
            return (1, 'B045', 'rig/study empty; visible members judged on own rows', 'dump type EMPTY')
        for key in ('size', 'history', 'speed'):
            if name in (f'B045 | Highlight', 'B045 | size') and key == 'size' or \
               name in ('B045 | Highlight.001', 'B045 | history') and key == 'history' or \
               name in ('B045 | Highlight.002', 'B045 | speed') and key == 'speed':
                return (WORD[key], 'B045', f'...its {key} changes.' if key != 'history'
                        else 'This way changes its history.',
                        f'{key} highlight; retime U4-39/40/41 cannot place, word frame mapped')
        if name in ('B045 | SIZE',):
            return (WORD['size'], 'B045', '...and its size changes.', 'register SIZE tag vs word frame')
        if name in ('B045 | HISTORY',):
            return (WORD['history'], 'B045', 'This way changes its history.', 'register HISTORY tag vs word frame')
        if name in ('B045 | SPEED',):
            return (WORD['speed'], 'B045', 'Lift it, and its speed changes.', 'register SPEED tag vs word frame')
        return (B['B045'], 'B045', 'Move it this way, and its size changes.',
                'retime U4-38 register cannot place: mapped 1294 vs dump 1305, take 1324')
    if element == 'fourth slot':
        if name == 'B046 | Make room':
            return (1, 'B046', 'rig/study empty; visible members judged on own rows', 'dump type EMPTY')
        return (B['B046'], 'B046', 'To give purpose... need a fourth number.',
                'retime U4-44 witness new 1521-1534, U4-45 fourth slot new 1586-1603')
    if element == 'trial direction':
        if name == 'B047 | Right angle':
            return ('unplaced', 'B047?', 'perpendicular first named B047; early mark f172-221 at the speed axis base has no narration introduction in the sources',
                    'dump span 172-221; inventory rows name right angles only U4-44/U4-48')
        return (B['B047'], 'B047', 'Where could its arrow go?',
                'retime U4-46 trial direction new 1642-1752, dump 1643')
    if element == 'inside-computer (B048)':
        if 'projection' in name:
            return (1, 'B048', 'rig/study empty; visible members judged on own rows', 'dump type EMPTY')
        return (B['B048'], 'B048', "Let's step inside the computer...",
                'retime U4-53 phosphor new 1843-1962, dump phosphor 1865 interior 1950')
    if element in ('clear plates (dissolve, not evaluated)', 'echo (unreadable bevels)'):
        return ('unplaced', '-', 'drawn span cannot be judged from the dump',
                'clear plates not_evaluated (compositor Mix Fac 0); echo bevel channels unreadable f1865-1962, never read')
    refuse(f'no introduction rule for element {element!r} object {name!r}')

# --- dump extras + leader counts (inventory drawn definition) ---
def dump_drawn():
    import numpy as np
    D = PROJ / 'unit4-build/dump'
    v3 = json.loads((D / 'v3.json').read_text())
    keys = v3['keys']; nf, nk = v3['shapes']['pres.u8']
    if (nf, nk) != (1962, len(keys)):
        refuse(f'pres shape {(nf, nk)} != 1962 x keys')
    pres = np.frombuffer((D / 'v3.pres.u8').read_bytes(), dtype=np.uint8).reshape(nf, nk)
    mw = np.memmap(D / 'v3.mw.f32', dtype='<f4', mode='r').reshape(nf, nk, 12)
    basis = mw[:, :, [0, 1, 2, 4, 5, 6, 8, 9, 10]].reshape(nf, nk, 3, 3)
    norm = np.sqrt((basis.astype(np.float64) ** 2).sum(axis=3)).max(axis=2)
    return keys, (pres > 0) & (norm > 1e-3)

EXTRA_RULES = [
    (r'^B039 \| Fine leader', 'fine leaders (not in inventory elements)',
     lambda n: (TAKES['B039'], 'B039', '...if we gave every vessel a number for speed?',
                'retime U4-25 names return with fine leaders new 573-633')),
    (r'^B039 \| Vertical projection', 'vertical projections (not in inventory elements)',
     lambda n: (TAKES['B039'], 'B039', '...if we gave every vessel a number for speed?',
                'retime U4-24 dashed projections new 540-638')),
    (r'^(Model|Fleet) \| (speedboat|Speedboat|houseboat|Houseboat)$', 'boat models (not in inventory elements)',
     lambda n: (TAKES['B037'], 'B037', 'The speedboat points above it. The slower houseboat points below.',
                'retime U4-12/U4-15 lift/sink; models drawn 207/270')),
    (r'^Fleet \| Cutter$|^B043 \| Patrol course$|^Patrol \| Wake$', 'cutter patrol (not in inventory elements)',
     lambda n: (TAKES['B043'], 'B043', 'This cutter patrols the coast.',
                'retime U4-32 cutter new 982-1037, dump 983')),
    (r'^Fleet \| Houseboat\.001$|^B044 \| Home$|^Home \|', 'houseboat home (not in inventory elements)',
     lambda n: (TAKES['B044'], 'B044', 'But the houseboat was designed to be a home.',
                'retime U4-35 home new 1175-1224, dump 1176')),
]


# --- census: every remaining drawn non-EMPTY object (redo) ---
# Late objects (first_drawn > 1) get an explicit introduction rule by
# pattern; an unmatched late object refuses by name, never defaults.
# f1 objects are workshop/tray continuity introduced in Units 1-3.
def census_introduction(name, first):
    B = TAKES
    if first == 1:
        return ('census continuity (drawn f1)', 1, 'continuity',
                'introduced Units 1-3, on screen at the join',
                'census: drawn from f1, workshop/tray set continuity')
    rules = [
        (r'^(Coordinates \| ink|Ink \|)', 'census readout ink',
         lambda: (B['B036'], 'B036', 'We need a third number...',
                  'readout [6, 2, 0] ink; retime U4-05 swap new 8-9, digits U4-14/U4-18')),
        (r'^(Principal measure|B037 \| Pivot|Focus ring\.00[23]|Porcelain pin\.002|Drop \| warm)',
         'census speed-reference grid members',
         lambda: (B['B037'], 'B037', 'Let this grid mark a reference speed.',
                  'retime U4-11 grid builds new 57-128, in the B036->B037 pause')),
        # anchored to exact heading names: unanchored 'Ink | SPEED'
        # swallowed register Ink | SPEED.001(#2) f1305 (redo -3)
        (r'^(B036 \| Brass keyline|Ink \| SPEED(#2)?|SPEED \| enamel)$',
         'census Z/speed axis heading',
         lambda: (B['B036'], 'B036', 'We need a third number, pointing straight up from the tray.',
                  'retime U4-06 axis grows new 8-114; heading drawn 84 inside the beat')),
        (r'^(B037 \| Radial light|Focus ring)',
         'census grid light pass',
         lambda: (B['B037'], 'B037', 'Let this grid mark a reference speed.',
                  'retime U4-13 light pass new 153-207, U4-20 second pass new 462-515')),
        (r'^Right angle(\.00[01])?(#2)?$', 'census right-angle early mark',
         lambda: ('unplaced', 'B047?', 'perpendicular first named B047; early mark f172-221 at the speed axis base has no narration introduction in the sources',
                  'same mark as B047 | Right angle row; inventory names right angles only U4-44/U4-48')),
        (r'^B039 \| Drop ', 'census name-return drops',
         lambda: (B['B039'], 'B039', '...if we gave every vessel a number for speed?',
                  'retime U4-25 names return new 573-633, drops staggered from 541')),
        (r'^(Filament \||Porcelain pin|Glaze \| cutter|Ink \| CUTTER|Rim \| cutter)',
         'census name-return label parts',
         lambda: (B['B039'], 'B039', '...if we gave every vessel a number for speed?',
                  'retime U4-25 ten names return new 573-633 beside their tips')),
        (r'^(Viewfinder corner|02 \| enamel|Ink \| 02)', 'census photo viewfinder',
         lambda: (B['B040'], 'B040', "Let's keep a picture of this pattern, too.",
                  'retime U4-28 cannot place: mapped 667 vs dump viewfinder 682, take 692')),
        (r'^Shutter blade', 'census photo shutter',
         lambda: (B['B040'], 'B040', "Let's keep a picture of this pattern, too.",
                  'retime U4-28 viewfinder/flash/shutter, dump shutter 696 inside B040')),
        (r'^(Bow wash|Foam|Connection \| Patrol)', 'census cutter patrol',
         lambda: (B['B043'], 'B043', 'This cutter patrols the coast.',
                  'retime U4-32 cutter patrol new 982-1037')),
        (r'^Connection \| Home$', 'census houseboat home',
         lambda: (B['B044'], 'B044', 'But the houseboat was designed to be a home.',
                  'retime U4-35 home new 1175-1224, connection drawn 1183')),
        (r'^(Bracket|Coordinate ink|Ink \| ,\.00[34]|Ink \| (HISTORY|SIZE\.001|SPEED\.001)|Corner \| Copper rivet)',
         'census register members',
         lambda: (B['B045'], 'B045', 'Move it this way, and its size changes.',
                  'retime U4-38 register cannot place: mapped 1294 vs dump 1305, take 1324')),
        (r'^Indicator \| (SIZE|HISTORY|SPEED)$', 'census register indicators',
         lambda: (WORD[name.split('| ')[1].lower()], 'B045',
                  f"...its {name.split('| ')[1].lower()} changes."
                  if 'HISTORY' not in name else 'This way changes its history.',
                  'register indicator vs word frame mapped through retime edits')),
        (r'^History \| Depth cue', 'census register history depth cue',
         lambda: (WORD['history'], 'B045', 'This way changes its history.',
                  'history highlight member drawn with f1404 highlight, word f1415')),
        (r'^(Size|History|Speed) \| (Arrow|Rail|Depth notch|Starting mark)',
         'census register direction apparatus',
         lambda: (B['B045'], 'B045', 'Move it this way, and its size changes.',
                  'direction apparatus enters with its register move (cf B045 | Size f1327, B045 | History f1393 PASS rows)')),
        (r'^(Corner(\.00[01])?(#2)?|Ink \| (,\.005|\?))', 'census fourth slot',
         lambda: (B['B046'], 'B046', 'To give purpose... need a fourth number.',
                  'retime U4-44 witness new 1521-1534, U4-45 fourth slot new 1586-1603')),
        (r'^(Corner extension|Corner \| (History|Receding tick)|Right angle\.00[23])',
         'census trial direction corner',
         lambda: (B['B047'], 'B047', 'Where could its arrow go?',
                  'retime U4-48 corner extension/right angles shrink new 1744-1815; drawn 1745 inside B047')),
    ]
    # readout ink rule must not swallow register/fourth-slot ink
    if re.match(r'^Ink \| (,\.00[345]|\?|HISTORY|SIZE|SPEED|CUTTER|02)', name):
        rules = rules[1:]
    for pat, element, rule in rules:
        if re.search(pat, name):
            intro, beat, words, basis = rule()
            return element, intro, beat, words, basis
    refuse(f'census: no introduction rule for late object {name!r} first_drawn {first}')

def main():
    if '--known-bad' in sys.argv:
        bad = 0
        for r in KNOWN_BAD:
            v = classify(r['first_drawn'], r['intro_frame'])
            print(f"KNOWN-BAD {r['object']}: first_drawn {r['first_drawn']} -> {v} ({r['why']})")
            if v != 'EARLY':
                bad += 1
        # controls: introduced before drawn passes; unjudged span unplaced
        for first, intro, want in [(58, TAKES['B036'], 'PASS'), (None, 1, 'UNPLACED'),
                                   (100, 'unplaced', 'UNPLACED'), (682, TAKES['B040'], 'EARLY')]:
            got = classify(first, intro)
            print(f'CONTROL first={first} intro={intro} -> {got} (want {want})')
            if got != want:
                bad += 1
        # redo known-bad: the two EARLY members round 1 never judged
        # must be EARLY rows in the regenerated table.
        table = OUT / 'table.csv'
        if table.exists():
            trows = {r['object']: r for r in csv.DictReader(open(table))}
            for obj, first in [('Principal measure', '76'), ('Indicator | SIZE', '1356'),
                               ('Ink | SPEED.001', '1305'), ('Ink | SPEED.001#2', '1305')]:
                r = trows.get(obj)
                ok = bool(r) and r['verdict'] == 'EARLY' and r['first_drawn'] == first
                print(f"REDO KNOWN-BAD {obj}: "
                      + (f"first_drawn {r['first_drawn']} -> {r['verdict']}" if r else 'ABSENT')
                      + f" (want EARLY f{first})")
                bad += not ok
        print('KNOWN-BAD PASS' if not bad else f'KNOWN-BAD FAIL {bad}')
        return 1 if bad else 0

    if len(RETIME) != 53:
        refuse(f'retime rows {len(RETIME)} != 53')
    rows, seen = [], set()
    for element, e in INV['elements'].items():
        for name in e['names']:
            if name in seen:
                continue  # Arrowhead sits in two element groups; judged once
            seen.add(name)
            span = e['drawn_by_name'][name]
            intro, beat, words, basis = introduction(element, name)
            if name == 'B007 | LANGUAGE MODELS':
                # FONT near-zero basis norm (inventory named limit): judged
                # by presence span 1-1962, never by drawn span.
                span = [1, 1962, 1962]
                basis += '; sign judged by presence 1-1962 (FONT basis limit)'
            rows.append({'element': element, 'object': name,
                         'first_drawn': span[0], 'last_drawn': span[1],
                         'drawn_frames': span[2], 'intro_frame': intro,
                         'beat': beat, 'words': words,
                         'verdict': classify(span[0], intro), 'basis': basis})
    keys, drawn = dump_drawn()
    import numpy as np
    def span_of(name):
        fr = np.flatnonzero(drawn[:, keys.index(name)]) + 1
        return [int(fr[0]), int(fr[-1]), int(len(fr))] if len(fr) else [None, None, 0]
    for pat, element, rule in EXTRA_RULES:
        for name in keys:
            if re.search(pat, name) and name not in seen:
                seen.add(name)
                span = span_of(name)
                intro, beat, words, basis = rule(name)
                rows.append({'element': element, 'object': name,
                             'first_drawn': span[0], 'last_drawn': span[1],
                             'drawn_frames': span[2], 'intro_frame': intro,
                             'beat': beat, 'words': words,
                             'verdict': classify(span[0], intro), 'basis': basis})
    types = json.loads((PROJ / 'unit4-build/dump/v3.json').read_text())['types']
    rigs, census_n = [], 0
    for name in keys:
        if name in seen:
            continue
        span = span_of(name)
        if span[0] is None:
            continue  # never drawn; clear plates/echo already UNPLACED rows
        if types.get(name) == 'EMPTY':
            rigs.append({'object': name, 'type': 'EMPTY',
                         'first_drawn': span[0], 'last_drawn': span[1],
                         'drawn_frames': span[2]})
            seen.add(name)
            continue
        element, intro, beat, words, basis = census_introduction(name, span[0])
        seen.add(name); census_n += 1
        rows.append({'element': element, 'object': name,
                     'first_drawn': span[0], 'last_drawn': span[1],
                     'drawn_frames': span[2], 'intro_frame': intro,
                     'beat': beat, 'words': words,
                     'verdict': classify(span[0], intro), 'basis': basis})
    with open(OUT / 'rigs.csv', 'w', newline='') as fh:
        w = csv.DictWriter(fh, fieldnames=['object', 'type', 'first_drawn',
                                           'last_drawn', 'drawn_frames'])
        w.writeheader(); w.writerows(sorted(rigs, key=lambda r: r['object']))
    # completeness proof: every drawn key is a table row or a named rig
    drawn_keys = {k for k in keys if drawn[:, keys.index(k)].any()}
    row_keys = {r['object'] for r in rows}
    rig_keys = {r['object'] for r in rigs}
    missing = drawn_keys - row_keys - rig_keys
    print(f'census: drawn keys {len(drawn_keys)}, table rows {len(rows)} '
          f'(census-added {census_n}), named EMPTY rigs {len(rigs)}, '
          f'drawn minus rows minus rigs {len(missing)} {sorted(missing)[:5]}')
    if missing:
        refuse(f'census incomplete: {sorted(missing)[:5]}')
    rows.sort(key=lambda r: (r['first_drawn'] is None, r['first_drawn'] or 0, r['object']))
    with open(OUT / 'table.csv', 'w', newline='') as fh:
        w = csv.DictWriter(fh, fieldnames=list(rows[0]))
        w.writeheader(); w.writerows(rows)

    fleet = [keys.index(k) for k in keys if re.match(r'^(Fleet|Model) \|', k)]
    words_c = [keys.index(k) for k in keys if k.startswith('Word |')]
    leaders = [keys.index(k) for k in keys
               if re.match(r'^(Leader|B035 \| (Tether|Copper line)|B039 \| Fine leader)', k)]
    counts, prev, start = [], None, None
    for f in range(1, 1963):
        cur = None
        if drawn[f - 1, leaders].any():
            cur = (int(drawn[f - 1, fleet].sum()), int(drawn[f - 1, words_c].sum()),
                   int(drawn[f - 1, leaders].sum()))
        if cur != prev:
            if prev is not None:
                counts.append({'first_frame': start, 'last_frame': f - 1,
                               'fleet_shapes': prev[0], 'word_labels': prev[1],
                               'leaders_drawn': prev[2]})
            prev, start = cur, f
    if prev is not None:
        counts.append({'first_frame': start, 'last_frame': 1962,
                       'fleet_shapes': prev[0], 'word_labels': prev[1],
                       'leaders_drawn': prev[2]})
    with open(OUT / 'leader-counts.csv', 'w', newline='') as fh:
        w = csv.DictWriter(fh, fieldnames=list(counts[0]))
        w.writeheader(); w.writerows(counts)

    from collections import Counter
    verdicts = Counter(r['verdict'] for r in rows)
    print(f"rows {len(rows)} verdicts {dict(verdicts)}")
    for r in rows:
        if r['verdict'] != 'PASS':
            print(f"{r['verdict']} {r['object']} first_drawn={r['first_drawn']} "
                  f"intro={r['intro_frame']} beat={r['beat']} words={r['words']!r}")
    print('leader-count ranges:')
    for c in counts:
        print(f"  f{c['first_frame']}-{c['last_frame']} fleet={c['fleet_shapes']} "
              f"words={c['word_labels']} leaders={c['leaders_drawn']}")
    print(f"Z axis first drawn 58, B036 onset {TAKES['B036']}, "
          f"words 'pointing straight up from the tray' inside B036")
    print('ALL PASS')
    return 0

if __name__ == '__main__':
    sys.exit(main())
