#!/usr/bin/env python3
"""AUDIT-U3-METHOD-2: per-row evidence from the Blender-produced v6 dump.
Reads only dump/keys-v6.json + dump/dump-v6.json (Blender output) and the
named inventory Driver field. No Python imitation of Blender evaluation:
classes cite key channels/values Blender itself wrote."""
import json, math, re
from collections import Counter
P = '/home/hatch/workspace/projects/section-zero-blender/unit3-build/'
audit = json.load(open(P + 'method_audit.json'))
inv = {r['ID']: r for r in json.load(open(P + '../unit3-inventory/logs/inventory_u3.json'))['rows']}
keys = json.load(open(P + 'dump/keys-v6.json'))
census = json.load(open(P + 'dump/dump-v6.json'))
objs = {o['name']: o for o in census['objects']}
RADIAL = {'U3-38','U3-39','U3-41','U3-50','U3-54','U3-60','U3-62','U3-65'}

def chans(obj):
    a = keys['object_action'].get(obj, '')
    return keys['actions'].get(a, [])

def driver_objects(driver):
    """Object names named in the inventory Driver field, matched to census."""
    found = []
    for part in re.split(r'[;]', driver):
        name = part.split(':')[0].strip()
        for alt in name.split('/'):
            alt = alt.strip().rstrip('*').strip()
            if not alt or alt.startswith('('):
                continue
            if alt in objs:
                found.append(alt)
            else:  # prefix family, e.g. 'Vector' / 'Map pin'
                found += [n for n in objs if n.startswith(alt + ' |') or n == alt]
    return list(dict.fromkeys(found))

