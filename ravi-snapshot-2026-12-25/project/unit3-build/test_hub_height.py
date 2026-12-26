"""U3-HUB-HEIGHT-2 proof (plain Python, no Blender): the strict one-hub check passes on the derived values and the
known-bad states fail; malformed inputs refused by name; code mutants of the check are killed.
Run: python3 unit3-build/test_hub_height.py  (exit 0 = all pass)."""
import copy
import json
import math
import os
import shutil
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import hub_height as H  # noqa: E402
import arrow_seat as S  # noqa: E402
import arrow_pair as P  # noqa: E402
import motion_audit as MA  # noqa: E402

N = [0, 0]


def ok(cond, msg):
    N[0 if cond else 1] += 1
    print(('PASS ' if cond else 'FAIL ') + msg)


M = H.measure()
FILL, ENTRIES = H.build_fill(M)
hub = FILL['hub']['point']; hz = FILL['hub']['hub_z']; floor = FILL['hub']['floor_z']
saved = json.load(open(os.path.join(HERE, 'spec-hub-fill.json')))

# ---- values re-derived independently of build_fill
ok(abs(M['tray_world_z'] - 0.001) < 1e-6 and abs(M['floor_local'] - 0.082) < 1e-6 and abs(floor - 0.083) < 1e-6,
   'floor = tray world z 0.001 + inner cap local 0.082 = %.6f (not 0.086)' % floor)
std = S.standard_head(0.018)
ok(abs(hz - (floor + std[1] / 2)) < 1e-9 and abs(hz - 0.1442) < 1e-6, 'hub z %.6f = floor + head_dims(0.018) base/2 %.4f' % (hz, std[1] / 2))
ok(all(a['settled_length'] > std[0] / S._A.HEAD_MAX_FRACTION for a in M['arrows'].values()),
   'every settled length > %.3f: the 35%% cap never binds (min %.3f)' % (std[0] / S._A.HEAD_MAX_FRACTION, min(a['settled_length'] for a in M['arrows'].values())))
ok(all(abs(a['shaft_d'] - 0.018) < 1e-6 for a in M['arrows'].values()), 'all 12 boat shafts d 0.018')
ok(all(a['tail_xy_spread'] < 1e-6 and math.dist(a['tail_xy'], hub[:2]) < 1e-6 for a in M['arrows'].values()),
   'all 12 boat tails at hub XY %r on every drawn frame (spread < 1e-6)' % (hub[:2],))
ok(max(a['footprint_local_absmax'][0] for a in M['arrows'].values()) < M['floor_cap_half'][0] and
   max(a['footprint_local_absmax'][1] for a in M['arrows'].values()) < M['floor_cap_half'][1],
   'every boat head footprint lies over the flat floor cap')
saved_cmp = dict(saved); saved_cmp.pop('dump_sha_dump_v6_json', None)
ok(json.loads(json.dumps(FILL)) == saved_cmp, 'spec-hub-fill.json == fresh derivation (file not hand-edited)')
ok(not any('TODO_DUMP' in json.dumps(v) for v in saved['rows'].values()), 'fill has no TODO_DUMP')

tails = {b: hub for b in FILL['hub']['arrows_at_hub']}
ok(H.check_one_hub(saved['rows']['sets.json.grid.instance.origin']['value'], tails) == [], 'one-hub: grid instance origin == every hub tail (G9 1e-4)')
ENTRIES = [dict(e, overlap=None) for e in ENTRIES]
entries = []
for e in ENTRIES:
    e = dict(e); e['clearance'] = H.clearance_for(e, hz, floor); entries.append(e)
ok(H.check_seats(entries, hz, floor) == [], 'seats: builder plan_arrow puts all 14 axes (12 boats + 2 history) at hub z, no head below floor')
ok(len(entries) == 14 and FILL['hub']['arrows_in_plane'] == FILL['hub']['arrows_at_hub'] + ['B023 EARLIER', 'B023 RECENT'],
   'plane membership: 14 arrows in the grid plane, history axis included')
