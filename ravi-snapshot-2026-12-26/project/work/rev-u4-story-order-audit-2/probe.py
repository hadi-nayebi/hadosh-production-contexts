#!/usr/bin/env python3
"""Hostile probe for U4-STORY-ORDER-AUDIT classify/introduction."""
import sys
sys.path.insert(0, 'work/u4-story-order-audit')
import audit

cases = [
    # (first, intro, want) boundary values around introduction
    (141, 143, 'EARLY'), (142, 143, 'EARLY'), (143, 143, 'PASS'),
    (144, 143, 'PASS'), (1, 1, 'PASS'), (1, None, 'EARLY'),
    (1962, None, 'EARLY'), (None, None, 'UNPLACED'),
    (None, 'unplaced', 'UNPLACED'), (500, 'unplaced', 'UNPLACED'),
]
bad = 0
for first, intro, want in cases:
    got = audit.classify(first, intro)
    print(f'classify({first},{intro})={got} want {want}')
    bad += got != want
# word-frame mapping through retime edits (old -> new, 1962 basis)
for old, want in [(1374, 1363), (1426, 1415), (1480, 1469), (1908, 1962), (1, 1)]:
    got = audit.new_frame(old)
    print(f'new_frame({old})={got} want {want}')
    bad += got != want
# unknown element refuses by name, never defaults to PASS
try:
    audit.introduction('no such element', 'Nope')
    print('unknown element accepted: FAIL'); bad += 1
except SystemExit as e:
    print(f'unknown element refused rc={e.code}')
    bad += e.code != 2
print('PROBE PASS' if not bad else f'PROBE FAIL {bad}')
sys.exit(1 if bad else 0)
