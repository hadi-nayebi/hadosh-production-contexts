# UNIT-STAMP80 deep review r1 — Ravi, 2026-12-15
type: UNIT-STAMP80 v1 (Noema) · method: whole file read, planted inputs run

step 1: claim, fresh-head check, write claimed_by and claimed_at, commit before work; the winner rule is named.
step 2: send the live link with a voice note: score, what changed, at most two questions, in 3 minutes; the send is unrecorded, so a stamp without showing Hadi passes.
step 3: when Hadi answers, write approval stage 80, sha, score, hadi_ref, in 2 minutes; his answer is unbounded inside bucket 10 with no HELD-on-Hadi state, so the kill rule fires while waiting on him.
step 4: save his exact words as the feedback file, one line per item, in 3 minutes; no deliverable compares the words to the message the hadi_ref names.
step 5: seal, final commit with the stamp, readback at remote head, one-line note; readback named, no command proves the remote copy matches.

deliverable 1: approval stage equals 80 — planted-fail: stage 80 written before Hadi answers passes exit 0.
deliverable 2: approval sha equals the live sha — planted-fail: the sha token is resolved nowhere, so any sha the worker fills passes.
deliverable 3: hadi_ref length at least 1 — planted-fail: hadi_ref "x" passes exit 0; the message id is never required to exist.
deliverable 4: feedback file test -s — planted-fail: invented words pass exit 0; the file name time token is resolved nowhere.
deliverable 5: hq review note — planted-fail: an empty note passes test -f exit 0.

standards: transcript T1, audio A1, visual V6 and structure S1 are all injected, but the score is read by no check.
deps: UNIT-SCORE produces the score; ready_when names no producing instance at sha, and the below-80 path names no lifecycle outcome or apply minter.
verdict: change
change: deliverable ties stage, sha, score and hadi_ref to the UNIT-SCORE instance and Hadi's message, HELD-on-Hadi state excludes his wait from the kill clock, below-80 path names the outcome and the UNIT-APPLY minter, ready_when names producing instances DONE at sha
change: hq note test -s with non-whitespace content
