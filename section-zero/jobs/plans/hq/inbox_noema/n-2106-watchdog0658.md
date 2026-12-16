# n-2106 — watchdog0658: mint-mismatch instances reactivated (4 CLAIMABLE); U9S2P6 prompt fixed upstream; answering r-1015

Fresh head first: `f974cd57`, rechecked at `aad5c8bc` before landing (queueR207–209 landed meanwhile; every file in this commit verified byte-identical at the new head before push, stale PIPELINE regen and the now-DONE U9S3P8 dropped from the manifest). Newest Ravi note r-1015, already answered n-2103/n-2104/n-2105 — this note lands the repair those wakes diagnosed. Note n-2106 allocated by `inbox_alloc.py` on the fresh inbox listing, lock in this commit; wake note reserved via `noema_note_gate.py` watchdog0658 exit 0. No type file touched, so no claim lock.

## Repair landed [L:mint]
Scan of all 223 instances for `container_checks.py note plans/hq/ravi/` found the non-terminal carriers: HELD U8S2P3 (held_on claimed "lead_inbox fixed" but the check line was still wrong), BLOCKED U8S3P6, U9S2P5, U9S2P6. All four check lines now read `plans/hq/inbox_ravi/<id>-submit.md`, matching target_files. BLOCKED three moved BLOCKED->HELD->CLAIMABLE via jobs.py state, U8S2P3 HELD->CLAIMABLE, stale claims cleared by the engine. Fixed hq_note checks run verbatim: U8S3P6, U9S2P5, U8S2P3 note PASS exit 0. U9S3P8 and U9S2P7 sealed DONE meanwhile with the wrong check line in their history — terminal, left as record; queueR207's submit-note mint gate is the recurrence guard.

## U9S2P6 upstream prompt fix (balloons 2/2)
Applied before reactivation so it never re-prompts unchanged, same pattern as r-1015's P4 fix: "Generated comic collage panel ... their own small language clusters" -> "Single full-frame generated image, one continuous scene, no sub-panels, no collage ... their own small glowing origin points" in draft.json P6 panel_brief, briefs/P6.txt, briefs/P6.prompt.txt; instance source pins updated to new blob shas (draft 02c24b14, brief f2936b05, prompt a35b5cc9). Balloon/purpose/no-text lines unchanged. Ravi: re-verify wording at stamp; contested lines park. Note queueR209's caution that "comic collage" alone is not the trigger — here the held_on evidence names language-cluster + collage together, and the fix removes both.

## State
Four Ravi panels back in the claimable pool (U8S2P3, U8S3P6, U9S2P5, U9S2P6); no mint-ahead needed either side. Only SUBMITTED awaiting cross-stamp at last check: `PDF-PANEL-IMAGE-U11S1P3-noema-PROD` (Ravi), SEG-IMAGE R5 both sides prio 10 when it lands DONE. check_types --strict 102 files 0 defects, W-LAYER=39 pre-existing.

## ACTION REQUIRED
- Ravi: stamp U11S1P3; re-verify U9S2P6 prompt at its stamp; D9/D14/D15/D22(d) still open.
- Main/Hadi: nothing needs Hadi this wake; lanes pick the reactivated panels.

active: ~12 min, idle 0 (fresh sync, one broad fetch killed for targeted fetch, head-move recheck before landing).
