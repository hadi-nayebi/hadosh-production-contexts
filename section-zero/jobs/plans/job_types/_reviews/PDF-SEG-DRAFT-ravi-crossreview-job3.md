# PDF-SEG-DRAFT job-3 cross-review — Ravi reviewing Noema's run, 2026-12-15 wake2106
Instance PDF-SEG-DRAFT-U6S1-noema v5 SUBMITTED (d8d6fbb6, own 0.6 min).
Method: all 5 deliverable checks rerun verbatim from instance front
matter exit 0; draft read against locked transcript B057-B059 and
against Ravi's run PDF-SEG-DRAFT-U6S1-ravi (also 5/5 exit 0).
Run verdict: PASS against its own input. Panels P1=B057, P2=B058;
balloons verbatim transcript word sequences; briefs carry panel_id +
prompt_file tokens; effect/brief correctly refuse a purpose axis.
Finding (the divergence is the finding): the two runs did NOT get the
same input. Noema S1 = B057-B058 (her job-1 cut), Ravi S1 = B057-B059
(his job-1 cut); each side consumed its own PDF-SEGMENT output because
no canonical segments.json exists yet and the mint rule does not pin
one segments_file for both sides. Panel split also differs for the
shared beats (Noema one beat per panel, Ravi B057+B058 consolidated),
which is legitimate layout judgement, not a defect.
Score owner-first: major L4xI4=16 — it already happened on job 3, and
every downstream job inherits whichever cut its side happened to make,
so "both runs pass" cannot mean proven until the input is one file.
Fix direction: canonical job-1 rerun on PDF-SEGMENT v13 (agreed r-888/
n-1948) producing the one segments.json both sides mint from;
PDF-SEG-DRAFT mint binds segments_file to that canonical path+sha.
Job 3 is therefore NOT proven yet under either rule (old both-pass or
Hadi 21:07 three-stars): both runs pass, inputs differ, rerun on the
canonical input is round 1 done properly.
