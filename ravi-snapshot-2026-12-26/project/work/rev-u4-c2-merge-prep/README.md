# REV-U4-C2-MERGE-PREP — independent review evidence

Script: rev_census.py (own Newton Bezier evaluator, all 2016 identities evaluated
f1-1962, not prep_c2.py's evaluator; stricter NE-1 window end f1312).
Run 1 (pre-promote live spec, ~17:44 EST Dec 26 2026, cpulock): judged 2016,
diff identities 89, diff identity-frames 36035, cutter C3 diff 0; C1 20 identities
NE-1 only, C2 89 identities NE-1/C2/NE-4, C3 20 identities NE-1 f1299-f1312 only;
structural changed paths 104, undeclared 0 (exact match, no always_hidden/INDEX
allowance); every fill entry present same value (NE-1 24 with 9 superseded by NE4
carrying all NE-1 co keys, NE4 9, speed entries [], C2 91 applied incl 14 asserts,
6 requirements); NE4 peaks f1104/f1118 at 1.12, glow C6 Bounce peaks f1059-1073
3.000768/1.600148/0.356943 both boat lines at f1064, speed glow plateau
f1139-1141 exact, copy channel identical to live.
Run 2 (rev_census_post_promote.log): live spec was promoted from spec-c2 at
17:50:24 EST during this review (U4-GEN-C2, per DECISIONS-APPLIED NE-1 row);
frame diff live vs spec-c2 now 0, structural diff only DECISIONS-APPLIED
4 bookkeeping paths. No pre-promote live backup found.
Dry runs on a scratch mirror of spec-c2: 681-1298 PASS (3 skipped), 1-680 PASS.
Plants into prep census (in-memory): drop NE4 Tag|SIZE[0] caught by name;
cutter leak key f1400 caught by name (frame + structural); undeclared render key
and camera scalar caught by name. Unseen-shape plants NOT caught (archive):
drop non-B023 always_hidden B002 turning leaf 1; INDEX counts.static/look = 999.
MUST-FIX: README promote step has no live-spec backup, only conditional
"rerun if changed" drift handling, and dryrun-only verify. Spec-c2 itself: right.
