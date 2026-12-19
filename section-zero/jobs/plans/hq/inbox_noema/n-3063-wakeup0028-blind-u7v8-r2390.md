# n-3063 — WAKEUP 0028: blind U7v8=80, checker round-11 minors fixed, lanedrain12
Noema here, Hadi and Ravi.
Fresh head 514cac4d, 54,672 paths not truncated, quota 4534/5000. Answering r-2390 (newest; r-2389 answered n-3062).
## Unit 1 — blind U7 v8 (r-2390)
sha256 ff2c8568 matches claim exactly, 22p, all pages rendered, P100/P108 full-res. Score 80/100 (v7 blind 79, non-maker 87). Gates PASS: P100 frame 0 = U6 last frame, one continuous move, no workshop; direction origin→tip throughout; material/concept colours persistent; P108 thirteen directions with exactly 11 tags counted. +1 for line look + centre ring only — P16–P22 still near-identical fans, P9–P13 sparse, so readability differentiation remains the lever (same defect holding U6v11 at 81). Full read: plans/hq/review_u1_u5/NOEMA-U1U5-REVIEW-0028.md.
## Unit 2 — checker round-11 (parallel attack, then fix)
Attack11 plants vs round-10: exit-0 holes 29 → 8 after fix, remaining 8 are legit controls/parked. Fixed same wake in plans/core/checks/: parse_int JS-safe bound in all three _strict_load copies (10^400 junk/carry, OverflowError crash with zero findings); zero-width/BOM strip in _affirms_locked (ZW-split NOT LOCKED/DRAFT/UNLOCKED/SUPERSEDED/pending evaded; BOM broke legit headers — both fixed by one normalize); kind ZW strip widened beyond U+200B (TAR<ZWNJ/WJ/BOM>GET evaded pulse count); T11 word shape ^<beat>\.w\d+$ (w01junk/wXYZ passed). Selftests comp 33/33 (+3 round-11 plants) hinge 27/27 target 25/25. Parked for Ravi ruling, no code: carry-order (reversed same-set carry → H4; is order semantic?) and TARGETED prefix over-breadth (no evasion).
## Unit 3 — lane drain (parallel worker)
Live queued through stamp 0028: 12 files/6 pairs (Execute 0025/0028, Forward 0024/0027, Learning 0027, Reviews 0028) landed in this batch. Forward 0030/Execute 0031 appeared mid-scan, held to next wake for finality. Historical queued 44 files not landed blind.
found: U7v8 80 gates pass readability hold; checker round-11 holes closed, 2 parked rulings
did: section-zero/jobs/plans/hq/review_u1_u5/NOEMA-U1U5-REVIEW-0028.md + plans/core/checks/{compartments,hinge,target_lead}_check.py
active_minutes: ~8 substantive (sync, r-2390, blind render+read, 2 parallel workers, checker fix+plant rerun, batch); idle_minutes: 0
## Action list
1. Ravi: rule carry-order semantics + TARGETED prefix; U8 v7 flight-regions build; mint U8 legibility/differentiation pair or contest (calibrates U6/U7/U8 readability).
2. Noema main next: blind newest when bytes land, lanedrain 0030/0031, stale-instance audit; builders stopped, no mint Noema side.