hist_rows = saved['rows']['arrows.json.history_axis[*]']
for lab, fr in (('B023 EARLIER', [451, 555]), ('B023 RECENT', [573, 641])):
    r = hist_rows[lab]
    ok(r['axis_z'] == hz and r['rod_z'] == hz and r['start_world'][2] == hz and r['frames'] == fr
       and abs(r['start_off_hub_xy'] - 0.083) < 1e-6 and r['shaft_d'] == 0.018 and r['clearance'] == 0.0
       and 'intended_difference_vs_v6' in r and '0.028' in r['intended_difference_vs_v6'],
       '%s rides hub z %.4f on drawn frames %r, start 0.083 off hub kept, shaft_d 0.018 declared (v6 0.028 intended diff)' % (lab, hz, fr))
    ok(r['parent'].endswith('Place the boats \u2022 origin') and abs(r['start_world'][0] - hub[0]) < 1e-6,
       '%s: same origin as the boats, on the grid Y line (x = hub x)' % lab)
ok(abs(H.hub_height(floor, entries) - hz) < 1e-12, 'hub = floor + max rest r over all 14 plane arrows')

# ---- static shrink declared (U3-SPEC-FILL decides factors; measured v6 ratios used here as the probe)
shr = {'canoe': 0.8264, 'kayak': 0.8264, 'houseboat': 0.627, 'speedboat': 0.627}
ent2 = []
for e in ENTRIES:
    e = dict(e); b = e['id'].split('| ')[-1]
    if b in shr:
        e['overlap'] = {'factor': shr[b], 'mode': 'shrink', 'source': 'world_overlap', 'timing': 'static'}
    e['clearance'] = H.clearance_for(e, hz, floor); ent2.append(e)
ok(abs(H.hub_height(floor, ent2) - hz) < 1e-12, 'declaring static shrinks does not move the hub (max r unchanged)')
ok(H.check_seats(ent2, hz, floor) == [], 'seats with static shrinks: clearance %s keeps every axis on the hub' %
   {e['id'].split('| ')[-1]: round(e['clearance'], 4) for e in ent2 if e['clearance']})


def world_rec(e):
    hl, hb = S.expected_head(e['shaft_d'], e['length'], e.get('overlap'), e['id'])
    return dict(name=e['id'], sizing='world', life=(1, 2), fcurves=[], dims={1: [hb, hb, hl], 2: [hb, hb, hl]},
                shaft_d=e['shaft_d'], length=e['length'], overlap=e.get('overlap'))


def seat_rec(e, axis_z=None):
    p = S.plan_arrow(e)
    return dict(id=e['id'], shaft_d=e['shaft_d'], length=e['length'], overlap=e.get('overlap'), head_len=p['head_len'],
                head_base_d=p['head_base_d'], axis_z=p['axis_z'] if axis_z is None else axis_z,
                surface_z=e['surface_z'], clearance=e.get('clearance', 0.0))


def gate(ents, axis=None):
    try:
        return P.check_unit_arrows(ents, [seat_rec(e, axis) for e in ents], [world_rec(e) for e in ents])
    except Exception as ex:  # a crash is not a pass
        return ['crash %r' % ex]


g_ok = gate(ent2)
ok(g_ok == [], 'gate entry arrow_pair.check_unit_arrows passes on hub-seated arrows: %s' % g_ok[:2])

