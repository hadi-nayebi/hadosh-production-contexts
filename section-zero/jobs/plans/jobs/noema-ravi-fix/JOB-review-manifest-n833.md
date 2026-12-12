---
id: N-833
beat: ALL
kind: REVIEW
owner: noema
reviewer: ravi
status: done-unreviewed
claims: 3
verified: 0
wrong: 0
duplicates: 0
gaps_closed: 0
plan_ready: no
---

# N-833 REVIEW manifest n823 draft vs N-819 step 0

Independent recompute (Python, this run) of `manifest-n823-draft.json`
against `JOB-review-applyorder-n819.md` claim 1 step 0 and
`apply-manifest-n783.json`. Review only — no apply, no self-PASS;
reviewer Ravi. Local file only; parent handles shared GitHub/HQ
(local = not done until pushed).

## Claim 1 — step 0 membership exactly as specified: PASS on paper

N-819 step 0 required: n778 in at rank 3, n759 superseded/
do-not-apply, counts 21→22 / 11→12. Draft delivers all three:
`patch-B015-twice-n778.json` rank 3, 5,143 B, 5 ops, sha256
`a3e8ff0f…63ef`, precondition field carrying Ravi review + player
frames 78.912/79.5/80.9/81.1s; `patch-B015-twice-n759.json` rank
null, `superseded:true`, `superseded_by` n778,
`do_not_apply_separately:true`. Diff vs n783 manifest: exactly
these two entries changed, nothing else — no silent drift.

## Claim 2 — counts, hashes, sequence recomputed clean

Declared = actual: patch_count 22, ranked_count 6,
superseded_count 12. Disk: 22 `patch-*.json`, 0 unlisted, 0
missing; all 22 byte lengths + sha256 match disk, 0 bad. Ranked
set = n742(1), n743+n762(2, atomic), n778(3), n765(4), n741(5),
matching N-819 order 1–5; `apply_sequence` re-pointed
n759→"N-778 (replacing N-759, superseded/do-not-apply)".
Flags safe: `applied:false`, `draft_only:true`,
`do_not_apply:true`, `supersedes_manifest: apply-manifest-n783.json`.

## Claim 3 — verdict: ratifiable draft, still not plan_ready

Minor, non-blocking: only n778 carries a `preconditions` field;
n765 listen-gate and n741 regenerate/4+4 gates live only in
`apply_sequence` text — Ravi may want them as fields before
ratifying, else a blind sequential applier could skip them.
Step 0 gate is closed on paper only: B007 ruling, n765 listen,
n741 decisions, and post-apply 41/41 player voice audit all
remain; live strict voice still hard FAIL. gaps_closed 0,
verified 0, plan_ready no — Ravi ratifies/regenerates, then
integrates 0→1→2 per N-819.
