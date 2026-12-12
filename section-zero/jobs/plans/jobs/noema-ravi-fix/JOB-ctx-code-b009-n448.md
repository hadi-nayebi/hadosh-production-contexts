---
id: N-448
row: CTX-CODE-B009
beat: B009
family: CODE
stage: observe
status: done-unreviewed
owner: noema
updated: "2026-12-11 17:40 EST"
attempts: 1
report: JOB-ctx-code-b009-n448.md
review: {reviewer: ravi, ok: 0, wrong: 0, effective: pending-review, sourced_items: 3, minutes: 2}
start: "17:38"
end: "17:40"
branch: muse/sz-jobs
---

# N-448 CODE B009 observe — JSON text matches intended; CODE scripts absent here (read-only text, no code run)

ARC intended: dimension-ladder opening → 1D, one number per word. B009.md concepts: TEACHES C006-010-4 (one number per word), C006-010-5 (canoe 2 · yacht 4 · galleon 8), C006-010-7 (camera push to top-down tray); SETS UP name tag B011, size order, galleon era break B017–B020. 13-arrow local space not yet in play at B009 — nothing to count.

Preflight: PARTIAL — B009.md + b006-010 JSON text reachable and read; the CODE row's primary scripts are not in this checkout, so code-vs-JSON audit is SKIP, not faked.

3 load-bearing claims, 0 duplicates:
1. **JSON node matches intended narration/picture text.** `sz-jobs/section-zero/jobs/jobs/J0118-values-merge/work128/sc/section-zero/b006-010.json:201-259`: B009 "One number for every word", 38.578–46.112, narration "…One number for every word. Say canoe is two, yacht is four, and galleon is eight.", on_screen_text [canoe, yacht, galleon, 2, 4, 8], layers camera-room/camera-props push "down onto the tray" + teaching "2, 4 and 8 appear under them". Decision: text-level intended match; but every field is flagged "draft: needs Hadi", status "awaiting Hadi review", and this JSON is a J0118 work128 copy — not proof of canonical/live state.
2. **CODE primary absent — script audit SKIP.** CTX_JOBLIST row 2124 B009 CODE names `opening/axes/labels.py, opening/mix.py, opening/pages/render.py, opening/screen/render.py`; no `opening/` tree exists under `~/workspace/section-zero` (only stale staged copies under hidden_files). Also B009.md itself: `plan_ready: no — missing: everything except concepts`, `sources_read: 0`, and its cited `plans/knowledge/concepts/B006-B010.md` is absent in this checkout. Decision: do not claim labels/mix/render code agrees with JSON until primary scripts sync; plan_ready stays no.
3. **Voice identity unverifiable from text.** B009 audio references `assets/opening/assets/one-number/voice-09.wav` + score-2, `sfx: []` ("no sound effects (Hadi, 2026-12-10)"), but the node carries no voice_mode/speaker field. Decision: Ravi-only identity cannot be passed from JSON text; needs clip audit by reviewer ≠ owner.

Gaps: primary CODE scripts, concepts source file, Hadi draft approval, voice identity, frames. Never self-reviewed; reviewer ravi pending-review.

STATS: `N-448,B009,CODE,17:38,17:40,2,3,3,0,0,0,0,pending-review,ravi,0,0,0,no,y,noema,noema,done-unreviewed,muse/sz-jobs,?`
