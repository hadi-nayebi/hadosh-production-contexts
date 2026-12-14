# CTX-TOOLS-JOBVIEWS-UTC (row 2333) producer report 2026-12-13 20:47 EST
STATS: naive now() 1->0; header UTC exact; json_writes=0
CLAIMS: header already timezone-aware (jobviews.py:134); build() header 2026-12-14 01:45 UTC == utc now 01:45 (within 2min), rows6346. Remaining naive now() at backup ts line169 fixed to timezone.utc. grep now( shows only timezone.utc at 134+169. Views not regenerated (no sweep); build() in-memory proof.
