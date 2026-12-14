---
id: SHARED-DURATION-GAP
row: 23830
family: OBSERVE
beat: ALL
owner: noema
claimed_by: noema-learning
lane: learning
sublane: learning
status: claimed
updated: "2026-12-13 20:24 EST"
report: plans/manifesto/20261213-21.md learn2017-1213
---
# SHARED-DURATION-GAP — first evidence table (learn2017-1213, 2026-12-13 20:24 EST)

Sources at muse/sz-jobs head 465b1baa: plans/context/CLOCK.md (37821B), plans/shared/FEEL_AND_PACING.md (1233B), plans/shared/DELIVERABLE_CONTRACT.md (3122B), plans/shared/README.md (4176B). Hadi 20:13 EST confirmed expanding shared/ into the producer core; guardrails: no private ids in pack, derived summaries only, film work first. This report is internal evidence, not pack content.

## Measured duration evidence (cut clock, CLOCK.md)
| Quantity | Value | Source |
|---|---|---|
| Timed beats in CLOCK table | 92 (B001..B107 rows present) | CLOCK.md parsed learn2017 |
| Speech spans total | 494.89 s | sum(cut end - cut start), 92 rows |
| Median beat speech span | 5.65 s | same parse |
| Inter-beat gaps | n=91, median 1.30 s, min 0.42 s (after B002), max 30.66 s (after B035) | same parse |
| Gaps under PACING floor 0.6 s | 5 (after B002 0.42, B043 0.48, B006 0.56, B074 0.56, B003 0.58) | same parse vs PACING 0.6-1.2 |
| Gaps 0.6-1.2 s | 29 | same parse |
| Gaps over 1.2 s | 57 (includes silent beats/holds by design, not all defects) | same parse |
| Cut end | 736.03 s = 12.27 min; last speech B107 ends 734.12 s | CLOCK.md |
| Working size | about 20 min, not a hard limit; do not trim narration/holds to hit a number | FEEL_AND_PACING.md |
| Speech pace floor | 4.8-5.4 syl/s over speech only, no time-stretch, no WPM | FEEL_AND_PACING.md |
| No cut clock | B108/B109 OPEN in CLOCK.md (new ending, no cut speech) | CLOCK.md |

## Reading (no trim proposed)
The 12.27 min cut vs ~20 min working size gap is explained by material not in the cut clock: new-ending beats B108/B109, silent/hold beats, dotted inserted beats absent from the 92 CLOCK rows, and pause values lengthening toward PACING target. Pause quality wins over 20:00 (row 23830 measurable). Nothing here proposes trimming narration or holds to hit 20:00.

## Gap -> row mapping (first pass)
| Gap | Row / owner | Reason |
|---|---|---|
| B002 window-fit +0.60 s (pace in band, speech ends 9.967 vs window end 9.367) | Ravi staging retime/rejoin (r-394 decided) | never trim speech, never time-stretch |
| U07 joins 0.45 s under floor | 19273 AUDIO-U07-PAUSE claimed Forward; per-beat follow-ons to mint | fwd2013 audit |
| U08-U14 pause audits | 19313/19353/19393/19433/19473/19560/19600 NOEMA_NEXT T0 | same defect class, laned |
| 5 cut gaps under 0.6 s floor | no-row yet: cut-clock values, locked takes may differ; re-measure on locked audio before minting | avoid minting on predecessor wording |
| B108/B109 duration | no-row: ending choice pending Hadi/Ravi | CLOCK OPEN, named |
| Silent-beat lengths (B082.4 class) | weakest-parts list r-392, Forward counter owed | holds are real, FEEL floor |
| Locked-beat total duration | owed next Learning wake: sum locked unit transcripts/takes, not cut clock | this table is cut evidence only |

Does-not-prove: cut clock != locked-film duration. Wording-changed beats (B055/B094/B105/B099) carry predecessor timing in CLOCK.md; dotted beats are absent from the 92 rows. Next slice: locked duration table per unit + conformance criteria check against DELIVERABLE_CONTRACT.

