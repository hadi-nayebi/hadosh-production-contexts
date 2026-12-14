# AUDIO-VALIDATOR-17ERR-FIX producer report (row 34693, 2026-12-14 02:50 EST)
STATS: new_items=6 sourced_items=6 gaps_closed=1 json_writes=6
CLAIMS:
1. Fresh count on current staging (head 8e7b71c, fragments hash-matched to stage
   rem, tree work/34693-root): validate_scene --no-smooth exit 1, 12 errors/50
   warnings, not 17 — row 30632 B032 trims had landed, leaving only B032-01 ravi
   past-window of the five B032 errors in the stale work/33258-root measurement.
2. All 12 fixed in beat-local JSON, enqueued stage_writer queue
   1797234605384-AUDIO-VALIDATOR-17ERR-FIX, 6 fragment files (b001-005, b006-010,
   b011-015, b016-020, b031-035, b056-060), spool sha != base sha 6/6, spool ==
   root 6/6, bases = staging rem. Live untouched, no GitHub calls.
3. Early starts: per-voice sourceStart = speech onset - at (onsets unchanged):
   B003 ravi 0.0404, B006 hadi 0.13/ravi 0.15, B009 hadi 0.3663/ravi 0.3763,
   B010 ravi 0.0753, B012 ravi 0.119667 (+held hadi 0.099667). B007 onset was
   -0.225 beat-local (head trim would cut speech): B006/B007 boundary moved
   0.335s earlier, timing.src 23.9->23.565 both beats, voice-07 at -0.225->0.11;
   total duration 1200.782607s before == after, absolute onsets unchanged.
4. Speech past window, tails measured per 0.1s peak dBFS: B006 hadi real speech
   (peak -15.6) len 3.125->3.24; B018 ravi decay (peak -30.2) len 7.065->7.182
   (+held hadi 7.235->7.345); B060 ravi decay (peak -28.3) len 8.153665->8.273208;
   B032-01 ravi real speech (peak -4.1) len 2.56->2.75 with sentence onsets
   02/03/04 re-spaced +0.14/+0.09/+0.045 (ravi gaps 0.05/0.115/0.315/0.175s,
   mixed larger, 05 unchanged). Resolved speech spans identical except B032-02/03/04.
5. consumer-check: cd work/34693-root && python3 tools/validate_scene.py
   --no-smooth system/scenes/section-zero-b001-035.final.json -> exit 0,
   SUMMARY 0 errors, 50 warnings; 195 beats.
6. Remainder: gate re-audit after staging lands + promotion to live; proof section
   in plans/context/reports/AUDIO-BASE-100.md row 34693.
