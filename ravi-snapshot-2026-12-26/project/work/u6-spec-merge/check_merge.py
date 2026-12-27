#!/usr/bin/env python3
"""U6-SPEC-MERGE check: merged live spec vs staged fill + pre-merge backup.
Run from PROJ: python3 work/u6-spec-merge/check_merge.py"""
import hashlib, json, os, sys
ROOT = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
sys.path.insert(0, os.path.join(ROOT, 'kit'))
SPEC = os.path.join(ROOT, 'unit6-build/spec')
STAGED = os.path.join(ROOT, 'unit6-build/spec-pending/spec-full-2323')
STAGED_PEND = os.path.join(ROOT, 'unit6-build/spec-pending/spec-full-2323-pending')
PEND = os.path.join(ROOT, 'unit6-build/spec-pending')
BACK = os.path.join(ROOT, 'work/u6-spec-merge/live-spec-before')
OPS = os.path.expanduser('~/workspace/goals/section-zero-blender-film/hidden_files/ops')

def load(p):
    with open(p) as f:
        return json.load(f)

def sha(p):
    return hashlib.sha256(open(p, 'rb').read()).hexdigest()

fails = []
def check(name, ok, detail=''):
    print(('PASS' if ok else 'FAIL'), name, detail)
    if not ok:
        fails.append(name)

# byte-equal copies
for name in ['INDEX.json', 'assets.json', 'camera.json', 'layout.json',
             'look.json', 'photo.json', 'render.json', 'sets.json',
             'sound.json', 'u6-hide-render.json']:
    check('byte-equal ' + name,
          sha(os.path.join(SPEC, name)) == sha(os.path.join(STAGED, name)))
check('no proof.json in spec', not os.path.exists(os.path.join(SPEC, 'proof.json')))
check('no spec-hub-fill.json in spec',
      not os.path.exists(os.path.join(SPEC, 'spec-hub-fill.json')))
check('hub beside spec equals staged hub',
      load(os.path.join(ROOT, 'unit6-build/spec-hub-fill.json')) ==
      load(os.path.join(STAGED, 'spec-hub-fill.json')))
check('pending arrows byte-equal staged',
      sha(os.path.join(PEND, 'u6-arrows-pending.json')) ==
      sha(os.path.join(STAGED_PEND, 'u6-arrows-pending.json')))
check('facing spec == pending',
      sha(os.path.join(SPEC, 'u6-facing.json')) ==
      sha(os.path.join(PEND, 'u6-facing.json')))

# TODO rows + owners live
rows = [l.split('\t') for l in open(os.path.join(SPEC, 'TODO-FILL.tsv')).read().splitlines() if l.strip()]
jobs = {j['id']: j.get('status') for j in load(os.path.join(OPS, 'jobs.json'))['jobs']}
owners = sorted({r[2].strip() for r in rows})
print('todo_rows=%d owners=%s' % (len(rows), {o: jobs.get(o) for o in owners}))
check('todo kit_route dropped', all('kit_route' not in r[0] for r in rows))
check('todo owners live', all(jobs.get(o) not in (None, 'done', 'superseded')
                              for o in owners), str(owners))

# camera rig verbatim vs pre-merge live
check('camera rig verbatim vs pre-merge',
      load(os.path.join(SPEC, 'camera.json'))['rig'] ==
      load(os.path.join(BACK, 'camera.json'))['rig'])

# anim: staged channels + U6-ARROWS arrow channels, FONT-ROT preserved
anim = load(os.path.join(SPEC, 'anim.json'))
staged_anim = load(os.path.join(STAGED, 'anim.json'))
back_anim = load(os.path.join(BACK, 'anim.json'))
def key(c):
    return (c['owner'], c['path'], c.get('index'))
merged_by = {}
for c in anim['channels']:
    merged_by.setdefault(key(c), []).append(c)
staged_missing = [key(c) for c in staged_anim['channels']
                  if c not in merged_by.get(key(c), [])]
check('all staged anim channels in merged', not staged_missing,
      'staged=%d merged=%d' % (len(staged_anim['channels']), len(anim['channels'])))
arrow_ch = [c for c in anim['channels'] if c['owner'].startswith(('Shaft |', 'Head |'))]
arrow_st = [c for c in anim['static'] if c['owner'].startswith(('Shaft |', 'Head |'))]
print('arrow_channels=%d arrow_static=%d anim_channels=%d anim_scope=%s'
      % (len(arrow_ch), len(arrow_st), len(anim['channels']), anim['scope_gen']))
check('anim scope full', anim['scope_gen'] == [1, 2323])
null_action = [c for c in anim['channels'] if c.get('action') is None]
check('no null-action anim channels', not null_action, 'count=%d' % len(null_action))

