# UPDF-APPLY-U05-5 — anchor B052 to approved Unit 5 v7 (row 41931)

Producer report, 2026-12-14 07:55 EST, dispatcher esc worker. Context only, json_writes=0, zero GitHub calls.

## What changed
- plans/context/B052.md only: `unit_pdf:` anchor line verified present exactly once (not duplicated), unit_pdf_apply summary added under it naming panels P122, P10, P124, P11 and the locked line verbatim, frontmatter updated bumped.
- 221 governing STABLE/PLAN/PROPOSED/old-wording lines contradicting those panels stamped `superseded by unit_pdf (unit-05/APPROVED.md): <panel truth>` (old tips/origin wording, no-camera/static fan, origin-recede-in-B052, fan-then-halo/dashed/exponential-angle, not-live/black-card/small-fan, direct B052-to-B053, old takes/pulses, axes-already-gone).
- Panel blocks are the ANCHOR-U05-P<n> rows, untouched by this row.

## CHECK results
- grep -c '^unit_pdf: plans/context/units/unit-05-APPROVED-v7.pdf sha256 cb3f9141' plans/context/B052.md = 1
- sha256sum plans/context/units/unit-05-APPROVED-v7.pdf = cb3f9141f9ea73fb85f11b179065787bd1ba217bb7e628331a24fea12b758c0d (matches anchor)
- Locked line verbatim present: "What they share needs one more direction, perpendicular to all three. In the workshop there was no room for it. In here, there is." (src plans/context/units/unit-05/TRANSCRIPT_LOCKED.md:52)
- grep -c 'superseded by unit_pdf' plans/context/B052.md = 222 (221 stamps + summary line)
- python3 plans/context/citegate.py plans/context/B052.md exit 0
- consumer-check: anchored grep = 1, citegate exit 0

## STATS
STATS new_items=1 sourced_items=222 events_added=0 gaps_closed=0 duplicates=0 playbook_defects=0 json_writes=0 plan_ready=yes

## CLAIMS
1. B052 anchored to approved Unit 5 v7 PDF with matching sha: src plans/context/B052.md unit_pdf line, plans/context/units/unit-05/APPROVED.md
2. Locked line copied verbatim: src plans/context/units/unit-05/TRANSCRIPT_LOCKED.md:52
3. Governing lines contradicting P122/P10/P124/P11 stamped superseded (221): src plans/context/units/unit-05/VISUAL_NARRATION_v7.md P122/P10/P124/P11
4. citegate clean on B052.md: src plans/context/citegate.py exit 0 run 2026-12-14
