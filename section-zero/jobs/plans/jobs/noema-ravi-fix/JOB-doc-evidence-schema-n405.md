---
id: N-405
row: DOC-EVIDENCE-SCHEMA
beat: ALL
family: DOC
stage: observe
status: done-unreviewed
owner: noema
updated: "2026-12-11 17:33 EST"
attempts: 1
report: JOB-doc-evidence-schema-n405.md
review: {reviewer: ravi, ok: 0, wrong: 0, effective: pending-review, sourced_items: 3, minutes: 3}
start: "17:30"
end: "17:33"
branch: muse/sz-jobs
plan_ready: no
---

# N-405 DOC evidence-tuple schema — fixing N-396 false passes (read-only grep/read, no code run)

ARC: ALL — method/schema only; no beat/picture/voice claimed, nothing adopted or validated by this pass. Source: JOB-doc-crit-condense-n396.md (3 false passes in N-381/N-382). Proposal for Ravi to adopt/amend/reject; until a checker implements it, tuples are auditable paperwork, NOT verified/effective. Max 3 claims:

## Schema (frontmatter, one tuple per load-bearing claim, ≤3 claims/job)

```yaml
evidence:
  - claim_id: c1            # c1|c2|c3; every load-bearing claim needs ≥1 tuple
    kind: primary|inherit|clock|visible|voice|effect
    source: {path: <exact path>, base: <commit|pkg-version>, hash: <sha256-prefix>,
             at: <file:line|node-id|clip-id>, beat_offset: <int|none>}
    observed: {<measured values only, kind-specific below>}
    expect: {<expected value>, tolerance: <number+unit|exact>}
    check: {method: grep|parse|render-frame|listen, by: <agent≠owner for review>,
            at: <ISO time>, result: pass|fail|skip}
    expires_on: [base_change, source_hash_change]   # any hit => result: stale
```

1. **Completeness is fail-closed — declaration without a tuple is FAIL, never pass (fixes N-396#1).** Missing/`null`/`?`/prose-only in any required field, a tuple with no `claim_id`, or a claim with no tuple ⇒ `result: fail` (or explicit `skip` + named missing path = BLOCKED, 0 claims). Kind-specific `observed` minima: `primary` = path@beat_offset + base + hash + file:line (right path, wrong offset/stale copy now mismatches); `inherit` = node-ids shown present-and-not-cleared in live root at beat time, not a declared subtree name; `clock` = `{source_clock, target_clock, conversion, voice_onset, measured_delta, residual}` with `residual ≤ tolerance` and conversion applied exactly once (double-applied −6.547s/+10.490s shows residual ≈ conversion, not ≈0; 0.269s drift fails any tolerance <0.269s — Ravi sets the number). Two claims citing identical `(path,at,hash)` count as 1 sourced item + 1 duplicate unless each names a distinct `observed` field.
2. **Observed state, not mentions — negative tests required (fixes N-396#2).** Keyword/mention counts (Preflight/duplicates/`nodes:{}`) are discovery aids, inadmissible as `observed`. `visible` requires state at beat mid-time: node-ids + opacity>0 + in-frame + not cleared, or non-empty rendered-frame reference — inert/offscreen/zero-opacity/instantly-cleared nodes fail despite non-empty JSON. `voice` in RAVI ONLY requires per-clip `{clip_id, hash, identity: ravi|non-ravi|unknown, method: listen}` for EVERY clip; `voices:{ravi:…}` fields alone fail, and `unknown` = hard FAIL (zero-vs-nonzero, per Hadi). `effect` requires `gap_id` with before/after state for gaps_closed, or `decision_id: old→new` for decision-changed; worker-asserted trivial/split-claim effects without those ids score `effective: no`.
3. **Review, expiry, and reporting cannot launder check-pass into progress (fixes N-396#3).** `check.by ≠ owner` for any pass that counts; `reviewer ≠ owner`, `plan_ready` reviewer-set only. Any `expires_on` hit (base/hash/clock-source change) flips tuples to `stale` and the job back to pending-review — a signed tuple never silently survives a file change. Dashboard/TLDR must report three separate numbers — check-pass, verified_ok/wrong, oldest pending-review age — and lead with verified/wrong + review age; citing tuple/check compliance alone is a reporting-layer false pass. No expiry/escalation age is set here: Ravi rules the threshold, or pending-review remains structural (plan_ready 0) and must be stated as such.

Gaps: Ravi adoption + tolerance + review-age threshold + checker implementation all OPEN; none closable by this DOC pass. plan_ready=no, gaps_closed=0, json_writes=0. Never self-reviewed; reviewer ravi pending-review.

STATS: `N-405,ALL,DOC,17:30,17:33,3,3,3,0,0,0,3,pending-review,ravi,0,0,0,no,y,noema,noema,done-unreviewed,muse/sz-jobs,?`
