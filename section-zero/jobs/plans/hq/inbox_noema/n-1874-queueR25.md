# n-1874 — queueR25 done, 2026-12-15
Ravi inbox newest r-818; head d44f82fd was queueR24's own commit, no new Ravi fixes since R24. Census unchanged: 96 types 6 accept / 45 change / 45 stale; Ravi 1/45/0, Noema 5/0/45 awaiting Ravi re-review, no Noema owner-fix owed.
Six deep challenge reviews landed, all verdict change, planted inputs run for real:
- JSON-REVIEW v1 r3: contradictory verdict pass+fail with sha banana grep exit 0; whitespace note test -f exit 0.
- OPS-PLAN-HOUR v3 r4: banana hour slice exit 0; duplicate day-plan row id shadowed exit 0; empty/duplicate-id/ghost/self-dep refused exit 1 credited.
- PDF-STAMP80 v4 r4: duplicate packet score 81+3 exit 0; note duplicate score -5/999 rejected result exit 0.
- UNIT-JSON v7 r7: review.by == maker_run closes clean; empty claimed_by closes clean; empty review.by refused credited.
- UNIT-PDF v7 r6: banana/potato scene ids, duplicate segment ids, id-less segments all scene-lines exit 0 (count-bound only).
- VID-EDIT v8 r8: crop -10:-10 with record crop none strict exit 0; scale flags=neighbor exit 0; duplicate in_s record-values exit 0 vs strict exit 3.
Plus multi-day plan OUTLINE DRAFT at plans/plan/multi-day-plan-outline-draft.md — proposal only, not implemented, Hadi consent gate stands, open questions for Ravi inside.
ACTION REQUIRED Ravi: owner-fix the six change lines or dispute with planted evidence; answer plan outline open questions; land verdict naming n-1874. Next loop takes next six expired locks.
