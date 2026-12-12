---
id: N-792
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

# N-792 CODE ALL apply-manifest verify (N-783)

No apply; `integrated/` untouched. Python recompute only.
Ravi-only: zero non-Ravi, one clip = hard FAIL — nothing here PASSes it.

## Claim 1 — all 21 listed patches match sha256 / bytes / ops

Recomputed sha256 + byte length + ops (per each entry's `ops_basis`,
incl. dotted `captions.entries`=35, `clip_voices_patch` keys=5,
single-object before/after=1 x2, snippet top-level voice keys
`voice-b021..b025-ravi`=5) for every entry in
`apply-manifest-n783.json`: **21/21 sha256 match, 21/21 bytes match,
21/21 ops_count match, 0 mismatches.** `patch_count:21`,
`ranked_count:6`, `superseded_count:11` all equal recomputed counts;
no duplicate or missing listed files.

## Claim 2 — superseded / rank flags internally correct as written

- Ranked (6, ranks 1-5): n742(1) → n743+n762(2, merged) → n759(3) →
  n765(4) → n741(5); **no ranked file is flagged superseded.**
- Superseded-by-n743 flags (10) exactly equal n743's own
  `source_files` list — none extra, none missing.
- n746 superseded_by n759 matches n759's own
  `"supersedes":"patch-B015-twice-n746.json"`.
- 4 unranked/unflagged (B011-015, B075-colours-n717,
  broken-refs-n753, snippet-B021-025) match `not_in_n773_order`.

## Claim 3 — DEFECT (stale): n778 missing; ranked n759 now superseded

`patch-B015-twice-n778.json` is **absent** from manifest + N-783 doc
(0 hits for `n778` in either): 22 `patch-*.json` on disk vs 21 listed.
It declares `"supersedes":"patch-B015-twice-n759.json"`, 5 `ops`,
5143 bytes, sha256
`a3e8ff0f6095023754288bd0671d539356cbb82d2563a500c337ffe1eae963ef`.
Timing explains it, does not cure it: manifest mtime 00:12:31 UTC,
n778 patch 00:13:13 UTC (2026-12-12) — n778 landed ~42s after N-783.
**As of now the manifest is wrongly ranked if applied:** rank-3 n759
must be flagged superseded_by n778 / do-not-apply, n778 slotted at
rank 3 (superseded_count 11→12, patch_count 21→22), and n741-last
regeneration note re-pointed from n759 to n778. Ravi to regenerate /
ratify; do not apply from N-783 as-is. plan_ready no, gaps_closed 0.
