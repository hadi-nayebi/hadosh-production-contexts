#!/usr/bin/env python3
"""v107: locked unit never carries proposed/awaiting chip; Unit11 lock beats present."""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import unitmap as UM
um = UM.build(); assert not UM.self_test(um)
for u in um['units']:
    if u['state'] in ('locked','approved'):
        bad=[c for c in u['chips'] if 'proposed' in c.lower() or 'awaiting hadi lock' in c.lower()]
        assert not bad, (u['label'],bad)
ids={b['id'] for u in um['units'] for b in u['beats']}
assert {'B094.1','B095.1','B098.3'} <= ids
assert not ({'B099','B102','B089'} & ids), ids & {'B099','B102','B089'}
print('test_v107 PASS', um['beats_total'], um['units_by_state'])
