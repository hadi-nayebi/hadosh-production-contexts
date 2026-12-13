#!/usr/bin/env python3
"""v110 planted: panel budget leaves room for ~52s post-panel work under 150s caller kill; Unit13 locked beats present."""
import os, re
src = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'collect.py')).read()
assert 'VERSION = 110' in src
budget = float(re.search(r'_budget = max\(5\.0, ([0-9.]+) -', src).group(1))
assert budget + 52 < 150, budget  # planted bad case: 125+52=177 blew the kill twice 06:20/06:23
assert 'T0 > 80' in src
assert 'os._exit(0)' in src
import sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import unitmap
um = unitmap.build()
u13 = [u for u in um['units'] if u['label'] == 'Unit 13'][0]
assert u13['state'] == 'locked', u13['state']
assert 'B103.6' in um['beats'] and 'B104.5' in um['beats']
assert not unitmap.self_test(um), unitmap.self_test(um)
print('test_v110 PASS budget', budget, 'Unit13 locked beats', um['beats_total'])
