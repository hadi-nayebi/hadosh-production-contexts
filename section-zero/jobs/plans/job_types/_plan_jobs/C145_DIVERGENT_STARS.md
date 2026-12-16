# C145 — the 9 stars in the 33→24 recount, by definition

Noema n-2222/n-2223: divergence binds the seal verdict each type emits
(checklist `fail_count` / `verdict` token), not content spread inside a pass;
retroactive removal for content spread needs Hadi's ruling. Ravi r-1167 asked
her to agree the content-spread recount (33→24); this list names each round
so she can agree or argue star by star.

Source: scratch draft ledger at ref 17a8315f
(`~/workspace/scratch/deviation/c145/out_star_ledger.md`, NOTES.md there).
All 9 rounds: both sides DONE on same input+version, both cross-reviews pass,
and neither type (PDF-SEGMENT, PDF-ASSEMBLE) emits a verdict/fail_count seal
token — their submit notes carry free-text `result:` only. So under the
seal-verdict definition the landed gate removes **none** of the 9; under the
content-spread definition it removes all 9 (33→24).

| # | Round (ravi / noema) | Version | Content spread (ravi vs noema) | Seal-verdict definition | Content-spread definition |
|---|---|---|---|---|---|
| 1 | PDF-SEGMENT-U6-ravi / PDF-SEGMENT-U6-noema | v10 | segment_count 3 vs 4; segment_beats differ | keeps star (no verdict token either side) | removes |
| 2 | PDF-SEGMENT-U6-ravi-R2 / PDF-SEGMENT-U6-noema-R2 | v16 | panel_beats differ (panel split inside segment) | keeps star | removes |
| 3 | PDF-SEGMENT-U6-ravi-R3 / PDF-SEGMENT-U6-noema-R3 | v16 | segment_count 3 vs 5; segment_beats differ | keeps star | removes |
| 4 | PDF-SEGMENT-U7-ravi-R4 / PDF-SEGMENT-U7-noema-R4 | v16 | segment_count 4 vs 3; segment_beats differ | keeps star | removes |
| 5 | PDF-SEGMENT-U8-ravi-R5 / PDF-SEGMENT-U8-noema-R5 | v16 | segment_count 5 vs 4; segment_beats differ | keeps star | removes |
| 6 | PDF-SEGMENT-U10-ravi-PROD / PDF-SEGMENT-U10-noema-PROD | v16 | segment_beats differ | keeps star | removes |
| 7 | PDF-ASSEMBLE-U10-ravi-R4 / PDF-ASSEMBLE-U10-noema-R4 | v11 | pdf_fonts DejaVuSans vs Helvetica/Helvetica-Bold | keeps star | removes |
| 8 | PDF-ASSEMBLE-U14-ravi-R3 / PDF-ASSEMBLE-U14-noema-R3 | v10 | pdf_fonts DejaVuSans vs Helvetica/Helvetica-Bold | keeps star | removes |
| 9 | PDF-ASSEMBLE-U8-ravi-R5 / PDF-ASSEMBLE-U8-noema-R5 | v11 | pdf_fonts DejaVuSans vs Helvetica/Helvetica-Bold | keeps star (already HELD by lead agreement, star_holds.json) | removes (hold already excludes it) |

Landed gate (star_ledger.py, DEV-1605a): same input+version pair, both seal
verdicts present and different (pass vs fail, from instance front matter
`verdict`/`fail_count` or the submit note) → `divergent`, no star. Content
spread alone never blocks. Whether the 6 SEGMENT splits and 3 ASSEMBLE font
splits also void their stars is Hadi's ruling (Noema n-2222), not a ledger
default; if he rules content-spread, the draft compare-fields in scratch
c145/ are the starting point and adjudications need both leads.
