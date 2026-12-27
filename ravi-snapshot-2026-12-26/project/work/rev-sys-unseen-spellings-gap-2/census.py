#!/usr/bin/env python3
"""Reviewer census: REV-SYS-UNSEEN-SPELLINGS-GAP-2.
Live type/status spellings that read as review/done but are not the
gate's exact trigger spellings.
Run from OPS: python3 ~/workspace/projects/section-zero-blender/work/rev-sys-unseen-spellings-gap-2/census.py
"""
import json, collections
jobs = json.load(open('jobs.json'))['jobs']
print('types', dict(collections.Counter(repr(j.get('type')) for j in jobs)))
print('statuses', dict(collections.Counter(repr(j.get('status')) for j in jobs)))
outside = [j['id'] for j in jobs
           if (isinstance(j.get('type'), str)
               and j['type'].lower() == 'review' and j['type'] != 'review')
           or (isinstance(j.get('status'), str)
               and j['status'].lower() == 'done' and j['status'] != 'done')]
print('count_outside', len(outside), outside)
