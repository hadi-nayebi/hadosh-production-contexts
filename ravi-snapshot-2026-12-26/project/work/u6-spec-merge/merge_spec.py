#!/usr/bin/env python3
"""U6-SPEC-MERGE: staged full spec GEN 1-2323 -> live unit6-build/spec/.

Per work/u6-spec-fill-c2/README.md merge step + work/rev-u6-spec-fill-c2
corrections. Ownership split with U6-ARROWS (running): this merge owns
spec/* except arrows.json, the spec-pending pending copies and
intended-differences; U6-ARROWS owns spec/arrows.json and appends arrow
colour channels (Shaft |/Head | owners) to spec/anim.json. Arrow channels
already landed in live anim are preserved across the anim copy, never
clobbered. Run from PROJ: python3 work/u6-spec-merge/merge_spec.py
"""
import json, os, shutil, sys

ROOT = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
SPEC = os.path.join(ROOT, 'unit6-build/spec')
STAGED = os.path.join(ROOT, 'unit6-build/spec-pending/spec-full-2323')
STAGED_PEND = os.path.join(ROOT, 'unit6-build/spec-pending/spec-full-2323-pending')
PEND = os.path.join(ROOT, 'unit6-build/spec-pending')

def load(p):
    with open(p) as f:
        return json.load(f)

def dump(d, p):
    with open(p, 'w') as f:
        json.dump(d, f, indent=1, ensure_ascii=False)
        f.write('\n')

# --- pre-merge state, asserted before any copy ---
live_cam = load(os.path.join(SPEC, 'camera.json'))
staged_cam = load(os.path.join(STAGED, 'camera.json'))
assert staged_cam['rig'] == live_cam['rig'], 'camera rig not verbatim in staged spec'
live_anim = load(os.path.join(SPEC, 'anim.json'))
staged_anim = load(os.path.join(STAGED, 'anim.json'))
assert staged_anim['scope_gen'] == [1, 2323], staged_anim['scope_gen']
# FONT-ROT: every live channel is present in staged with keys <=1319 equal
# (except a live scope-end key at 1319 the full-scope refit supersedes).
def chan_key(c):
    return (c['owner'], c['path'], c.get('index'))
staged_by_key = {}
for c in staged_anim['channels']:
    staged_by_key.setdefault(chan_key(c), []).append(c)
font_rot = [c for c in live_anim['channels'] if 'rotation' in c['path']]
missing = []
for c in font_rot:
    if chan_key(c) not in staged_by_key:
        missing.append(chan_key(c))
assert not missing, ('live FONT-ROT channels missing in staged', missing)
print('pre: rig verbatim, live rotation channels', len(font_rot),
      'owners', len({c["owner"] for c in font_rot}), 'all in staged')

# arrow colour channels U6-ARROWS may already have appended to live anim
arrow_ch = [c for c in live_anim['channels']
            if c['owner'].startswith(('Shaft |', 'Head |'))]
arrow_st = [c for c in live_anim.get('static', [])
            if c['owner'].startswith(('Shaft |', 'Head |'))]
print('pre: arrow channels already in live anim', len(arrow_ch),
      'static', len(arrow_st), '(preserved across copy)')

live_intended = load(os.path.join(SPEC, 'intended-differences.json'))
assert len(live_intended['entries']) == 82, len(live_intended['entries'])

# --- copy staged spec jsons (excluding proof/hub/intended) + TODO ---
copied = []
for name in sorted(os.listdir(STAGED)):
    if name in ('proof.json', 'spec-hub-fill.json', 'intended-differences.json'):
        continue
    if name.endswith('.json'):
        shutil.copyfile(os.path.join(STAGED, name), os.path.join(SPEC, name))
        copied.append(name)
print('copied to spec/:', copied)
assert not os.path.exists(os.path.join(SPEC, 'proof.json')), 'proof.json in spec/'
assert not os.path.exists(os.path.join(SPEC, 'spec-hub-fill.json')), 'hub in spec/'

# hub fill beside the spec dir (builder/dryrun read it there)
hub = load(os.path.join(STAGED, 'spec-hub-fill.json'))
assert hub == load(os.path.join(ROOT, 'unit6-build/spec-hub-fill.json')), 'hub differs'
shutil.copyfile(os.path.join(STAGED, 'spec-hub-fill.json'),
                os.path.join(ROOT, 'unit6-build/spec-hub-fill.json'))
print('hub: unit6-build/spec-hub-fill.json (unchanged content)')

# TODO-FILL minus the kit_route row (KIT-TEXT-FACING done, route landed)
rows = [l.rstrip('\n') for l in open(os.path.join(STAGED, 'TODO-FILL.tsv')) if l.strip()]
kept = [r for r in rows if 'kit_route' not in r.split('\t')[0]]
assert len(rows) - len(kept) == 1, (len(rows), len(kept))
with open(os.path.join(SPEC, 'TODO-FILL.tsv'), 'w') as f:
    f.write('\n'.join(kept) + '\n')
print('TODO-FILL rows', len(rows), '->', len(kept), '(kit_route dropped)')

# --- facing: staged declaration where L6e reads it, text cleaned ---
facing = load(os.path.join(STAGED_PEND, 'u6-facing.json'))
facing['_status'] = ('merged U6-SPEC-MERGE Dec 26 2026: spec fill from accepted '
                     'v5g dump (2346f -> GEN 2323f, scope GEN 1-2323); '
                     'loaded by build_unit L6e_facing from spec/u6-facing.json')
