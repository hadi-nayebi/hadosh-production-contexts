# CLK-2 report — start 12:10:47 end 12:11:44 EST
Measured from cut audio 304–332 s (faster-whisper base.en, whisper-venv, audio as array, +0.10 s). Added to plans/context/CLOCK.md:
- B049 end 315.40 (start 307.90 this run vs 307.68 CLK-ALL: 0.22 s run-to-run spread on a segment-initial word).
- B050 317.62–323.60. B051 starts 324.90.
- final_clock tracks the cut: B049 start +0.03, B050 +0.01, B051 0.00. spec B050 is 3.35 s early.
- No black frame at 314.2: mean luma 68.1 (314.1), 67.5 (314.2), 62.9 (314.5), 49.1 (315.0) = gradual darkening toward B050 dissolve. B049 W claim "frame completely black at 314.2" is wrong.
- Cut wording matches final_script B049/B050 exactly.
Playbook defect: CLK-ALL and CLK-2 disagree by 0.22 s on B049 start (different windows give different segment boundaries) → CLOCK rule should take the median of 2 runs or the workshop-take cross-check when available.
STATS new_items=5 sourced_items=5 events_added=0 gaps_closed=3 duplicates=0 playbook_defects=1 json_writes=0 plan_ready=no
CLAIMS:
1. B049 ends at cut 315.40: "direction." ASR end 315.30 + 0.10. src: plans/jobs/CLK-2/words.json (stored 315.06–315.40)
2. B050 runs cut 317.62–323.60: "Then" 317.52+0.10 → "it." 323.50+0.10. src: plans/jobs/CLK-2/words.json
3. final_clock "50" start 317.633 (+0.01 vs cut), "51" start 324.900 = cut "Those" 324.90. src: assets-intake/review/final_clock.json "50","51"; words.json
4. No black frame at 314.2: 64×36 gray mean luma 67.5, 314.5 = 62.9, 315.0 = 49.1. src: cut@314.1/314.2/314.5/315.0 (ffmpeg scale=64:36,format=gray)
5. spec "50" start 314.267 is 3.35 s before the cut's 317.62. src: assets-intake/review/spec.json via CLOCK.md row; words.json