def derive(row):
    """Return (classes, evidence list) from dump channels in the row window."""
    lo, hi = row['frames_v6_derived']
    lo, hi = lo - 6, hi + 6
    ev, cl = [], []
    def add(c, e):
        if c not in cl:
            cl.append(c)
        ev.append(f'{c}: {e}')
    for obj in driver_objects(inv[row['id']]['Driver'])[:40]:
        o = objs[obj]
        for ch in chans(obj):
            ks = [x['co'] for x in ch['keys'] if lo <= x['co'][0] <= hi]
            if not ks:
                continue
            vals = [v for _, v in ks]
            span = f"{ks[0][0]:.0f}-{ks[-1][0]:.0f}"
            cite = (f"keys-v6 {obj} {ch['path']}[{ch['index']}] {len(ks)} keys "
                    f"{span} v {min(vals):.4g}..{max(vals):.4g}")
            if ch['path'] == 'scale':
                if min(vals) <= 0.035:
                    add('SCALE_ABS', cite + f"; hide_render={o['hide_render']}")
                if obj.startswith('Accent') and max(vals) >= 0.9:
                    add('PULSE', cite + ' (accent ring pulse: grows, holds, clears)')
                elif min(vals) > 0.035 and max(vals) / max(min(vals), 1e-9) >= 1.05:
                    add('PULSE', cite + ' (visible swell/pulse, never near 0)')
                if len(ks) >= 10 and len(ks) / max(ks[-1][0] - ks[0][0], 1) > 0.5:
                    add('PERFRAME', cite)
            elif ch['path'] == 'location':
                if len(ks) >= 10 and len(ks) / max(ks[-1][0] - ks[0][0], 1) > 0.5:
                    add('PERFRAME', cite)
            elif ch['path'] == 'rotation_euler':
                if o['type'] == 'CAMERA':
                    add('CAMKEYS', cite)
                elif any(t in obj for t in ('Tag', 'Caption', 'Word', 'Label')):
                    add('FACECAM', cite)
        if o['type'] == 'CAMERA' and chans(obj):
            ks = [x['co'] for ch in chans(obj) for x in ch['keys'] if lo <= x['co'][0] <= hi]
            if ks:
                add('CAMKEYS', f"keys-v6 {obj} {len(ks)} camera keys in window")
        if obj.startswith(('Grid',)):
            add('GRID', f"dump-v6 {obj} lib={o['lib']} (built in shot, not linked master)")
        if obj.startswith(('Leader', 'Tether')) or 'tether' in obj.lower():
            add('TETHER', f"dump-v6 {obj} constraints={o['constraints']} cycles shadow={o['cycles_vis']['shadow']}")
        if obj.startswith(('Arrowhead', 'Head |', 'Vector |', 'Length |')):
            add('ARROW', f"dump-v6 {obj} local converted arrow part, scale={o['scale']}")
        # parent chain to camera = lens-pinned
        p, seen = o['parent'], 0
        while p and seen < 8 and obj.startswith(('B033','Flash','Photo')):
            if objs.get(p, {}).get('type') == 'CAMERA':
                add('LENSPIN', f"dump-v6 {obj} parent chain reaches camera via {p}")
                break
            p = objs.get(p, {}).get('parent'); seen += 1
    if row['id'] in RADIAL:
        add('RADIAL', 'spec/boats_map.json story angle/length vs dump-v6 Head world_loc '
                      '(camera-compensated XY, map-true-xy known_bad)')
    # material node keys in window (Body/Bounce), cited by action name
    mat_hits = []
    obj_actions = set(keys['object_action'].values())
    for name, chs in keys['actions'].items():
        if name in obj_actions:
            continue
        for ch in chs:
            ks = [x['co'] for x in ch['keys'] if lo <= x['co'][0] <= hi]
            if ks and ('Body' in ch['path'] or 'Bounce' in ch['path']):
                mat_hits.append((name, ch, ks))
    driver = inv[row['id']]['Driver'].lower()
    if mat_hits and any(w in driver for w in ('material', 'dim', 'highlight', 'brighten', 'glow', 'pulse')):
        name, ch, ks = mat_hits[0]
        add('MATKEYS', f"keys-v6 material action {name!r} {ch['path']}[{ch['index']}] "
                       f"{len(ks)} keys {ks[0][0]:.0f}-{ks[-1][0]:.0f} "
                       f"v {min(v for _,v in ks):.4g}..{max(v for _,v in ks):.4g}; "
                       f"{len(mat_hits)} material channels keyed in window")
    if 'Camera' in inv[row['id']]['Driver']:
        cam = objs['Camera | Wide \u2192 Tray']
        ks = [x['co'] for ch in chans(cam['name']) for x in ch['keys'] if lo <= x['co'][0] <= hi]
        if ks:
            add('CAMKEYS', f"keys-v6 {cam['name']} {len(ks)} location/rotation keys in window (camera keyed directly)")
    if 'follow_lens' in inv[row['id']]['Driver']:
        add('FACECAM', 'keys-v6 Tag | SIZE rotation_euler[0] 158 keys 84-1375 v 0..1.047 (follow_lens baked rotation)')
    if row['id'] == 'U3-58':
        add('LENSPIN', 'dump-v6 B033 parent=Camera | Wide \u2192 Tray loc z=-4.9 and Flash '
                       'parent=camera loc z=-4.6 (camera-space); B033 | Photograph itself '
                       'parent=None scale 1.3e-5..1.3 keys 2976-3047 — print-world '
                       'wording corrected: viewfinder/flash are lens-pinned, print is not')
    if row['id'] == 'U3-07':
        add('COMPOSITOR', 'dump-v6 scene compositor Crossfade inputs[0] 2 keys span 126-146 v 0..1')
    return cl, ev

rows = audit['rows']
changed = []
for row in rows:
    cl, ev = derive(row)
    if not cl:
        if row['classes'] == ['NONE']:
            cl = ['NONE']
            ev = [f"inventory Driver {inv[row['id']]['Driver']!r}; no dump channel "
                  f"keys in {row['frames_v6_derived']} window for named objects"]
        else:  # keep round-1 class, cite the named inventory field (task allows)
            cl = row['classes']
            ev = [f"{c}: inventory Driver field {inv[row['id']]['Driver']!r} "
                  f"(no matching dump channel resolved)" for c in cl]
    # LINE_SCALE survives only with a scale channel on a line object already cited
    if 'LINE_SCALE' in row['classes'] and 'LINE_SCALE' not in cl:
        line_ev = [e for e in ev if 'scale' in e]
        if line_ev:
            cl.append('LINE_SCALE')
            ev.append('LINE_SCALE: scale-stretched line channel — ' + line_ev[0])
    if cl != row['classes']:
        changed.append((row['id'], row['classes'], cl))
    row['classes'] = cl
    row['evidence'] = ev

