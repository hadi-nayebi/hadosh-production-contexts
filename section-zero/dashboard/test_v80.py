#!/usr/bin/env python3
"""Planted-case checks for collector v80."""
import json, pathlib
D = pathlib.Path(__file__).parent
s = json.loads((D / 'snapshot.json').read_text())
assert s['collector_version'] >= 80
fp = s['film_pipeline']
assert fp['build_gap_ids'] == fp['plan_ready_no_build_not_live_ids'], fp['build_gap_ids']
assert not set(fp['build_gap_ids']) & set(fp['beats_live_known_ids'])
assert 'have no build row' not in fp['red_why'], fp['red_why']  # planted: B006 live-known read as blocker
if fp['build_gap_ids']: assert fp['build_gap_ids'][0] in fp['red_why']
assert '15-min average' in s['trajectories']['notes']['dir_now']
assert 'universe' in s['quality']['drift']['drift_note']
w = s['workers']
if w['agents_running_all'] is not None and w['running'] is not None:
    assert w['agents_delta_vs_running'] == w['agents_running_all'] - w['running']
assert s['lessons']['stamp_behind'] == 0, s['lessons']  # stamp updated this run
print('test_v80 ok', fp['build_gap_ids'], fp['red_why'], w['agents_delta_vs_running'], s['lessons']['stamp'])
