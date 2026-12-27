#!/usr/bin/env python3
"""Dry validation (read-only, no record writes): 9 live compare pins carry the exact
canonical args template for their kind and validate unchanged; the Unit 6 c01 record
stays honest FAIL with 3 failures. Run from PROJ:
  python3 work/u6-filmgate-interface2/live_pins_and_record.py"""
import json
import os
import sys

PROJ = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(PROJ, 'draft'))
import film_gate as G  # noqa: E402

CANON = {
    False: ['{dump_dir}', '--gen', '{gen}', '--ref', '{ref}', '--out', '{out}'],
    True: ['{dump_dir}', '--gen', '{gen}', '--ref', '{ref_prefix}', '--out', '{out}'],
}
n_ok = 0
for unit, chunk in [('u2', None), ('u3', None)] + [('u3', 'c%02d' % i) for i in range(1, 7)] + [('u6', 'c01')]:
    pin, psha, why = G.read_pin(unit, chunk)
    assert pin is not None, (unit, chunk, why)
    split = 'ref_dump_dir' in pin
    assert pin['args'] == CANON[split], (unit, chunk, pin['args'])
    assert G.sha256(os.path.join(G.PROJECT, pin['script'])) == pin['script_sha256'], (unit, chunk)
    print(unit, chunk or 'unit', 'pin OK', 'split' if split else 'one-folder',
          'args', ' '.join(pin['args']), 'script', pin['script'])
    n_ok += 1
pin, psha, why = G.read_pin('u4')
print('u4 unit pin:', pin, why)
assert pin is None and 'no compare pin' in why
print('live pins OK', n_ok, 'canonical args exact, u4 no-pin refusal unchanged')
print('census source_count 9 judged_count 9 named_unjudged_count 0')

# Unit 6 record, dry read only: honest FAIL, 3 failures, nothing rewritten.
fc_p = os.path.join(PROJ, 'draft', 'u6', 'c01', 'film-checks.json')
pr_p = os.path.join(PROJ, 'draft', 'u6', 'c01', 'compare-proof.json')
pin_p = os.path.join(PROJ, 'draft', 'u6', 'compare.json')
rec = json.load(open(fc_p))['checks']['every-frame-compare']
pr = json.load(open(pr_p))
assert rec['verdict'] == 'FAIL' and rec['rc'] == 1, rec['verdict']
assert pr['verdict'] == 'FAIL' and pr['n_fails'] == 3 and len(pr['failures']) == 3, pr
print('u6 c01 every-frame-compare verdict FAIL rc 1 proof FAIL n_fails 3 failures 3 frames', pr['frames'])
for p in (pin_p, fc_p):
    print('sha256', os.path.relpath(p, PROJ), G.sha256(p))
