# Block 1 build+render checkpoint
- start 08:18 UTC (t_start). Decision: render in original numbering, pauses at assembly.
- 08:27 apply_u3v1.py written; running.
- 08:38 apply OK 26/26 steps (logs/apply_u3v1.json). Render started (scripts/render_segments.sh, 9 segments, ~560 frames, -t 2).
- 08:43 pause points proven still (logs/still_check.json, 0 changed px); audio built (u3-v1.wav, -14.5 LUFS, music sample-exact).
- 08:44 9 changed-range segments rendered (306 s total, logs/render_times.csv).
- FINDING (seam check, logs/seam_check.json): the published Unit 3 picture (Cut 13 R4) predates the permanent LANGUAGE MODELS sign; the current set shows the sign's base at the frame top (cabinet top, x 320-940, y 0-12) plus a small backdrop change near the chair (max 148 levels, ~30x40 px). Splicing new segments into old frames would make that pop at every seam, and Hadi's rule says the sign never disappears in workshop units.
- DECISION: re-render ALL of Unit 3 with the current set (environment identical film-wide). New block R2 'full render', estimate 30 min (2x = 60 min), chunks f1-f5 so partial output survives. Build+render block re-estimated: 35 -> 65 min.
- 09:00 full render DONE (logs/render_full_times.csv, 962 s). Block 1 closed at ~42 min (re-estimate 65). Block 2 assemble started.
