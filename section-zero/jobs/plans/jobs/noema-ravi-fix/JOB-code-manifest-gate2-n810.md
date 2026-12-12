---
id: N-810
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

# N-810 CODE ALL manifest gate recheck (from N-801)

No apply; nothing integrated. Python sha256 recompute, apply-ready only:
manifest-ranked (`apply_order_rank` set), not superseded, not
`do_not_apply_separately` in `apply-manifest-n783.json` (still the sole
manifest on disk). Ravi-only: zero non-Ravi, one clip = hard FAIL —
this gate does not PASS it.

## Claim 1 — content drift: none, unchanged since N-801

6/6 sha256 match manifest, 6/6 byte lengths match; all 21 listed
patches also hash-match (0 drift):

| rank | file | bytes | sha256 match |
|---|---|---|---|
| 1 | patch-root-include-n742.json | 1245 | yes |
| 2 | patch-B001-035-consolidated-n743.json | 41276 | yes |
| 2 | patch-consolidated-fix-n762.json | 4420 | yes |
| 3 | patch-B015-twice-n759.json | 3532 | yes |
| 4 | patch-voice-gaps-n765.json | 17171 | yes |
| 5 | patch-captions-root-n741.json | 10230 | yes |

## Claim 2 — membership drift: GATE FAIL persists, rank 3 still stale

22 `patch-*.json` on disk vs manifest `patch_count:21`; 0 listed files
missing; sole unlisted file still `patch-B015-twice-n778.json`
(5143 bytes, 5 ops, sha256
`a3e8ff0f6095023754288bd0671d539356cbb82d2563a500c337ffe1eae963ef`,
unchanged). Its `"supersedes":"patch-B015-twice-n759.json"` still makes
manifest rank-3 n759 not apply-ready despite its hash matching. No new
manifest has landed since N-801, so corrected set (n778 swapped in at
rank 3, still 6) remains ungateable as written.

## Claim 3 — verdict: DO NOT APPLY from N-783 manifest as-is

Hash integrity passes; membership/ranking fails, identical to N-801.
Before any apply, Ravi to regenerate/ratify manifest: `patch_count`
21→22, `superseded_count` 11→12, n759 flagged superseded_by n778 /
do-not-apply, n778 entered at rank 3, n741-last regeneration note
re-pointed n759→n778. Even then not blind-sequential: n742 is
apply-first-noop, n762 merges into n743 (not sequential), n765 is
post-listen, n741 is apply-last with hashes/timings regenerated.
Manifest `applied:false` unchanged. plan_ready no, gaps_closed 0.
