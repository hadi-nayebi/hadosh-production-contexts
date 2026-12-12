---
id: N-809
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

# N-809 CODE B001-B035 broken-refs sample3

Third independent sample audit, following N-791
(`JOB-code-broken-sample-n791.md`) and N-800
(`JOB-code-broken-sample2-n800.md`), against primary
`patch-broken-refs-n753.json` and live `integrated/` (read-only;
nothing applied, `integrated/` untouched).

Method: Python, `random.seed(809)`, excluded all 60 N-791+N-800
sampled ids from the 1,690 `classification == "unfixable-from-integrated"`
entries (pool 1,630, all ids unique), then `random.sample(pool, 30)`.
For each checked `integrated/<src>` existence and basename presence
anywhere under `integrated/` (46 files). Also recomputed full
category counts.

## Sample result: 30/30 absent, 0 overlap with N-791/N-800

All 30: path absent, basename absent anywhere in `integrated/`,
`basename_candidates: []`, `stem_candidates: []`. Composition:
28 `.webp`, 2 `.png`, 0 audio; prefixes 16 `assets/opening/assets`,
10 `assets/opening/ceramic-direction`, 4 `assets/opening/muse`;
all 30 from `section-zero-b001-035.final.json` (expected:
1,658/1,690 = 98.1%).

| # | id | src |
|---|---|---|
| 1 | `centered-move-tray-shadow-11` | `assets/opening/assets/centered-workshop/move-tray-shadow-11.webp` |
| 2 | `cer-b21-tray-shadow38` | `assets/opening/ceramic-direction/assets/two-numbers/tray-shadow/038.webp` |
| 3 | `swap-canoe-edge` | `assets/opening/assets/trade-labels/canoe-edge.png` |
| 4 | `sticker-galleon` | `assets/opening/muse/final/sticker/galleon.webp` |
| 5 | `sticker-canoe-rank-shadow` | `assets/opening/muse/final/sticker/canoe-rank-shadow.webp` |
| 6 | `label-size` | `assets/opening/muse/b021-025/J0013-label-size.webp` |
| 7 | `cer-b21-dictionary17` | `assets/opening/ceramic-direction/assets/two-numbers/dictionary/017.webp` |
| 8 | `book-close-shadow-1069` | `assets/opening/assets/tabletop-polish/b008-close/book-close-shadow-1069.webp` |
| 9 | `cer-b21-guide72` | `assets/opening/ceramic-direction/assets/two-numbers/guide/072.webp` |
| 10 | `numbers13` | `assets/opening/assets/tabletop-polish/numbers13.webp` |
| 11 | `cer-b21-guide27` | `assets/opening/ceramic-direction/assets/two-numbers/guide/027.webp` |
| 12 | `book-one-shadow-12` | `assets/opening/assets/one-number/b009-remake/push-shadow-12.webp` |
| 13 | `centered-move-tray-32` | `assets/opening/assets/centered-workshop/move-tray-32.webp` |
| 14 | `cer-b21-workshop16` | `assets/opening/ceramic-direction/assets/two-numbers/workshop/016.webp` |
| 15 | `trial-bevel-light` | `assets/opening/assets/size-trials/bevel-light.png` |
| 16 | `cer-b21-cover75` | `assets/opening/ceramic-direction/assets/two-numbers/cover/075.webp` |
| 17 | `book-shadow-51` | `assets/opening/assets/one-number/camera/book-shadow-51.webp` |
| 18 | `book-tilt-069` | `assets/opening/assets/one-number/b009-remake/book-tilt-069.webp` |
| 19 | `crt-sweep-07` | `assets/opening/assets/crt-sweep-07.webp` |
| 20 | `book-tilt-044` | `assets/opening/assets/one-number/b009-remake/book-tilt-044.webp` |
| 21 | `sticker-canoe-shadow` | `assets/opening/muse/final/sticker/canoe-shadow.webp` |
| 22 | `cer-b21-size-rail71` | `assets/opening/ceramic-direction/assets/two-numbers/size-rail/071.webp` |
| 23 | `book30` | `assets/opening/assets/tabletop-polish/book30.webp` |
| 24 | `book-50` | `assets/opening/assets/one-number/camera/book-50.webp` |
| 25 | `cer-b21-dictionary55` | `assets/opening/ceramic-direction/assets/two-numbers/dictionary/055.webp` |
| 26 | `centered-move-tray-shadow-45` | `assets/opening/assets/centered-workshop/move-tray-shadow-45.webp` |
| 27 | `cer-camera-galleon-46` | `assets/opening/ceramic-direction/assets/atlas/camera-galleon-46.webp` |
| 28 | `book-tilt-shadow-027` | `assets/opening/assets/one-number/b009-remake/book-tilt-shadow-027.webp` |
| 29 | `cer-b21-cover32` | `assets/opening/ceramic-direction/assets/two-numbers/cover/032.webp` |
| 30 | `polish-book-rise-43-shadow` | `assets/opening/assets/tabletop-polish/book-rise-43-shadow.webp` |

Combined with N-791+N-800: 90 distinct sampled ids, 90/90 absent.
Full-population cross-check (same run): 1,690/1,690 unfixable src
paths absent under `integrated/`.

## Category counts recomputed — match N-781/N-791/N-800 exactly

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

No discrepancy. Categorization holds on a third disjoint sample.

## Claims (3)

1. **Third sample confirms unfixable label:** 30/30 new seeded-random
   ids (seed 809, N-791+N-800 ids excluded, 0 overlap) absent by full
   path and basename in `integrated/` (46 files), empty basename/stem
   candidates. Combined evidence 90/90; full check 1,690/1,690 absent.
2. **Arithmetic exact again:** extension, prefix, and source-JSON
   counts each sum to 1,690; 1,690 + 14 = 1,704. No double-count,
   missing tail, or drift since N-800.
3. **Gap unchanged:** audit closes nothing. Fix still requires Ravi
   sync of `assets/opening/assets` (896) +
   `assets/opening/ceramic-direction` (696) = 1,592/1,690 (94.2%),
   then 98-ref tail. gaps_closed: 0, plan_ready: no. Sampling is now
   saturated — population fully checked three times; next step is
   sync, not a fourth sample.

## Blocker / next
Ravi: sync the two opening image trees (1,592 refs), then tail;
review N-781/N-791/N-800/this. No self-review; reviewer: ravi.
No apply.
