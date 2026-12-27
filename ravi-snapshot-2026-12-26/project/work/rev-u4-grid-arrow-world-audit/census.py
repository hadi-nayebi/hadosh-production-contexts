#!/usr/bin/env python3
"""Reviewer census: claimed anchored classes + near-miss over the
broad keyword universe, plus assembly members outside that universe."""
import json, re, sys
sys.path.insert(0, 'work/u4-grid-arrow-world-audit')
import audit as A
meta = json.load(open('unit4-build/dump/v3.json'))
keys = meta['keys']
census, near = A.classify(keys)
claimed = {k for _, k in census} | {k for k, _ in near}
broad = [k for k in keys if A.BROAD.search(k)]
print('dump keys', len(keys), 'broad', len(broad),
      'classified', len(census), 'near-miss', len(near),
      'broad outside claimed', len([k for k in broad if k not in claimed]))
member = re.compile(r'^(Scale notch(\.\d+)?|B037 \| (Fulcrum|Size|History|'
                    r'Suspended XY|The speed reference)|Focus ring(\.\d+)?(#\d+)?)$')
omitted = [k for k in keys if member.match(k) and k not in claimed]
print('assembly members outside claimed set', len(omitted))
for k in omitted:
    print(' omitted', k)
