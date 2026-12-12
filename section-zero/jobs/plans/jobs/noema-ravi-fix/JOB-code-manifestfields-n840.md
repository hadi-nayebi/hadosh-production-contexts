---
id: N-840
beat: ALL
kind: CODE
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

# N-840 CODE manifest precondition fields draft (n765 / n741)

Draft only — NO apply, manifest not edited. Sources read this run:
`manifest-n823-draft.json` patches[5]/[6], `JOB-code-voice-gaps-fix-n765.md`
+ `patch-voice-gaps-n765.json`, `JOB-code-captions-patch-n741.md` +
`patch-captions-root-n741.json`, `JOB-code-manifest-n823.md`.
Local file only — parent handles shared GitHub/HQ push.

## Claim 1 — gap: both entries encode their gate only in free text

n765 entry (rank 4, 17,171 B, sha256 `1a87c532…c8e`, 40 entries) has
`apply_role:"apply-post-listen-per-n773"` and n741 entry (rank 5,
10,230 B, sha256 `2c05bcdb…69c`, 35 caption entries) has
`apply_role:"apply-last-regenerate-hashes-timings"`. Neither has any
machine-checkable precondition field, so a scripted applier reading the
manifest alone would apply both unconditionally once rank order is
reached — the listen gate (n765) and regenerate/decisions gate (n741)
live only in the patch files / job docs. Proposed common fields per
ranked entry, fail-closed by default:

```json
"preconditions": [{"id":"<slug>","kind":"listen|decision|regenerate|hash|order",
  "blocking":true,"status":"unmet","checked_by":"ravi",
  "evidence_required":"<exact artifact>","on_fail":"do_not_apply"}],
"apply_blocked_until": ["<precondition ids>"],
"preconditions_met": false
```

Rule: applier must refuse while any `blocking:true` precondition is not
`status:"met"` with `evidence_required` present; missing field = unmet,
never assumed met. Owner (noema) cannot set `met` — reviewer ravi only.

## Claim 2 — n765 precondition values (voice-gaps, rank 4)

```json
"preconditions":[
 {"id":"n765-listen-head","kind":"listen","blocking":true,"status":"unmet",
  "checked_by":"ravi","evidence_required":"player listen 23.2-23.9s: voice-006 tail ends before voice-07 start 23.565",
  "on_fail":"flip that trim to hold + shift next start; do not trim"},
 {"id":"n765-listen-b032","kind":"listen","blocking":true,"status":"unmet",
  "checked_by":"ravi","evidence_required":"player listen 198.6-210.8s: 4 B032 tails end before next starts (201.155/203.75/206.27/208.79); voice-b032-05 spill to 210.79 confirmed trailing silence",
  "on_fail":"flip audible-tail trims to hold + shift next; do not trim"},
 {"id":"n765-base-hash","kind":"hash","blocking":true,"status":"unmet",
  "checked_by":"ravi","evidence_required":"recompute patch sha256 == 1a87c5329d2cf3000aa3b764b25c76c2cd5108d956537333bd50639712356c8e and base chunks unchanged since N-765 parse",
  "on_fail":"regenerate entries from current integrated chunks; do not apply stale times"}],
"apply_blocked_until":["n765-listen-head","n765-listen-b032","n765-base-hash"],
"preconditions_met":false
```

Covers exactly the 5 gated trims / 3 holds / 32 none in N-765 claim 3;
no trim is script-appliable on JSON evidence alone.

## Claim 3 — n741 precondition values (captions root, rank 5, last)

```json
"preconditions":[
 {"id":"n741-order-last","kind":"order","blocking":true,"status":"unmet",
  "checked_by":"ravi","evidence_required":"ranks 1-4 (n742,n743+n762,n778,n765) applied or explicitly waived by ravi",
  "on_fail":"do_not_apply"},
 {"id":"n741-regenerate","kind":"regenerate","blocking":true,"status":"unmet",
  "checked_by":"ravi","evidence_required":"35 caption entries regenerated post-prior-patches: beat start/end + caption_sha256[0:16] recomputed, 35/35 non-null, caption==narration rechecked; take id/hash + base commit supplied (owed per N-741 claim 2, not invented)",
  "on_fail":"do_not_apply stale hashes/timings"},
 {"id":"n741-decisions","kind":"decision","blocking":true,"status":"unmet",
  "checked_by":"ravi","evidence_required":"ravi rulings: render source written.caption vs narration; per-clip split (B032/B033); player reads root captions at all; style/default",
  "on_fail":"captions.enabled stays false"},
 {"id":"n741-gates","kind":"hash","blocking":true,"status":"unmet",
  "checked_by":"ravi","evidence_required":"4 fail-closed gates in patch verification_gates_fail_closed pass in order (root validator, text==take==locked script, ear/ASR coverage, in-player render; Hadi listen final)",
  "on_fail":"captions.enabled stays false"}],
"apply_blocked_until":["n741-order-last","n741-regenerate","n741-decisions","n741-gates"],
"preconditions_met":false
```

Verdict: draft ready for Ravi to ratify/merge into the regenerated
manifest (with N-823 membership fix); until then both patches remain
do-not-apply, `applied:false` unchanged, gaps_closed 0, plan_ready no.
No self-review.
