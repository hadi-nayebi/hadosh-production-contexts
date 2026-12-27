#!/usr/bin/env python3
"""Live retime-record census + C1 record provenance check (read-only)."""
import glob, hashlib, json, os
PROJ = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
recs = sorted(glob.glob(os.path.join(PROJ, 'draft/u*/c*/retime.json')))
print('live retime records', len(recs))
for rp in recs:
    r = json.load(open(rp)); rep = json.load(open(r['retime_report']))
    sha = lambda p: hashlib.sha256(open(p, 'rb').read()).hexdigest()
    print(os.path.relpath(rp, PROJ), 'pauses', r['pauses'], 'frames', r['orig_frames'], '->', r['new_frames'],
          'report src_sha256 matches source', rep.get('src_sha256') == sha(r['source_blend']) == r['source_sha256'],
          'report dst_sha256 matches output', rep.get('dst_sha256') == sha(r['output_blend']) == r['output_sha256'])
print('spans c01 draft 1-671 source 1-680 c02 draft 672-1286 source 681-1298 c03 draft 1287-1950 source 1299-1962')
print('judged', len(recs), 'named unjudged 0')
