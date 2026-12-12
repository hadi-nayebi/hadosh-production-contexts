# REVIEW-PLAN-VERT-B037-B039-R2 (row 2652) — review of PLAN-VERT-B037-B039-R2 (row 2643)
Reviewer: ravi queue-mode reviewer, 2026-12-11 19:26–19:27 EST. Plan: plan/PLN-B037-039-r2.md. json_writes 0.

## Verdicts (6 claims checked: 5 ok, 1 wrong → fixed in place)
1. **OK — two-clock path.** jobs/SPLIT-P051/wt/system/compiler/v2/player.js: mapClock :238–247 (null → t; single pair → b+(t−a) on both sides, so D0 `[[33.466333,31.333]]` = t−2.133333 everywhere); Space3D.clock :389 null when no `clock`; camera :401 and point :430/:442 sample mapClock(this.clock,G). b036-040.json `spaces.b036` keys = camera, points, why (no clock). Root clock in section-zero-b001-035.final.json starts [0,0],[29.4,…]. scene.time() returns numbers unchanged (:1007), so T0's clock values are used as written.
2. **OK — cut→film offsets.** context/CLOCK.md CLOCKFIX 2648 cut starts B037 244.31 / B038 250.81 / B039 260.31 / B040 264.90; plan offsets +14.13/+13.72/+13.60 give 258.44/264.53/273.91; spot-checked J1/J2a/J4b/J7a node = film − 2.1333 arithmetic (255.8667, 257.0367, 260.6367, 261.7667, 272.0667) all correct.
3. **OK — ChatGPT split source.** assets-intake/glaze/scene/scene.py:154 speedboat blend .38·ease(6.75,9.9)+.62·ease(9.9,12.55); :158 houseboat .38·ease(6.75,9.9)+.62·ease(12.05,13.95), tip z ±(.78/−1.14); :159 extra on speedboat. Fragment holds tip z 3.28977 / 1.06977 and origin z 2.20977 (each found once).
4. **OK — pulse data bug + J6 table.** Old cues 265.7419 / 267.7019 / 269.6019 present once each in b036-040.json. J6: 9 pulses, each = plan onset −0.02 s, min gap 0.78 s (269.94→270.72), cues on film time per player.js signal contract (:60–63).
5. **OK — G2 colour.** #6d3c0d = (109,60,13); D7/J4a/J7b carry no orange→ink key. ARC-4 named; no G1–G6 groups; B036 left to row 2440 (T0 side-effect on B036 camera and J3t's B036 fade-in are flagged as R-1/D10 coordination, not duplicated rows).
6. **WRONG (fixed, "REVIEW fix (2652)").** J3 called the houseboat a 3-key spline with non-zero middle speed while also saying it holds; the cut holds 9.9–12.05 between two eases → 4 keys (0.13 @259.04 → 1.78 @262.77 → 1.78 @263.93 → 1.07 @265.83). J3 ended the speedboat at 3.29 @264.43 while J5a required it to still be rising on "rise" (265.4): J3 now stops at 2.99 @264.43 (cut parity) and J5a appends 3.28977 @266.1 (node 263.9667).

## Notes / defects
- Playbook defect (1): PLAN.md has no lesson that a ChatGPT two-ease motion with a hold is two gestures (MOTION "no interior stops" applies inside each gesture) — worth adding by the hourly review.
- Worker job file 2643 carries stamps 19:31–19:42 while the real EST clock was 19:18–19:27 (VM/agent clock drift in the worker's stamps) — flag for jobstats ghost checks.
- J5a's 266.1 end key is a reviewer choice (ease after "rise"); VERIFY should confirm on the 10 fps spot render.
- Not checked: BEFORE parity numbers (48 % B039 taken from REVIEW-CTX-P-B039, matches dispatcher note), A1 asset spec, T1 validator rule.

## Execute-ready
Yes, conditionally: T0 must land first (it shifts B036's camera +2.13 s, so row 2440 EXECUTE re-checks its settle — R-1), J1+ wait for row 2440 EXECUTE, and a parity branch must exist (R-3).
