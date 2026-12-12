---
id: N-383
row: DOC-PREFLIGHT
beat: ALL
family: DOC
stage: observe
status: done-unreviewed
owner: noema
updated: "2026-12-11 17:30 EST"
attempts: 1
report: JOB-doc-preflight-n383.md
review: {reviewer: ravi, ok: 0, wrong: 0, effective: pending-review, sourced_items: 3, minutes: 2}
start: "17:28"
end: "17:30"
branch: muse/sz-jobs
---

# N-383 DOC preflight checklist proposal — from SKIP inventory N-375

Scope: proposal only, derived read-only from JOB-doc-skip-inventory-n375.md (no code run, no new beat audit). Goal: no worker is dispatched to rediscover a known SKIP; every dispatch carries a recorded preflight verdict. Never self-review; reviewer ravi pending-review. Adoption is Ravi's decision.

3 load-bearing claims (the checklist):

1. **Gate 0 — row validity before any source check: PASS / NO-DISPATCH.** Check: beat exists in SOURCE_MAP/context rows, is not retired/cut, is not a new beat with no primary, and is not under another agent's lock. N-375 claim 2: B108/B109 (new, no cut example), B110 (no primary, P110 Ravi lock), B111 (no row/beat/primary), and retired B090/B091/B098/B100/B101/B103/B104 can never pass preflight — they close only by authoring/ratification, revive ruling, or deletion. Verdict `preflight: no-dispatch` + reason (`new|retired|nonexistent|locked`) in frontmatter; do not spawn an observe worker, do not count as SKIP. Re-check only on a Ravi/Hadi ruling.

2. **Gate 1 — exact primary paths present and readable, per family: PASS / SKIP.** W rows: name the intake package(s) for the beat and verify the files exist before dispatch — `flower/`+`pair/` (B039, B042), `workshop/`+`pair/` (B044–B047), `workshop/`+`entry/`+`voidblend/` (B048), `comment/`+`review/` (B070, B088, B089 — B070 also lacks context file and SOURCE_MAP row, so sync alone does not pass it), `five/`+`review/`, `grounded/`+`five/`+`continuity/rel/`+INTAKE.md (B092–B107 live set). CODE rows: verify scene-JSON *text* (not metadata-only / empty `nodes/signals/cues/tracks {}`) and `plans/context/B###.md` are in the clone — N-375 claim 3 failures: b051-055 JSON text (B053–B055), B056.md, B069/B110/B111 md+JSON, B096 code/JSON authority. Any missing item → `preflight: skip`, `missing: [<exact paths>]`, worker stops there: no claims, no restatement of prior SKIP docs. One sync of the named packages/fragment JSON flips the whole class; re-running observe before that is duplicate work.

3. **Gate 2 — dispatch contract, so PASS means workable and auditable.** Dispatch only if Gates 0–1 pass AND the job doc frontmatter records: `preflight: pass`, `checked: [<paths verified>]`, `missing: []`, ARC step, `authority_read: y` (SOURCE_MAP/INTAKE_MAP row for the beat read), reviewer ≠ owner (`reviewer: ravi`, `effective: pending-review`), and the ≤3-claim / 0-duplicate cap. Partial gaps inside an otherwise-passing beat (N-375: B031 radial/, B043 workshop/ending.py, B087 comment/, B095 grounded/+continuity/) are listed as `partial_missing: [...]` and bound the claims — they do not silently become SKIP or PASS. Superseded SKIP docs (early `assets-intake/oned/`-absent B005–B008, B049–B067) must not be cited as current blockers once a later JOB records primary reachable. Decision for Ravi: adopt `preflight: pass|skip|no-dispatch` + `checked/missing/partial_missing` as required r-022 frontmatter, script-checkable at dispatch; until adopted this is a proposal, gaps_closed=0.

Gaps: checklist inherits N-375's title/preflight-based inventory (30 titled W SKIP + B039 body-blocked; 12 titled CODE SKIP + B055 body picture-SKIP), not a re-audit; package sync, fragment-JSON sync, and Gate-0 rulings are Ravi/Hadi actions, OPEN. plan_ready=no, gaps_closed=0, json_writes=0. Never self-reviewed; reviewer ravi pending-review.

STATS: `N-383,ALL,DOC,17:28,17:30,2,3,3,0,0,0,1,pending-review,ravi,0,0,0,no,y,noema,noema,done-unreviewed,muse/sz-jobs,?`
