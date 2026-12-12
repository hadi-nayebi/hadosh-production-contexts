---
id: N-801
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

# N-801 CODE ALL manifest gate (from N-792)

No apply; nothing integrated. Python sha256 recompute, apply-ready only:
manifest-ranked (`apply_order_rank` set), not superseded, not
`do_not_apply_separately` in `apply-manifest-n783.json`.
Ravi-only: zero non-Ravi, one clip = hard FAIL — this gate does not PASS it.

## Claim 1 — content drift: none in the 6 manifest apply-ready patches

6/6 sha256 match manifest, 6/6 byte lengths match:

| rank | file | bytes | sha256 match |
|---|---|---|---|
| 1 | patch-root-include-n742.json | 1245 | yes |
| 2 | patch-B001-035-consolidated-n743.json | 41276 | yes |
| 2 | patch-consolidated-fix-n762.json | 4420 | yes |
| 3 | patch-B015-twice-n759.json | 3532 | yes |
| 4 | patch-voice-gaps-n765.json | 17171 | yes |
| 5 | patch-captions-root-n741.json | 10230 | yes |

## Claim 2 — membership drift: GATE FAIL, rank 3 is stale

22 `patch-*.json` on disk vs manifest `patch_count:21`; 0 listed files
missing; sole unlisted file is `patch-B015-twice-n778.json`
(5143 bytes, 5 ops, sha256
`a3e8ff0f6095023754288bd0671d539356cbb82d2563a500c337ffe1eae963ef`,
matching N-792). Its own field declares
`"supersedes":"patch-B015-twice-n759.json"`, so manifest rank-3 n759 is
no longer apply-ready despite its hash matching. Corrected apply-ready
set is still 6, with n778 swapped in at rank 3 — but n778 has no
manifest entry to gate against, so it cannot pass this gate as written.

## Claim 3 — verdict: DO NOT APPLY from N-783 manifest as-is

Hash integrity passes; membership/ranking fails. Before any apply, Ravi
to regenerate/ratify manifest: `patch_count` 21→22,
`superseded_count` 11→12, n759 flagged superseded_by n778 /
do-not-apply, n778 entered at rank 3, n741-last regeneration note
re-pointed n759→n778. Even then not blind-sequential: n742 is
apply-first-noop, n762 merges into n743 (not sequential), n765 is
post-listen, n741 is apply-last with hashes/timings regenerated.
Manifest `applied:false` unchanged. plan_ready no, gaps_closed 0.
