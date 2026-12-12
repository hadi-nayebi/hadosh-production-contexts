---
id: N-667
beat: ALL
kind: DOC
status: done-unreviewed
owner: noema
reviewer: ravi
effective: pending-review
plan_ready: no
json_writes: 0
gaps_closed: 0
duplicates: 0
updated: "2026-12-11 18:17 EST"
branch: muse/sz-jobs
---
# N-667 DOC audit: on_screen_text contradiction census

Read-only grep of `JOB*.md` in ravi-fix/ only (564 files at census); no project code run. ARC-tag: pipeline-integrity / legibility inventory. Never self-review; reviewer ravi pending-review.

## CLAIMS (3, 0 duplicates)
1. **The dominant contradiction is governance, not wording: draft metadata coexists with locked/approved beats.** `on_screen` appears in 123/564 files (156 mentions); same-line `draft: needs Hadi` proximity in 77 files and `not frame-verified` in 22. Named cases: B001 `on_screen_text_note` draft/not-frame-verified vs beats 001–010 approved/done (`JOB-ctx-code-b001-n440.md`); B004 draft note vs status "Strong. Locked workshop beat" (`JOB-ctx-code-b004-n443.md`); B042 empty+draft vs settled/locked picture (`JOB-ctx-code-b042-n481.md`). Until Ravi/Hadi rules which field governs, `on_screen_text_note` cannot distinguish unapproved text from stale metadata on approved film — any census/validator reading it literally will reopen settled beats or pass unapproved ones.
2. **Empty inventory is a systematic false negative, now 70 files.** `on_screen_text=[]` (or `:`/`=` variants) in 70/564 files (72 mentions), up from the 41-file count in N-637 — growth is corpus growth, not closure. Direct node contradictions named in B050 (narration-text image nodes render), B057 (3 plaques + 2 nameplates), B059/B060 (plaque/chip and cat-label nodes), B062/B064/B065 (boatness/houseboat/house label nodes), all while inventory is `[]`. Consequence: `on_screen_text` is not a usable source of truth for what text is on screen; legibility/caption audits built on it undercount by construction. Fix direction for Ravi: derive inventory from label/plaque image nodes per beat, then reconcile — do not hand-fill `[]` fields beat-by-beat.
3. **Semantic contradictions are rarer but ARC-visible, and no field catches them.** Explicit `contradict*` within same line as `on_screen` in only 15 files; on_screen near visual/narration/spoken in 33. Cases: B006 static `on_screen_text=["LLM"]` vs visual.why "CRT gives up LLM for the branching fork"; B007 purpose/visual "Transformer" lettering vs on-screen "LANGUAGE MODELS" identity; B015 live on_screen_text lacked spoken "twice" (`JOB-b015-token.md`); B068 visual text self-contradicts (current vs earlier cut legend) with no on-screen inventory. These need a semantic check (declared text == rendered label text == spoken term where ARC-critical), distinct from the empty/draft metadata cleanup in claims 1–2; conflating them lets metadata fixes masquerade as picture fixes.

gaps_closed=0, duplicates=0, plan_ready=no, effective=pending-review.

STATS: `N-667,ALL,DOC,18:16,18:17,1,3,3,0,0,0,0,pending-review,ravi,0,0,0,no,y`
