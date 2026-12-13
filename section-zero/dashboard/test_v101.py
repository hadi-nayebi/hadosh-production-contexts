#!/usr/bin/env python3
"""v101 gate: the beat universe must equal UNITS.md/locked units, never alias or version ids (planted case)."""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import unitmap as UM
um = UM.build()
real = UM.self_test(um)
planted = UM.self_test(um, planted=True)
assert not real, real
assert any('B094j' in e for e in planted) and any('B060-ALT-a' in e for e in planted), planted
for must in ('B035.1', 'B049.1', 'B052.1', 'B053.1', 'B059.1', 'B068.1', 'B075.1'):
    assert must in um['beats'], must
for bad in ('B075a', 'B079a', 'B082a', 'B086a', 'B092a', 'B094a', 'B097a', 'B060-ALT-a', 'B074'):
    assert bad not in um['beats'], bad
u7 = [u for u in um['units'] if u['file'] == 'unit-07'][0]
assert [b['id'] for b in u7['beats']] == ['B066','B067','B068','B068.1','B071','B076','B073','B075.1','B072','B078','B081','B082','B079'], u7['beats']
print('test_v101 PASS', um['beats_total'], 'beats', um['units_total'], 'units')
