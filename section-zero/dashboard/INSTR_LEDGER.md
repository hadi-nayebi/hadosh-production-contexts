# Dashboard instruction improvements (Hadi 2026-12-12 14:59)

| Time | Improvement | Signal | Check |
|---|---|---|---|
| 2026-12-12 16:46 | PARSER DRIFT enforced in code: collect.py v78 parser_missed_fresh diagnostic instead of a 7th workers regex; fixed STATUS line row 7832 | workers.parser_missed_fresh=false and log_at fresh in snapshot after dispatcher adopts STATUS line | 2026-12-12 17:46 EST |
| 2026-12-12 16:46 | Definition-beside-number: trajectories/film/flags/lessons notes shipped in payload (L-313) | no neighbour-panel definition mismatch flagged next 3 runs | 2026-12-12 19:46 EST |
| 2026-12-12 17:42 | Verified 16:46 parser-drift diagnostic: kept — parser_missed_fresh=true correctly labelled 17:41, row 7832 still pending so signal not yet met, check moved 18:15 via HQ 1742-1. Definition-beside-number: kept, extended v79 (open_total/slots_note/build-gap ids) | parser_missed_fresh=false by 18:15; no definition mismatch next run | 2026-12-12 18:42 EST |
| 2026-12-12 17:42 | New: planted-case test file test_v79.py shipped with collector (L-323) — every collector version adds an assert for its headline count | test_v79.py exit 0 on snapshot 354; next version extends it | 2026-12-12 18:42 EST |
