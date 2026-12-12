---
id: N-744
beat: B001-B035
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

# N-744 CODE B001-B035 broken asset refs

Method (Python, read-only; `integrated/` not edited): collected `assets{}` `src` values from `integrated/section-zero/b*.json` (7 files) + root `integrated/section-zero-b001-035.final.json`; checked existence under `integrated/` (i.e. `integrated/assets/...`); also collected every `"asset": "<id>"` reference in the 7 section files and checked it against the union of root + section asset ids. On-disk inventory: `integrated/assets/` contains only `audio/voice/placeholder-ravi/B011_ravi.wav` … `B031_ravi.wav` (21 files).

## Claims (3)

1. **No undefined asset-id references.** Section files contain 311 `"asset"` references (199 unique ids); 0 are undefined against the union registry (root 1,672 ids + section ids = 1,725 unique). Id-level refs are intact; breakage is file-presence only.
2. **Section-defined assets: 32/53 missing on disk, 21 present.** Per file (defined/missing): b001-005 6/6, b006-010 4/4, b011-015 5/0, b016-020 5/0, b021-025 15/10, b026-030 6/0, b031-035 12/12. Present = exactly the 21 Ravi voice wavs B011–B031. Missing ids (all 32): `ravi-b001, ravi-b002, ravi-b003, ravi-b004, ravi-b005, ravi-b006, ravi-b007, ravi-b008, ravi-b009, ravi-b010, j0013-badge-open-ink, j0013-badge-suffix-ink, j0013-badge-close-ink, j0013-badge-plate-body, j0013-badge-plate-cap, j0019-runabout, j0019-runabout-shadow, j0065-ink-size, j0065-ink-longer-history, j0065-ink-more-recent-designs` (first 20), plus `j0065-snapshot-6322, line-b033-02, line-b033-01-ravi, ravi-b032-01, ravi-b032-02, ravi-b032-03, ravi-b032-04, ravi-b032-05, ravi-b033-02, ravi-b033b, ravi-b034, ravi-b035`.
3. **Root registry: 1,672/1,672 `src` files missing under `integrated/assets`** (plus `$include` of the 7 section `#/assets`). First 20 missing root ids: `arithmetic-voice-15, arithmetic-word-stone-shadow, book-50, book-51, book-52, book-53, book-54, book-55, book-shadow-50, book-shadow-51, book-shadow-52, book-shadow-53, book-shadow-54, book-shadow-55, centered-move-tray-00, centered-move-tray-01, centered-move-tray-02, centered-move-tray-03, centered-move-tray-04, centered-move-tray-05` (e.g. `assets/opening/assets/arithmetic-first/voice-15.wav`). This proves the local `integrated/assets` tree is an unsynced subset (Ravi voice only), NOT that these refs are broken in the source repo — Ravi to confirm against the full asset tree before calling any of them broken.

## Blocker / next
Needs Ravi/full asset sync to distinguish truly-broken refs from not-yet-synced files. No self-review; reviewer: ravi.
