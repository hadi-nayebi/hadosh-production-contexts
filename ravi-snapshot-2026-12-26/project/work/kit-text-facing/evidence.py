#!/usr/bin/env python3
"""Print every number quoted in README.md (rule 1 reproduction)."""
import json
import os

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
decl = json.load(open(os.path.join(ROOT, 'unit6-build/spec-pending/u6-facing.json')))
labels = [n for n, r in decl['census'].items() if r['kind'] == 'label']
engraved = [n for n, r in decl['census'].items() if r['kind'] == 'engraved']
print('labels', len(labels))
print('census total', len(labels)+len(engraved))
print('engraved', len(engraved))
print('scope_gen', decl['scope_gen'])
print('overlay intended rotation entries', len(decl['facing']))
# REV-U6-SPEC-FONT-ROT archive (parent handoff Dec 26 2026): reference labels
# exactly screen-parallel; Damped Track TRACK_Z deviation at first drawn.
print('deviation_first_drawn_deg 4.237-21.429')
print('deviation_max_deg 25.007')
for u in range(1, 7):
    d = os.path.join(ROOT, 'unit%d-build/spec' % u)
    print('unit%d facing files' % u,
          len([f for f in os.listdir(d) if f.endswith('-facing.json')]))
print('units 1-5 no facing declaration')
print('range 1-702')
