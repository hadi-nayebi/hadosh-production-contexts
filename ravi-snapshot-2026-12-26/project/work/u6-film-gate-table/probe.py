#!/usr/bin/env python3
"""Known-bad probes on copies of the u6 table (consumer: draft_core)."""
import copy
import json
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(ROOT, 'draft'))
import draft_core as D  # noqa: E402

table = json.load(open(os.path.join(ROOT, 'draft/u6/chunks.json')))
cases = {}
t = copy.deepcopy(table); t['chunks'][1]['start'] += 1; cases['gap'] = t
t = copy.deepcopy(table); t['chunks'][1]['start'] -= 1; cases['overlap'] = t
t = copy.deepcopy(table); t['frames'] -= 1; cases['frames-short'] = t
t = copy.deepcopy(table); t['chunks'][0]['beats'] = ['B57']; cases['bad-beat'] = t
t = copy.deepcopy(table); t['chunks'] = t['chunks'][:-1]; cases['missing-chunk'] = t
t = copy.deepcopy(table); t['bogus'] = 1; cases['unknown-key'] = t
for name, t in sorted(cases.items()):
    problems = D.validate_chunks(t, table['frames'], unit='u6')
    print('probe', name, 'problems', len(problems), problems)
    assert problems, name
print('probe all', len(cases), 'known-bads refused')
