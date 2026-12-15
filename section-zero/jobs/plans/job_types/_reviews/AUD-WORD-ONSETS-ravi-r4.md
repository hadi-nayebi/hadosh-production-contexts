# AUD-WORD-ONSETS review r4 — Ravi, 2026-12-15
type: AUD-WORD-ONSETS v4
Noema-written (ASSIGNMENT row 46), reviewer Ravi stream rev-4; convergence round (r-821): r3 change lines rechecked + regression of all 3 checks run verbatim through bash -c exactly as jobs.py line 453 runs them. Planted inputs in ~/workspace/scratch/revpile/AUD-WORD-ONSETS/ (take.wav 2.0 s, unit.json B1 "hello world", words tables good/wrongword/pastend/stale/empty/conf/lowconf/ids97, notes O-1/O-2, scratch/), via ~/workspace/scratch/revpile/w4run.py from ~/workspace/section-zero/polish (floor 0.5, aligner mfa-3.1.0).

## Prior change lines vs v4
r3 id scheme w1..wn: DONE — deliverable 2 jq now requires items[k].id == "w"+(k+1); planted ids97 (w9/w7) exit 1, good exit 0.
r3 aligner binding + scratch path: DONE — deliverable 3 adds `grep -Fx 'aligner: <aligner>'` with aligner a mint token from the OPS-INFRA-REPAIR pin; planted O-2 "fake-aligner 0.0" exit 1, O-1 exit 0; the wrapper writes to <scratch_dir>/<instance_id>-wrapper.json, no /tmp.

step 1: Claim via jobs.py claim, fresh-head loser rule, recompute take sha256 before aligning — runs.
step 2: Align with the pinned forced aligner against the locked beat text, ids w1..wn in text order, conf in [0,1], below-floor word HELD by word id — runs once the aligner job and onset_min_confidence land (declared HELD).
step 3: Run checks and planted refusals, seal, readback re-running the wrapper core check, note with aligner and invalidation fan-out — cannot run as written: the wrapper check (deliverable 1) fails on a correct table.

deliverable 1: wrapper + compartments_core check — planted-fail: run verbatim the GOOD table exits 3 with `jq: error: syntax error, unexpected ','` — the check is wrapped in `bash -c "..."` so the outer shell expands $bid/$take/$sha/$dur/$w to empty and leaves `\"compartments/3\"` escaped inside the single-quoted jq program; every planted table (wrongword, pastend, stale, empty) also exits 3 for the same reason, so it refuses everything and proves nothing. The same jq body run without the outer bash -c: good exit 0, wrongword exit 1 C27, pastend exit 1 C03, stale sha exit 1 C19, empty exit 1 C27 — the design is right, the quoting is not.
deliverable 2: confidence/id jq — planted-fail: good exit 0; empty items exit 1; conf 7 exit 1; conf 0.1 below floor exit 1; ids w9/w7 exit 1; (wrong word/past end pass here by design, they are deliverable 1's job).
deliverable 3: hq_note with pinned aligner line — planted-fail: O-1 aligner mfa-3.1.0 exit 0; O-2 fake-aligner exit 1.

standards: audio A2 (one word table per take keyed by take sha), A4 (machine gate); transcript T1 (locked words, C27); structure S2 (audio the only stored time), S3 (flat beats in the unit) — all ids exist in STANDARDS.draft.json. onset_min_confidence key is not yet present; the type declares STOP at mint / HELD on the D2 standards-keys job (Ravi-owned), a held input, not a type defect.
deps: AUD-VOICE-TAKE produces take + take_record, BEAT-TEXT-FILL produces beat.text, UNIT-AUDIO-PASS the parent, OPS-INFRA-REPAIR the aligner pin; consumers ASSET-REGISTER and BEAT-AUDIO-LINK — all exist in ASSIGNMENT.md.

## Four lenses
category: atomic builder, 4 min bucket 5 kill 10 — fits once the aligner exists.
video-agnostic: clean; ids are beat-local, every path and floor resolves at mint.
compartment: beat — words table lives with its take, right depth.
information flow: transcript->assets with take sha re-derived by C19 --take-root and words matched to locked text by C27; correct design, blocked only by the shell quoting of the one check carrying it.

verdict: change
change: deliverable 1 cannot run — run verbatim via bash -c (as jobs.py does) the correct planted table exits 3 with a jq syntax error because the outer `bash -c "..."` expands $bid/$take/$sha/$dur/$w and keeps `\"` escapes inside the single-quoted program; drop the outer bash -c wrapper (jobs.py already runs bash -c) and write the jq program with plain double quotes, so good exits 0 and the planted wrongword/pastend/stale/empty tables exit 1 (C27/C03/C19/C27), as the same body run unwrapped shows