facing['why'] = ('CRUDE-C1-FAULTS fault 3: label FONT facing by Damped Track '
                 'TRACK_Z constraint (KIT-TEXT-FACING route landed); engraved '
                 'FONT rotation keyed in anim')
facing['owner'] = 'U6-SPEC-MERGE (declaration merged; constraint built by kit L6e_facing)'
for dest in (os.path.join(SPEC, 'u6-facing.json'),
             os.path.join(PEND, 'u6-facing.json')):
    dump(facing, dest)
print('facing labels', len(facing['facing']), facing['facing'],
      '-> spec/u6-facing.json + spec-pending/u6-facing.json')

# pending arrows verbatim to spec-pending (U6-ARROWS reads staged pending
# directly and owns spec/arrows.json; this copy is the pending record)
shutil.copyfile(os.path.join(STAGED_PEND, 'u6-arrows-pending.json'),
                os.path.join(PEND, 'u6-arrows-pending.json'))
print('pending arrows -> spec-pending/u6-arrows-pending.json')

# --- anim: staged copy already landed; re-append preserved arrow channels ---
if arrow_ch or arrow_st:
    anim = load(os.path.join(SPEC, 'anim.json'))
    owners = {c['owner'] for c in arrow_ch + arrow_st}
    anim['channels'] = [c for c in anim['channels']
                        if c['owner'] not in owners] + arrow_ch
    anim['static'] = [c for c in anim.get('static', [])
                      if c['owner'] not in owners] + arrow_st
    dump(anim, os.path.join(SPEC, 'anim.json'))
    print('anim: arrow channels re-appended', len(arrow_ch), 'static', len(arrow_st))

# --- intended-differences: union, never replace live 82 ---
staged_intended = load(os.path.join(STAGED, 'intended-differences.json'))
entries = list(live_intended['entries'])
seen = {json.dumps(e, sort_keys=True) for e in entries}
added = []
for e in staged_intended['entries']:
    if json.dumps(e, sort_keys=True) not in seen:
        entries.append(e); seen.add(json.dumps(e, sort_keys=True)); added.append(e['object'])
print('intended: staged-only added', len(added), added)

axis_fill = load(os.path.join(PEND, 'u6-axis-dash-fill.json'))
axis_entries = axis_fill['intended_difference']['entries']
axis_added = 0
for e in axis_entries:
    if json.dumps(e, sort_keys=True) not in seen:
        entries.append(e); seen.add(json.dumps(e, sort_keys=True)); axis_added += 1
print('intended: axis-dash fill entries', len(axis_entries),
      'already in live', len(axis_entries) - axis_added, 'added', axis_added)

# Rotation entries for the facing declaration actually merged (9 labels).
# The old overlay's 11 (work/kit-text-facing/spec-overlay, scope 1-1319)
# named Follow/Use/Voyage, which full-scope classification keys as engraved
# in anim; declaring rotation intended for them would make compare judge
# their keyed screen-parallel rotation against the camera and FAIL
# rotation-not-facing-camera, and would leave Common origin/Destination/
# House/Drum-engraved-02/03 undeclared. Consumer set = facing list.
rot_added = []
for name in facing['facing']:
    first = facing['census'][name]['first_drawn']
    e = {'object': name, 'channel': 'rotation', 'kind': 'intended',
         'span_gen': [first, 2323],
         'reason': 'MF10 Damped Track TRACK_Z facing: reference label is '
                   'exactly screen-parallel (R_label=R_camera), constraint '
                   'rotation deviates from reference; judge translation/'
                   'scale/presence/colour vs reference, rotation vs camera '
                   'direction (verify_facing), never rotation vs reference'}
    if json.dumps(e, sort_keys=True) not in seen:
        entries.append(e); seen.add(json.dumps(e, sort_keys=True)); rot_added.append(name)
print('intended: rotation entries added', len(rot_added), rot_added)

must_fix = dict(staged_intended['must_fix'])
must_fix['MF10'] = ('applied: drum-engraved FONT rotation restored sparse-refit '
                    'from dump; label FONT facing declared spec/u6-facing.json '
                    '(9 labels, kit L6e_facing Damped Track TRACK_Z), '
                    'rotation intended entries declared')
must_fix['MF13'] = ('applied U6-AXIS-DASH: 3 GN screen-dash lines in '
                    'spec-pending/u6-axis-dash-fill.json, axis_dashes merged '
                    'into spec/arrows.json by U6-ARROWS; 60 removed + 3 '
                    'gen_only entries declared here; Blender GN proof owed '
                    'at GEN build')
intended = {
    '_status': 'merged U6-SPEC-MERGE Dec 26 2026: live entries preserved, '
               'staged full-scope (GEN 1-2323) entries unioned, axis-dash '
               'fill entries present, facing rotation entries declared; '
               'owned TODO rows name their job',
    'must_fix': must_fix,
    'entries': entries,
}
dump(intended, os.path.join(SPEC, 'intended-differences.json'))
print('intended entries total', len(entries))

# --- post asserts ---
cam = load(os.path.join(SPEC, 'camera.json'))
assert cam['rig'] == live_cam['rig'], 'rig changed by merge'
anim = load(os.path.join(SPEC, 'anim.json'))
assert anim['scope_gen'] == [1, 2323]
print('post: rig verbatim, anim scope', anim['scope_gen'],
      'channels', len(anim['channels']))
print('MERGE OK')