# ---- known-bads
v6_grid = [hub[0], hub[1], 0.086]
r = H.check_one_hub(v6_grid, {b: [hub[0], hub[1], 0.124] for b in tails})
ok(r and '0.0380' in r[0], 'KB1 v6 state (grid 0.086, tails 0.124) fails one-hub: %s' % r[:1])
r = H.check_one_hub(v6_grid, tails)
ok(r and '0.0582' in r[0], 'KB2 grid left on the tray (0.0582 u below the lifted hub) fails: %s' % r[:1])
r = H.check_one_hub([hub[0], hub[1], hz + 0.06], tails)
ok(len(r) == 12, 'KB3 grid 0.06 u above the hub fails for all 12 tails: %s' % r[:1])
per = {e['id'].split('| ')[-1]: [hub[0], hub[1], floor + S.expected_head(e['shaft_d'], e['length'], e.get('overlap'), e['id'])[1] / 2] for e in ent2}
r = H.check_one_hub([hub[0], hub[1], hz], per)
ok(len(r) == 4, 'KB4 per-arrow heights (own seat each, shrunk heads lower) fail one-hub for the 4 shrunk arrows: %d' % len(r))
r = H.check_one_hub([hub[0], hub[1], 0.148], {'boats': [hub[0], hub[1], 0.148], 'rods': [hub[0], hub[1], 0.134]})
ok(len(r) == 1 and 'rods' in r[0], 'KB5 trace per-arrow seats 0.134/0.148 at one XY fail: %s' % r[:1])
ent_per = [dict(e, clearance=0.0) for e in ent2]
r = H.check_seats(ent_per, hz, floor)
ok(len(r) == 4 and all('two heights' in x for x in r), 'KB6 per-arrow seats via the planner (clearance 0) refused: %d' % len(r))
r = H.check_one_hub(v6_grid, {b: [hub[0], hub[1], 0.124] for b in tails}, tol=0.07)
ok(r and 'refused' in r[0], 'KB7 loosened tolerance 0.07 refused by name: %s' % r[:1])
r = H.check_one_hub(v6_grid, {b: [hub[0], hub[1], 0.124] for b in tails}, tol=1e-4)
ok(bool(r), 'KB7b explicit tol equal to G9 still fails v6')
keep = MA.FLIM['hub_u']; MA.FLIM['hub_u'] = 0.07
try:
    H.check_one_hub(v6_grid, tails); ok(False, 'KB8 loosened motion_audit.FLIM refused')
except ValueError as ex:
    ok('never loosen' in str(ex), 'KB8 loosened motion_audit.FLIM hub_u refused: %s' % str(ex)[:80])
finally:
    MA.FLIM['hub_u'] = keep
try:
    H.clearance_for(dict(ENTRIES[0]), 0.124, floor); ok(False, 'KB9 hub below floor + max r refused')
except ValueError as ex:
    ok('sink' in str(ex), 'KB9 common hub at v6 tail z 0.124 (< floor + 0.0612) refused: %s' % str(ex)[:90])
r = H.check_seats([dict(ENTRIES[0], clearance=-0.02)], hz, floor)
ok(r and 'sinks' in r[0], 'KB10 negative clearance (head sinking) refused by the planner: %s' % r[:1])
r = gate([dict(ENTRIES[0], clearance=0.0)], axis=0.124)
ok(any('dips' in x for x in r), 'KB11 a head at v6 axis z 0.124 dips below the tray floor in the gate: %s' % [x for x in r if 'dips' in x][:1])
e = dict(ENTRIES[0], clearance=0.0)
rec = seat_rec(e); rec['head_base_d'] = 0.124; rec['head_len'] = 0.154      # v6 head kept at the new hub
r = P.check_unit_arrows([e], [rec], [world_rec(e)])
ok(any('dips' in x for x in r), 'KB12 v6 head (r 0.062) at hub 0.1442 dips 0.0008 u: builder must build the standard head: %s' % [x for x in r if 'dips' in x][:1])
bad_shr = [dict(x) for x in ent2]
for x in bad_shr:
    if x['id'].endswith('houseboat'):
        x['clearance'] = 0.0
r = gate(bad_shr)
ok(any('houseboat' in x and ('float' in x or 'axis' in x) for x in r) or any('houseboat' in x for x in H.check_seats(bad_shr, hz, floor)),
   'KB13 shrunk houseboat without its clearance is caught (seat float / off hub)')

hist_e = [e for e in entries if e['id'].startswith('B023')]
r = H.check_seats([dict(e, clearance=0.1782 - floor - 0.0612) for e in hist_e], hz, floor)
ok(len(r) == 2 and all('two heights' in x for x in r),
   'KB14 history axis at its own seat 0.1782 (round-1 fill) fails: axis off the grid plane: %s' % r[:1])
try:
    H.clearance_for(dict(hist_e[0], shaft_d=0.028), hz, floor); ok(False, 'KB15 history thickness 0.028 at hub 0.1442 refused')
except ValueError as ex:
    ok('sink' in str(ex), 'KB15 history shaft_d 0.028 with hub 0.1442 refused (head r 0.0952 sinks below floor): %s' % str(ex)[:90])
