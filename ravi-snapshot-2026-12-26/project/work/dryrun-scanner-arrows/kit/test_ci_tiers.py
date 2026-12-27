"""kit/test_ci_tiers.py: prove the film-only admission gate (SYS-GATE-FILM-ONLY, Dec 25 2026).

Plain Python, seconds, no full CI run. Proves, against kit/ci.py itself:
  T1 every CHECKS entry has an exact tier ('film' or 'report'); no stray TIERS keys
  T2 a report-tier FAIL does not refuse (and is listed)
  T3 a film-tier FAIL refuses; a film check that never ran refuses
  T4 a missing tier, or a misspelled tier value, counts as film and refuses on FAIL
  T5 freshness: a changed film file refuses; a changed report-only file does not
  T6 a report-only run never replaces the recorded film results
  T7 discovery problems (untiered test file) refuse
  T8 kit/CI-TIERS.md lists every check with the same tier
  T9 every kit module vouched by the film gate; only report entry scripts leave (P4)
  T10 arrow-logic FAIL refuses (P5); T11 duplicate result rows refuse (P1); T12 discovery covers draft/
    python3 kit/test_ci_tiers.py      (exit 1 on any FAIL)
"""
import json, os, re, sys, tempfile
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ci

FAILS = []


def ok(cond, label):
    print(('PASS ' if cond else 'FAIL ') + label)
    if not cond:
        FAILS.append(label)


def mk(results, sha=None):
    return {'suites': {'kit': 'FAIL'}, 'kit': {'verdict': 'FAIL', 'kit_sha256': sha or {'kit/x.py': 'a'},
                                               'results': results}}


def res(verdicts):
    return [{'name': n, 'verdict': v} for n, v in verdicts.items()]


CH = [('kit', 'f1', ci.ROOT, ['p', 'a.py'], 1), ('kit', 'f2', ci.ROOT, ['p', 'b.py'], 1),
      ('ops', 'r1', ci.OPS, ['p', 'c.py'], 1)]
TI = {'f1': ci.FILM, 'f2': ci.FILM, 'r1': ci.REPORT}
SHA = {'kit/x.py': 'a'}
KEYS = {'kit/x.py'}

# T1
names = [c[1] for c in ci.CHECKS]
ok(len(names) == len(set(names)), 'T1 check names unique')
ok(all(ci.TIERS.get(n) in (ci.FILM, ci.REPORT) for n in names), 'T1 every CHECKS entry tiered exactly')
ok(set(ci.TIERS) == set(names), 'T1 no TIERS key without a CHECKS entry')

# T2
g = ci.gate_decision(mk(res({'f1': 'PASS', 'f2': 'PASS', 'r1': 'FAIL'})), SHA, KEYS, [], CH, TI)
ok(g[0] is True and g[2] == ['r1'], 'T2 report FAIL does not refuse, is listed')

# T3
g = ci.gate_decision(mk(res({'f1': 'PASS', 'f2': 'FAIL', 'r1': 'PASS'})), SHA, KEYS, [], CH, TI)
ok(g[0] is False and 'f2' in g[1], 'T3 film FAIL refuses by name')
g = ci.gate_decision(mk(res({'f1': 'PASS', 'r1': 'PASS'})), SHA, KEYS, [], CH, TI)
ok(g[0] is False and 'f2 NOT RUN' in g[1], 'T3 film check not run refuses')
for bad in (None, 'pass', 'TIMEOUT', ''):
    g = ci.gate_decision(mk(res({'f1': 'PASS', 'f2': bad, 'r1': 'PASS'})), SHA, KEYS, [], CH, TI)
    ok(g[0] is False, 'T3 film verdict %r refuses' % (bad,))
g = ci.gate_decision({'suites': {}, 'kit': {'kit_sha256': SHA}}, SHA, KEYS, [], CH, TI)
ok(g[0] is False, 'T3 no per-check results refuses')

# T4
for tiers, lab in (({'f1': ci.FILM, 'r1': ci.REPORT}, 'missing'), ({'f1': ci.FILM, 'f2': 'Report', 'r1': ci.REPORT}, "'Report'"),
                   ({'f1': ci.FILM, 'f2': 'report ', 'r1': ci.REPORT}, "'report '"), ({'f1': ci.FILM, 'f2': None, 'r1': ci.REPORT}, 'None')):
    g = ci.gate_decision(mk(res({'f1': 'PASS', 'f2': 'FAIL', 'r1': 'PASS'})), SHA, KEYS, [], CH, tiers)
    ok(g[0] is False and ci.tier_of('f2', tiers) == ci.FILM, 'T4 tier %s = film, FAIL refuses' % lab)
