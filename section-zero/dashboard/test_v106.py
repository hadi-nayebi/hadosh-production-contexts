#!/usr/bin/env python3
"""v106 gate: held Unit 11 + stale transcript version in title/chips caught (planted)."""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import unitmap as UM
um = UM.build()
assert not UM.self_test(um), UM.self_test(um)
planted = UM.self_test(um, planted=True)
assert any('stale transcript version' in e for e in planted), planted
u10 = [u for u in um['units'] if u['n'] == 10][0]; u11 = [u for u in um['units'] if u['n'] == 11][0]
assert 'v6' in u10['title'] and u11['state'] == 'held', (u10, u11)
print('test_v106 PASS', um['beats_total'], 'beats', um['units_by_state'])
