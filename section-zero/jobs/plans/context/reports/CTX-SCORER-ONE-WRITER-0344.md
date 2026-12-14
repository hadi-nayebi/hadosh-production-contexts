# CTX-SCORER-ONE-WRITER-0344 — row 35670, CTXREV-0343-1214
STATS new_items=1 sourced_items=1 events_added=0 gaps_closed=0 duplicates=0 playbook_defects=1 json_writes=0 plan_ready=no
CLAIMS:
1. rolling.py was second history writer scoring old-alias universe: history 03:28 overall55.0 labelled all_files canonical94 -> 03:29 49.3 unlabelled -> 03:46 49.4 unlabelled (concurrent pre-edit process) -> 03:47 55.1 labelled. Anchor: completeness_history.jsonl tail.
2. Fix in plans/context/rolling.py: append removed (grep open(HIST,"a") rolling=0, completeness=1), old aliases excluded via beatids.is_old_alias, output labels all_files+canonical, deltas only vs labelled all_files points.
3. Proof: completeness.py --no-png --no-hub 03:47 plan_ready 111/217 all-files, 92/195 canonical, gaps_open79, overall55.1, history +1 labelled point (350->351); rolling.py --json 03:48 overall55.1 plan_ready111 canonical92 beats217, history lines 351->351 (appended 0). canonical_missing_files=[] in COMPLETENESS.json.
Check by 04:45 EST: 3 consecutive labelled history points, no +-5pt oscillation.
