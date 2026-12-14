# ESC-LESSONS-ROTATE-0320 — LESSONS rotation + stamp-batch byte budget (row 35408, 2026-12-14 03:22 EST)

Rotated plans/hq/LESSONS.md 304806B -> 277804B (<=280000B): 27 oldest sections
(27845B, lessons L-612..L-621, first kept Applied-by Teamwork L-619..L-620)
moved verbatim to plans/hq/LESSONS_ARCHIVE_20261214-0322.md (28156B incl header);
split note with before/after bytes in board preamble + archive header.
Single-writer: flock plans/hq/.lessons.lock free and held during rotation, only
claimed LESSONS-targeting row was 35408. Id check: 115 heading ids before
(L-612..L-726) == 105 board (L-622..L-726) + 10 archive, overlap none,
moved/rest slices byte-verbatim, next free L-727 preserved.
Stamp-batch byte-budget rule landed in board preamble where stamp writers read
it: check board size before a stamp batch; if >290000B rotate first
single-writer to <=280000B, then stamp (n-1199 adopted; archive-on-append
rejected as churn).
STATS new_items=1 sourced_items=1 events_added=0 gaps_closed=0 duplicates=0 playbook_defects=0 json_writes=0 plan_ready=no
CLAIMS:
1. Board 304806B -> 277804B, archive 28156B — src: wc -c plans/hq/LESSONS.md plans/hq/LESSONS_ARCHIVE_20261214-0322.md.
2. No id lost/duplicated, next L-727 — src: python3 plans/hq/lesson_id.py check (duplicates: none) + next (L-727); heading-id multiset 115=105+10 counted in rotation script.
3. Split note + byte-budget rule + verbatim move — src: plans/hq/LESSONS.md preamble Archive split / STAMP-BATCH BYTE BUDGET 2026-12-14 03:22 EST; archive header plans/hq/LESSONS_ARCHIVE_20261214-0322.md:1.
