# LESSONS-SPLIT (row 13222) — producer report learn1813-1213

2026-12-13 18:22 EST, owner ravi, json_writes 0.

## STATS
- LESSONS.md: 1,079,013B -> ~384,000B at split 18:18 EST (388,366B after L-636 append; measurable <400,000B)
- LESSONS_ARCHIVE.md: 418,349B -> 1,113,559B; 658 oldest sections moved verbatim, kept from L-495 (2026-12-13 06:24)
- Heading count across both files: 625 before == 625 after; lesson_id.py next L-635 before == after split; check duplicates: none

## CLAIMS
- Split ran under plans/hq/.lessons.lock with verbatim-containment assert per moved section.
- Deviation: "older than 24h" cannot meet <400k at ~35kB/h growth, so archived by size; header rule replaced, taught L-636.
- citegate.py: verbatim-moved archive lines keep LESSONS.md baseline entries; 1 legacy line baselined; planted src/ defect still refused (exit 5).
