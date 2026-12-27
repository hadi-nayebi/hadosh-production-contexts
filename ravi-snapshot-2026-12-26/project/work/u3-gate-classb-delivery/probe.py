#!/usr/bin/env python3
"""Hostile shapes for classification_record_problems + known-bad catalogue."""
import copy, os, sys
PROJ = os.path.expanduser("~/workspace/projects/section-zero-blender")
sys.path.insert(0, os.path.join(PROJ, "draft"))
sys.path.insert(0, os.path.expanduser(
    "~/workspace/goals/section-zero-blender-film/hidden_files/ops"))
import film_gate as F

BIND = ('b' * 64, 'd' * 64)
BASE = {'unit': 'u3', 'chunk': 'c04', 'check': 'unit-gate', 'blend_sha256': BIND[0],
        'manifest_sha256': BIND[1], 'gate_script': 'unit3-build/gate_u3_gen.py',
        'gate_script_sha256': 'e' * 64, 'classified_by': 'U3-CARD-CLEARANCE-C4',
        'reviewed_by': 'REV-U3-CARD-CLEARANCE-C4', 'judgment': 'pending-hadi',
        'pairs': [{'card': 'Rim | a', 'point': 'Head | b', 'class': 'B', 'reason': 'fly-over'}]}
fails = []
def check(name, rec, want_bad=True):
    probs = F.classification_record_problems(rec, 'u3', 'c04', BIND)
    ok = bool(probs) == want_bad
    print(('PASS' if ok else 'FAIL'), name, probs[:1])
    if not ok:
        fails.append(name)

check('honest record passes', copy.deepcopy(BASE), want_bad=False)
def mut(name, fn):
    r = copy.deepcopy(BASE); fn(r); check(name, r)
mut('wrong chunk', lambda r: r.update(chunk='c03'))
mut('wrong unit', lambda r: r.update(unit='u2'))
mut('check not unit-gate', lambda r: r.update(check='screen-floors'))
mut('stale blend binding', lambda r: r.update(blend_sha256='a' * 64))
mut('stale manifest binding', lambda r: r.update(manifest_sha256='a' * 64))
mut('judgment already judged', lambda r: r.update(judgment='accepted'))
mut('classified_by with spaces', lambda r: r.update(classified_by='some one'))
mut('reviewed_by empty', lambda r: r.update(reviewed_by=''))
mut('gate_script absolute', lambda r: r.update(gate_script='/etc/passwd'))
mut('gate_script traversal', lambda r: r.update(gate_script='../x.py'))
mut('gate_script_sha not hex', lambda r: r.update(gate_script_sha256='zz'))
mut('missing key', lambda r: r.pop('pairs'))
mut('extra key', lambda r: r.update(extra=1))
mut('pairs empty (vacuous)', lambda r: r.update(pairs=[]))
mut('pairs dict not list', lambda r: r.update(pairs={}))
mut('class A', lambda r: r['pairs'][0].update(**{'class': 'A'}))
mut('class D', lambda r: r['pairs'][0].update(**{'class': 'D'}))
mut('class lowercase b', lambda r: r['pairs'][0].update(**{'class': 'b'}))
mut('class bool', lambda r: r['pairs'][0].update(**{'class': True}))
mut('duplicate pair', lambda r: r['pairs'].append(dict(r['pairs'][0])))
mut('card unhashable list', lambda r: r['pairs'][0].update(card=['Rim | a']))
mut('point None', lambda r: r['pairs'][0].update(point=None))
mut('reason empty', lambda r: r['pairs'][0].update(reason='  '))
mut('pair extra key', lambda r: r['pairs'][0].update(gap=-3))
check('record not a dict', ['pairs'])
check('record None', None)

import known_bad_shapes as K
# Survivors are equivalent at the pure-record level: card/point identity and
# gate_script are exact-matched against the fresh gate re-run / recorded
# command in classified_unit_gate (coverage probes in selftest_draft
# test_classified_gate); classified_by/reviewed_by/reason are free-text
# provenance carried into the delivery report.
FREE = ['gate_script', 'classified_by', 'reviewed_by',
        'pairs.0.card', 'pairs.0.point', 'pairs.0.reason']
ALLOW = {}
for f in FREE:
    ALLOW[('proof_not_content_bound', '%s data mutated, proof untouched' % f)] = \
        'judged downstream in classified_unit_gate or free-text provenance'
    for v in ("'FOO'", "'%s'" % f.split('.')[-1].upper(), "' x '", "'x+y'"):
        pass
SPELL = {
 'gate_script': ["'FOO'", "'UNIT3-BUILD/GATE_U3_GEN.PY'",
                 "' unit3-build/gate_u3_gen.py '", "'unit3-build/gate_u3_gen.py+x'"],
 'classified_by': ["'FOO'"], 'reviewed_by': ["'FOO'"],
 'pairs.0.card': ["'FOO'", "'RIM | A'", "' Rim | a '", "'Rim | a+x'"],
 'pairs.0.point': ["'FOO'", "'HEAD | B'", "' Head | b '", "'Head | b+x'"],
 'pairs.0.reason': ["'FOO'", "'FLY-OVER'", "' fly-over '", "'fly-over+x'"]}
for f, vals in SPELL.items():
    for v in vals:
        ALLOW[('enum_and_spelling', '%s string -> %s' % (f, v))] = \
            'exact-matched downstream or free-text provenance'
NA = ['declared_evidence_skipped', 'duplicate_keep_last', 'bool_fraction_as_int',
      'nonfinite_value', 'one_side_only', 'identity_swap_count_preserving',
      'boundary_and_span', 'timestamp_value', 'matrix_improper',
      'tolerance_perturbation', 'wrong_container', 'extent_vs_origin']
try:
    rep = K.assert_all_fail(
        lambda rec: not F.classification_record_problems(rec, 'u3', 'c04', BIND),
        copy.deepcopy(BASE), allow_surviving=ALLOW, allow_not_applicable=NA)
    print('catalogue mutants:', sum(r['mutants'] for r in rep.values()),
          'survivors allowed by name:', len(ALLOW))
except AssertionError as e:
    fails.append('catalogue: %s' % e)
    print('catalogue holes:', e)
print('FAILURES', fails if fails else 'none')
sys.exit(1 if fails else 0)
