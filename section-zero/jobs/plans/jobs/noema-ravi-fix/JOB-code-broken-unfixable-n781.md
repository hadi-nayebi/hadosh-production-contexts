---
id: N-781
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

# N-781 CODE B001-B035 broken-refs unfixable categorization

Read `JOB-code-broken-refs-fix-n770.md` (1,690 `unfixable-from-integrated`,
14 fixable chip copies, gap open) and categorized all 1,690 unfixable entries
in `patch-broken-refs-n753.json` by Python (read-only; nothing applied,
`integrated/` untouched). All 1,690 are evidence `E0`, with 1,690 unique
ids and 1,690 unique `src` paths — no duplicate entries inflating the count.

## By type (extension)

| Type | Count | Share |
|---|---:|---:|
| `.webp` image | 1,547 | 91.5% |
| `.png` image | 78 | 4.6% |
| `.wav` audio | 62 | 3.7% |
| `.svg` / `.mp3` / `.json` | 1 each | 0.2% |

Images total 1,626 (96.2%); audio 63 (3.7%); 1 analysis JSON. This is
overwhelmingly a missing image-tree sync, not a voice problem.

## By src prefix (first 3 path segments; 10 categories, sums to 1,690)

| Prefix | Count | Breakdown |
|---|---:|---|
| `assets/opening/assets` | 896 | 809 webp, 72 png, 15 wav |
| `assets/opening/ceramic-direction` | 696 | 690 webp, 6 png |
| `assets/opening/muse` | 45 | 44 webp, 1 svg |
| `assets/voice/lines` | 22 | 22 wav |
| `assets/audio/voice` | 20 | 20 wav |
| `assets/opening/muse-derived` | 4 | 4 webp |
| `assets/opening/review-source` | 3 | 3 wav |
| `assets/audio/score` | 2 | 1 mp3, 1 json |
| `assets/opening/cost-and-phrase-source` | 1 | 1 wav |
| `assets/audio/sfx` | 1 | 1 wav |

Top-2 prefixes = 1,592 (94.2%). Finer (4 segments, 89 distinct): largest are
`ceramic-direction/assets` 696, `opening/assets/tabletop-polish` 319,
`opening/assets/one-number` 289, `opening/assets/centered-workshop` 166,
`opening/muse/final` 28, `audio/voice/placeholder-ravi` 20.
By id prefix (122 distinct): `cer-*` 696, `book-*` 326, `centered-*` 166,
`polish-*` 126, `room-*` 50, then ≤22 each.
By source JSON: `section-zero-b001-035.final.json` 1,658;
`section-zero/b031-035.json` 12; `b021-025.json` 10; `b001-005.json` 6;
`b006-010.json` 4.

## Top 10 category examples (one representative each)

1. `arithmetic-voice-15` — `assets/opening/assets/arithmetic-first/voice-15.wav`
2. `cer-b21-workshop8` — `assets/opening/ceramic-direction/assets/two-numbers/workshop/008.webp`
3. `j0013-badge-open-ink` — `assets/opening/muse/b021-025/J0013-badge-open-ink.webp`
4. `line-b033-02` — `assets/voice/lines/B033-02_voice.wav`
5. `ravi-b001` — `assets/audio/voice/placeholder-ravi/B001_ravi.wav`
6. `motor-yacht` — `assets/opening/muse-derived/b021-025/motor-yacht.webp`
7. `voice-10-revised` — `assets/opening/review-source/voice-10-revised.wav`
8. `workshop-score` — `assets/audio/score/workshop-score.mp3`
9. `take-30` — `assets/opening/cost-and-phrase-source/cont-takes/30.wav`
10. `camera-shutter` — `assets/audio/sfx/camera-shutter.wav`

## Claims (3)

1. **Image-tree sync is the fix, in two chunks:** 1,626/1,690 (96.2%) are
   images; `assets/opening/assets` (896) + `assets/opening/ceramic-direction`
   (696) alone cover 94.2%. Syncing those two trees from Ravi's source
   resolves nearly all unfixable refs; the remaining 8 prefixes total only 98.
2. **Audio is small and split:** 63 audio refs (62 wav + 1 mp3) across
   `voice/lines` 22, `audio/voice/placeholder-ravi` 20, 15 wav inside
   `opening/assets`, and 6 scattered — a separate small sync, not blocking
   the image fix. Note 20 are placeholder-Ravi voice (Ravi-only audit still
   applies before any use).
3. **No dedupe shortcut:** 1,690 unique ids / unique srcs / all E0, and
   1,658 sit in the root final JSON — categorization closes no gap;
   gaps_closed: 0, plan_ready: no, pending Ravi source sync + review.

## Blocker / next
Ravi: sync `assets/opening/assets` + `assets/opening/ceramic-direction`
(1,592 refs) first, then the 98-ref tail; review this categorization.
No self-review; reviewer: ravi.
