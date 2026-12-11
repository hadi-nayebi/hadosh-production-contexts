# Section Zero job ledger (sz_job.py writes it; one row per job)

| job | family | category | stretch | agent | title | start (EST) | end (EST) | took | status | effective | commit | deliverable | note | assignee |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| J0001 | FIX | JSON-1 | — | authorA | P900 build | 2026-12-11 09:10:57 |  |  | running | — | — | — |  | ravi |
| J0002 | REVIEW | REVIEW | — | revB | P900 review (reviews J0001) | 2026-12-11 09:11:01 | 2026-12-11 09:11:06 | 0:05 | resumed→J0003 | — | — | — | resume: step 3 | ravi |
| J0003 | REVIEW | REVIEW | — | revC | resumes J0002: P900 review (reviews J0001) | 2026-12-11 09:11:10 | 2026-12-11 09:11:15 | 0:05 | resumed→J0004 | — | — | — | resume: step 4 | ravi |
| J0004 | REVIEW | REVIEW | — | revD | resumes J0003: P900 review (reviews J0001) | 2026-12-11 09:11:22 | 2026-12-11 09:11:50 | 0:28 | resumed→J0006 | — | — | — | resume: step 5 | ravi |
| J0005 | FIX | JSON-1 | — | otherE | P901 other | 2026-12-11 09:11:27 |  |  | running | — | — | — |  | ravi |
| J0006 | REVIEW | REVIEW | — | revF | resumes J0004: P900 review (reviews J0001) | 2026-12-11 09:12:03 |  |  | running | — | — | — |  | ravi |
