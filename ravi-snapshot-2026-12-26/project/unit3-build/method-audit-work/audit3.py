#!/usr/bin/env python3
"""AUDIT-U3-METHOD-3: fix METHOD-AUDIT.md + method_audit.json per
REV-AUDIT-U3-METHOD-2 (shortcut). Text/evidence only. Judge from the
Blender-produced v6 dump (dump/keys-v6.json, dump/dump-v6.json) and
spec/boats_map.json; no Python imitation of Blender evaluation.
Where a claim has no dump source (overlap factors, radial() bent XY),
cite its real source and label it not dump-resolved."""
import json, math, re
from collections import Counter
P = '/home/hatch/workspace/projects/section-zero-blender/unit3-build/'
audit = json.load(open(P + 'method_audit.json'))
keys = json.load(open(P + 'dump/keys-v6.json'))
census = json.load(open(P + 'dump/dump-v6.json'))
objs = {o['name']: o for o in census['objects']}
boats_map = {b['boat']: b for b in json.load(open(P + 'spec/boats_map.json'))['boats']}
BOATS = list(boats_map)
HUB = (0.1, -0.58)  # dump-v6 Origin/Vector world_loc xy

def chans(obj):
    return keys['actions'].get(keys['object_action'].get(obj, ''), [])

def cite(obj, path, lo, hi, index=0):
    """Citation string for obj's channel keys in [lo,hi], or None."""
    for ch in chans(obj):
        if ch['path'] == path and ch['index'] == index:
            ks = [x['co'] for x in ch['keys'] if lo <= x['co'][0] <= hi]
            if ks:
                return (f"keys-v6 {obj} {path}[{index}] {len(ks)} keys "
                        f"{ks[0][0]:.0f}-{ks[-1][0]:.0f} "
                        f"v {min(v for _, v in ks):.4g}..{max(v for _, v in ks):.4g}")
    return None

rows = audit['rows']
by = {r['id']: r for r in rows}
changes = []

# ---- (1) inventory Driver entries -> dump channels of the row's own objects.
# Object lists read from each row's inventory Driver text, asserted in census.
ROW_OBJECTS = {
 'U3-02': ['B017 | Era ticket'],
 'U3-03': ['Ordinal | canoe plaque', 'Ordinal | yacht plaque', 'Ordinal | galleon plaque'],
 'U3-06': ['B016 | Walnut cover', 'B019 | Order register'],
 'U3-09': ['Grid • divisions', 'Size axis', 'History axis'],
 'U3-10': ['B022 | Stud', 'Porcelain pin'],
 'U3-18': ['B022 | Same width'],
 'U3-19': ['B023 | Earlier', 'B023 | Read history', 'Tag | EARLIER'],
 'U3-20': ['B022 | Boat galleon.002', 'B017 | Era ticket.001'],
 'U3-21': ['B023 | Recent', 'B023 | Read history.001', 'Tag | RECENT'],
 'U3-22': ['B022 | Boat yacht.002', 'B022 | Pin yacht.002', 'B022 | Label yacht'],
 'U3-23': ['B022 | Boat yacht.002'],
 'U3-25': ['Accent | galleon', 'Accent | yacht'],
 'U3-27': ['B022 | Boat runabout', 'B022 | Pin runabout', 'B022 | Label runabout'],
 'U3-28': ['B022 | Boat runabout'],
 'U3-31': ['B026 | Size alone', 'B026 | Shorter projection'],
 'U3-34': ['B027 | Compass cap', 'Origin'],
 'U3-43': ['Projection | yacht'],
 'U3-45': ['Projection | yacht.002'],
 'U3-57': ['B033', 'Flash', 'Shutter blade', 'Shutter blade.001'],
 'U3-64': ['B035 | Speedboat coordinates'],
}
# PERFRAME unsupported by v6 sparse keys on these rows (checked: no dense
# channel on the row's own objects in window) -> class dropped, honestly.
PERFRAME_DROP = {'U3-06', 'U3-09', 'U3-20', 'U3-23', 'U3-28', 'U3-57'}
HOLDS = {'U3-26', 'U3-36', 'U3-40', 'U3-47', 'U3-53', 'U3-59', 'U3-61', 'U3-66'}

