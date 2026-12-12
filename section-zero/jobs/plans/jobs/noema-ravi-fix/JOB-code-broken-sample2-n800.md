---
id: N-800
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

# N-800 CODE B001-B035 broken-refs sample2

Second independent sample audit, following N-791
(`JOB-code-broken-sample-n791.md`), against primary
`patch-broken-refs-n753.json` and live `integrated/` (read-only;
nothing applied, `integrated/` untouched).

Method: Python, `random.seed(800)`, excluded all 30 N-791 sampled ids
from the 1,690 `classification == "unfixable-from-integrated"` entries
(pool 1,660, all ids unique), then `random.sample(pool, 30)`. For each
checked `integrated/<src>` existence and basename presence anywhere
under `integrated/` (46 files, matching patch summary
`integrated_inventory_files: 46`). Also recomputed full category counts.

## Sample result: 30/30 absent, 0 overlap with N-791

All 30: path absent, basename absent anywhere in `integrated/`,
`basename_candidates: []`, `stem_candidates: []`. Composition:
27 `.webp`, 3 `.png`, 0 audio; prefixes 16
`assets/opening/ceramic-direction`, 13 `assets/opening/assets`,
1 `assets/opening/muse`; all 30 from
`section-zero-b001-035.final.json` (expected: 1,658/1,690 = 98.1%).

| # | id | src |
|---|---|---|
| 1 | `book-close-shadow-1080` | `assets/opening/assets/tabletop-polish/b008-close/book-close-shadow-1080.webp` |
| 2 | `cer-b21-size-rail56` | `assets/opening/ceramic-direction/assets/two-numbers/size-rail/056.webp` |
| 3 | `cer-camera-galleon-50` | `assets/opening/ceramic-direction/assets/atlas/camera-galleon-50.webp` |
| 4 | `centered-move-tray-shadow-02` | `assets/opening/assets/centered-workshop/move-tray-shadow-02.webp` |
| 5 | `cer-b21-size-rail8` | `assets/opening/ceramic-direction/assets/two-numbers/size-rail/008.webp` |
| 6 | `cer-b21-guide36` | `assets/opening/ceramic-direction/assets/two-numbers/guide/036.webp` |
| 7 | `book-tilt-048` | `assets/opening/assets/one-number/b009-remake/book-tilt-048.webp` |
| 8 | `cer-b21-era18` | `assets/opening/ceramic-direction/assets/two-numbers/era/018.webp` |
| 9 | `cer-b21-dictionary23` | `assets/opening/ceramic-direction/assets/two-numbers/dictionary/023.webp` |
| 10 | `book-one-shadow-36` | `assets/opening/assets/one-number/b009-remake/push-shadow-36.webp` |
| 11 | `centered-move-tray-23` | `assets/opening/assets/centered-workshop/move-tray-23.webp` |
| 12 | `cer-b21-size-rail48` | `assets/opening/ceramic-direction/assets/two-numbers/size-rail/048.webp` |
| 13 | `polish-book34-shadow` | `assets/opening/assets/tabletop-polish/book34-shadow.webp` |
| 14 | `upright-language-models` | `assets/opening/muse/final/upright-language-models.webp` |
| 15 | `polish-book35-shadow` | `assets/opening/assets/tabletop-polish/book35-shadow.webp` |
| 16 | `centered-move-tray-shadow-21` | `assets/opening/assets/centered-workshop/move-tray-shadow-21.webp` |
| 17 | `cer-b21-era75` | `assets/opening/ceramic-direction/assets/two-numbers/era/075.webp` |
| 18 | `polish-book-rise-25-shadow` | `assets/opening/assets/tabletop-polish/book-rise-25-shadow.webp` |
| 19 | `cer-camera-canoe-36` | `assets/opening/ceramic-direction/assets/atlas/camera-canoe-36.webp` |
| 20 | `cer-b21-cover19` | `assets/opening/ceramic-direction/assets/two-numbers/cover/019.webp` |
| 21 | `cer-b21-tray63` | `assets/opening/ceramic-direction/assets/two-numbers/tray/063.webp` |
| 22 | `size-guide-shadow` | `assets/opening/assets/size-order/guide-shadow.png` |
| 23 | `cer-b21-cover24` | `assets/opening/ceramic-direction/assets/two-numbers/cover/024.webp` |
| 24 | `cer-b21-workshop66` | `assets/opening/ceramic-direction/assets/two-numbers/workshop/066.webp` |
| 25 | `cer-b21-dictionary34` | `assets/opening/ceramic-direction/assets/two-numbers/dictionary/034.webp` |
| 26 | `centered-move-tray-48` | `assets/opening/assets/centered-workshop/move-tray-48.webp` |
| 27 | `recap-rim-yacht` | `assets/opening/assets/word-and-order/rim-yacht.png` |
| 28 | `recap-key-back` | `assets/opening/assets/word-and-order/key-back.png` |
| 29 | `cer-b21-guide42` | `assets/opening/ceramic-direction/assets/two-numbers/guide/042.webp` |
| 30 | `cer-camera-canoe-61` | `assets/opening/ceramic-direction/assets/atlas/camera-canoe-61.webp` |

Combined with N-791: 60 distinct sampled ids, 60/60 absent.
Full-population cross-check (same run): 1,690/1,690 unfixable src
paths absent under `integrated/`.

## Category counts recomputed — match N-781/N-791 exactly

- Extension: `.webp` 1,547 + `.png` 78 + `.wav` 62 + `.svg` 1 +
  `.mp3` 1 + `.json` 1 = **1,690** ✓
- Prefix (3 segments): `assets/opening/assets` 896 +
  `assets/opening/ceramic-direction` 696 + `assets/opening/muse` 45 +
  `assets/voice/lines` 22 + `assets/audio/voice` 20 +
  `assets/opening/muse-derived` 4 + `assets/opening/review-source` 3 +
  `assets/audio/score` 2 + `assets/opening/cost-and-phrase-source` 1 +
  `assets/audio/sfx` 1 = **1,690** ✓
- Source JSON: `section-zero-b001-035.final.json` 1,658 +
  `section-zero/b031-035.json` 12 + `b021-025.json` 10 +
  `b001-005.json` 6 + `b006-010.json` 4 = **1,690** ✓
- Classification: 1,690 unfixable + 14 fixable = 1,704 total ✓

No discrepancy. Categorization holds on a second disjoint sample.

## Claims (3)

1. **Second sample confirms unfixable label:** 30/30 new seeded-random
   ids (seed 800, N-791 ids excluded, 0 overlap) absent by full path
   and basename in `integrated/` (46 files), empty basename/stem
   candidates. Combined evidence 60/60; full check 1,690/1,690 absent.
2. **Arithmetic exact again:** extension, prefix, and source-JSON
   counts each sum to 1,690; 1,690 + 14 = 1,704. No double-count,
   missing tail, or drift since N-791.
3. **Gap unchanged:** audit closes nothing. Fix still requires Ravi
   sync of `assets/opening/assets` (896) +
   `assets/opening/ceramic-direction` (696) = 1,592/1,690 (94.2%),
   then 98-ref tail. gaps_closed: 0, plan_ready: no. Further sampling
   has diminishing value — population already fully checked; next
   step is sync, not a third sample.

## Blocker / next
Ravi: sync the two opening image trees (1,592 refs), then tail;
review N-781/N-791/this. No self-review; reviewer: ravi. No apply.
