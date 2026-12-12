---
id: N-791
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

# N-791 CODE B001-B035 broken-refs unfixable sample audit

Independent sample audit of N-781 (`JOB-code-broken-unfixable-n781.md`)
against primary `patch-broken-refs-n753.json` and live `integrated/`
(read-only; nothing applied, `integrated/` untouched).

Method: Python, `random.seed(791)`, `random.sample(unfixable, 30)` where
unfixable = `classification == "unfixable-from-integrated"` (1,690 of 1,704
entries; 14 fixable). For each sampled id checked
`integrated/<src>` existence and basename presence anywhere under
`integrated/` (46 files inventoried, matching patch summary
`integrated_inventory_files: 46`). Also recomputed N-781 category counts
from scratch.

## Sample result: 30/30 absent

All 30 sampled: path absent in `integrated/`, basename absent anywhere in
`integrated/`, `basename_candidates: []`, `stem_candidates: []`.
Sample composition: 27 `.webp`, 1 `.png`, 2 `.wav` — consistent with the
96.2% image / 3.7% audio split in N-781.

| # | id | src |
|---|---|---|
| 1 | `book-close-shadow-1061` | `assets/opening/assets/tabletop-polish/b008-close/book-close-shadow-1061.webp` |
| 2 | `book46` | `assets/opening/assets/tabletop-polish/book46.webp` |
| 3 | `cer-camera-galleon-31` | `assets/opening/ceramic-direction/assets/atlas/camera-galleon-31.webp` |
| 4 | `ravi-b032-01` | `assets/audio/voice/placeholder-ravi/B032-01_ravi.wav` |
| 5 | `book47` | `assets/opening/assets/tabletop-polish/book47.webp` |
| 6 | `recap-key-green` | `assets/opening/assets/word-and-order/key-green.png` |
| 7 | `cer-b21-tray-shadow68` | `assets/opening/ceramic-direction/assets/two-numbers/tray-shadow/068.webp` |
| 8 | `book-tilt-shadow-069` | `assets/opening/assets/one-number/b009-remake/book-tilt-shadow-069.webp` |
| 9 | `cer-b21-era10` | `assets/opening/ceramic-direction/assets/two-numbers/era/010.webp` |
| 10 | `sticker-galleon-rank` | `assets/opening/muse/final/sticker/galleon-rank.webp` |
| 11 | `centered-move-tray-13` | `assets/opening/assets/centered-workshop/move-tray-13.webp` |
| 12 | `cer-b21-dictionary45` | `assets/opening/ceramic-direction/assets/two-numbers/dictionary/045.webp` |
| 13 | `cer-b21-workshop22` | `assets/opening/ceramic-direction/assets/two-numbers/workshop/022.webp` |
| 14 | `polish-pencil-shadow` | `assets/opening/assets/tabletop-polish/pencil-shadow.webp` |
| 15 | `cer-camera-galleon-58` | `assets/opening/ceramic-direction/assets/atlas/camera-galleon-58.webp` |
| 16 | `book-close-shadow-1053` | `assets/opening/assets/tabletop-polish/b008-close/book-close-shadow-1053.webp` |
| 17 | `words18` | `assets/opening/assets/tabletop-polish/words18.webp` |
| 18 | `cer-b21-workshop30` | `assets/opening/ceramic-direction/assets/two-numbers/workshop/030.webp` |
| 19 | `polish-book-rise-24` | `assets/opening/assets/tabletop-polish/book-rise-24.webp` |
| 20 | `numbers17` | `assets/opening/assets/tabletop-polish/numbers17.webp` |
| 21 | `cer-b21-era23` | `assets/opening/ceramic-direction/assets/two-numbers/era/023.webp` |
| 22 | `cer-camera-canoe-22` | `assets/opening/ceramic-direction/assets/atlas/camera-canoe-22.webp` |
| 23 | `cer-b21-guide11` | `assets/opening/ceramic-direction/assets/two-numbers/guide/011.webp` |
| 24 | `cer-camera-canoe-24` | `assets/opening/ceramic-direction/assets/atlas/camera-canoe-24.webp` |
| 25 | `book-close-1046` | `assets/opening/assets/tabletop-polish/b008-close/book-close-1046.webp` |
| 26 | `centered-move-tray-shadow-47` | `assets/opening/assets/centered-workshop/move-tray-shadow-47.webp` |
| 27 | `cer-camera-canoe-38` | `assets/opening/ceramic-direction/assets/atlas/camera-canoe-38.webp` |
| 28 | `cer-b21-dictionary57` | `assets/opening/ceramic-direction/assets/two-numbers/dictionary/057.webp` |
| 29 | `ravi-b034` | `assets/audio/voice/placeholder-ravi/B034_ravi.wav` |
| 30 | `centered-move-tray-shadow-26` | `assets/opening/assets/centered-workshop/move-tray-shadow-26.webp` |

Full-population cross-check (same run): all 1,690/1,690 unfixable src paths
absent under `integrated/` — sample is not hiding a present subset.

## Category counts sum to total (recomputed, matches N-781 exactly)

- By extension: `.webp` 1,547 + `.png` 78 + `.wav` 62 + `.svg` 1 +
  `.mp3` 1 + `.json` 1 = **1,690** ✓
- By src prefix (3 segments, 10 categories): `assets/opening/assets` 896 +
  `assets/opening/ceramic-direction` 696 + `assets/opening/muse` 45 +
  `assets/voice/lines` 22 + `assets/audio/voice` 20 +
  `assets/opening/muse-derived` 4 + `assets/opening/review-source` 3 +
  `assets/audio/score` 2 + `assets/opening/cost-and-phrase-source` 1 +
  `assets/audio/sfx` 1 = **1,690** ✓
- By source JSON: `section-zero-b001-035.final.json` 1,658 +
  `section-zero/b031-035.json` 12 + `b021-025.json` 10 + `b001-005.json` 6 +
  `b006-010.json` 4 = **1,690** ✓
- Classification: 1,690 unfixable + 14 fixable = 1,704 total ✓

No discrepancy vs N-781 found in any count.

## Claims (3)

1. **Sample confirms unfixable label:** 30/30 seeded-random unfixable ids
   absent by both full path and basename in `integrated/` (46 files), with
   empty basename/stem candidates; full check 1,690/1,690 paths absent.
   No sampled ref is secretly fixable from current `integrated/`.
2. **N-781 arithmetic is exact:** extension, 3-segment prefix, and source
   JSON category counts each independently sum to 1,690, and
   1,690 + 14 fixable = 1,704 patch total. Categorization is internally
   consistent; no double-count or missing tail.
3. **Gap unchanged:** audit closes nothing — fix still requires Ravi sync
   of `assets/opening/assets` (896) + `assets/opening/ceramic-direction`
   (696) = 1,592/1,690 (94.2%), then 98-ref tail. gaps_closed: 0,
   plan_ready: no. Note sampled `ravi-b032-01`/`ravi-b034` are
   placeholder-Ravi voice — Ravi-only audit applies before any use.

## Blocker / next
Ravi: sync the two opening image trees (1,592 refs) first, then tail;
review N-781 + this audit. No self-review; reviewer: ravi. No apply.
