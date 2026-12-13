#!/usr/bin/env python3
"""v109 planted: cache keeps newest key per path; Unit 14 extra slot exists."""
import os, sys, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import panelcache as PC
cache = {}
for i in range(50):  # one path, 50 collector-mtime keys
    cache[json.dumps(['/x/a.md', 100, 10, 1000 + i])] = i
cache[json.dumps(['/x/b.md', 100, 10, 5])] = 'b'
pruned, changed = PC._prune_newest_per_path(cache)
assert changed and len(pruned) == 2, (changed, len(pruned))
assert pruned[json.dumps(['/x/a.md', 100, 10, 1049])] == 49
import unitmap
um = unitmap.build()
assert um['units_total'] == 14, um['units_total']
assert um['units'][-1]['label'] == 'Unit 14' and um['units'][-1]['state'] == 'proposed'
assert 'B106' in um['beats'] and 'B104.6' in um['beats']
assert not unitmap.self_test(um)
print('test_v109 PASS cache 51->2 keys, Unit14 slot, beats', um['beats_total'])
