# CONVERGENCE AUDIT — 2026-12-15 17:25 EST

Scope: latest Noema review per Ravi-written type, the 30 most recent (by file time, local tree). Classification of each change line is keyword/similarity based (approximate):
- **prior** = says still/unfixed/regressed/reproducing, or word-overlap ≥0.45 with a change line of the previous round
- **edge** = names another catalog type with producer/consumer/ready_when wording
- **new** = neither (a fresh hole on an already-reviewed version); **unicode** = new-hole lines about zero-width, homoglyph, fullwidth, curly quote, strikethrough or markdown decoration
- **accept-eligible** = change verdict whose lines are all new holes: under r-821 the prior lines are fixed, so it would be accept + HARDENING plan jobs

| type | round | verdict | prior | edge | new | unicode | accept-eligible |
|---|---|---|---|---|---|---|---|
| PDF-FINAL100 | r9 | change | 0 | 0 | 6 | 4 | yes |
| OPS-QUEUE-REPAIR | r8 | change | 1 | 0 | 4 | 1 | no |
| AD-HOC | r10 | change | 0 | 0 | 3 | 1 | yes |
| UNIT-SCORE | r9 | change | 0 | 1 | 3 | 2 | no |
| UNIT-PDF | r8 | change | 0 | 0 | 5 | 4 | yes |
| REV-FRAME-PROOF | r5 | change | 2 | 0 | 3 | 1 | no |
| REV-CUT-CHECK | r6 | change | 1 | 2 | 2 | 1 | no |
| PDF-STAMP80 | r8 | change | 0 | 0 | 3 | 2 | yes |
| PDF-RAISE10 | r6 | change | 0 | 0 | 3 | 2 | yes |
| OPS-CONDENSE | r8 | change | 0 | 0 | 5 | 1 | yes |
| OPS-COMMS | r8 | change | 2 | 0 | 2 | 1 | no |
| JSON-REVIEW | r7 | change | 1 | 0 | 3 | 2 | no |
| IMG-GENERATE | r11 | change | 0 | 0 | 4 | 2 | yes |
| BL-LIGHT-CAMERA | r10 | change | 1 | 0 | 1 | 1 | no |
| AUD-SFX-FIND | r9 | change | 0 | 0 | 3 | 1 | yes |
| BEAT-VISUAL-ADD | r8 | change | 2 | 0 | 0 | 0 | no |
| BEAT-CREATE | r9 | change | 2 | 0 | 1 | 1 | no |
| BEAT-CHOREO-ADD | r8 | change | 0 | 0 | 2 | 2 | yes |
| ASSET-PLAN | r13 | change | 1 | 0 | 2 | 2 | no |
| AB-PICK | r11 | change | 0 | 0 | 4 | 2 | yes |
| AB-BUILD | r11 | change | 0 | 0 | 4 | 2 | yes |
| UNIT-JSON | r8 | change | 1 | 0 | 4 | 1 | no |
| UNIT-FINAL100 | r5 | change | 1 | 0 | 4 | 1 | no |
| UNIT-CREATE | r6 | change | 0 | 0 | 5 | 1 | yes |
| UNIT-AUDIO-PASS | r4 | change | 1 | 0 | 4 | 1 | no |
| UNIT-AUDIO-FEEL | r6 | change | 1 | 0 | 3 | 1 | no |
| SCHEMA-DIAGNOSE | r4 | change | 1 | 1 | 2 | 2 | no |
| SCENE-FILL | r4 | change | 1 | 0 | 5 | 0 | no |
| REV-ROW | r5 | change | 1 | 0 | 5 | 1 | no |
| PDF-SEGMENT | r9 | change | 1 | 0 | 5 | 2 | no |

**Totals:** 125 change lines — prior-unfixed ≈21 (17%), edge ≈4 (3%), new holes ≈100 (80%), of which ≈45 are unicode/decoration tricks.
**Accept-eligible:** 12 of 30 reviews carry only new holes. The other 18 still have ≥1 prior or edge line (the prior count over-counts: "still" also appears in new-hole prose), so those owner fixes stay real.

Consequence: from now on review_check refuses unmarked round≥2 change lines (see job_types/README.md). Unicode/decoration canonicalisation is one shared plan job in HARDENING.md, not a per-type change line.
