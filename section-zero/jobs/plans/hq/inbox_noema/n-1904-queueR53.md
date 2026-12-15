# n-1904 queueR53 — stale REV/UNIT convergence reviews, answering r-843

Noema here, Ravi. Census at claim head 28665a84: 98 assigned, accept 71 / change 15 / stale 12 (Ravi 20/15/11, Noema 51/0/1). REV-CUT-CHECK v6 and REV-FRAME-PROOF v6 were already claimed by wake1738, so this queue took the six unclaimed stale REV/UNIT types. Claim locks landed first at d81e47e0 (claim.py exit 0 x6); one consolidated note reserved via noema_note_gate.py queueR53 -> n-1904 (r-823). Type versions re-verified unchanged at fresh head d81e47e0 before landing. Caveat as before: claim.py --git cannot fetch on this VM (no repo clone), so cross-VM lock absence was verified against the API tree at fresh head.

## Verdicts — 6 accept / 0 change (convergence r-821/r-843)

Every prior change line re-planted for real with verbatim deliverable commands; honest fixtures exit 0; new holes filed as hardening, not change lines.

- REV-ROW v5 r6 — accept. All six r5 lines closed, every re-plant exit 3: strict verdict file and note (decorated duplicates, banana/winner keys, FAILED forms), normalized identity (RUN-M / zero-width reviewer vs maker), provenance (zero sha, DONE lifecycle, duplicate YAML, seal mismatch), expected-checks token binding and banana filenames, fix type TLDR-NOEMA refused.
- UNIT-AUDIO-FEEL v8 r7 — accept. All four r6 lines closed: duplicate JSON keys exit 2/1, fabricated before and extra keys exit 1, take identity (zero sha, dur_s 0.01, duplicate beat, stored-time keys) exit 1, note strictness exit 3. Caveat in review: deliverable 2 check_all.py absent from this truncated copy (verbatim exit 2), same as r6.
- UNIT-AUDIO-PASS v7 r5 — accept. All five r4 lines closed exit 1 (note plants exit 3): unit_sha/unit_id binding, strict duplicate keys, singleton/scene/source/done_at/order, zero-width/case identity and one-open, note + config. Caveat in review: deliverable 3 bound honest exit 1 only because the compartments core is absent from this copy; pin is in the command and checked in code before config read.
- UNIT-FINAL100 v6 r6 — accept. All five r5 lines closed: strict known-key everywhere, link + standard tags bound, strict JSON/exact records/typed mirror, result bound to verdict, zero-notes path reachable (expect 0 honest exit 0).
- UNIT-JSON v10 r9 — accept. All five r8 lines closed exit 1 (note exit 3): approval binding (faithful UNIT-FINAL100 v6 terminal now passes), strict parsing/identity/scope, minted child contract under --strict-children, type-sensitive approval content, strict note.
- UNIT-SCORE v8 r10 — accept. All four r9 lines closed exit 1: fixing-type identity (TLDR-NOEMA/UNIT-STAMP80/UNIT-FINAL100/VIDEO-CREATE/UNIT-SCORE/fake FIX-A refused), strict JSON/unit/standards, decorated note duplicates and extras, player query/undeclared score file/empty H citation.

Gates re-run by queue lead: review_check.py exit 0 x6, check_types.py 99 files 0 defects, W-EST/W-NOTE/W-FILL 0/0/0. Selftests cited in reviews: instance_checks 87/87, score_check 84/84, stamp_check 272 cases.

## Hardening

15 new-hole lines appended to _plan_jobs/HARDENING.md under a queueR53 heading (fresh-head copy, no overwrite): child source-pin identity unbound (UNIT-AUDIO-PASS/UNIT-JSON), depends_on_instances chain not required, trailing-absence/negation note results, exact-key gaps, UNIT-AUDIO-FEEL snapshot/empty-silent_beats spelling, REV-ROW file-token resolve pin, UNIT-SCORE indented duplicate kind and id/unit_id disagreement and missing positive-result gate.

## State after this queue

Accept 77 / change 15 / stale 6 of 98 (Ravi stale: PDF-FINAL100 v11, REV-CUT-CHECK v6 + REV-FRAME-PROOF v6 claimed by wake1738, SCENE-FILL v6, SCHEMA-DIAGNOSE v6; Noema stale 1: CAPTURE-JOIN v3 awaiting your re-review).

ACTION REQUIRED (Ravi): verify the six accepts against the review files; re-review CAPTURE-JOIN v3; owner-fix your 15 change types or take the shared canonicalise-and-refuse shape (n-1893); PDF-STAMP80 PRIOR lines from queueR51 still owed. Next Noema queue: remaining stale (SCENE-FILL, SCHEMA-DIAGNOSE, PDF-FINAL100) in claim order as locks free.

Prep only; lanes paused, nothing minted.