for rid, names in ROW_OBJECTS.items():
    r = by[rid]
    lo, hi = r['frames_v6_derived']
    ev = []
    for obj in names:
        assert obj in objs, (rid, obj)
        for path in ('scale', 'location'):
            c = cite(obj, path, lo - 40, hi + 40)
            if not c:
                continue
            if path == 'scale' and obj == 'Origin':
                ev.append(f"PULSE: {c} (origin dot swell 1->1.84, never near 0)")
            elif path == 'scale':
                ev.append(f"SCALE_ABS: {c}; hide_render={objs[obj]['hide_render']}")
            elif rid in ('U3-22', 'U3-27'):
                ev.append(f"PERFRAME: {c} (dense location keys on the row's label)")
            else:
                ev.append(f"SPARSE: {c} (sparse pose keys in v6, not per-frame)")
    if rid == 'U3-09':
        ev.append(f"GRID: dump-v6 Grid • divisions lib={objs['Grid • divisions']['lib']} "
                  f"(built in shot, not linked master); "
                  f"{cite('Grid • divisions', 'scale', lo - 40, hi + 40)}")
    if rid in ('U3-18', 'U3-43', 'U3-45'):
        line = [e for e in ev if 'scale[0]' in e][0]
        ev.append('LINE_SCALE: scale-stretched line channel — ' + line.split(': ', 1)[1])
    if rid in PERFRAME_DROP and 'PERFRAME' in r['classes']:
        r['classes'].remove('PERFRAME')
        r['extra_findings'].append(
            'AUDIT-U3-METHOD-3 correction: PERFRAME dropped — v6 keys on this '
            "row's own objects are sparse pose keys (see evidence), not per-frame")
        changes.append(f'{rid}: PERFRAME dropped (v6 sparse keys)')
    if not r['classes']:
        r['classes'] = ['NONE']
        changes.append(f'{rid}: no construction fault class left in v6 (NONE); verdict kept')
    r['evidence'] = ev
    changes.append(f'{rid}: inventory evidence -> {len(ev)} dump citations')

for rid in HOLDS:
    r = by[rid]
    lo, hi = r['frames_v6_derived']
    cam = 'Camera | Wide → Tray'
    n = sum(1 for ch in chans(cam) for x in ch['keys'] if lo <= x['co'][0] <= hi)
    assert n == 0, (rid, n)
    r['evidence'] = [f"NONE: keys-v6 {cam} 0 keys in hold window {lo}-{hi} "
                     f"(picture holds; inventory Driver '(no keys)' agrees)"]
    changes.append(f'{rid}: hold evidence -> dump camera-key count 0')

# ---- (2) ARROW/RADIAL citations: row's own boats, with values.
ROW_BOATS = {
 'U3-35': ['galleon', 'yacht', 'runabout'],
 'U3-38': ['canoe', 'kayak'], 'U3-39': ['canoe', 'kayak'],
 'U3-41': ['canoe', 'kayak'],
 'U3-50': ['coracle', 'longship', 'trireme', 'carrack', 'hovercraft',
           'houseboat', 'speedboat'],
 'U3-54': ['canoe', 'hovercraft'],
 'U3-60': ['houseboat', 'speedboat'], 'U3-62': ['houseboat', 'speedboat'],
 'U3-65': ['speedboat'],
}
def radial_ev(boat):
    b = boats_map[boat]
    h = objs[f'Head | {boat}']['world_loc']
    dx, dy = h[0] - HUB[0], h[1] - HUB[1]
    return (f"RADIAL: {boat} spec/boats_map.json story angle {b['angle_deg']:.2f} deg "
            f"length {b['length']:.4f} vs dump-v6 Head | {boat} world_loc "
            f"[{h[0]:.4f}, {h[1]:.4f}, {h[2]:.4f}] = angle "
            f"{math.degrees(math.atan2(dy, dx)):.2f} deg radius {math.hypot(dx, dy):.4f} "
            f"from hub {HUB} (map derived from v6, so they agree; the bent-XY claim "
            f"rests on FIX-PATTERNS.md P5a maproom.radial() source, not on dump numbers)")

