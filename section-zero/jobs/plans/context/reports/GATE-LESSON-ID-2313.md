# GATE-LESSON-ID-2313 — producer report (2026-12-14 00:45 EST)
## STATS
- Planted duplicate L-694 append via copy of plans/hq/lesson_id.py: REFUSED exit 2.
- Planted fresh L-NEXT append: PASS exit 0, allocated L-695 on copy.
- Real board: lesson_id.py check duplicates none exit 0; next L-706. json_writes=0 gaps_closed=0.
## CLAIMS
- Consumer append path refuses explicit/duplicate lesson ids; only L-NEXT allocation under lock passes. Row was satisfied-but-pending past dl00:15 (L-704/L-705), flipped not rebuilt.
