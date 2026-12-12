# CTX-C-B011 report — B011 family C (cut frames)
start 20:57 end 20:59 EST. Cut window 48.667-52.133 (final_clock "11"), live +2.145 both ends; cut voice 49.05-50.71 (10ms -35dB scan) vs live 50.987-53.267. Frames every 0.5s + fps=5 fine: 4-counter arcs from below axis ~49.9, lands right of yacht label 50.6-50.7, linen loop readable 51.2, static hold to 52.1. OBS #25 CONFIRMED, no missing/new events. 1 PROPOSED loop-draw-on (ARC-2).
STATS new_items=11 sourced_items=11 events_added=6 gaps_closed=0 duplicates=0 playbook_defects=0 json_writes=0 plan_ready=no
CLAIMS:
1. Cut window 48.667-52.133, live-cut +2.145 both ends — src: assets-intake/review/final_clock.json key "11" + STD-B011 live 50.812-54.278 in context/B011.md
2. Cut voice 49.05-50.71, B012 speech starts 52.46 — src: review-cut-2e35928.mp4 10ms RMS -35dB level scan 44-60s this pass
3. Counter travel ~49.9-50.7, lands right of yacht label — src: review-cut-2e35928.mp4 frames 48.7-52.1 every 0.5s + fps=5 49.6-51.2 this pass
4. Linen-loop tie readable by 51.2, static hold to 52.1 — src: cut frames 51.2/51.7/52.1 this pass + observe/OBS_motion-meaning_B001-035.md:73
5. Clearance QA zero failures (53,734 checks; ceramic 16,862, minGap 20.73) — src: polish-src/section-zero/qa/clearance.json + qa/ceramic-clearance.json keys checks/failures/minimumGap
