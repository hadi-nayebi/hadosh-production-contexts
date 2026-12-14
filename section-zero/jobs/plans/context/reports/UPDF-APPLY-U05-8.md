# UPDF-APPLY-U05-8 — anchor B053.1 to approved Unit 5 v7 (row 42051)

Producer report, 2026-12-14 08:02 EST, dispatcher worker. Context only, json_writes=0, zero GitHub calls.

## What changed
- plans/context/B053.1.md only: `unit_pdf:` anchor line verified present exactly once (not duplicated), unit_pdf_apply summary added under it naming panels P16, P110, P111, P17, P112, P18, P113 and the locked line verbatim, frontmatter updated bumped.
- 12 governing lines contradicting those panels stamped `superseded by unit_pdf (unit-05/APPROVED.md): <panel truth>` (STABLE not-in-live/staging, PROPOSED two-forms/steep-curves picture, gaps[0] no-take, gaps[1] no-window/clock, gaps[2] picture-not-built, density/sync/motion/transitions/space3d/watch lines built on straight-vs-curved form entries, morph, or two-forms reveal, DOC/H future-approval governance). Locked narration and pacing/caption/music/colour/clutter measurements consistent with the panels left unstamped.
- Panel blocks are the ANCHOR-U05-P<n> rows, untouched by this row.

## CHECK results
- grep -c '^unit_pdf: plans/context/units/unit-05-APPROVED-v7.pdf sha256 cb3f9141' plans/context/B053.1.md = 1
- sha256sum plans/context/units/unit-05-APPROVED-v7.pdf = cb3f9141f9ea73fb85f11b179065787bd1ba217bb7e628331a24fea12b758c0d (matches anchor)
- Locked line verbatim present: "There are two ways to draw these arrows. As straight lines from the distant origin. Or curving in toward a local origin, the one every three-dimensional view needs, where they differ only at their tips. We'll stay with the straight lines, and bring the local view back when we need it." (src plans/context/units/unit-05/TRANSCRIPT_LOCKED.md:55; grep -F count 3 incl. summary)
- grep -c 'superseded by unit_pdf (unit-05/APPROVED.md)' plans/context/B053.1.md = 12
- python3 plans/context/citegate.py plans/context/B053.1.md exit 0
- consumer-check: anchored grep = 1, citegate exit 0

## STATS
STATS new_items=1 sourced_items=5 events_added=0 gaps_closed=0 duplicates=0 playbook_defects=0 json_writes=0 plan_ready=no

## CLAIMS
1. B053.1 anchored to approved Unit 5 v7 PDF with matching sha: src plans/context/B053.1.md unit_pdf line, plans/context/units/unit-05/APPROVED.md
2. Locked line copied verbatim: src plans/context/units/unit-05/TRANSCRIPT_LOCKED.md:55
3. Governing lines contradicting P16/P110/P111/P17/P112/P18/P113 stamped superseded (12): src plans/context/units/unit-05/VISUAL_NARRATION_v7.md P16/P110/P111/P17/P112/P18/P113
4. citegate clean on B053.1.md: src plans/context/citegate.py exit 0 run 2026-12-14