# FONT-ROT: pre-merge live rotation channels vs merged, keys <1319 exact;
# the live scope-end key at 1319 is superseded by the full-scope refit
# (REV-U6-SPEC-FILL-C2 continuity exception).
rot_live = [c for c in back_anim['channels'] if 'rotation' in c['path']]
same = diff = 0
for c in rot_live:
    cands = merged_by.get(key(c), [])
    lk = [k for k in (c.get('keys') or []) if k['co'][0] < 1319]
    # exact, except the last pre-1319 key's right handle, which aims at the
    # next key (live scope-end vs full-scope next key; co/ipo unchanged)
    def ok(m):
        mk = [k for k in (m.get('keys') or []) if k['co'][0] < 1319]
        return (len(mk) == len(lk) and lk[:-1] == mk[:-1]
                and lk[-1]['co'] == mk[-1]['co']
                and lk[-1]['hl'] == mk[-1]['hl']
                and lk[-1]['ipo'] == mk[-1]['ipo'])
    if any(ok(m) for m in cands):
        same += 1
    else:
        diff += 1
print('font_rot_live_channels=%d keys_lt_1319_preserved=%d differing=%d'
      % (len(rot_live), same, diff))
check('FONT-ROT keys preserved', diff == 0)
check('FONT-ROT channels present in merged',
      all(key(c) in merged_by for c in rot_live))

# intended-differences union
intended = load(os.path.join(SPEC, 'intended-differences.json'))
back_intended = load(os.path.join(BACK, 'intended-differences.json'))
entries = intended['entries']
seen = {json.dumps(e, sort_keys=True) for e in entries}
check('all pre-merge live intended entries preserved',
      all(json.dumps(e, sort_keys=True) in seen for e in back_intended['entries']),
      'live_before=%d' % len(back_intended['entries']))
axis = load(os.path.join(PEND, 'u6-axis-dash-fill.json'))['intended_difference']['entries']
check('axis-dash fill entries all present',
      all(json.dumps(e, sort_keys=True) in seen for e in axis),
      'axis_entries=%d' % len(axis))
rot = [e for e in entries if e.get('channel') == 'rotation']
facing = load(os.path.join(SPEC, 'u6-facing.json'))
print('intended_entries=%d rotation_entries=%d facing_labels=%d'
      % (len(entries), len(rot), len(facing['facing'])))
check('rotation entries == facing list',
      sorted(e['object'] for e in rot) == sorted(facing['facing']))
engraved_old = ['Follow cutter', 'Follow houseboat', 'Use 0', 'Use 1',
                 'Use 2', 'Use 3', 'Voyage']
check('engraved-keyed labels not rotation-declared',
      not any(e['object'] in engraved_old for e in rot))
kinds = {}
for e in entries:
    kinds[e.get('kind')] = kinds.get(e.get('kind'), 0) + 1
print('intended_kinds=%s' % kinds)
check('intended kinds in compare vocabulary',
      set(kinds) <= {'intended', 'gen_only', 'must_not_draw_gen',
                     'removed_v6', 'removed_v6/must_not_draw_gen'})

# facing_plan consumer accepts merged declaration
import asset_place
layout = load(os.path.join(SPEC, 'layout.json'))
plan = asset_place.facing_plan(facing, layout['objects'], anim)
print('facing_plan=%s' % plan)
check('facing_plan accepts', sorted(plan) == sorted(facing['facing']))

# arrows.json is U6-ARROWS': report, never edit
arrows_p = os.path.join(SPEC, 'arrows.json')
if os.path.exists(arrows_p):
    arrows = load(arrows_p)
    print('arrows_tip_items=%d arrows_axis_dashes=%d'
          % (len(arrows['tip_arrows']['items']), len(arrows['axis_dashes']['items'])))
else:
    print('arrows.json absent (U6-ARROWS still running)')

layout_objs = layout['objects']
print('layout_objects=%d' % len(layout_objs))
pend = load(os.path.join(PEND, 'u6-arrows-pending.json'))
print('pending_tip=%d pending_later=%d pending_axis_objects=%d '
      'pending_arcs=%d pending_light_sweep=%d old_overlay_rotation=11 '
      'engraved_old=%d'
      % (len(pend['tip_arrows']['items']), len(pend['later_arrows']['items']),
         len(pend['axis_dashes']['objects']), len(pend['arcs']['objects']),
         len(pend['light_sweep']['objects']), len(engraved_old)))
print('CHECK-MERGE', 'FAIL ' + str(fails) if fails else 'PASS')
sys.exit(1 if fails else 0)
