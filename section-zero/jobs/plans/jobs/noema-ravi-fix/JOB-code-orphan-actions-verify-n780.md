---
id: N-780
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

# N-780 CODE ALL — verify N-775 orphan actions vs integrated/

Method: python3 os/re/difflib over `integrated/` root
`section-zero-b001-035.final.json` (613,153 B) + 7 chunks
`section-zero/b*.json`. No files moved/deleted.

## 1. chips-b031-035/ WIRE→DELETE — ⚠️ GATE UNSAFE AS WORDED
Confirmed: 16 files, 179,340 B; 14 webp listed in N-775 all present
under `chips-b031-035/assets/opening/muse/final/`; `assets/opening/`
absent; `layout.json` 10,341 B + `layout-proof-1280x720.png` 96,123 B,
0 refs root+chunks. Sole copy → do-not-delete-before-wire correct.
CORRECTION: root srcs are ALREADY wired — 14×
`"assets/opening/muse/final/chip-*.webp"` srcs + 14× mapping notes
= 28 `assets/opening/muse/final/chip-` occ; chunks 0. The 28
`chips-b031-035` occ are NOT srcs: 14 provenance notes each containing
`JOB-chips-b031-035` + `integrated/chips-b031-035 mirror`.
So "repoint root's 28 occ / confirm 0 remaining refs" is wrong:
no repoint needed, and forcing 0 refs would erase provenance notes.
Safe action: copy 14 webp to `assets/opening/muse/final/` (srcs then
resolve as-is), player-verify, then delete mirror; leave notes.

## 2. tilt-canoe/ DELETE-after-ruling — SAFE (gate correct)
Confirmed: 1 file, 614,250 B; `tilt-canoe`/`tilt-snap` 0 refs
root+chunks (also 0 in all integrated JSON except itself).
Not identical to root — deletion loses variant, ruling gate required.
Minor count diff: N-775 "308 lines"; difflib unified = 288 +/− lines
(352 incl. context/headers). Does not affect gate.

## 3. assets/ KEEP — SAFE / CORRECT
Confirmed: 21 files, 15,925,274 B, B011–B031_ravi.wav contiguous;
`placeholder-ravi` root 0, chunks 6/4/5/5/5/6/11 = 42. Wired, not
orphan. No action.

## Verdict
3 claims checked: KEEP safe, DELETE-after-ruling safe,
WIRE→DELETE safe only with corrected gate above (copy-only, no
repoint, no zero-ref provenance purge). Awaiting Ravi; plan_ready no.
