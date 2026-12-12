---
id: N-739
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

# N-739 CODE ALL root-include audit

Scope: `integrated/` top level only (`assets/`, `chips-b031-035/`, `section-zero/`, `section-zero-b001-035.final.json`, `tilt-canoe/`); root JSON = `integrated/section-zero-b001-035.final.json`; chunk files on disk = `integrated/section-zero/*.json`. Read-only; `integrated/` not edited. No self-review — reviewer: ravi.

## Claims (3)
1. On disk, 7 chunk files: `b001-005.json`, `b006-010.json`, `b011-015.json`, `b016-020.json`, `b021-025.json`, `b026-030.json`, `b031-035.json`.
2. Root JSON contains 56 `$include` values, all `section-zero/<chunk>#/...` (no non-chunk includes). Per chunk: b001-005:8, b006-010:9, b011-015:7, b016-020:7, b021-025:10, b026-030:8, b031-035:7. Per top-level section, each of beats/assets/cues/signals/tracks/audio includes all 7 chunks (7 each) and root includes all 7 (14 includes).
3. Missing-from-root chunks: **none** — every chunk present on disk is included in root; conversely no included chunk is absent from disk (no dangling chunk include).

## Method
Python `json` walk of root JSON collecting every `$include` (string or list), compared set-wise against `section-zero/*.json` filenames.
