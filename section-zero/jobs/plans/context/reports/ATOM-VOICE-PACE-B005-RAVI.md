# ATOM-VOICE-PACE-B005-RAVI (row 6176) 2026-12-13 10:25-10:32 EST
Landed s120 Ravi re-take for B005 per UNBLOCK ruling (density judged >=30 s window only): B005_ravi.wav one-for-one swap + b001-005.json ravi-b005 asset sha256/note and voices.ravi time override [16.18, 19.783125]; mixed/Hadi voice-05 unchanged. Pace 5.81/6.10 -> 5.11/5.26 syl/s, gaps 0.733/0.730 s, validator 1err/47warn before and after. Enqueue 1797175943876-6176.
STATS new_items=1 sourced_items=1 events_added=0 gaps_closed=1 duplicates=0 playbook_defects=1 json_writes=1 plan_ready=no
CLAIMS:
1. enqueue id 1797175943876-6176, 2 files, based=2, spool sha != base both (wav 4e3a47d2 != ed2c5d04; b001-005.json ea1697b8 != fcde434a) — stage_writer output + STAGE_QUEUE.jsonl 2026-12-13 10:32 EST
2. pace old 5.81/6.10, s120 5.11/5.26 syl/s, -20.1 -> -20.2 LUFS — work/6176/meas.py pinned scan re-run 2026-12-13
3. gaps 0.733/0.730 s at clip start 16.18, neighbours speech end 15.517 / onset 20.400 — work/6176/dens.py + independent -35 dB segment measure
4. density single-beat 84.4% informational; B001-B010 window 77.6% -> 78.5% — direct clip speech measure 2026-12-13
5. validator 1err/47warn before and after, sorted diff empty — work/6176b/val_before.txt, val_after.txt
