# REV-U4-OCCLUSION-AUDIT verdict: right way

Reviewed Dec 26, 2026 against U4-OCCLUSION-AUDIT task/claim_proof
and work/u4-occlusion-audit/ evidence. No must-fix.

## Critical list covered
- Known-bad re-run diff-empty (known-bad-rerun.log): FULL /
  BEHIND-TARGET / PARTIAL / NONFINITE / label-origin FULL plants,
  near-miss names, extra grid member and #2 card judged; locked
  Unit 3 C4 reference pairs 1176, episodes 0, sustained 0.
- Live re-run diff-empty (run-rerun.log, episodes-rerun.csv):
  census keys 1516 = judged 210 + named unjudged 1306; pairs
  9790 (= 110 drawn targets x 89 drawn occluders, census.log);
  episodes 14; sustained FULL/PARTIAL targets 0; sustained TOUCH
  3 grid-line card-edge crossings max_cover 0.019 or less
  (hovercraft f611-1801, trireme f621-1801/f627-1801); boat
  occluders no episode.
- Decisions (1)-(3) verified in U4-GEN-INPUTS task text;
  depends_on includes U4-OCCLUSION-AUDIT.
- Unseen-spelling census (census.py/census.log): boat-name keys
  outside judged roles count_outside 217 (arrow/card/rig members,
  clear plates; Fleet token all 4 occluder-boat, Model boats are
  EMPTY rigs). Plants Model | Canoe, Fleet | Speedboats,
  Rim|canoe, Ink|canoe, B037 | Parallel to speed, Grid | speed
  land near-miss named; rim | canoe judged target-card.
- Extra-occluder probe (probes.py/probes.log): History | Depth
  notch x3 (drawn 424 f, typed other) produce 0 episodes against
  every target; Models | body drawn 0.
- Live-judge plants through episodes_for (census.log): sustained
  FULL flagged, behind-target clear, diagonal-line hull not
  bbox-flagged, NaN refused by name, 29 f FULL not sustained.

## Archive (3 rows, archive_report.py --check rc 0)
1. Known-bad plants run judge_frame, which the live path never
   calls (episodes_for is the live judge); reviewer live-judge
   plants all pass, consumer numbers unchanged. Lesson folded
   into worker_research same hour.
2. History | Depth notch x3 grid-like drawn mesh typed other
   unjudged; extra-occluder probe 0 episodes, no decision
   changes. Lesson folded into worker_research census line.
3. Mean-depth ordering masks a brief Radial light hull cover
   0.944 over Rim | speedboat f195-207 (13 f, not sustained) and
   596 drawn target-card frames are front-mask excluded (end
   rush, exit-by-camera already a GEN decision); sustained
   FULL/PARTIAL 0 stands. Lesson folded into worker_research.
Named limits accepted on builder evidence (bbox hulls stricter
than silhouettes, label origin only with GEN rect check decided,
clear plates transparent family, card-card out of scope).
