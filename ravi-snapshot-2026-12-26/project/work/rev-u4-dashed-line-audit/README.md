# REV-U4-DASHED-LINE-AUDIT — verdict: right way

No must-fix. Evidence beside this file: census.py/census.log,
known-bad-rerun.log, run-rerun.log, scratch/ copies.

## Critical list covered

- Known-bad re-run from a scratch copy diff-empty: extra family
  members refused by name, thin 0.8 px FAIL-THIN, kit 1.5/2.6 px
  PASS, stretched dash + long break FAIL-DASH, constant dash PASS,
  all through classify()+judge together; locked Unit 3 reference
  thread 2.06 px / Major axis 2.92 px PASS, Size division 0.80 px
  FAIL-THIN (source divisions thin in the locked unit too, GEN grid
  replaces them — named in README and consumer).
- Derived re-run diff-empty: lines.csv byte-identical (1516 rows),
  run log identical except the csv path line. Census re-derived:
  keys 1516, rows 1516, difference 0, keyset equal; grid-line 67,
  leader-thread 3, named-line 78, drop-dash 62, curve-stroke 98,
  line-rig 18, near-miss 180 named, other 1010; judged 248 +
  named unjudged 1268 = 1516. Verdicts PASS 181, FAIL-THIN 67,
  UNJUDGED-never-drawn 48.
- Main finding stands: grid-line FAIL-THIN 62 of 67, settled-min
  0.10..3.25 px; leader threads 2.02..2.19 px PASS; named lines
  66 of 67 PASS (Filament trireme thin; lowest PASS 1.53 px);
  Focus ring 0.98 px FAIL-THIN. Decisions in U4-GEN-INPUTS task
  text, depends_on includes the audit (kit screen-constant grid,
  never source ribbons, prove settled width; thicken/declare
  filament + focus ring; drop-dash rebuild rule).
- Drop-dash settled PASS re-derived stronger: at full scale only
  (norm >= 99% max) every group dash ratio 1.003 over 17 frames
  (census.log); the printed 1.10 is the 90% settled-band edge.
  Gap near dash, no long break.
- Settled-band hole probed: no PASS object is thin for 30+ frames
  in the 50-90% scale band (census.log), so the 90% settled rule
  hides no resting-thin line live.
- Unseen-spelling census + plants: broad-token keys outside the
  anchored patterns count_outside 0; line-token keys in other/
  near-miss 12, all EMPTY axis/plumb rigs, Foot ring furniture, or
  named rails. Plants Parallel to speed / bare Parallel to size /
  Leader threads / Drop speed-boat / double-space / Size divisions
  / Drop canoe#2 / drop_warm_core all REFUSE-extra-member;
  Filament trireme.001 classified named-line.

## Archive

3 rows, archive check rc 0: (1) judge_width/judge_dash NaN/inf
PASS — live nonfinite judged matrices are the 4 Echo #2 curve
strokes f1865-1962, all UNJUDGED, no PASS affected; lesson already
in worker_research census line. (2) Extra-member refusal covers
only broad-token families: Major axes / Spindle inlay#2 / Principal
measure#2 plants land near-miss named, Grid line | size swallowed
by the Grid .+ rig pattern; no such member live (count_outside 0),
lesson folded into worker_research census line same hour.
(3) Drop ratio 1.10 settled-band artefact, full-scale 1.003;
consumer decision unchanged, dropped. Named limits accepted on
builder evidence (width at origin, shader/GN geometry not in dump,
alpha not judged, curve bevel width, dash settled).
