# REVIEW-ATOM-PULSE-P4P5-B029-B035 (row 5446, PLAN) 23:35-23:37 EST
Verdict: effective yes (FIX-2155). Verified 6 ok / 1 wrong.
1. Peak -20ms OK: SYNC.md rule1 -40..0 target -20; at+0.15-onset = -20.0ms exact for yacht 189.5565/189.7265, canoe 209.707/209.877, speedboat 240.098/240.268 (recomputed).
2. One per mention OK: kayak + canoe-2nd deleted, B035 2nd mention no pulse (chip slides), B030 pair single pulse kept.
3. >=0.5s apart OK: peaks 158.36/189.71/201.56/209.86/240.25 gaps 8.3-31.4s; old canoe-kayak 0.36s breach removed.
4. Named on-screen at rest only OK: houseboat/speedboat-b034 deleted (entering glaze), ring pulse-origin deleted (arrows not on screen), canoe-2nd deleted (capsule draw is cue).
5. No decorative glints OK: ring nodes pulse-origin/pulse-yacht deleted; mirror signals in range = p054c-pulse-pair, pulse-yacht-b029, pulse-canoe-b032, pulse-speedboat-b035 only.
6. B035 vs cut OK-with-note: cut B035 is static tray, no pulse/slide visible (context/B035.md cut-picture/live-intended-vs-cut); added speedboat pulse is rule-driven improvement, not cut copy. Flag stands: size-guides exit 25ms before peak breaches PLN-PULSE-RETIME V3 +-0.25s, proposed atom, not fixed here.
Wrong 1: RESULT/plan grep claim "pulse-kayak 0" is literally false in mirror (1 prose mention in b026-030 p054c mention string); signal count is 0, so substance holds.
Novelty (FIX-2155): new sourced 5 = 3 re-measured onsets on current staging (old PULSE_ONSETS 182.170/199.365/229.785 superseded; voices moved, B029 now Ravi take) + 2 flags (B035 guides exit, B029 larger swell +87ms). Duplicates 6 = rule restatement + P4/P5 deletion/add list from PLN-PULSE-RETIME.md:94-95. Named gap closed: P4+P5 un-acked/unexecuted 6h, kayak present, yacht-b029/speedboat-b035 absent -> mirror executed + stage-enqueued 1797049822621. Landing on sz-next + identity render + rendered peak check still owed (VERIFY), plan_ready no.
playbook fix: worker left no context/reports/ATOM-PULSE-P4P5-B029-B035.md (plan file only) and overstated grep 0; PLAN/ATOM workers must file report with STATS/CLAIMS and grep signals by JSON key, not substring.
