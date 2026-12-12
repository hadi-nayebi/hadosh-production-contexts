---
id: N-669
beat: ALL
kind: DOC
status: done-unreviewed
owner: noema
reviewer: ravi
effective: pending-review
plan_ready: no
json_writes: 0
gaps_closed: 0
duplicates: 0
updated: "2026-12-11 18:18 EST"
branch: muse/sz-jobs
---
# N-669 DOC audit: master gain / limiter packet

Read-only grep of 573 `JOB*.md` in ravi-fix/ only; no project code run. ARC-tag: audio-continuity. Packet audit only — does not restate N-662 (TP census / +7.4dB arithmetic) or N-658 (duck/final-mix evidence). Never self-review; reviewer ravi pending-review.

Census: `master` 14 files/18 lines, `limiter` 1/2, `compressor` 1/2, `alimiter`/`dynaudnorm`/`sidechain`/`volume=` 0, `loudnorm` 3/3, `ffmpeg` 4/4, `gain` 184/220, `duck` 4/8, `ceiling` 3/5. Spec anchor: final −14 LUFS ±1, TP ≤−1 dBTP, duck 10–14 LU (JOB-CONTEXT-ChatGPT-established.md:45).

## CLAIMS (3, 0 duplicates)
1. **There is no master-chain packet to review — every `master`/`limiter` hit is a false positive or this audit's own predecessor.** All 14 `master` files mean master clock/chapter/HQ/encode (e.g. master-chapter-clock, JOB-ctx-w-b018-n506:22; 7298-frame glaze master, JOB-ctx-w-b031-n526:24; HQ (master), JOB-resource-inventory-n172:30); the sole `limiter`/`compressor` file is N-662 itself noting their absence. No doc names a chain order (voice gain → duck → sum → limiter → encode), a limiter ceiling/attack/release, a root JSON field to encode it in, or who owns it. Packet verdict: master stage = UNSPECIFIED, not merely unmeasured; a grep for `master` returning 14 files must never be cited as coverage. Ravi to create the packet (chain, parameters, encoding location, owner) before any execute job can implement or verify it.
2. **Per-clip gain exists in at least four unreconciled regimes, so one global master gain cannot level the film.** Live B011–B031 Ravi gain 0.871 (JOB-live-3f47149-audit:39); staged B046+ gain 0.861 (41 mentions); live B036/B038/B039 gain 0.891 (JOB-ctx-code-b036-n475:33, JOB-review-b039:28) while the local B038 copy says 0.861 (JOB-review-b038-n156:26 — same clip, two gains, stale-risk); primary-era recipes carry bespoke gains 0.69/0.835485/0.781713 and gain 1 stems (JOB-ctx-w-b009-n498:26, JOB-ctx-w-b017-n505:23). Spread 0.861→0.891 alone is 0.30 dB, 0.861→1 is 1.30 dB, applied on top of takes already normalized to −20.1 LUFS. No doc states which regime is canonical, where regime boundaries fall, or whether the master stage compensates per-regime or the clips get re-staged to one gain first. Decision owed before limiter tuning: normalize staging to a single documented gain (or publish a per-stretch compensation table); tuning a limiter against mixed regimes bakes the steps in.
3. **Take-prep recipes feeding the (absent) master stage are themselves non-uniform, so limiter input level/peak behaviour will vary by batch.** B011–B015: gain to −20.1, pad, 10ms fades (JOB-B011-015:32). B016–B020: gain to −20.1, pad, pcm_s24le, no fades stated (JOB-B016-020:36). B021–B025: ffmpeg loudnorm, pcm_s24le (JOB-B021-025:37). B026–B031: loudnorm, pcm_s16le, gain-correct *including pad*, re-measure (JOB-B026-031:39) — pad-inclusive correction only here, so identical speech measures differently across batches. Acceptance packet for Ravi, in order: (a) pick one take recipe (format, fades, pad in/out of measurement); (b) pick canonical clip gain per claim 2; (c) specify master chain + limiter ceiling per claim 1; (d) one rendered-stretch measurement (integrated LUFS + TP, post-duck, post-limiter) as the only PASS evidence — take-level numbers never substitute. Until (a)–(d): gaps_closed=0, plan_ready=no, effective=pending-review.

gaps_closed=0, duplicates=0, plan_ready=no, effective=pending-review.

STATS: `N-669,ALL,DOC,18:17,18:18,1,3,3,0,0,0,0,pending-review,ravi,0,0,0,no,y`