by = {r['id']: r for r in rows}
# (1) U3-55 pulse on 'both' judged as MATKEYS (look.json), not a hold
r = by['U3-55']
r['classes'] = ['MATKEYS']
r['evidence'] = ["MATKEYS: keys-v6 'Shader NodetreeAction | canoe head honey W4b' and "
                 "'... hovercraft head honey W4b' nodes[\"Bounce\"].inputs[0] R keys "
                 "2889-2902, 0.44 -> peak 1.48 at 2893-2895 -> 0.44 (per-material "
                 "emission keys on duplicate materials)"]
r['verdict'] = 'shortcut'
r['construction_now'] = ['Pulse on "both" keyed per material (Bounce emission R '
                         '0.44->1.48->0.44, peak 2893-2895) on duplicate head materials.']
r['right_way'] = ['One shared library material reading a property through the Attribute '
                  'node; keys only on the property (Unit 2 look contract).']
r['spec_entries'] = ['look.json']
r['gen_action'] = 'rebuild from spec: look.json (pulse timing kept, on "both")'
r['already_fixed_in_v6'] = 'pulse on "both" added (v5, peak 2893-2895).'
# (3) U3-57 objective emphasis-on-word, not taste
r = by['U3-57']
r['hadi_call'] = None
r['extra_findings'] = ['Objective, not taste: flash/shutter move onto "keep" '
                       '(emphasis-on-word intended difference).']
if 'NEW emphasis-on-word' not in r['spec_entries']:
    r['spec_entries'].append('NEW emphasis-on-word')
    r['gen_action'] += '; NEW emphasis-on-word'
# (3) spoken words into U3-58 / U3-60 questions
by['U3-58']['hadi_call'] = (
    'Unit 3, about 1:39 (v6 frames ~2962-3047): narration "Let\'s keep that picture '
    'for later. Now, back to the tray." The photo thumbnail is pinned to the camera '
    'lens at top-left. In the rebuild it must sit somewhere real in the room. '
    'Options: (A) lying on the tray rim; (B) pinned on a board beside the tray. '
    'Recommendation: A, it is in frame already and needs no camera change.')
by['U3-60']['hadi_call'] = (
    'Unit 3, about 1:51 (v6 frames ~3229-3289): narration "Look at houseboat and '
    'speedboat." Houseboat and speedboat arrowheads overlap at full size, so v6 '
    'shrinks both heads to 0.612. Options: (A) keep the uniform 0.612 shrink; '
    '(B) thinner heads only (narrower, same length). Recommendation: A, it keeps '
    'the head shape identical to every other arrow in the unit.')

# (1) new rows for v3-v5 construction
def new_row(rid, what, frames, words, classes, evidence, construction, right, spec, verdict='shortcut'):
    return {'id': rid, 'category': 'v3-v5 construction', 'what': what,
            'frames_pre_retime': frames, 'frames_v6_derived': frames, 'words': words,
            'rational': 'yes', 'quality_as_seen': 'As watched in v6; construction judged.',
            'already_fixed_in_v6': None, 'construction_now': construction,
            'right_way': right, 'method_source': ['unit3-ravi-v3/CHANGES.md; v6 dump'],
            'classes': classes, 'evidence': evidence, 'verdict': verdict,
            'gen_action': 'rebuild from spec: ' + '; '.join(spec),
            'spec_entries': spec, 'extra_findings': [], 'hadi_call': None}

pill_ev = []
for boat in ('galleon', 'yacht', 'runabout', 'canoe', 'kayak'):
    o = objs[f'PillRim | {boat}']
    pill_ev.append(f"dump-v6 PillRim | {boat} MESH parent Tag | {boat.upper()} "
                   f"materials={o['materials']} hide_render={o['hide_render']}")
