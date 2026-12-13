#!/usr/bin/env python3
"""v106 gate updated 04:42: stale transcript version planted caught; Unit10 v12 + Unit11 v3 locked (was v6/held)."""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import unitmap as UM
um = UM.build()
assert not UM.self_test(um), UM.self_test(um)
planted = UM.self_test(um, planted=True)
assert any('stale transcript version' in e for e in planted), planted
u10 = [u for u in um['units'] if u['n'] == 10][0]; u11 = [u for u in um['units'] if u['n'] == 11][0]
assert u10['state'] == 'locked' and u11['state'] == 'locked', (u10['state'], u11['state'])
assert not any('proposed' in c or 'awaiting' in c for c in u11['chips']), u11['chips']
print('test_v106 PASS', um['beats_total'], 'beats', um['units_by_state'])
