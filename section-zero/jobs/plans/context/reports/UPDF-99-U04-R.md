# UPDF-99-U04-R (row 11572) — producer report
2026-12-13 16:10 EST, owner ravi, json_writes 0 (no staging/live/JSON timing writes).

## STATS
- PDF v5: unit-04-storyboard-v5.pdf, 16 pages, sha256 e628b149556b…; pdftotext 0 lines (image pages), evidence via build_pdf_u04_v5.py + desc_v5.json.
- F1–F8 dispositioned in plans/context/units/unit-04/NOEMA_REVIEW_v5_DISPOSITION.md: F1 partial, F2 resolved-but-stale-text, F3 not a PDF defect, F4 partial, F5 valid (tally 9/2/2), F6/F7 valid in CLOCK_TABLE, F8 labelled/cross-review owed.
- Measured defects: 7/18 panels (P2/P6/P7/P8/P10/P11/P18) pre-9551 move times; CLOCK_TABLE 13/13 rows pre-9551; audio_owed 0/18.
- Recompute (recompute_consol_v5.py, run twice, idempotent): weights 100, score 95.25 → 84.41; description 11/18, clock 0.5, noema 0.4, comic 0.95.
- No re-render: other UPDF renders running (u03 warm_png, u05/u10 Blender via render_slot.sh).

## CLAIMS
- Cross-check item stays 0.4/1 honestly: Noema never read the finished PDF; her flags dispositioned by Ravi is not her page/panel verdict.
- Unit 4 PDF v5 is NOT at 99 and must not be presented as 99; exact path to real 99 named in disposition (v6 text fixes, CLOCK_TABLE regen, rebuild + fresh check, Noema finished-PDF verdict, comic arrow colour; ceiling 98.25 without comic fix, Hadi 1% his).
- Files changed: jobs/ctx/11572.md, context/units/unit-04/NOEMA_REVIEW_v5_DISPOSITION.md, recompute_consol_v5.py, consolidation_v5.json, NOEMA_CROSSCHECK_v5.md, CLOCK_TABLE.md, this report.