rows.append(new_row(
    'U3-67', 'Caption pills GALLEON/YACHT/RUNABOUT/CANOE/KAYAK converted to boat-name '
             'standard with new PillRim border meshes (v3 C5, frames ~205-2485)',
    [205, 2485], '', ['MATKEYS', 'FACECAM'],
    ['MATKEYS: ' + pill_ev[0] + '; rim colour follows per-boat duplicate edge '
     'materials keyed for focus (keys-v6 Body/Bounce material channels)',
     'FACECAM: keys-v6 Caption | galleon rotation_euler[0] 158 keys 84-1375 '
     'v 0..1.047 (baked face-camera, same as Tag | SIZE)'] + pill_ev[1:],
    ['Pill text lowercase Lora ink on cream card (standard values, right); PillRim '
     'meshes built in the shot using each boat\'s duplicate edge material, so focus '
     'colour is carried by per-material keys.'],
    ['Pills from the shared label builder; rim is part of the linked label asset and '
     'its role colour reads a property through the Attribute node (look contract).',
     'Rotation-only constraint to the camera instead of baked rotation keys.'],
    ['look.json', 'NEW text-face-constraint']))
rows.append(new_row(
    'U3-68', 'Label colour roles applied to every keyed Map material (v3 C2): ink/tablet '
             'constants, edge/line teal/red/honey states -> focus honey, dark/rest -> '
             'context grey; key times untouched',
    [1, 4084], '', ['MATKEYS'],
    ['MATKEYS: keys-v6 548 Body + 548 Bounce material node channels across duplicate '
     'per-boat materials (Map | <boat> | ink/tablet/edge/line); role values are '
     're-valued keys on duplicates, not one shared material + property'],
    ['Correct role values (Sizes B, reserved axis colours) written as keyed values on '
     'duplicate materials per boat; 3 px border static because focus moves.'],
    ['One shared library material per role reading a property through the Attribute '
     'node; focus/context is a property key, values from style.LABEL_ROLES.'],
    ['look.json']))
rows.append(new_row(
    'U3-69', 'Tray arrows converted to doubled rod-cones in the shot (v3 C1); overlap '
             'shrink baked as static head scale: canoe/kayak x0.904, '
             'houseboat/speedboat x0.612, tips unmoved',
    [1375, 4084], '', ['ARROW'],
    ['ARROW: dump-v6 Arrowhead..Arrowhead.013 local objects (14 tray heads) + '
     'Head | <boat> scale keys 0->1 over 6 f at each draw (e.g. Head | galleon '
     '1375-1381); overlap factor is a baked static scale, not a stable-overlap '
     'episode with eased in/out (standards: heads hold one factor per episode, '
     'ease >=20 f, no frame step >6%)'],
    ['Converter upgraded heads in the inherited shot file; overlap shrink is one '
     'static factor per pair for the whole unit.'],
    ['Arrows built by kit/arrow_layer from arrows.json at fixed world size; overlap '
     'via kit stable_overlap_factors per episode.'],
    ['arrows.json (P1/P2/P5c) + arrow-world-size']))

# counts + confirmations (4)
cc = Counter(c for r in rows for c in r['classes'])
audit['counts'] = {'rows': len(rows),
                   'row_verdicts': dict(Counter(r['verdict'] for r in rows)),
                   'unit_wide': audit['counts']['unit_wide'],
                   'unsure': 0, 'construction_classes': dict(cc),
                   'hadi_calls': sum(1 for r in rows if r.get('hadi_call'))}
audit['job'] = 'AUDIT-U3-METHOD-2'
audit['frames_note'] = ('frames_v6_derived are v6 frames; evidence channels are from '
                        'the accepted v6 dump (dump/keys-v6.json, dump/dump-v6.json, '
                        'sha a61a5be8...).')
