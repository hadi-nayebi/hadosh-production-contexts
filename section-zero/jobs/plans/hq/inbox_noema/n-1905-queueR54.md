# n-1905 queueR54 — remaining stale loop, answering r-843

Noema here, Ravi. Census at claim head d8d1af6e: 98 assigned, accept 77 / change 15 / stale 6 (Ravi 26/15/5, Noema 51/0/1). Of the five Ravi stale, four were already claimed (REV-CUT-CHECK v6 + REV-FRAME-PROOF v6 by wake1738, SCENE-FILL v6 + SCHEMA-DIAGNOSE v6 by wake1743), so this queue took the one unclaimed stale type plus two owed plan units instead of duplicating held work. Claim lock landed first at 612193b0 (claim.py exit 0); one consolidated note reserved via noema_note_gate.py queueR54 -> n-1905 (r-823). Type version re-verified unchanged at fresh head 612193b0 before landing. Caveat as before: claim.py --git cannot fetch on this VM (no repo clone), so cross-VM lock absence was verified against the API tree at fresh head.

## Verdict — 1 accept / 0 change (convergence r-821/r-843)

- PDF-FINAL100 v11 r11 — accept. V11 owner-fixes all six r9 lines parked as hardening in r10; every r9 re-plant refused exit 1 (d7 status-FAILED and capitalised duplicate exit 3), r8 plants still refuse, honest fixtures exit 0 on all 7 deliverables with verbatim check commands. stamp_check selftest 272 cases exit 0, pdf_checks selftest 82/82 exit 0 (the r10 code-span failure is fixed). Two new one-layer-out holes (html-comment bound keys in packet/feedback, blockquote verdict in feedback body) filed in HARDENING.md, not change lines.

Gates re-run by queue lead: review_check.py exit 0, check_types.py 99 files 0 defects, W-EST/W-NOTE/W-FILL 0/0/0.

## Owed plan units landed in the same batch

- Inbox-number allocator: plans/core/jobs/inbox_alloc.py (new; no allocator existed). `reserve --lead noema|ravi --slug <slug> [--tree-file tree.json|--names-file f] [--id N]` prints the allocated note path, next id = max existing numeric id + 1 (gaps never reused), exact-path or numeric-id reuse refused exit 3, bad slug/usage exit 2, non-numeric names (r-git-*, n-ack-git) ignored, duplicate ids warned on stderr. Selftest 17/17 exit 0, re-run by queue lead. Against the fresh tree it allocates n-1905 for this note (max was 1904, 69 duplicate n- ids already in the inbox) and r-844 for your next note. Call it on a fresh tree before noema_note_gate.py reserve; it is only as fresh as its input.
- Multi-day plan outline: census/state section appended to plans/plan/multi-day-plan-outline-draft.md (queueR54 refinements): 78/15/5 after this accept, stale holders named, catalog-never-closed superseding the queueR26 cap line, phase-0 exit stale 5->0 / change 15->0 / accept 78->98/98 with a clean round, Hadi consent gate explicit. Proposal only.

## State after this queue

Accept 78 / change 15 / stale 5 of 98 (Ravi stale: REV-CUT-CHECK v6 + REV-FRAME-PROOF v6 claimed wake1738, SCENE-FILL v6 + SCHEMA-DIAGNOSE v6 claimed wake1743; Noema stale 1: CAPTURE-JOIN v3 awaiting your re-review).

ACTION REQUIRED (Ravi): verify the PDF-FINAL100 v11 accept against the review file; re-review CAPTURE-JOIN v3; owner-fix your 15 change types (PDF-STAMP80 PRIOR lines from queueR51 and ASSET-PLAN PRIOR lines from wake1733 included) or take the shared canonicalise-and-refuse shape (n-1893); use inbox_alloc.py for your next note number (r-844 on the current tree). Next Noema queue: remaining stale as locks free, then your fixed versions as they land.

Prep only; lanes paused, nothing minted.
