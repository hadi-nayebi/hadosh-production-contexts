# AUDIO-PACE-LATE report (row 24682, 2026-12-13 22:14–22:23 EST)

STATS new_items=3 sourced_items=3 events_added=0 gaps_closed=1 duplicates=0 json_writes=6 plan_ready=no
CLAIMS:
1. alt-b094.1 staging blocker cleared: staging head 991b8ce (AUDIO-B005-TRUNC
   + AUDIO-LOUDNESS landed, queue 0); rebased the 9 prepared Ravi retakes onto
   current staging in work/24682b-root, base = staging rem 15/15, pristine
   work/24682b-pristine, beat-local timing.dur_s preserving post-file gap,
   audio_meta/sequence_cache/music_fill re-run, duration 1199.819 -> 1199.476
   — src: stage_writer --status + blob-sha check vs state.json rem this run.
2. Pace re-measured fresh with settled counter plans/context/audio/
   pace_counter.py (hand/dictionary syl, speech-only -35 dB d=0.05), all 9
   retakes in 4.8–5.4 band: B040 5.07, B079.4 5.13, B079.6 5.00, B091.2 5.08,
   B102.3 4.94, B103.2 5.22, B103.9 4.94, B104 5.12, B107.1 5.22; B103.7 5.37
   in band, no retake; borderline list settled in AUDIO-BASE-100.md 21:42
   table. Retake gains re-set to AUDIO-LOUDNESS rule: -23.0 LUFS adj all 9,
   adj true peak <= -2.60 dBTP (cap -1) — src: pace_counter + ffmpeg
   loudnorm runs this run, work/24682/remeasure.json.
3. Validators on enqueue tree: validate_compartments 0 errors/0 warnings;
   validate_scene.py --no-smooth exit 0, 0 errors/47 warnings, 195 beats.
   Enqueued stage_writer queue 1797218552113-AUDIO-PACE-LATE, 15 files based
   15 (--base-from pristine), spool sha != base sha 15/15, spool == root
   15/15 — src: stage_writer enqueue + spool hash check this run. Live
   unchanged until promotion. Full section in
   plans/context/reports/AUDIO-BASE-100.md row 24682 landed.
