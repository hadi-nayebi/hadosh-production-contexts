---
id: N-456
row: CTX-CODE-B017
beat: B017
family: CODE
stage: observe
status: done-unreviewed
owner: noema
updated: "2026-12-11 17:42 EST"
attempts: 1
report: JOB-ctx-code-b017-n456.md
review: {reviewer: ravi, ok: 0, wrong: 0, effective: pending-review, sourced_items: 3, minutes: 3}
start: "17:39"
end: "17:42"
branch: muse/sz-jobs
---

# N-456 CODE B017 observe — plan/apply text matches intended; canonical JSON absent here (read-only text, no code run)

ARC intended: ARC-2, 1D size line; era is a second property with nowhere to go on the one-number line, setting up another direction. 13-arrow local space not yet in play — B017's two era-travel wings are opposed travel indicators, must stay neutral/full-shape, never read as a chosen local-space direction. Ravi-only: no voice identity is provable from any text read here; one non-Ravi clip in Ravi-only mode is a hard FAIL. json_writes=0.

Preflight: PARTIAL — `sz-jobs/section-zero/jobs/plans/context/B017.md`, `jobs/b016-020/INSTRUCTION.md`, and `jobs/b016-020/apply_pln_b016_020.py` (385 lines, read as text only, never run) are reachable. The canonical scene JSON (`system/scenes/section-zero/b016-020.json`, per EXE-J0005) and the J0118 work128 copy (which has b006-010/b036-040 but no b016-020) are both absent in this checkout, so code-vs-live-JSON audit is SKIP, not faked. Claims are new vs N-437 (W: rest gap, verification transfer, shadow inventory) and N-229; duplicates=0. plan_ready=no.

3 load-bearing claims, 0 duplicates:
1. **B017's own context file is a stub; its cited source is absent.** B017.md: "stub — CPT only; full C pass not yet run", `plan_ready: no`, `passes_done: 0`, `sources_read: 0`, only "TEACHES C016-020-2 · RELIES ON C016-020-1 · SETS UP B018 test" citing `plans/knowledge/concepts/b016-020.md` — no such file in this checkout. Decision: CODE cannot be checked against a beat-level intended spec from sz-jobs alone; INSTRUCTION.md (a B016–B020 stretch plan) is the only intended-text available, and it is stretch-scoped, not B017-scoped.
2. **Apply-script text matches INSTRUCTION decisions for B017, but every assert targets the absent JSON.** INSTRUCTION D8/D9-pulse: keep B017 wing opening, wings close/reopen around trials at full shape (no 0.554 shrink/stretchY stub), `pulse-guide-b017` peak 95.842 on "this SIZE line" (onset 95.862) replacing deleted `era-reading-groove`/`era-groove-reflection`, and no pulse on "GALleon" (92.187) because the date tag drop is already the event (S4 one-event-per-mention). Script mirrors this: DEL4 includes `era-reading-groove`, `era-groove-reflection`; steps rewrite `era-travel-left/right` stretch keys (keep t≤95.3, append close/reopen keys) and delete leaf flutter/shadow keys at `closing-era`. Decision: text-level intended match only — the script's OLD-value asserts and idempotency ("second run must be a no-op") are unverifiable until b016-020.json syncs; do not claim the live fragment carries these values.
3. **Time-base split is the silent-failure trap for any B017 CODE edit.** INSTRUCTION §0: node tracks/cues inside `teaching` use teaching-local time (real − 3.5667 for real 82.23–97.65, covering B017), while signals and audio use real film time; clock ramps A–C deliberately leave voice sync untouched because audio is film-time. Decision: a CODE patch that keys a B017 cue in film time (or vice versa) misplaces it by ~3.57s with no assert failure; PLAN/VERIFY must state the base per key, and Ravi-take onsets (film time) must never be pasted into teaching-local tracks unconverted. Voice identity likewise absent from all text read — needs clip audit by reviewer ≠ owner.

Gaps open: canonical b016-020.json, concepts source, live fragment values, Ravi clip identity/onsets, frames; plan_ready=no. Reviewer ravi, pending-review, never self-reviewed, no fake effective.

STATS: `N-456,B017,CODE,17:39,17:42,3,3,3,0,0,0,0,pending-review,ravi,0,0,0,no,y,noema,noema,done-unreviewed,muse/sz-jobs,?`
