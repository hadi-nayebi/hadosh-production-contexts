---
id: N-850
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

# N-850 CODE manifest n823 fields patch draft (add N-840 preconditions)

Draft only — NO apply. Output: `manifest-n850-draft.json` (14,998 B,
sha256 `90e4b6cfded81ac2f7d635bec148d20bf4c519b7a39c122f1933aa75e7cb7547`),
derived programmatically from `manifest-n823-draft.json` +
`JOB-code-manifestfields-n840.md` claims 1-3. Local file only — parent
handles shared GitHub/HQ push. `applied:false`, `draft_only:true`,
`do_not_apply:true` retained; `supersedes_manifest` re-pointed to
`manifest-n823-draft.json`, `source_order` extended with N-840.

## Claim 1 — only the two N-840 entries changed

Diff vs N-823: exactly 2 of 22 patch entries differ —
`patch-voice-gaps-n765.json` (rank 4) gains N-840 claim 2's 3
preconditions (`n765-listen-head`, `n765-listen-b032`,
`n765-base-hash`) and `patch-captions-root-n741.json` (rank 5) gains
claim 3's 4 (`n741-order-last`, `n741-regenerate`, `n741-decisions`,
`n741-gates`), each with matching `apply_blocked_until` and
`preconditions_met:false`. All 7 are `blocking:true`,
`status:"unmet"`, `checked_by:"ravi"` — fail-closed per N-840 claim 1;
noema set none to met. Membership, ranks, roles, superseded flags
(12), counts (22/6/12) and `apply_sequence` untouched.

## Claim 2 — carried-forward hashes still verify

Recompute this run: all 22 entries' byte lengths and sha256 match
the patch files on disk (0 mismatches), including n765
`1a87c532…c8e` and n741 `2c05bcdb…69c` cited inside the new
preconditions. Output JSON re-parses. Note: n778's pre-existing
`preconditions` remains a free-text string (N-823), unlike the new
structured lists — left as-is, Ravi may normalize it to the N-840
schema when ratifying; not silently rewritten here.

## Claim 3 — verdict: draft ready for Ravi, nothing applied

A scripted applier reading this draft must now refuse ranks 4-5
until Ravi marks each blocking precondition met with its
`evidence_required` present. Still not plan_ready: Ravi
ratify/regenerate, n743+n762 atomicity/B007 ruling, n765 listen,
n741 regenerate/decisions/gates, and the 41/41 player audit all
remain open. gaps_closed 0, verified 0 — reviewer Ravi, not self.