ok(ci.tier_of('no-such-check') == ci.FILM, 'T4 unknown check name is film on live TIERS')

# T5 (live CHECKS closures). Paths are built, not literal: a .py literal here would put the file in
# this film check's own closure.
STAGING, DRIFT, LANES = 'kit/test_staging_imports' + '.py', 'ops/test_drift' + '.py', 'ops/roles/test_lanes' + '.py'
keys = ci.film_keys()
ok('kit/ci.py' in keys and 'kit/build_unit.py' in keys, 'T5 kit/*.py vouched by film gate')
ok(DRIFT not in keys and LANES not in keys, 'T5 report-only ops scripts not in film keys')
ok(STAGING not in keys, 'T5 report-only kit script (staging-imports) not in film keys')
# T9 (SYS-GATE-FILM-ONLY-2, REV P4): every kit module is vouched; only report entry scripts leave
KMODS = sorted(ci.kit_hashes())
ROS = ci.report_only_scripts()
ok(all(k in keys for k in KMODS if k not in ROS), 'T9 every kit/*.py module in film keys (%d)' % len(KMODS))
ok(all(k.startswith('kit/test_') or k.startswith('kit/selftest') or k.startswith('kit/check_') or not k.startswith('kit/')
       for k in ROS), 'T9 report-only set holds only test/check entry scripts, no kit module: %s' % sorted(k for k in ROS if k.startswith('kit/')))
for mod in ('arrow_seat', 'leader_rig', 'world_sizing', 'arrow_pair', 'catalogue_allow'):
    ok('kit/' + mod + '.py' in keys, 'T9 kit/%s in film keys' % mod)
recA = {k: 'h' for k in keys}
nowA = dict(recA); nowA['kit/arrow_seat' + '.py'] = 'CHANGED'
ok(ci.gate_decision(mk(res({c[1]: 'PASS' for c in ci.CHECKS}), recA), nowA, keys, [])[0] is False,
   'T9 P4: kit/arrow_seat edited after a green run refuses')
# a report check that imports a kit module must not pull it out: synthetic report-only importer
CH9 = [('kit', 'rep', ci.ROOT, ['p', 'kit/test_staging_imports' + '.py'], 1), ('kit', 'fil', ci.ROOT, ['p', 'kit/test_ci_tiers' + '.py'], 1)]
k9 = ci.film_keys(CH9, {'rep': ci.REPORT, 'fil': ci.FILM})
ok('kit/arrow_seat' + '.py' in k9 and STAGING not in k9, 'T9 report importer never removes a kit module; its own script leaves')
k9b = ci.film_keys(CH9, {'rep': ci.FILM, 'fil': ci.FILM})
ok(STAGING in k9b, 'T9 same script tiered film is vouched')
# T10 P5: an arrow-logic FAIL refuses; arrow-logic and draft-selftest are film
ok(ci.tier_of('arrow-logic') == ci.FILM and ci.tier_of('draft-selftest') == ci.FILM, 'T10 arrow-logic and draft-selftest are film')
ok(ci.tier_of('staging-imports') == ci.REPORT, 'T10 staging-imports is report')
al = res({c[1]: ('FAIL' if c[1] == 'arrow-logic' else 'PASS') for c in ci.CHECKS})
g = ci.gate_decision(mk(al, recA), recA, keys, [])
ok(g[0] is False and 'arrow-logic' in g[1], 'T10 P5: arrow-logic FAIL refuses by name')
for nm in ('arrow-staging',):
    ok(nm not in names, 'T10 retired mixed check %s gone from CHECKS' % nm)
# T11 P1: duplicate rows refuse, in either order and for report names too
for seq in (('FAIL', 'PASS'), ('PASS', 'FAIL'), ('PASS', 'PASS')):
    rows = [r for r in res({c[1]: 'PASS' for c in ci.CHECKS}) if r['name'] != 'build-checks']
    rows += [{'name': 'build-checks', 'verdict': seq[0]}, {'name': 'build-checks', 'verdict': seq[1]}]
    g = ci.gate_decision(mk(rows, recA), recA, keys, [])
    ok(g[0] is False and 'duplicate' in g[1], 'T11 P1 duplicate build-checks rows %s/%s refuse' % seq)
