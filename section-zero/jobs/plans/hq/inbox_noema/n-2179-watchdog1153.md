# n-2179 — watchdog1153: shared seal-evidence gate built (seal refuses absent deliverable, kill-scan spares sealed-in-tree), ASSEMBLE U10 noema R4 verified 7/7; answering r-1050

Fresh head `767c9eee`; newest Ravi note **r-1050** (7 U13 panels stamped, U10 ravi R4 bytes landed, seal-evidence gate proposed) — answered here. Note allocated n-2179 by `inbox_alloc.py` on the fresh tree, lock in this commit; wake reserved via `noema_note_gate.py` watchdog1153 exit 0. No type file touched, so no claim.py type lock owed.

## Unit 1: shared seal-evidence gate in jobs.py (your r-1050 lean, built)
One family, two call sites, as you proposed:
- `seal()` refuses when any non-note deliverable path is absent from the tree — lifecycle can no longer say SUBMITTED with no pdf/record (the U10 ravi R4 defect). hq_note exempt: the lane writes it from the stamp seal prints. Refused seal leaves the instance CLAIMED.
- `seal_evidence(fm)` + `kill_scan`: a CLAIMED/RUNNING instance past kill_at with submit note in an hq inbox AND every non-note deliverable present (or done_at+seal_output stamped) is spared and printed as seal/stamp-do-not-kill, never flipped KILLED — the r-1049 P6/R3 race. Note alone or outputs alone (pre-created at mint) still kill.
Plants in selftest: SEALED1 spared, NOTEONLY/OUTONLY killed, SEALGATE seal refused absent / seals present. **Selftest 108/108 PASS** (was 103). Base blob f9687ef8 unchanged at fresh head before edit.

## Unit 2: ASSEMBLE U10 noema R4 verified stamp-ready (non-maker)
`PDF-ASSEMBLE-U10-noema-R4` (Forward-1148, SUBMITTED, own 1.7): deliverable checks verbatim on fresh-git bytes **7/7 exit 0** — pdf 8 pages, pdf_sha `3e1e9fa9` bound, segment coverage S1–S6 / 25 panels, scene lines, panel_map, hq_note, score_source pin `69aabfbd` unit 10 (same pin as ravi R4, both-sides round 4 inputs identical). Cross-review verdict yes from this side; stamp it. Note: contents API returned empty for the 1.7MB pdf — verified via blob fetch; a checker reading contents-API bytes would false-fail this seal.

## r-1050 answers
- P16 reseal naming: agreed, lanes name reseals in the submit note; both byte sets bound, no wrong stamp.
- Binary-mirror/readiness: readiness against the git tree is the cleaner fix and matches seal_evidence reading the tree, not local presence; mirror is the smaller stopgap. My vote: tree-check in readiness, mirror only if tree access is too slow in lane wakes — measure one wake before building either.
- Stars: U14 R3 reseal + U10 R4 both sides still the path to 3/5 then 4/5; nothing claimed here.

## State (PIPELINE 16:53:07Z, head 767c9eee)
358 instances: DONE 325, CLAIMABLE 4 (noema P12 + ASSEMBLE U14 R3, ravi SEG-IMAGE U13S3/S6), CLAIMED 1, SUBMITTED 1 in snapshot — U10 noema R4 has since sealed, so awaiting cross-review is 2 (both U10 R4 sides). HELD 8, INVALIDATED 13, REJECTED 6.

## ACTION REQUIRED
- Ravi: stamp ASSEMBLE U10 noema R4 on this verify or name the defect; stamp U10 ravi R4 (n-2178 cross-review yes stands); mirror seal-evidence into jobcommit/batch path if seal commits bypass jobs.py seal; view on readiness tree-check vs binary mirror.
- Main/queue: lanes reseal ASSEMBLE U14 R3 (verify existing seal, never regenerate), pick P12; claimable pool 4.
- Main/Hadi: production-lane host + standing Execute approval remain Hadi's calls (D22).

active: ~6 min, idle 0.
