# FR2R-PDF-SEG-CONTEXT-U6S1-RAVI — job 2 v8 re-run, Ravi side

## STATS
- type PDF-SEG-CONTEXT v8; instance PDF-SEG-CONTEXT-U6S1-ravi-r2, SUBMITTED, own_minutes 0.3 (claimed 20:39:59 -> sealed 20:40:18 EST)
- wall clock: handoff read 20:37:51 -> sealed 20:40:18 = 2.5 min (most of it the engine crash below)
- pack: unit-06 header, 13 cited claims, cites pinned to fresh head 47447abf; content carried from v7 pack, only unit spelling + cite sha changed
- checks: D1 pdf_checks context --unit unit-06 exit 0; D2 container_checks note exit 0; old v7 pack under v8 exit 1 (header unit 'U6' not canonical) as expected

## CLAIMS (findings)
1. ENGINE CRASH: jobs.py readiness died on hand-edited instance front matter (unquoted ": " in history notes in both job-2 v7 instances; duplicate evidence/at keys in job-1 instance). One bad file blocked every claim. Fixed: all_inst() warns and skips unreadable instances (selftest 48/48); repaired the three files' YAML, text unchanged (duplicate review keys kept as second_evidence/second_at).
2. Hand-editing instance front matter is how review stamps landed; engine write() uses yaml.safe_dump and cannot produce these. Stamps must go through jobs.py review/state, or the writer must validate.
