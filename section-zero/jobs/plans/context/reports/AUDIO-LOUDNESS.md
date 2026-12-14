# AUDIO-LOUDNESS report (row 24762, 2026-12-13 22:06–22:14 EST)

STATS new_items=3 sourced_items=3 events_added=0 gaps_closed=1 duplicates=0 json_writes=68 plan_ready=no
CLAIMS:
1. Before, current staging takes (ffmpeg loudnorm integrated LUFS + true
   peak, whole take, gain-adjusted): main 208 playable takes (193 ravi +
   15 hadi) median -23.00 LUFS, range -25.64 (B088.7 ravi) .. -20.35
   (B004 hadi) = 5.29 LU spread, max true peak -1.63 dBTP — src: loudnorm
   runs this run on work/24762-root assets, table work/24762/takes.json.
   Audit's 6.1 LU was on older takes (B040 retake is now loud, not quiet).
2. Per-take gains set in beat-local JSON to target -23.0 LUFS gain-adjusted,
   true-peak cap -1.0 dBTP: clip gain = Ravi take, 15 hadi takes carry
   voices.hadi.gain overrides, hadi_held clips keep clip gain with updated
   ravi override, 45 alt takes normalized too. After: main spread 0.32 LU
   (-23.32..-23.00), ravi 0.32, hadi 0.00, alt 0.57, all 253 takes 0.57 LU;
   max gain-adjusted true peak -1.00 dBTP; peak-capped below target only
   B086.4 ravi -23.32 (alt -23.57), B091.1 -23.08. Master gain_db unchanged
   (voice-energy shift -0.06/-0.08 dB) — src: work/24762/verify.py reading
   edited JSON gains x measured takes; diff vs pristine is gain/hadi/master
   lines only.
3. Enqueued staging sz-next queue 1797218069131-AUDIO-LOUDNESS, 68 JSON
   files, --base-from pristine staging 2683952 rebased on queued
   AUDIO-B005-TRUNC b001-005.json, spool sha != base sha 68/68, spool ==
   root 68/68; validate_scene.py --no-smooth exit 0, 0 errors, 195 beats —
   src: stage_writer enqueue/status + sha256 spool check this run. Live
   unchanged until promotion; gate re-audit then. Full section in
   plans/context/reports/AUDIO-BASE-100.md row 24762 resolution.
