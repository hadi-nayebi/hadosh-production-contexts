---
id: N-862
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

# N-862 CODE manifest verify redo (N-858 incomplete)

Redo verification of N-850. Sources read this run:
`hidden_files/ravi-fix/JOB-code-manifest-n850.md` and
`manifest-n850-draft.json` in same directory. No git, no apply.

## Claim 1 — manifest file is valid JSON, size/hash match N-850

Python `json.load` succeeds. Byte size 14998, sha256
`90e4b6cfded81ac2f7d635bec148d20bf4c519b7a39c122f1933aa75e7cb7547`
— exactly as cited in N-850. Top-level type dict, top keys:
`id, beat, kind, owner, reviewer, status, applied, source_order,
generated, patch_count, ranked_count, superseded_count,
not_in_n773_order, apply_sequence, patches, supersedes_manifest,
draft_only, do_not_apply, note` (19 keys).

## Claim 2 — header/counts and fail-closed flags match N-850

`id:N-850`, `applied:false`, `draft_only:true`, `do_not_apply:true`,
`patch_count:22`, `ranked_count:6`, `superseded_count:12`,
`supersedes_manifest:manifest-n823-draft.json`,
`source_order` extended with `JOB-code-manifestfields-n840.md claims 1-3`.
`patches` length 22, `apply_sequence` length 5,
`not_in_n773_order` length 4.

## Claim 3 — N-840 preconditions present, unmet, verdict unchanged

`patch-voice-gaps-n765.json`: preconditions
`n765-listen-head, n765-listen-b032, n765-base-hash`,
`preconditions_met:false`, matching `apply_blocked_until`.
`patch-captions-root-n741.json`: preconditions
`n741-order-last, n741-regenerate, n741-decisions, n741-gates`,
`preconditions_met:false`, matching `apply_blocked_until`.
Nothing applied; still not plan_ready pending Ravi ratify/regenerate,
listen/decisions/gates, and player audit. gaps_closed 0, verified 0 —
reviewer Ravi, not self.