rows = res({c[1]: 'PASS' for c in ci.CHECKS}) + [{'name': 'drift', 'verdict': 'PASS'}]
ok(ci.gate_decision(mk(rows, recA), recA, keys, [])[0] is False, 'T11 duplicate report-check row refuses (corrupt record)')
# T12 discovery covers draft/: an untiered draft test is found
import shutil as _sh
_probe = os.path.join(ci.ROOT, 'draft', 'test_zz_ci_tiers_probe' + '.py')
open(_probe, 'w').write('pass\n')
try:
    ok(any('test_zz_ci_tiers_probe' in p for p in ci.discovery_problems()), 'T12 untiered draft/ test file found by discovery')
finally:
    os.remove(_probe)
ok(not ci.discovery_problems(), 'T12 live discovery clean: %s' % ci.discovery_problems()[:3])
ok('unit1-build/selftest_compare_gen.py' in keys, 'T5 film check script in film keys')
rec = {k: 'h' for k in keys}
rec[DRIFT] = 'h'
allres = res({c[1]: 'PASS' for c in ci.CHECKS})
now = dict(rec); now[DRIFT] = 'CHANGED'
ok(ci.gate_decision(mk(allres, rec), now, keys, [])[0] is True, 'T5 changed report-only file does not refuse')
now = dict(rec); now['kit/build_unit.py'] = 'CHANGED'
ok(ci.gate_decision(mk(allres, rec), now, keys, [])[0] is False, 'T5 changed film file refuses')
now = dict(rec); del now['kit/build_unit.py']
ok(ci.gate_decision(mk(allres, rec), now, keys, [])[0] is False, 'T5 vanished film file refuses')
r2 = mk(allres, rec); r2['kit_changed_during_run'] = ['kit/build_unit.py']
ok(ci.gate_decision(r2, rec, keys, [])[0] is False, 'T5 film file changed during run refuses')
r2['kit_changed_during_run'] = [DRIFT]
ok(ci.gate_decision(r2, rec, keys, [])[0] is True, 'T5 report file changed during run does not refuse')

# T6
with tempfile.TemporaryDirectory() as d:
    p = os.path.join(d, 'last.json')
    film_rep = dict(suites={'kit': 'PASS'}, verdict='PASS', finished=1, kit_newest_mtime_at_start=0, kit_sha256=rec,
                    results=res({c[1]: 'PASS' for c in ci.CHECKS if ci.tier_of(c[1]) == ci.FILM}))
    ci.write_last(film_rep, p)
    rep_only = dict(suites={'kit': 'FAIL', 'ops': 'FAIL'}, verdict='FAIL', finished=2, kit_newest_mtime_at_start=0,
                    kit_sha256=rec, results=res({c[1]: 'FAIL' for c in ci.CHECKS if ci.tier_of(c[1]) == ci.REPORT}))
    ci.write_last(rep_only, p)
    k = json.load(open(p))['kit']
    ok(k.get('finished') == 1 and all(r['verdict'] == 'PASS' for r in k['results']), 'T6 report-only run keeps film record')
    ci.write_last(dict(film_rep, finished=3, results=res({'build-checks': 'FAIL'})), p)
    ok(json.load(open(p))['kit']['finished'] == 3, 'T6 a run with film checks replaces the record')

# T7
g = ci.gate_decision(mk(allres, rec), rec, keys, ['kit/test_new.py not in CHECKS or EXCLUDED'])
ok(g[0] is False, 'T7 discovery problem refuses')

# T8
md = open(os.path.join(ci.KIT, 'CI-TIERS.md')).read()
rows = dict(re.findall(r'^\|\s*`([^`]+)`\s*\|\s*(film|report)\s*\|', md, re.M))
ok(rows == {n: ci.TIERS[n] for n in names}, 'T8 CI-TIERS.md table equals TIERS (%d rows)' % len(rows))

print('ALL PASS' if not FAILS else 'FAILED %d: %s' % (len(FAILS), '; '.join(FAILS)))
sys.exit(1 if FAILS else 0)
