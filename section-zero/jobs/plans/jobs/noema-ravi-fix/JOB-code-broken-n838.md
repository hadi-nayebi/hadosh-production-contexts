---
id: N-838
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

# N-838 CODE broken-refs remaining sample check

Remaining = the 98-ref tail left after the two dominant trees in
N-781/N-809 (`assets/opening/assets` 896 +
`assets/opening/ceramic-direction` 696 = 1,592/1,690). Prior samples
N-791/N-800/N-809 were 98% root-JSON image refs and N-809 declared
sampling saturated; this checks the under-sampled tail instead of a
fourth equivalent sample. Read-only Python against primary
`patch-broken-refs-n753.json` (1,704 entries: 1,690 unfixable + 14
fixable) and `integrated/` (46 files); nothing applied.

Method: filtered unfixable entries not under the two dominant
prefixes → 98. Full-population existence + basename check on all 98,
plus `random.seed(838)` sample of 15 listed below.

## Result: 98/98 absent, sample 15/15 absent

Tail composition (sums to 98): `assets/opening/muse` 45,
`assets/voice/lines` 22, `assets/audio/voice` 20,
`assets/opening/muse-derived` 4, `assets/opening/review-source` 3,
`assets/audio/score` 2, `assets/opening/cost-and-phrase-source` 1,
`assets/audio/sfx` 1. By extension: 48 webp, 47 wav, 1 svg, 1 mp3,
1 json — unlike the 96.2%-image whole, the tail is ~49% audio
(48/98), so it will not be fixed by the image-tree sync alone.

All 98: path absent under `integrated/`, basename absent anywhere in
`integrated/`. Full-population recheck in same run: 0/1,690
unfixable src paths present.

Seed-838 sample (15/15 absent by path and basename):
`line-b024` `assets/voice/lines/B024_what-about-a-yacht.wav`;
`line-b035` `assets/voice/lines/B035_slide-the-speedboat.wav`;
`canoe-hull` `assets/opening/muse-derived/b026-030/canoe-hull.webp`;
`sticker-yacht-rank` `assets/opening/muse/final/sticker/yacht-rank.webp`;
`voice-11-revised` `assets/opening/review-source/voice-11-revised.wav`;
`ravi-b010` `assets/audio/voice/placeholder-ravi/B010_ravi.wav`;
`badge-open` `assets/opening/muse/final/badge-open-ink.webp`;
`line-b034` `assets/voice/lines/B034_houseboat-and-speedboat.wav`;
`sticker-yacht-rank-shadow` `assets/opening/muse/final/sticker/yacht-rank-shadow.webp`;
`anything-word-glazed` `assets/opening/muse/final/anything-word-glazed.webp`;
`line-b032-04` `assets/voice/lines/B032-04_voice.wav`;
`voice-10-revised` `assets/opening/review-source/voice-10-revised.wav`;
`curl-arrow` `assets/opening/muse/curl-arrow-atlas.webp`;
`line-b006` `assets/voice/lines/B006_find-the-next-move.wav`;
`take-30` `assets/opening/cost-and-phrase-source/cont-takes/30.wav`.

## Claims (3)

1. **Tail confirmed unfixable-from-integrated:** 98/98 remaining refs
   absent by full path and basename in `integrated/` (46 files);
   seed-838 sample 15/15 absent. No hidden local copy rescues any.
2. **Tail needs its own sync, mostly audio:** 48/98 audio (47 wav +
   1 mp3) across `voice/lines` 22 + `audio/voice` 20 + 6 scattered,
   plus 49 muse/muse-derived images. Syncing only the two opening
   image trees leaves all 98 broken; placeholder-Ravi items in tail
   still need Ravi-only voice audit before use.
3. **Gap unchanged:** counts reconcile (1,592 + 98 = 1,690;
   1,690 + 14 fixable = 1,704), no drift since N-809.
   gaps_closed: 0, plan_ready: no. Next step is Ravi source sync
   (image trees + this 98 tail), not more sampling.

## Blocker / next
Ravi: sync `assets/opening/assets` + `assets/opening/ceramic-direction`
(1,592) and the 98-ref tail (incl. voice/lines + placeholder-ravi
audio); review N-781/N-791/N-800/N-809/this. No self-review;
reviewer: ravi. No apply.