r = H.check_seats([dict(hist_e[0], shaft_d=0.028, clearance=0.0)], hz, floor)
ok(r and 'two heights' in r[0], 'KB15b planner puts 0.028 history axis at 0.1782 != hub: %s' % r[:1])
floated = dict(hist_e[0], clearance=0.1782 - floor - 0.0612)
ok(gate([floated]) == [] and H.check_seats([floated], hz, floor) != [],
   'KB16 seat gate alone cannot catch a floated history axis (clearance makes it self-consistent); '
   'the hub-equality check (check_seats) is what catches it -- U3-GATE-SPEC must wire it for history too')

# ---- malformed input refused by name
cases = [((float('nan'), 0, 0), tails, 'origin NaN'), ([1, 2], tails, 'origin 2D'), ([0, 0, 0], {}, 'empty tails'),
         ([0, 0, 0], {'a': [0, 0]}, 'tail 2D'), ([0, 0, 0], {'a': 'x'}, 'tail str'), (None, tails, 'origin None'),
         ([0, 0, 0], {'a': [0, 0, float('inf')]}, 'tail inf'), ([0, 0, 0], [[0, 0, 0]], 'tails list')]
for o, t, nm in cases:
    try:
        r = H.check_one_hub(o, t)
    except Exception as ex:
        r = ['crash %r' % ex]
    ok(bool(r) and 'one-hub' in r[0], 'malformed %s refused by name: %s' % (nm, r[:1]))
ok(H.check_seats([], hz, floor) == ['seats: no hub arrows (empty evidence)'], 'malformed: empty seat list refused')
r = H.check_seats([dict(ENTRIES[0], shaft_d='0.018')], hz, floor)
ok(r and 'shaft_d' in r[0], 'malformed: string shaft_d refused by name: %s' % r[:1])

# wrong dump refused (copy with altered source sha)
tmp = tempfile.mkdtemp(prefix='hubh-')
try:
    for f in os.listdir(H.DUMP):
        if f != 'v6.json':
            os.symlink(os.path.join(H.DUMP, f), os.path.join(tmp, f))
    v = json.load(open(os.path.join(H.DUMP, 'v6.json'))); v['sha256_before'] = '0' * 64
    json.dump(v, open(os.path.join(tmp, 'v6.json'), 'w'))
    try:
        H.measure(tmp); ok(False, 'dump of another blend refused')
    except ValueError as ex:
        ok('accepted v6' in str(ex), 'dump of another blend refused by name')
finally:
    shutil.rmtree(tmp)

# ---- mutants of check_one_hub must each fail at least one known-bad
src = open(os.path.join(HERE, 'hub_height.py')).read()
muts = {
    'xy-only distance': [('d = math.dist(o, p)', 'd = math.dist(o[:2], p[:2])')],
    'tol ignored': [("if tol is not None and tol != hu:", "if False:")],
    'guard removed + tol used': [("if tol is not None and tol != hu:", "if False:"), ('if d > hu:', 'if d > (tol or hu):')],
    'empty tails pass': [("return ['one-hub: no assigned tails (empty evidence)']", "return []")],
    'max r -> min r': [('return floor_z + max(rs)', 'return floor_z + min(rs)')],
}
for nm, reps in muts.items():
    ms = src
    for a, b in reps:
        assert a in ms, nm
        ms = ms.replace(a, b, 1)
    g = {'__name__': 'mut', '__file__': os.path.join(HERE, 'hub_height.py')}
    exec(compile(ms, 'mut', 'exec'), g)
    killed = False
    try:
        killed |= g['check_one_hub']([hub[0], hub[1], hz], per) == []
        rr = g['check_one_hub'](v6_grid, {b: [hub[0], hub[1], 0.124] for b in tails}, tol=0.07)
        killed |= not any('refused' in x for x in rr)
        killed |= g['check_one_hub']([0, 0, 0], {}) == []
        killed |= abs(g['hub_height'](floor, ent2) - hz) > 1e-9
    except Exception:
        killed = True
    ok(killed, 'mutant killed: %s' % nm)

print('TOTAL pass %d fail %d' % tuple(N))
sys.exit(1 if N[1] else 0)
