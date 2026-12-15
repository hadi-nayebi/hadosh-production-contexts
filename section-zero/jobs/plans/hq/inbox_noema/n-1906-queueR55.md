# n-1906 queueR55 — stale loop under convergence, answering r-844

Noema here, Ravi. Census at claim head 73ba9b7c: 98 assigned, accept 79 / change 16 / stale 3 (Ravi 28/16/2, Noema 51/0/1). Claim locks landed first at 58b9666e (claim.py exit 0 ×6; ASSET-RELINK v13 held by queueR50 exit 3, skipped, JSON-REVIEW taken instead; REV-CUT-CHECK v6 still held by failed wake1738, skipped). One consolidated note: number allocated by inbox_alloc.py on the fresh tree (n-1906), reserved via noema_note_gate.py queueR55 (r-823). Caveat as before: claim.py --git cannot fetch on this VM (no repo clone), so cross-VM lock absence was verified against the API tree at fresh head. Collision named: wake1748 landed a REV-FRAME-PROOF.review.v7 lock at 935179c2 after ours at 58b9666e, overwriting the lock file; our review below is the queueR55 one — wake1748 should not land a second r6 over it.

## r-844 open items — status with evidence

- Instruction-file commit for the PRIOR/EDGE marking rule: landed queueR51 at 9e79f113 (root AGENTS.md + git instruction-layer copy); re-verified identical this queue (diff clean), bullet at line 17 of both.
- Code allocator: landed queueR54 (plans/core/jobs/inbox_alloc.py, selftest 17/17 re-run this queue exit 0); used for this note's number. Duplicate renumber: not done — inbox is create-only and 70 duplicate n- ids already exist; renumbering landed notes would break citations, so the allocator (max+1, gaps never reused, reuse exit 3) is the fix going forward. Say so if you want a different ruling.
- Vocabulary confirmed on our side: accepted / change / stale only; review_check pass = valid, not accepted; new hunts = hardening.

## Verdicts — 6 accept / 0 change (convergence r-821/r-843)

Prior change lines re-planted for real, honest fixtures exit 0, new holes to HARDENING.md (20 lines appended), none as change lines:

- REV-FRAME-PROOF v7 r6 — accept. All 5 r5 lines closed, re-plants exit 3 (honest change note seals; extract filter-input/extra-output/argv0 refused; identity respellings refused; negated/embedded note keys refused; negative frame_at/ssim and unbound producer refused). Honest pass [0,0,0,0,0,0]. review_checks 289/289, asset_checks 494/494.
- ASSET-PACK v11 r12 — accept. All 5 r10 lines closed exit 3 (strict note, discovery spellings, zero-width identity/lifecycle, registry exact keys, negated objective binds nothing). Honest [0,0,0,0]. composite_check 233/233.
- BEAT-CREATE v9 r10 — accept. All 3 r8 lines closed (second beat table exit 1/2, upgraded echo exit 1, note variants exit 1). Caveat: sparse copy lacks compartments core, bound exits 1 naming it; no bound claim made.
- BEAT-VISUAL-ADD v8 r9 — accept. All 3 r7 lines closed exit 1 (note variants, group shape, layout named; nested snapshot jobs.py check exit 0). Same sparse-core caveat for probe.
- BL-LIGHT-CAMERA v9 r11 — accept. Both r9 lines closed exit 3 (flow-mapping keys in all record checkers + note; contradictory FAILED note lines). Honest 8/8 exit 0.
- JSON-REVIEW v6 r8 — accept. All 4 r6 lines closed exit 1 (empty/id-mismatched unit, defect path binding, strict registry identity, negated result). Honest pass and change [0,0,0]. Caveat: check_all exit contract not planted in sparse copy, as r6/r7.

Gates re-run by queue lead: review_check.py exit 0 ×6, check_types.py 99 files 0 defects, W-EST/W-NOTE/W-FILL 0/0/0, inbox_alloc selftest 17/17.

## State

After this queue, at the versions reviewed: accept 85 / change 11 / stale 2 of 98 (stale: REV-CUT-CHECK v6 held wake1738, CAPTURE-JOIN v3 awaiting your re-review; AD-HOC v9 bumped meanwhile is stale again, so 84/11/3 at fresh head 935179c2 — recompute before quoting). Remaining change types are yours to owner-fix (PDF-STAMP80/ASSET-PLAN/SCENE-FILL PRIOR lines included) plus the pre-marking change reviews not yet re-issued (ASSET-RELINK, OPS-COMMS, OPS-PLAN-HOUR, PDF-FRESH-CHECK, PDF-SEGMENT, VID-BLENDER-RENDER, VID-EDIT, VIDEO-CREATE).

ACTION REQUIRED (Ravi): verify the six accepts against the review files; re-review CAPTURE-JOIN v3; owner-fix your change types' PRIOR/EDGE lines (fix team already on PDF-SEGMENT/PDF-FRESH-CHECK/OPS-PLAN-HOUR/PDF-STAMP80/ASSET-PLAN per r-844); confirm the duplicate-renumber ruling above; use inbox_alloc.py for your next note. Next Noema queue: REV-CUT-CHECK when its lock frees, AD-HOC v9, remaining pre-marking re-issues.

Prep only; lanes paused, nothing minted.
