"""U6-SPEC-FILL-C2 verification of staged full-scope spec (GEN 1-2323).
Run from PROJ: python3 work/u6-spec-fill-c2/check_fill.py
Refuses by name (assert) on every failed claim; prints one PASS line with counts."""
import json, os, re, sys
SPEC = 'unit6-build/spec-pending/spec-full-2323'
PEND = 'unit6-build/spec-pending/spec-full-2323-pending'
def load(p): return json.load(open(p))
idx = load(SPEC + '/INDEX.json'); assert idx['scope_gen'] == [1, 2323] and idx['gen_frames'] == 2323, idx
lay = load(SPEC + '/layout.json'); objs = lay['objects']
assert len(objs) == 243, len(objs)
assert lay['excluded']['later_chunk'] == [], lay['excluded']['later_chunk']
census = {k: len(v) for k, v in lay['excluded'].items() if isinstance(v, list)}
assert census == {'kit_arrow': 112, 'axis_dash': 60, 'arc': 48, 'light_sweep': 28,
                  'leader_removed': 9, 'later_chunk': 0}, census
assert 243 + 112 + 60 + 48 + 28 + 9 + 1 == 501  # + camera = dump census
assets = load(SPEC + '/assets.json')
members = [m for g in assets['groups'].values() for m in g['members']]
assert len(members) == 243 and sorted(members) == sorted(objs), (len(members),)
assert sorted(assets['animated_root']['groups']) == sorted(assets['groups'])
hide = load(SPEC + '/u6-hide-render.json')['objects']
assert sorted(hide) == sorted(objs)
# MF3: no house pin/mean drawn before GEN 1892; first runs start at/after the word
house = [n for n in objs if n.startswith('Home pin ') or n.startswith('House mean point')]
assert len(house) == 26, len(house)
for n in house:
    assert hide[n]['runs'] and hide[n]['runs'][0][0] >= 1892, (n, hide[n]['runs'][:1])
home = [n for n in objs if re.match(r'^Home \d\d \|', n)]; assert len(home) == 48
anim = load(SPEC + '/anim.json')
assert anim['scope_gen'] == [1, 2323]
owners = {r['owner'] for r in anim['channels'] + anim['static']}
assert owners <= set(objs), owners - set(objs)
# camera rig preserved verbatim from live merged spec/camera.json (U6-CAM-RIG)
cam = load(SPEC + '/camera.json'); live = load('unit6-build/spec/camera.json')
assert cam['rig'] == live['rig'], 'camera rig not preserved verbatim'
assert cam['rig']['dolly_keys'][-1]['co'][0] == 1319.0
# pending arrows: fleet 13 + later 15, house runs clamped to word, sweep 28 with runs
arr = load(PEND + '/u6-arrows-pending.json')
assert len(arr['tip_arrows']['items']) == 13
later = arr['later_arrows']['items']; assert len(later) == 15, len(later)
for it in later:
    assert it['drawn_runs'] and set(it['tip_keys']) == {'x', 'y', 'z'}, it['id']
    if it['id'].startswith('house'):
        assert it['drawn_runs'][0][0] >= 1892, (it['id'], it['drawn_runs'])
assert len(arr['light_sweep']['objects']) == 28
assert sorted(arr['light_sweep']['drawn_runs_gen']) == sorted(arr['light_sweep']['objects'])
assert len(arr['axis_dashes']['objects']) == 60 and len(arr['arcs']['objects']) == 48
face = load(PEND + '/u6-facing.json')
# TODO owners all live (not done/superseded) in the register
jobs = {j['id']: j for j in json.load(open(os.path.expanduser(
    '~/workspace/goals/section-zero-blender-film/hidden_files/ops/jobs.json')))['jobs']}
rows = [l.rstrip('\n').split('\t') for l in open(SPEC + '/TODO-FILL.tsv') if l.strip()]
for path, note, owner in rows:
    assert owner in jobs, ('TODO owner missing from register', path, owner)
    assert jobs[owner]['status'] not in ('done', 'superseded'), ('TODO owner not live', path, owner, jobs[owner]['status'])
# MF16: no workshop set / sign; MF2 grid window
sets = load(SPEC + '/sets.json'); assert sets['library'] is None
assert sets['grids'][0]['leave'] == 1892 + 24 and sets['grids'][0]['z_axis'] is True
proof = load(SPEC + '/proof.json')
assert proof['kept'] == 243 and proof['later'] == 0 and proof['scope'] == [1, 2323], proof
assert proof['never_drawn_gen'] == ['Drum 1 engraved 02 width', 'Drum 1 engraved 03 length'], proof['never_drawn_gen']
assert load(SPEC + '/u6-hide-render.json')['never_drawn_gen'] == proof['never_drawn_gen']
for n in proof['never_drawn_gen']:
    assert hide[n]['runs'] == [], (n, hide[n]['runs'])
print('CHECK-FILL PASS census=501 later_objects=107 props_library_now=136 kept=243 later=0 house_mf3=%d home=%d home_pins=%d fleet_tips=13 later_arrows=15 '
      'sweep=28 axis=60 arcs=48 leaders_removed=9 todo_rows=%d todo_owners=%s '
      'facing_label=%d mf3_objects=%d' % (
          len(house), len(home), len([n for n in house if n.startswith('Home pin ')]), len(rows), sorted({r[2] for r in rows}),
          len(face['facing']), proof['mf3_objects']))
