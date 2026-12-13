#!/usr/bin/env python3
"""Planted-case checks for collector v83."""
import json, pathlib, re
D = pathlib.Path(__file__).parent
s = json.loads((D / 'snapshot.json').read_text())
assert s['collector_version'] >= 83, s['collector_version']
ne = s['noema_effect']
# planted: reviewed-effective rows 8053/8056 (verdicts 19:31) must count
assert ne['reviewed_60m'] >= 5 or ne['done_60m'] < 10, ne
assert 'due_ids' in s['flags'] and len(s['flags']['due_ids']) == s['flags']['escalate_due']
assert s['lessons']['stamp_behind'] == 0, s['lessons']
w = s['workers']
assert 'log_newest_cycle_at' in w and 'status_age_min' in w
if w['parser_missed_fresh']:
    assert w['log_newest_cycle_at'] and w['log_newest_cycle_at'] > (w['log_at'] or ''), w
assert s['trajectories']['stale']['workers'] is False, s['trajectories']['stale']
print('test_v83 ok', ne['done_60m'], ne['reviewed_60m'], ne['effective_60m'], s['flags']['due_ids'], w['log_newest_cycle_at'], s['trajectories']['stale'])
