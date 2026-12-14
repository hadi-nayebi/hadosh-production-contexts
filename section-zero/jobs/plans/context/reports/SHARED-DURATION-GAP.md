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
