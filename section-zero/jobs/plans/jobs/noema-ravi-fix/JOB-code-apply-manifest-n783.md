---
id: N-783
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

# N-783 CODE ALL apply-package manifest

Manifest: `apply-manifest-n783.json`. No apply; `integrated/` untouched.
Ravi-only: zero non-Ravi, one clip = hard FAIL — nothing here PASSes it.

## Claim 1 — 21 patch-*.json inventoried with sha256 + ops count

`ops_basis` names the counted field (schemas differ; counts not directly
comparable — e.g. n753 `entries`=1704 audit rows, n741 `captions.entries`=35
but n773 counted 1 root write). Full hashes in manifest JSON.

| file | ops | basis | sha256[:16] | rank | superseded |
|---|---:|---|---|---|---|
| patch-root-include-n742.json | 0 | operations | b18fa4996312ad8e | 1 | - |
| patch-B001-035-consolidated-n743.json | 38 | patches | 40b46660797fa5f9 | 2 | - |
| patch-consolidated-fix-n762.json | 3 | ops | 72115dcb66522dc4 | 2 | - |
| patch-B015-twice-n759.json | 5 | proposed_patch | c52947b562fe0454 | 3 | - |
| patch-voice-gaps-n765.json | 40 | entries | 1a87c5329d2cf300 | 4 | - |
| patch-captions-root-n741.json | 35 | captions.entries (n773 counted 1 root write) | 2c05bcdb503058b5 | 5 | - |
| patch-B001-005-strict-n718.json | 5 | patches | 3b65fa82116987dc | - | patch-B001-035-consolidated-n743.json |
| patch-B006-009-strict-n724.json | 3 | patches | 7908e7e71ff0b8e3 | - | patch-B001-035-consolidated-n743.json |
| patch-B010-voice-n716.json | 1 | single-object patch (before/after) | 604f8499af663949 | - | patch-B001-035-consolidated-n743.json |
| patch-B011-012-015-strict-n725.json | 3 | changes | 4d325f5303a91d70 | - | patch-B001-035-consolidated-n743.json |
| patch-B011-015.json | 5 | clip_voices_patch keys | aafc083edec6028c | - | - |
| patch-B013-strict-n714.json | 2 | changes | 23221bde8a49a8ee | - | patch-B001-035-consolidated-n743.json |
| patch-B014-strict-n715.json | 1 | single-object patch (before/after) | ad41a83cd3fa07a1 | - | patch-B001-035-consolidated-n743.json |
| patch-B015-twice-n746.json | 3 | proposed_patch | d6b4e0fa3b5cdced | - | patch-B015-twice-n759.json |
| patch-B016-020-strict-n719.json | 5 | clips | 3b4cc866bfdc1c59 | - | patch-B001-035-consolidated-n743.json |
| patch-B021-025-strict-n720.json | 5 | changes | abda128e88bd37eb | - | patch-B001-035-consolidated-n743.json |
| patch-B026-030-strict-n721.json | 5 | patches | 9f149b09cab9c252 | - | patch-B001-035-consolidated-n743.json |
| patch-B031-035-strict-n722.json | 9 | patches | 6cb36ada14def1a2 | - | patch-B001-035-consolidated-n743.json |
| patch-B075-colours-n717.json | 14 | nodes | 44efdb09572c6bce | - | - |
| patch-broken-refs-n753.json | 1704 | entries | f4a2cd5da0364095 | - | - |
| patch-snippet-B021-025.json | 5 | top-level voice entries | a6d8e7e3ab2ba402 | - | - |

## Claim 2 — apply-order rank per n773 claim 3

N-742 rank1 (no-op) → N-743 rank2 merged with N-762 (rank2, patch-on-patch,
not sequential) → N-759 rank3 → N-765 rank4 post-listen → N-741 rank5 last
(hashes/timings regenerated after N-759+N-765). 6 files ranked 1–5.

## Claim 3 — superseded / do-not-apply-separately flags

- Explicit: N-746 superseded by N-759 (1).
- Consolidated: 10 source files of N-743 flagged superseded_by
  n743 (basis: n743 `source_files`) — applying them separately double-writes.
- Not in n773 order and not flagged superseded (4): patch-B011-015.json, patch-B075-colours-n717.json, patch-broken-refs-n753.json, patch-snippet-B021-025.json — Ravi ruling needed, do not slot in silently.
- Blockers from n773 stand (extend dry-run, missing asset/cue measure,
  Ravi rulings, listen gates). plan_ready no, gaps_closed 0.
