# ESC-LESSONS-ROTATE-0300 — LESSONS rotation (row 35121, 2026-12-14 03:05 EST)

Rotated plans/hq/LESSONS.md 354862B -> 298663B (<=300000B): 59 oldest sections
(first moved L-589, last moved Applied-by Reviews L-607..L-610, first kept L-612)
moved verbatim to plans/hq/LESSONS_ARCHIVE_20261214-0305.md (56916B incl header);
split note with before/after bytes in board preamble. Single-writer: only claimed
LESSONS-targeting row was 35121, .lessons.lock acquired nonblocking, board hash
unchanged during rotation. Id check: heading ids 135 unique before (L-589..L-723)
== 112 board + 23 archive after, multiset equal, duplicates none, next free L-724
preserved. Sections 316 = 257 board + 59 archive.
STATS new_items=1 sourced_items=1 events_added=0 gaps_closed=0 duplicates=0 playbook_defects=0 json_writes=0 plan_ready=no
CLAIMS:
1. Board 354862B -> 298663B, archive 56916B — src: wc -c plans/hq/LESSONS.md plans/hq/LESSONS_ARCHIVE_20261214-0305.md.
2. No id lost/duplicated, next L-724 — src: python3 plans/hq/lesson_id.py check (duplicates: none) + next (L-724); heading-id multiset 135=112+23 counted in rotation script.
3. Split note + verbatim move — src: plans/hq/LESSONS.md preamble Archive split 2026-12-14 03:05 EST; archive header plans/hq/LESSONS_ARCHIVE_20261214-0305.md:1.
