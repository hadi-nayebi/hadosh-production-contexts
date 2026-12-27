#!/usr/bin/env python3
"""Sync draft/CHUNKS.json (+CHUNKS.md rows) unit ranges from live draft/u<N>/chunks.json.

DRAFT-CHUNKS-JSON-STALE: CHUNKS.json is the CHUNK-MAP-2 plan; a unit with a
live table has re-snapped boundaries there (U3 c02 end 1302, c06 start 3462).
The plan copy must not keep stale ranges a reader could pick. Units without a
live table keep their plan ranges (re-snap on GEN dump, per method note).
"""
import json, os, re, sys
P = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
plan_p = os.path.join(P, 'draft/CHUNKS.json')
plan = json.load(open(plan_p))
changed = []
for u in plan['units']:
    live_p = os.path.join(P, 'draft/u%d/chunks.json' % u['unit'])
    if not os.path.isfile(live_p):
        continue
    live = json.load(open(live_p))
    assert len(live['chunks']) == len(u['chunks']), u['unit']
    for pc, lc in zip(u['chunks'], live['chunks']):
        if (pc['frame_start'], pc['frame_end']) != (lc['start'], lc['end']):
            changed.append('%s %d-%d -> %d-%d' % (pc['chunk'], pc['frame_start'],
                           pc['frame_end'], lc['start'], lc['end']))
            pc['frame_start'], pc['frame_end'] = lc['start'], lc['end']
            pc['frames'] = lc['end'] - lc['start'] + 1
            pc['seconds'] = round(pc['frames'] / 30.0, 2)
            pc.setdefault('notes', []).append(
                'range synced from live draft/u%d/chunks.json '
                '(DRAFT-CHUNKS-JSON-STALE); re-snapped boundary, see live table note'
                % u['unit'])
json.dump(plan, open(plan_p, 'w'), indent=1)
md_p = os.path.join(P, 'draft/CHUNKS.md')
md = open(md_p).read()
for u in plan['units']:
    for pc in u['chunks']:
        md = re.sub(r'(\| %s \| )\d+–\d+( \| )[\d.]+ s' % pc['chunk'],
                    r'\g<1>%d–%d\g<2>%s s' % (pc['frame_start'], pc['frame_end'],
                    ('%.2f' % pc['seconds']).rstrip('0').rstrip('.')), md)
open(md_p, 'w').write(md)
print('synced:', '; '.join(changed) if changed else 'none')
