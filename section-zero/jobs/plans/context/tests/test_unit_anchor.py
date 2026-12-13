#!/usr/bin/env python3
"""UNIT-ANCHOR-2303 planted test: completeness.py unit loading.
- 's1' hinge entries never own a beat file; 's2' owns it; letter-suffixed beats (B035a) map like any beat.
- planted bad case: a unit that lists only 'B099s1' must NOT claim B099.md.
Run: python3 plans/context/tests/test_unit_anchor.py  (exit 0 = pass)"""
import os, json, tempfile, re
HERE = os.path.dirname(os.path.abspath(__file__))
src = open(os.path.join(HERE, '..', 'completeness.py')).read()
start = src.index('UNIT_RANGE = []'); end = src.index('UNITS, UNIT_OF_BEAT = _load_units()')
tmp = tempfile.mkdtemp() + '/'
units = [['B001', 'B002s1'], ['B002s2', 'B003', 'B003a', 'B004(s1)'], ['B099s1']]
for i, bs in enumerate(units, 1):
    os.makedirs(tmp + 'units/unit-%02d' % i)
    json.dump({'unit_id': 'unit-%02d' % i, 'beats': bs}, open(tmp + 'units/unit-%02d/unit-%02d.json' % (i, i), 'w'))
ns = {'os': os, 'json': json, 're': re, 'CTX': tmp, 'UNIT_SHORT': []}
exec(src[start:end], ns)
_, owner = ns['_load_units']()
fails = []
def want(b, u):
    if owner.get(b) != u: fails.append('%s -> %r, want %r' % (b, owner.get(b), u))
want('B001', 0); want('B002', 1); want('B003a', 1); want('B004', None); want('B099', None)
want('B002s1', None)
print('FAIL ' + '; '.join(fails) if fails else 'PASS test_unit_anchor (5 owner cases + planted B099s1-only unit refused)')
raise SystemExit(1 if fails else 0)
