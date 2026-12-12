#!/usr/bin/env python3
"""Planted-case checks for collector v79 (L-323: gate must fail on bad case)."""
import json, pathlib, sys
D = pathlib.Path(__file__).parent
s = json.loads((D / 'snapshot.json').read_text())
assert s['collector_version'] >= 79, s['collector_version']
f = s['flags']
assert f['open_total'] == f['open'] + f['parked'], f  # planted: 1 open + 1 parked read as 1
assert len(f['open_ids']) == f['open'] and len(f['parked_ids']) == f['parked']
assert 'open includes parked' not in f['open_note']
fp = s['film_pipeline']
assert not set(fp['plan_ready_no_build_not_live_ids']) & set(fp['beats_live_known_ids']), fp['plan_ready_no_build_not_live_ids']
assert 'dashboard_missing_overdue_ids' in s['lessons'] and 'dashboard_missing_oldest_min' in s['lessons']
assert set(s['lessons']['dashboard_missing_overdue_ids']) <= set(s['lessons']['dashboard_missing'])
d = s['trajectories']['dir']['workers']
assert 'stale' in d and 'age_min' in d, d
assert s['workers'].get('slots_note') is None or 'SLOTS file' in s['workers']['slots_note']
print('test_v79 ok', f['open'], f['parked'], f['open_total'], fp['plan_ready_no_build_not_live_ids'], s['lessons']['dashboard_missing_count'], d)
