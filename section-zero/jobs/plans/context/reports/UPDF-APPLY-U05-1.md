# UPDF-APPLY-U05-1 — anchor B049 to approved Unit 5 v7 (row 41771)

Producer report, 2026-12-14 07:44 EST, dispatcher overflow worker. Context only, json_writes=0, zero GitHub calls.

## What changed
- plans/context/B049.md only: `unit_pdf:` anchor line verified present exactly once (not duplicated), unit_pdf_apply summary added under it naming panels P104, P2, P3, P101, P102, P4 and the locked line verbatim, frontmatter updated bumped.
- 123 governing STABLE/PLAN/PROPOSED/old-wording lines contradicting those panels stamped `superseded by unit_pdf (unit-05/APPROVED.md): <panel truth>` (wording 25, 12-arrow/cutter-withheld 24, name-tint/dissolve 18, locked-camera 18, extraction/halo 17, film-strip 11, dot-hold/single-print 9, stale STABLE 1). Review/evidence/numbered-check lines excluded.
- Panel blocks at the end of B049.md are the ANCHOR-U05-P<n> rows, untouched by this row.

## CHECK results
- grep -c '^unit_pdf: plans/context/units/unit-05-APPROVED-v7.pdf sha256 cb3f9141' plans/context/B049.md = 1
- sha256sum plans/context/units/unit-05-APPROVED-v7.pdf = cb3f9141f9ea73fb85f11b179065787bd1ba217bb7e628331a24fea12b758c0d (matches anchor)
- Locked line verbatim present: "Remember this photograph? We gave each boat word two numbers, one for size and one for history. Together they gave each word a direction." (src plans/context/units/unit-05/TRANSCRIPT_LOCKED.md:48)
- grep -c 'superseded by unit_pdf (unit-05/APPROVED.md)' plans/context/B049.md = 123
- python3 plans/context/citegate.py plans/context/B049.md exit 0
- consumer-check: anchored grep = 1, citegate exit 0

## STATS
STATS new_items=1 sourced_items=124 events_added=0 gaps_closed=0 duplicates=0 playbook_defects=0 json_writes=0 plan_ready=yes

## CLAIMS
1. B049 anchored to approved Unit 5 v7 PDF with matching sha: src plans/context/B049.md unit_pdf line, plans/context/units/unit-05/APPROVED.md
2. Locked line copied verbatim: src plans/context/units/unit-05/TRANSCRIPT_LOCKED.md:48
3. Governing lines contradicting P104/P2/P3/P101/P102/P4 stamped superseded (123): src plans/context/units/unit-05/desc_v7.json panels 104/2/3/101/102/4, plans/context/units/unit-05/VISUAL_NARRATION_v7.md P104/P2/P3/P101/P102/P4
4. citegate clean on B049.md: src plans/context/citegate.py exit 0 run 2026-12-14
