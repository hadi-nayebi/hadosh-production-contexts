#!/usr/bin/env python3
"""REV-KIT-PREFLIGHT-CHUNK-ALLOW own plants: unseen spellings of chunk_scope
dispatch in build_unit.main() must refuse by name; stale/method-name shapes
recorded honestly. In-memory source mutants only; live files untouched."""
import os, sys
PROJ = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(PROJ, 'kit'))
import preflight_build as P

src = open(os.path.join(PROJ, 'kit/build_unit.py')).read()
fails = []
def plant(name, mut, expect_named):
    assert mut != src, name
    _, probs = P.layer_enumeration(build_src=mut)
    hit = [p for p in probs if expect_named in p]
    ok = bool(hit)
    print(('PASS ' if ok else 'FAIL ') + name + ' :: ' + str(hit or probs))
    if not ok:
        fails.append(name)

# alias import: import chunk_scope as cs; cs.bogus_xyz(...)
m = src.replace('import chunk_scope\n', 'import chunk_scope as cs\n', 1)
m = m.replace('chunk_scope.parse_range', 'cs.bogus_xyz', 1)
plant('alias cs.bogus_xyz refuses', m, 'cs.bogus_xyz()')

# from-import bare unknown call
m = src.replace('import chunk_scope\n',
                'from chunk_scope import bogus_xyz\n', 1)
m = m.replace('chunk_scope.parse_range', 'bogus_xyz', 1)
plant('from-import bogus_xyz() refuses', m, 'calls bogus_xyz()')

# getattr computed dispatch
m = src.replace('chunk_scope.parse_range',
                "getattr(chunk_scope, 'parse_range')", 1)
plant('getattr dispatch refuses', m, 'computed dispatch')

# case variant receiver
m = src.replace('chunk_scope.parse_range', 'Chunk_Scope.parse_range', 1)
plant('Chunk_Scope.parse_range refuses', m, 'Chunk_Scope.parse_range()')

# nested attribute
m = src.replace('chunk_scope.parse_range', 'chunk_scope.sub.parse_range', 1)
plant('chunk_scope.sub.parse_range refuses', m,
      'chunk_scope.sub.parse_range()')

# known-good control: honest source, no problems
_, probs = P.layer_enumeration(build_src=src)
print(('PASS ' if probs == [] else 'FAIL ') + 'honest control clean :: %r' % probs)
if probs:
    fails.append('honest control')

# recorded shapes (not asserted): method-name attr on module receiver,
# stale allow entry with no live call
m = src.replace('chunk_scope.parse_range', 'chunk_scope.read', 1)
_, probs = P.layer_enumeration(build_src=m)
print('RECORD chunk_scope.read() problems:', probs)
saved = P.MAIN_ATTRIBUTE_CALLS
try:
    P.MAIN_ATTRIBUTE_CALLS = saved | {'chunk_scope.gone_xyz'}
    _, probs = P.layer_enumeration()
finally:
    P.MAIN_ATTRIBUTE_CALLS = saved
print('RECORD stale chunk_scope.gone_xyz entry problems:', probs)

print('ALL PASS' if not fails else 'FAILURES: %r' % fails)
sys.exit(1 if fails else 0)
