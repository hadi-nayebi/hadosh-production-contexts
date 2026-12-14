# UPDF-APPLY-U05-6 — anchor B052.1 to approved Unit 5 v7 (row 41971)

Producer report, 2026-12-14 07:54 EST, dispatcher worker. Context only, json_writes=0, zero GitHub calls.

## What changed
- plans/context/B052.1.md only: `unit_pdf:` anchor line verified present exactly once (not duplicated), unit_pdf_apply summary added under it naming panels P12, P13, P123, P14 and the locked line verbatim, frontmatter updated bumped.
- 4 governing lines contradicting those panels stamped `superseded by unit_pdf (unit-05/APPROVED.md): <panel truth>` (PROPOSED picture pull-back, gaps[2] pull-back/row-8494 check, STANDARDS camera pull-back spline, DOC/H future-approval governance). Lines consistent with the panels left unstamped.
- Panel blocks are the ANCHOR-U05-P<n> rows, untouched by this row.

## CHECK results
- grep -c '^unit_pdf: plans/context/units/unit-05-APPROVED-v7.pdf sha256 cb3f9141' plans/context/B052.1.md = 1
- sha256sum plans/context/units/unit-05-APPROVED-v7.pdf = cb3f9141f9ea73fb85f11b179065787bd1ba217bb7e628331a24fea12b758c0d (matches anchor)
- Locked line verbatim present: "Look closer. Keep the tips where they are, and follow the arrows back. They don't start here. Their origin is much, much farther away." (src plans/context/units/unit-05/TRANSCRIPT_LOCKED.md:53; grep -F count 2 incl. summary)
- grep -c 'superseded by unit_pdf (unit-05/APPROVED.md)' plans/context/B052.1.md = 4
- python3 plans/context/citegate.py plans/context/B052.1.md exit 0
- consumer-check: anchored grep = 1, citegate exit 0

## STATS
STATS new_items=1 sourced_items=5 events_added=0 gaps_closed=0 duplicates=0 playbook_defects=0 json_writes=0 plan_ready=no

## CLAIMS
1. B052.1 anchored to approved Unit 5 v7 PDF with matching sha: src plans/context/B052.1.md unit_pdf line, plans/context/units/unit-05/APPROVED.md
2. Locked line copied verbatim: src plans/context/units/unit-05/TRANSCRIPT_LOCKED.md:53
3. Governing lines contradicting P12/P13/P123/P14 stamped superseded (4): src plans/context/units/unit-05/desc_v7.json panels 12/13/123/14, plans/context/units/unit-05/VISUAL_NARRATION_v7.md P12/P13/P123/P14
4. citegate clean on B052.1.md: src plans/context/citegate.py exit 0 run 2026-12-14
