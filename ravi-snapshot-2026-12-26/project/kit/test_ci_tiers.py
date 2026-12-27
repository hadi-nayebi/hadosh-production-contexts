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

# T13 non-Python film inputs hashed (SYS-CI-FILM-INPUTS, REV-SYS-GATE-FILM-ONLY-2 flag 1):
# draft launcher, chunk tables, unit spec JSON -- enumerated, edited/deleted/added after a
# green run that recorded them refuses; a pre-hashing record admits and names them unvouched.
nonpy = ci.nonpy_film_inputs()
for want in ('draft/render_chunk.sh', 'draft/CHUNKS.json', 'draft/u3/chunks.json'):
    ok(want in nonpy and want in keys, 'T13 %s enumerated and in film keys' % want)
for unit in ('unit1-build', 'unit2-build', 'unit3-build'):
    ok(any(k.startswith(unit + '/spec/') and k.endswith('.json') for k in nonpy),
       'T13 %s spec JSON enumerated (%d files)' % (unit, sum(1 for k in nonpy if k.startswith(unit + '/spec/'))))
ok(all(ci.is_nonpy_film_key(k) for k in nonpy), 'T13 every enumerated input matches the key predicate')
for bad_key in ('draft/u3/c01/chunks.json', 'unit3-build/spec/sub/x.json', 'draft/ux/chunks.json',
                'unit3-build/look.json', 'kit/ci.py', 'draft/render_chunk.sh.bak', None, 42):
    ok(not ci.is_nonpy_film_key(bad_key), 'T13 non-input key %r does not match' % (bad_key,))
fresh = ci.freshness_hashes()
ok(all(fresh.get(k) not in (None, 'MISSING') for k in nonpy),
   'T13 freshness_hashes records a real hash for every non-Python film input (%d)' % len(nonpy))
# planted tree: enumeration finds each category, fixed files present even when missing
with tempfile.TemporaryDirectory() as td:
    for rel in ('draft/render_chunk.sh', 'draft/CHUNKS.json', 'draft/u9/chunks.json',
                'unit9-build/spec/look.json', 'unit9-build/spec/anim.json', 'unit9-build/other.json'):
        p = os.path.join(td, rel); os.makedirs(os.path.dirname(p), exist_ok=True)
        open(p, 'w').write('x')
    planted = ci.nonpy_film_inputs(td)
    ok(set(planted) == {'draft/render_chunk.sh', 'draft/CHUNKS.json', 'draft/u9/chunks.json',
                        'unit9-build/spec/look.json', 'unit9-build/spec/anim.json'},
       'T13 planted tree enumerates exactly the film inputs: %s' % sorted(planted))
    os.remove(os.path.join(td, 'draft/render_chunk.sh'))
    ok('draft/render_chunk.sh' in ci.nonpy_film_inputs(td),
       'T13 deleted fixed input stays a key (hashes MISSING, refuses)')
# gate: each category edited after green refuses; deleted refuses; added refuses;
# pre-hashing record (no non-Python key recorded) admits with the unvouched note.
rec13 = {k: 'h' for k in keys}
for cat in ('draft/render_chunk.sh', 'draft/CHUNKS.json', 'draft/u3/chunks.json',
            sorted(k for k in nonpy if k.startswith('unit3-build/spec/'))[0]):
    now13 = dict(rec13); now13[cat] = 'CHANGED'
    g = ci.gate_decision(mk(allres, rec13), now13, keys, [])
    ok(g[0] is False and cat in g[1], 'T13 %s edited after green refuses by name' % cat)
    now13 = dict(rec13); del now13[cat]
    g = ci.gate_decision(mk(allres, rec13), now13, keys - {cat}, [])
    ok(g[0] is False and cat in g[1], 'T13 %s deleted after green refuses by name' % cat)
now13 = dict(rec13); now13['unit9-build/spec/new.json'] = 'h'
g = ci.gate_decision(mk(allres, rec13), now13, keys | {'unit9-build/spec/new.json'}, [])
ok(g[0] is False and 'unit9-build/spec/new.json' in g[1], 'T13 spec JSON added after green refuses by name')
# marker: a hashing record stripped of every non-Python key still refuses (no revert to
# pre-hashing), and a changed enumerated set refuses via the marker value
rec_m = dict(rec13); rec_m[ci.NONPY_MARKER] = 'set-a'
now_m = dict(rec_m)
ok(ci.gate_decision(mk(allres, rec_m), now_m, keys, [])[0] is True, 'T13 hashing record with marker admits unchanged')
rec_stripped = {k: v for k, v in rec_m.items() if not ci.is_nonpy_film_key(k)}
g = ci.gate_decision(mk(allres, rec_stripped), now_m, keys, [])
ok(g[0] is False, 'T13 hashing record stripped of non-Python keys refuses (marker remains): %s' % g[1][:90])
now_m2 = dict(rec_m); now_m2[ci.NONPY_MARKER] = 'set-b'
g = ci.gate_decision(mk(allres, rec_m), now_m2, keys, [])
ok(g[0] is False and ci.NONPY_MARKER in g[1], 'T13 enumerated input set changed refuses via marker')
ok(ci.freshness_hashes().get(ci.NONPY_MARKER), 'T13 freshness_hashes records the marker')
rec_old = {k: 'h' for k in keys if not ci.is_nonpy_film_key(k)}
now_old = dict(rec_old); now_old.update({k: 'anything' for k in nonpy})
g = ci.gate_decision(mk(allres, rec_old), now_old, keys, [])
ok(g[0] is True and 'unvouched' in g[1], 'T13 pre-hashing record admits, names inputs unvouched: %s' % g[1])

# T14 arrow-logic timeout ~2x the 304 s measured under contention (flag 2)
to = {c[1]: c[4] for c in ci.CHECKS}
ok(to['arrow-logic'] == 600, 'T14 arrow-logic timeout %d s = ~2x measured 304 s (register: 600 s)' % to['arrow-logic'])

# T15 unknown / malformed result rows refuse by name (flag 4)
for extra, lab in (([{'name': 'arrow-logic ', 'verdict': 'PASS'}], "'arrow-logic ' trailing space"),
                   ([{'name': 'no-such-check', 'verdict': 'PASS'}], 'unknown name'),
                   ([{'name': None, 'verdict': 'PASS'}], 'name None'),
                   ([{'name': 42, 'verdict': 'PASS'}], 'name int'),
                   ([{'verdict': 'PASS'}], 'name missing'),
                   (['arrow-logic PASS'], 'row not a dict')):
    g = ci.gate_decision(mk(allres + extra, rec13), rec13, keys, [])
    ok(g[0] is False and 'unknown checks' in g[1], 'T15 result row %s refuses by name: %s' % (lab, g[1][:90]))

# T16 draft-selftest probe lives under draft/, not ops scratch (flag 3)
_sd = open(os.path.join(ci.ROOT, 'draft', 'selftest_draft' + '.py')).read()
ok('probe_rev_draft_preset3' in _sd and 'ops/scratch' not in _sd,
   'T16 selftest_draft runs the probe from draft/, no ops/scratch dependency')
ok(os.path.isfile(os.path.join(ci.ROOT, 'draft', 'probe_rev_draft_preset3' + '.py')),
   'T16 draft/probe_rev_draft_preset3.py exists')

print('ALL PASS' if not FAILS else 'FAILED %d: %s' % (len(FAILS), '; '.join(FAILS)))
sys.exit(1 if FAILS else 0)