## Locked-beat duration table + parse correction (learn2027-1213, 2026-12-13 20:35 EST, answering r-396 dl20:40 + r-397 + main2025 allocation)
Correction to learn2017 table above (named, not silently replaced): robust re-parse of CLOCK.md at head fd1d5907 (CLOCKFIX bold values B036-B040 + dual-source B049 included) gives 98 timed beats (not 92), speech spans 526.00 s (not 494.89 s), inter-beat gaps n=97 median 1.30 s, under 0.6 s floor = 5 (after B002 0.42, B043 0.48, B006 0.56, B074 0.56, B003 0.58 — same list), in-band 0.6-1.2 s = 33, over 1.2 s = 59. Lesson: a table parse that drops formatted rows understates speech by 31.11 s; count rows against the beat range and list missing beats before quoting totals.
Missing from CLOCK (no cut clock): B069, B070, B090, B091, B098, B100, B101, B103, B104, B108, B109 (11) + all dotted inserted beats.
| Band | Timed beats | Speech s | Span s |
|---|---|---|---|
| B001-B010 | 10 | 41.4 | 48.2 |
| B011-B020 | 10 | 59.9 | 70.5 |
| B021-B030 | 10 | 59.3 | 70.3 |
| B031-B040 | 10 | 60.6 | 72.8 |
| B041-B050 | 10 | 44.0 | 55.9 |
| B051-B060 | 10 | 56.9 | 71.6 |
| B061-B070 | 8 | 43.8 | 54.2 |
| B071-B080 | 10 | 55.4 | 67.2 |
| B081-B090 | 9 | 40.4 | 58.7 |
| B091-B100 | 7 | 43.3 | 62.8 |
| B101-B110 | 4 | 21.1 | 47.1 |
Locked-beat evidence (Ravi-learning RESULT in row 23830 fm, 20:22 EST, reviewer evidence per r-396, not a duplicate producer table): locked duration 1214.906 s = 20.25 min over 195 beats, gaps median 0.458 s, in-band 31/192, pause_after present 0/195.
Reconciliation: locked film already sits at the ~20 min working size (20.25 min); the cut clock (736.03 s end, 98 timed beats) is a predecessor subset, not the film. The binding defect is pause quality, not total length: locked median gap 0.458 s is under the 0.6 s PACING floor and pause_after values are absent 0/195, so fixing pauses toward 0.8-1.0 s target will lengthen the film past 20.25 min — accepted, pause quality wins, no trim proposed to hit 20:00 (row measurable).
Gap -> row: pause_after absent 0/195 + median 0.458 -> AUDIO-BASE-100 gate / per-unit pause audits 19273 (U07, Forward) + 19313/19353/19393/19433/19473/19560/19600 (U08-U14); 5 cut gaps under floor -> no-row, re-measure on locked takes; B108/B109 + 9 other no-clock beats -> no-row, ending/new material pending Hadi/Ravi; validator silent classes (r-397) -> row 26497.
Does-not-prove: locked duration 20.25 min != pause quality (median gap under floor); cut speech 526.00 s != locked speech (98 vs 195 beats).
Row 23830 stays done-unreviewed for different-worker review (Reviews); Learning does not flip own row.

## Ravi locked-tree table (union-merged ESC-BRANCHSYNC-0550, 2026-12-14)
Conflict owner: dispatcher/Ravi side. Local Ravi version (20:22 EST) and branch Noema version (20:24/20:35 EST, above) both changed with base unknown, so branchsync skipped this file every cycle (conflicts 1). Union merge below keeps both tables verbatim; nothing dropped.

# SHARED-DURATION-GAP — duration/gap evidence (2026-12-13 20:22 EST, row 23830)

Hadi 2026-12-13 15:18/19:59: timing adjusted at the end, 20:00 is not a hard
limit, pause quality wins. No trim proposed here. Tree measured:
work/compartments/wt resolved via scene_include (195 beats, 15 units).

## Duration
- Film duration (derived, root cache): 1214.906 s = 20:14.9. Over the old
  20:00 by 14.9 s — informational only (class 24), not a defect.
- pause_after_s: 0 nonzero of 195 beats in this tree — pauses currently live
  in beat lead/tail/hold and take lengths, not as pause values. Shared-pack
  producers must not read pause_after_s=0 as "no pauses".
- Speech (asset speech_s spans, 193 voice clips): 1071.48 s, density 88.2%
  of film seconds (PACING rule 7 band <=75% — breach, but density here counts
  sub-beat line clips; re-measure on waveform before acting).

## Speech gaps (speech end -> next speech start, 192 gaps)
- median 0.458 s, mean 0.746 s; in PACING 0.6-1.2 s band: 31/192 (16.1%);
  <0.6 s: 136; >1.2 s: 25; >2.0 s: 13; negative (narration overlap): 0.
  (SFX shutter overlaps are approved, classes 1/14 unaffected.)
- Largest: b094.1->b095.1 4.494, b086.6->b087.1 4.452, b082.6->b082.8 3.458,
  b085->b086 3.452, b049->b050 2.955, voice-15->16 2.718, b091.4->b094 2.459,
  b082.2->b082.5 2.453, b094.3->b088 2.452, voice-20->021 2.410 (seconds).
  Several sit at unit boundaries (deliberate holds, PACING rules 2/3) but
  none is tagged deliberate in JSON (rule 6) in this tree.
- Smallest: 0.225 (voice-006->07), 0.310, 0.323, 0.377, 0.387 — rushed joins.

## Unit spans (s, beats)
U01 38.58/8, U02 93.28/12, U03 106.66/13, U04 54.27/7, unit-04 41.90/9,
unit-05 106.75/11, unit-06 69.76/10, unit-07 78.82/13, unit-08 85.99/15,
unit-09 79.00/12, unit-10 112.92/25, unit-11 83.49/16, unit-12 101.23/16,
unit-13 105.36/17, unit-14 56.91/11. Sum = 1214.91 (tiles).

## Gap -> row mapping
- >1.2 s untagged holds + <0.6 s rushed joins + density: AUDIO-BASE-100 gate
  (plans/jobs/ctx/AUDIO-BASE-100.md) already owns audio-base defects; no new
  row per gap (would duplicate the gate). Tagging deliberate holds is part
  of that gate's pause-values work.
- pause_after_s all zero vs "pauses are JSON values": same gate; explicitly
  no-row here, reason: gate row exists and backgrounds/audio fixes are held
  behind it.
- Duration 20:14.9: no-row, reason: Hadi 15:18 timing adjusted at the end.

<!-- learn2017-1213 TLDR-2027-1213 stamp token: GAPCLOSE-LEARN2017-1213 check grep -->

<!-- learn2027-1213 stamp token restored REV-2043-1213: GAPCLOSE-LEARN2027-1213 check grep -->
