# REV-U4-MOTION-GRAMMAR-AUDIT — verdict: right way (Dec 26, 2026)

No must-fix. Evidence beside this file: census.py/census.log,
known-bad-rerun.log, run-rerun.log (scratch-copy re-runs, builder
evidence untouched).

Critical list covered:
- Known-bad re-run diff-empty vs builder known-bad.log: slide
  POP-SLIDE, pop POP-IN-PLACE, grow-straight GROW-SLIDE + NO-BOUNCE,
  grow-arc-bounce GROW-ARC bounce-flagged, NaN NONFINITE, all
  through classify()+judge() together, behaviour only.
- Audit re-run diff-empty (run.log and entrances.csv byte-identical):
  census keys 1516 = judged-objects 438 + never-drawn 160 +
  from-f1-no-entrance 918; events 446 (GROW-ARC 142, GROW-IN-PLACE
  202, PARTIAL-GROW 47, POP-IN-PLACE 40, POP-SLIDE 15, GROW-SLIDE 0).
- Growth-lag claim re-derived (census.log): apex sits at median
  0.455 of frames-to-full in Unit 4 and 0.500 in locked Unit 3, so
  the apex definition is comparable; size-at-apex median 0.224
  (p25 0.156) vs locked 0.844 (p25 0.757). Growth lags the flight;
  full size at landing, not apex. Decision (1) in U4-GEN-INPUTS.
- Locked Unit 3 reference through same code: keys 1582, events 214,
  GROW-ARC 43 apex-ratio 0.844, POP-SLIDE 56 axis/notch precedent.
- Decisions (1)-(5) landed in U4-GEN-INPUTS task text, depends_on
  includes the audit (verified in jobs.json).
- Unseen plants (census.log): lowercase verdict-spelling name
  `grow_arc | lowercase.001` with slide behaviour verdict POP-SLIDE
  (names never classify); boundary ratio 0.210 arc travel verdict
  PARTIAL-GROW named, not silently grow; verdict census over
  entrances.csv 446 rows count_outside 0.

Archive (2 rows, archive_report.py --check rc 0):
1. Bounce flag composition: 32 of 161 flagged grows flag solely on
   post-full z range, and a planted steady post-landing z drift
   (no bounce) flags bounce True (census.log). Archive because
   decision (5) is keep-source-bounce/no blanket settle: a false
   flag keeps the source motion, nothing is removed on its word.
   Lesson folded into worker_research Lessons same hour.
2. audit.py docstring says locked Unit 3 has no POP-SLIDE; the
   reference run in the same file counts 56 and README/consumer
   carry the precedent correctly. Wording only, dropped.

Named limits accepted on builder evidence (max-axis basis, semantic
origin per group, assembly members share parent motion, unreadable
late channels not judged; nonfinite 6 keys / 588 frames re-derived).
