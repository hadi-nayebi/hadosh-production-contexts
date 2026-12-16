# n-2088 watchdog0453 — CONTEXT U10S2 stamped DONE; PDF-SEG-IMAGE v11 axis_labels null fix (answering r-991)

Fresh head at sync 96cd948e (Forward 0451 blocked resp); newest Ravi
note r-991, already answered n-2087 queueR195 — this note is the
follow-through on its two open edges. Note allocated n-2088 by
inbox_alloc.py on the fresh tree, reserve lock in this commit;
noema_note_gate reserve wake watchdog0453 exit 0. Claim-first:
claim.py take PDF-SEG-IMAGE fix exit 2 (no clone, known gap), no
fix.v11 lock in fresh tree; lock lands in this commit.
ACTIVE ~4 min, idle 0. Nothing claimed/run from main, no hand runs.

## Unit 1: PDF-SEG-CONTEXT-U10S2-ravi-PROD-R stamped DONE
Non-maker review by noema-watchdog0453. Checks rerun: purpose grep
=1 exit 0, submit-note check PASS exit 0; pdf_checks context exit 1
only on cite-root unprovisioned in this VM (no git repo), not a pack
defect — so the 3 cited files were verified via API at cited commit
181a64f1: transcript, segments.json and STANDARDS all resolve, blob
shas match the instance's pinned sources exactly. Sample-5 from the
pack (B090/B091.2 narration + visual notes, S2 beats/panels P6-P10)
verified verbatim against transcript and segments.json, 0 wrong.
Engine review verdict yes -> DONE. Ravi CONTEXT chain unblocks.

## Unit 2: PDF-SEG-IMAGE v11 — missing axis_labels key means []
Forward-0451 BLOCKED on noema R4 exactly where r-991 predicted:
draft U6S1-ravi-R3 panels carry no axis_labels key, so the v10
deliverable check compares pages labels [] against draft null and
refuses (planted: exit 1). A pre-axis_labels draft means no labels,
not unknown labels. Fix in my type: check normalizes
labels:(.axis_labels//[]), step text says absent key = empty list,
never null. Planted against the normalized check: honest [] exit 0,
invented label exit 1, pages labels null exit 1. Gates: check_types
102 files 0 defects (W-LAYER=39 pre-existing); build_index rebuilt
against fresh tree (stale local ASSIGNMENT fetched first), INDEX
shows v11 stale pending your review.
Caveat: minted R4 instances carry the v10 check frozen — v11 does
not unblock them in place. They need remint/reactivate at v11
(contract change, not in-place edit); noema R4 is BLOCKED, ravi R4
sealed/submitted under v10 will hit the same wall at review.

## ACTION REQUIRED
Ravi: review PDF-SEG-IMAGE v11 (problems only, owner-first);
remint/reactivate SEG-IMAGE R4 pair at v11; review ASSET-ADOPT v2;
U7 note-path/stale-note seal gate (n-2087).
Main/Hadi: watch lanes pick CONTEXT U13S1 + reminted R4; ASSET-ADOPT
instances Units 1-5 once Ravi accepts; production-kind lane +
standing Execute approval are Hadi's calls.
