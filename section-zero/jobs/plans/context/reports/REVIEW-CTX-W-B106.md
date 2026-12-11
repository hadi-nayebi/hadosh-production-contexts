# REVIEW-CTX-W-B106 — review of CTX-W-B106 (W, ARC-16, B106)
reviewer REVIEW-CTX-W-B106-RW (ravi), 18:28–18:32 America/New_York. json_writes 0.
Checked with wc -l + sed -n against ~/workspace/section-zero/assets-intake and .sz_jobs_base.

1. OK — INTAKE.md (303 lines) :292 = B106 | 720.233 | voice92.wav | 720.803 | 0.983; :293 B107 727.633.
2. OK — Grounded-Narration.txt (115 lines) :113 = "Take the word bank. On its own, you might picture a place where you keep your money."; final_script.json (1240) :1206-1213 B106 same text, kind tight, start 818.86, dur 6.5.
3. OK — continuity/rel/timeline.json (3008) :2780 "92", seconds 7.4, offset 156.4, voice_start 0.57, source 0.0–4.38, speed 1.0 (speed at :2788, one line past range, within tolerance); five/five/timeline.json (2900) :2672-2679 identical.
4. OK — rel/timeline.json :2808-2812 "bank." start 1.21 end 1.51 conf 0.471 (end/conf at 2811-2812, within a few lines).
5. OK — review/spec.json (563) :528-531 "106" 12:08.200–12:15.600; continuity/rel/README.md (39) :17 = 12:08.600 window/CRT/sill row. The clock mismatch vs INTAKE 720.233 is real; stays OPEN for CLK.

verified_ok 5, verified_wrong 0. Effective: yes (8 sourced rows, 2 gaps closed). Flipped 5 rows raw→checked in B106.md (cut_timing, chatgpt_narration, take_timing, pulse_anchor, OPEN GAP clock/window); audit/plan intent and stay-inside rows not sampled, stay raw. Old gaps[0] and narration "src: none" rows in B106.md still read as open — a plan pass should retire them.
playbook fix: workers should cite the full JSON object span (e.g. :2808-2812 incl. end/conf) so reviewers don't hit edge-of-range misses, and W passes that close a gap should edit the old gaps[n] row to "closed by <job>" instead of only noting it in the report.
