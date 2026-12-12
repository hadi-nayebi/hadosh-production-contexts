---
id: N-662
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
updated: "2026-12-11 18:17 EST"
branch: muse/sz-jobs
---
# N-662 DOC audit: loudness / true-peak census

Read-only grep of 564 `JOB*.md` in ravi-fix/ only; no project code run. ARC-tag: audio-continuity. Census only — does not restate N-646/N-658 (music spec) or N-657 (validator gate). Never self-review; reviewer ravi pending-review.

Census: `loudness` 2 files/3 lines, `LUFS` 17/50, `dBTP` 5/7, `true peak` 1/1, `clipping` 2/3, `ebur128` 2/2, `loudnorm` 2/2, `limiter` 0, `compressor` 0, `master gain` 0. Spec anchors: takes −20.1 LUFS 48k mono; final −14 LUFS ±1, TP ≤−1 dBTP (JOB-CONTEXT-ChatGPT-established.md:45).

## CLAIMS (3, 0 duplicates)
1. **Per-beat true-peak evidence exists for exactly 10 beats (B011–B020); the other ~100 beats have none.** Only primary TP tables: B011–B015 −2.81/−3.35/−3.89/−2.68/−3.46 dBTP (JOB-B011-015:36; B011 regen −5.1, :49) and B016–B020 −2.76/−4.38/−2.46/−2.66/−3.53 (JOB-B016-020:43-47). B021–B031 batches record LUFS only (−20.09…−20.11, JOB-B021-025:55; −20.11…−20.07, JOB-B026-031:56) with no TP column; B032+ placeholder mentions cite −20.1 LUFS sporadically (e.g. B046/B050/B057/B060/B065) and TP never. Worst measured TP is B018 −2.46 dBTP — only 1.46 dB of headroom against the final ≤−1 ceiling *before* any master gain or music summation. Census verdict: TP compliance is evidenced for 10/110 beats, all pre-music, pre-gain; owed = TP column in every future take batch + one TP measurement per rendered stretch.
2. **Placed-gain staging silently moves voice ~1.3 LU below the take spec, and no document closes the arithmetic to −14.** `gain 0.861` appears 45 times in 41 files (= −1.30 dB), so a −20.1 LUFS take plays at ≈−21.4 LUFS before music; exceptions exist with no stated rationale (0.891 B036 = −1.00 dB, JOB-ctx-code-b036-n475:33; 0.871 Ravi vs 0.8741 Hadi at B016, JOB-ctx-code-b016-n455:25). Reaching final −14 from ≈−21.4 needs ≈+7.4 dB somewhere, yet `limiter`/`compressor`/`master gain` occur in 0/564 files — applied naively, +7.4 dB puts B018's TP at ≈+4.9 dBTP (hard clipping), so either a limiter/master stage exists undocumented, or the −14 target is unreachable as staged. Ravi to name the master chain (gain + limiter ceiling) in the root spec; until then −14/≤−1 is not just unmeasured (N-658) but arithmetically unclosed.
3. **Take-level tolerance is stated three ways and the observed spread exceeds all of them.** Targets: exact −20.1 (most batches), −20.1±0.1 (JOB-B026-031:41), and final-mix ±1 (CONTEXT:45). Observed per-take values span −20.46…−19.86 in B011–B015 (JOB-B011-015:36) and −20.3…−19.6 across the integrated B011–B020 set (JOB-INTEGRATE-ravi-zero:60) — a 0.7 LU spread, 3.5× the ±0.1 band, with method named in only 2 files (`ebur128`, JOB-B011-015:48, JOB-B016-020:55) and no statement of whether LUFS is measured pre- or post-silence-pad (pad-inclusive measurement understates speech loudness, more so on short lines: B011 speech 1.927s in a 2.28s slot). Census verdict: −20.1 is a recipe label, not a controlled tolerance; owed = one measurement definition (tool, gated/ungated, pad in/out) + acceptance band, then re-audit of B011–B020 spread against it.

gaps_closed=0, duplicates=0, plan_ready=no, effective=pending-review.

STATS: `N-662,ALL,DOC,18:16,18:17,1,3,3,0,0,0,0,pending-review,ravi,0,0,0,no,y`
