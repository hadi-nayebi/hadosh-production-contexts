# REV-U4-ARROW-STANDARD-AUDIT-2 — right way

Reviewed U4-ARROW-STANDARD-AUDIT-2 against its task/claim_proof and
evidence in work/u4-arrow-standard-audit-2/. No must-fix.

Critical list covered:
- Known-bad re-run from scratch copy (audit-copy.py) diff-empty vs
  known-bad.log: old small head FAIL-SMALL-HEAD, flat head/shaft
  FAIL-FLAT-IN-3D, NaN REFUSE-NONFINITE, needle base 0.01
  FAIL-NARROW-BASE, kit reference PASS, classify plants refused,
  extra Arrowhead.099 / B045 | Highlight.003 refused by name through
  classify+completeness, accepted only named-unpaired, duplicate and
  swapped pairing refuse. Round-one silent drop shown in
  known-bad-before.log.
- Audit re-run diff-empty (run-rerun.log); pairs.csv, census.csv,
  unpaired.csv byte-identical to builder's; pairs.csv identical to
  round one. Census keys 1516 broad 90 rows 90 difference 0; head 19
  shaft 20 rig 39 near-miss 12; judged 39 named_unjudged 51.
  Completeness heads 19 shafts 20 paired 19 named_unpaired 1
  problems 0. Pairs 19 PASS 15 FAIL-SMALL-HEAD 4, every pair
  ROUND/ROUND.
- History rod verified live: B045 | Highlight.001 parent B045 |
  history, rod 0.024 x 1.903, drawn 34 f1405-f1438, FAIL-NO-HEAD;
  dump children confirm Arrowhead.001 under B045 | size and
  Arrowhead.014 under B045 | speed, no head under B045 | history
  (census.log).
- Consumer: U4-GEN-INPUTS arrow segment replaced (round-one segment
  and judged 78 gone), decisions (1)-(5) present, history
  FAIL-NO-HEAD decision in (2), depends_on includes the redo.
  Kit constants verified in kit/arrows.py: 8.5, base 0.80.
- Unseen plants (census.py/census.log): Arrowhead.0999 and
  B045 | Highlight.099 classify head/shaft and completeness refuses
  by name; trailing-space/caps variants match broad and classify
  None (refused unclassified in run); judge boundaries ratio 7.65
  PASS / under FAIL, base/len 0.72 PASS / under FAIL-NARROW-BASE;
  inf/zero refuse; named-unpaired rig, paired-and-named and
  missing pair member all refuse by name. Synonym census
  cone/pointer/needle/spike/barb/dart/wedge/tip outside broad:
  count_outside 0.

Archive: 1 row — Cone/Pointer synonym names sit outside the BROAD
pattern (classify None, not refused), live count_outside 0, no
consumer reads them; dropped, lesson already in worker_research
census line (synonym census bounds the broad pattern universe).

Named limits accepted on builder evidence (local dims, world ratio
basis norms, screen px camera scope, overlap shrink not separated).