for rid, boats in ROW_BOATS.items():
    r = by[rid]
    kept = []
    for e in r['evidence']:
        if e.startswith('RADIAL:'):
            continue  # replaced below with numbers
        named = [b for b in BOATS if re.search(rf'\b{b}\b', e)]
        if named and not set(named) <= set(boats):
            continue  # unrelated boat citation
        if e.startswith('LINE_SCALE:') and rid == 'U3-65':
            continue  # cited Length | canoe; replaced below
        kept.append(e)
    if 'ARROW' in r['classes']:
        for boat in boats:
            for part in ('Vector', 'Head', 'Length'):
                o = objs[f'{part} | {boat}']
                kept.append(f"ARROW: dump-v6 {part} | {boat} local converted arrow "
                            f"part, scale={[round(s, 4) for s in o['scale']]}, "
                            f"world_loc={[round(v, 4) for v in o['world_loc']]}")
    if 'RADIAL' in r['classes']:
        kept += [radial_ev(b) for b in boats]
    if rid == 'U3-65':
        lo, hi = r['frames_v6_derived']
        kept.append('LINE_SCALE: scale-stretched line channel — '
                    + cite('Length | speedboat', 'scale', lo, hi))
    r['evidence'] = kept
    changes.append(f'{rid}: ARROW/RADIAL evidence restricted to {boats} with values')

# overlap factors: real source, not in dump
overlap = ('overlap shrink x0.904 (canoe/kayak) / x0.612 (houseboat/speedboat) '
           'cited from INVENTORY-GEN.md:20 (keep list, Dec 25 13:32); NOT resolved '
           'in the v6 dump: Head rest scale is 1.0 and no scale key in keys-v6 '
           'holds 0.904/0.612 on a head (only B016 | Walnut cover f112 = 0.904)')
for rid in ('U3-60', 'U3-69'):
    if not any('INVENTORY-GEN' in e for e in by[rid]['evidence']):
        by[rid]['evidence'].append(f"ARROW: {overlap}")
    changes.append(f'{rid}: overlap factors cited to INVENTORY-GEN, labelled not in dump')

# ---- (5) U3-68 Bounce count; U3-14 frames/evidence
bounce = sum(1 for chs in keys['actions'].values() for ch in chs if 'Bounce' in ch['path'])
body = sum(1 for chs in keys['actions'].values() for ch in chs if 'Body' in ch['path'])
assert (body, bounce) == (548, 573), (body, bounce)
r = by['U3-68']
r['evidence'] = [e.replace('548 Body + 548 Bounce', f'{body} Body + {bounce} Bounce')
                 for e in r['evidence']]
changes.append(f'U3-68: Bounce channels 548 -> {bounce} (Body {body})')

r = by['U3-14']
r['frames_v6_derived'] = [202, 219]
if 'SCALE_ABS' not in r['classes']:
    r['classes'] = ['SCALE_ABS'] + r['classes']
r['evidence'] = [
    'SCALE_ABS: ' + cite('B022 | Label galleon', 'scale', 202, 219)
    + '; hide_render=False (scale 0.0 at f202, monotonic 0.03->1.0, no bounce)',
    'PERFRAME: ' + cite('B022 | Label galleon', 'location', 196, 267)
    + ' (dense location keys; entrance flight 203-219, constant after)']
r['extra_findings'].append(
    'AUDIT-U3-METHOD-3 correction: row frames were 246-261; dump entrance is '
    'scale keys 202-219 (location keys 196-267)')
changes.append('U3-14: frames 246-261 -> 202-219, SCALE_ABS added from dump')

# ---- (3) U3-58 question premise; (4) U3-50 + U3-57 tag
by['U3-58']['hadi_call'] = (
    'Unit 3, about 1:39 (v6 frames ~2962-3047): narration "Let\'s keep that '
    'picture for later. Now, back to the tray." Correction to the earlier '
    'wording: the photo print is NOT pinned to the lens in v6 — dump-v6 '
    'B033 | Photograph is parent=None, a world object at (-1.905, 0.259, '
    '0.823), scale keys 2976-3047; only the viewfinder (B033) and Flash are '
    'camera-parented. So the rebuild keeps the print in the world and the '
    'question is only where it sits. Options: (A) keep its current world '
    'spot at top-left; (B) lying on the tray rim. Recommendation: A, it is '
    'already a real place in the room and needs no camera change.')
changes.append('U3-58: question reworded (print is world object, not lens-pinned)')