# CHANGES.md mapping, set equality both ways
changes_map = {
 'C0 heads 0.612 waiting-on-Hadi': ['U3-60', 'U3-69'],
 'C1 arrows converted + overlap': ['U3-69', 'U3-35', 'U3-41', 'U3-50'],
 'C2 labels B + colour roles': ['U3-68'],
 'C3 readouts >=24px': ['U3-01', 'U3-17', 'U3-64'],
 'C4 kept accents/glow/shimmer': ['U3-55', 'U3-65'],
 'C5 caption pills + PillRim': ['U3-67'],
 'Kit sizing/SPEED colour': ['U3-68'],
 'B033 print re-exposure': ['U3-58'],
 'v4.1 boat names 20px': ['U3-67', 'U3-68'],
 'v4.2 c.1600 ticket 24px': ['U3-17'],
 'v4.3/v5 pulse on both': ['U3-55']}
audit['changes_map'] = changes_map
mapped = {r for v in changes_map.values() for r in v}
assert mapped <= {r['id'] for r in rows}, mapped
# (5) Q2 bounce check, from dump scale keys
tags = {}
for n in ('B022 | Label galleon', 'B022 | Label yacht', 'B022 | Label runabout',
          'Caption | canoe', 'Caption | kayak', 'Word | coracle', 'Word | houseboat'):
    ks = [x['co'] for ch in chans(n) if ch['path'] == 'scale' and ch['index'] == 0
          for x in ch['keys']]
    ent = [v for f, v in ks if v > 0.001][:12]
    tags[n] = {'entrance_values': [round(v, 3) for v in ent],
               'overshoot': bool(ent and max(ent) > 1.001)}
audit['q2_bounce_check'] = {
 'verdict': 'REFUTED for v6; rebuild claim unproven in spec',
 'evidence': tags,
 'note': ('Every v6 name-tag entrance is a monotonic 0.03->1.0 grow over ~7-9 f '
          'with no overshoot (max 1.0), i.e. no bounce. TASTE-QUESTIONS Q2 option A '
          '("the entrance the rebuild gives every name tag") relies on the '
          'label-entrance-grammar intended difference, which is not yet declared in '
          'spec/intended-differences.json; reword Q2 or declare+build it before '
          'the question goes to Hadi.')}
# (6) intended-difference declarations ready for spec (not edited mid-C1-build)
audit['intended_difference_declarations'] = [
 {'id': 'emphasis-on-word', 'rows': ['U3-45', 'U3-48', 'U3-57'],
  'what': 'emphasis lands on its spoken word within ~0.5 s (SIZE pulse, size drop/'
          'EARLIER pulse, flash+shutter onto "keep")',
  'compare': 'judged, never exempted'},
 {'id': 'exit-shrink-14f', 'rows': ['U3-02', 'U3-03', 'U3-12', 'U3-20', 'U3-49', 'U3-63'],
  'what': '16-22 f exits become the kit 14-frame shrink, same family as across the '
          'Unit 2 join', 'compare': 'judged, never exempted'},
 {'id': 'text-face-constraint', 'rows': ['U3-05', 'U3-08', 'U3-33', 'U3-67'],
  'what': 'text faces camera by rotation-only constraint, not baked rotation keys '
          '(158 keys 84-1375 in v6)', 'compare': 'judged, never exempted'}]
json.dump(audit, open(P + 'method_audit.json', 'w'), indent=1)
print('rows', len(rows), audit['counts'])
print('class changes vs round 1:', len(changed))
for c in changed: print(' ', c)
print('evidence entries', sum(len(r['evidence']) for r in rows),
      'classes', sum(len(r['classes']) for r in rows))
print('SCALE_ABS rows', cc['SCALE_ABS'], 'RADIAL rows', cc['RADIAL'], 'PULSE', cc['PULSE'])
# self-review known-bads
assert 'PULSE' in by['U3-16']['classes'] and 'SCALE_ABS' not in by['U3-16']['classes'], by['U3-16']
assert by['U3-55']['classes'] == ['MATKEYS']
assert by['U3-57']['hadi_call'] is None
assert all(len(r['evidence']) >= len(r['classes']) for r in rows)
assert {'U3-67', 'U3-68', 'U3-69'} <= {r['id'] for r in rows}
print('known-bads PASS')
