# UPDF-APPLY-U05-7 — anchor B053 to approved Unit 5 v7 (row 42011)

Producer report, 2026-12-14 08:01 EST, dispatcher esc worker. Context only, json_writes=0, zero GitHub calls.

## What changed
- plans/context/B053.md only (plus this report and the job row): `unit_pdf:` anchor line verified present exactly once (not duplicated), UPDF-APPLY-U05-7 anchor block added under it naming panels P105, P15, P106 and the locked line verbatim, frontmatter updated bumped.
- 93 governing STABLE/PLAN/PROPOSED/old-wording lines contradicting those panels stamped `superseded by unit_pdf (unit-05/APPROVED.md): <panel truth>` (old/TX wording, audio take/pace/gaps on old wording, fan/halo and exponential-angle proposals, wire-fleet/procession assets, orbit/held handoffs, layer/camera/pulse/pace specs, stale STABLE/CLOCK/PLAN).
- Panel blocks are the ANCHOR-U05-P105/P15/P106 rows, untouched by this row.

## CHECK results
- grep -c '^unit_pdf: plans/context/units/unit-05-APPROVED-v7.pdf sha256 cb3f9141' plans/context/B053.md = 1
- sha256sum plans/context/units/unit-05-APPROVED-v7.pdf = cb3f9141f9ea73fb85f11b179065787bd1ba217bb7e628331a24fea12b758c0d (matches anchor)
- Locked line verbatim present: "From the side, most of each arrow runs together." (src plans/context/units/unit-05/TRANSCRIPT_LOCKED.md B053 row)
- grep -c 'superseded by unit_pdf (unit-05/APPROVED.md)' plans/context/B053.md = 94 (93 stamped lines + anchor block)
- python3 plans/context/citegate.py plans/context/B053.md exit 0
- consumer-check: anchored grep = 1, citegate exit 0

## STATS
STATS new_items=1 sourced_items=94 events_added=0 gaps_closed=0 duplicates=0 playbook_defects=0 json_writes=0 plan_ready=yes

## CLAIMS
1. B053 anchored to approved Unit 5 v7 PDF with matching sha: src plans/context/B053.md unit_pdf line, plans/context/units/unit-05/APPROVED.md
2. Locked line copied verbatim: src plans/context/units/unit-05/TRANSCRIPT_LOCKED.md B053 row
3. Governing lines contradicting P105/P15/P106 stamped superseded (93): src plans/context/units/unit-05/desc_v7.json panels 105/15/106, plans/context/units/unit-05/VISUAL_NARRATION_v7.md:116-124
4. citegate clean on B053.md: src plans/context/citegate.py exit 0 run 2026-12-14
