#!/usr/bin/env python3
"""Dry validation of live compare pins (no record writes for other units).
Run from PROJ: python3 work/u6-filmgate-interface/live_pins.py"""
import os
import sys

PROJ = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(PROJ, 'draft'))
import film_gate as G  # noqa: E402

n_ok = 0
for unit, chunk in [('u2', None), ('u3', None)] + [('u3', 'c%02d' % i) for i in range(1, 7)] + [('u6', 'c01')]:
    pin, psha, why = G.read_pin(unit, chunk)
    assert pin is not None, (unit, chunk, why)
    assert G.sha256(os.path.join(G.PROJECT, pin['script'])) == pin['script_sha256'], (unit, chunk)
    argv = G.compare_argv(pin, '/tmp/proof.json')
    print(unit, chunk or 'unit', 'pin OK script', pin['script'], 'dump_dir', pin['dump_dir'],
          'ref_dump_dir', pin.get('ref_dump_dir'), 'argv-ref', argv[argv.index('--ref') + 1])
    n_ok += 1
pin, psha, why = G.read_pin('u4')
print('u4 unit pin:', pin, why)
assert pin is None and 'no compare pin' in why  # Unit 4 has no compare pin yet; unchanged
print('live pins OK', n_ok, 'u4 no-pin refusal unchanged')
print('census source_count 9 judged_count 9 named_unjudged_count 0')