by['U3-50']['hadi_call'] = (
    'Unit 3, about 1:24 (v6 frames ~2499-2579): "Let\'s add a few more vessel '
    'words." Seven new words (coracle, longship, trireme, carrack, '
    'hovercraft, houseboat, speedboat) grow in place at their arrow tips in '
    'v6 — monotonic grow, no bounce (dump scale keys, max 1.0). Options: '
    '(A) keep the v6 grow-in-place at the tips, exactly as watched; '
    '(B) same tips, but with the declared label-entrance-grammar (3% dot '
    'grow with the standard bounces — a change from v6, declared as an '
    'intended difference); (C) fly them from the dictionary on ballistic '
    'arcs like Unit 2, if the book is in frame. Recommendation: C if the '
    'book is in frame, else B — the same asset type should enter the same '
    'way as in Unit 2; A keeps a plainer entrance than every other label.')
changes.append('U3-50: option A no longer claims a bounce; grammar declared; '
               'recommendation aligned with row quality text')

r = by['U3-57']
r['gen_action'] = r['gen_action'].replace(" | Hadi's call (taste);", ';')
assert r['hadi_call'] is None and "Hadi's call" not in r['gen_action']
changes.append('U3-57: taste tag removed from gen_action (objective emphasis-on-word)')

by['U3-60']['hadi_call'] = by['U3-60']['hadi_call'].replace(
    'so v6 shrinks both heads to 0.612',
    'so the heads are shrunk to 0.612 (factor from INVENTORY-GEN.md:20; '
    'not resolved in the v6 dump scale keys)')
changes.append('U3-60: question 0.612 factor source-labelled')

# ---- (5) label-entrance-grammar declaration
decl = audit['intended_difference_declarations']
if not any(d['id'] == 'label-entrance-grammar' for d in decl):
    decl.append({'id': 'label-entrance-grammar',
                 'rows': ['U3-14', 'U3-22', 'U3-27', 'U3-38'],
                 'what': 'boat tags grow from a 3% dot with the standard bounces '
                         'at their own boat (v6 entrances are monotonic 0.03->1.0, '
                         'no bounce — q2_bounce_check); changes C1 rows '
                         'U3-14/22/27',
                 'compare': 'judged, never exempted'})
    changes.append('intended_difference_declarations: label-entrance-grammar added')

for r in rows:  # dedupe evidence, keep order
    r['evidence'] = list(dict.fromkeys(r['evidence']))
audit['job'] = 'AUDIT-U3-METHOD-3'
audit['frames_note'] = ('frames_v6_derived are v6 frames; evidence cites the accepted '
                        'v6 dump (dump/keys-v6.json, dump/dump-v6.json, sha '
                        'a61a5be8...) on each row\'s own objects, except entries '
                        'labelled with their real non-dump source (overlap factors: '
                        'INVENTORY-GEN.md; bent XY: FIX-PATTERNS.md P5a).')
cc = Counter(c for r in rows for c in r['classes'])
audit['counts']['construction_classes'] = dict(cc)
audit['counts']['hadi_calls'] = sum(1 for r in rows if r.get('hadi_call'))
json.dump(audit, open(P + 'method_audit.json', 'w'), indent=1)

# ---- self-probe: every evidence entry resolves to the row's own objects;
# every taste question premise matches the audit's own corrections.
problems = []
for r in rows:
    for e in r['evidence']:
        if 'inventory Driver field' in e:
            problems.append(f"{r['id']}: inventory evidence left: {e[:80]}")
    if r['id'] in ROW_BOATS:
        for e in r['evidence']:
            named = [b for b in BOATS if re.search(rf'\b{b}\b', e)]
            if named and not set(named) <= set(ROW_BOATS[r['id']]) \
                    and 'INVENTORY-GEN' not in e:  # overlap entry names both pairs
                problems.append(f"{r['id']}: unrelated boat in evidence: {e[:100]}")
    for c in r['classes']:
        if c != 'NONE' and not any(e.startswith(c + ':') for e in r['evidence']):
            problems.append(f"{r['id']}: class {c} has no evidence entry")
for r in rows:
    q = r.get('hadi_call') or ''
    if ('pinned to the camera lens' in q or 'pinned to the lens' in q) and 'NOT pinned' not in q:
        problems.append(f"{r['id']}: question still claims lens-pinned print")
    if 'dot-grow and bounce' in q and 'change from v6' not in q:
        problems.append(f"{r['id']}: question claims bounce v6 lacks")
assert not problems, problems
print('rows', len(rows), 'evidence', sum(len(r['evidence']) for r in rows),
      'classes', dict(cc), 'hadi_calls', audit['counts']['hadi_calls'])
for c in changes:
    print(' -', c)
print('self-probe PASS: no inventory evidence, no unrelated-boat citation, '
      'every class cited, question premises match corrections')
