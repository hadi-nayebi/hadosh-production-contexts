---
id: N-823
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

# N-823 CODE manifest membership regen draft (per N-819 step 0)

Draft only — NO apply. Output: `manifest-n823-draft.json`, regenerated
from `apply-manifest-n783.json` per N-819 claim 1 step 0 / N-810 claim 3.
Ravi ratifies/regenerates before any apply; `applied:false`,
`draft_only:true`, `do_not_apply:true` in the draft. Local file only —
not yet shared/pushed (parent handles shared GitHub/HQ).

## Claim 1 — n778 in at rank 3, n759 out

`patch-B015-twice-n778.json` entered at `apply_order_rank:3`
(5,143 B, 5 ops, sha256
`a3e8ff0f6095023754288bd0671d539356cbb82d2563a500c337ffe1eae963ef`,
matching N-810), role apply-replacing-n759, precondition Ravi
review/apply + player frames 78.912/79.5/80.9/81.1s (N-819 claim 2).
`patch-B015-twice-n759.json` demoted: rank null, `superseded:true`,
`superseded_by: patch-B015-twice-n778.json`,
`do_not_apply_separately:true` — applying stale n759 is the own-goal
N-819 warns against. `apply_sequence` re-pointed n759→n778.

## Claim 2 — counts corrected, hashes verified

`patch_count` 21→22 (= 22 `patch-*.json` on disk, 0 unlisted, 0
missing), `superseded_count` 11→12, `ranked_count` stays 6
(n742, n743, n762, n778, n765, n741). Python recompute: all 22
entries' byte lengths and sha256 match disk; JSON parses. No other
entry changed — membership was the only drift (N-810).

## Claim 3 — verdict: draft ready for Ravi, nothing applied

This closes the N-810 membership gate on paper only. Still not
blind-sequential and not plan_ready: n742 apply-first-noop,
n743+n762 atomic (B007 ruling pending), n765 post-listen, n741 last
with hashes/timings regenerated after prior patches; live strict
voice remains hard FAIL until Ravi integrates and the 41/41 player
audit exists. gaps_closed 0, verified 0 — reviewer Ravi, not self.
