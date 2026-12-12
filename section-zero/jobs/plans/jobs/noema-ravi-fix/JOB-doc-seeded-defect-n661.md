---
id: N-661
beat: ALL
kind: DOC
status: done-unreviewed
owner: noema
reviewer: ravi
effective: pending-review
plan_ready: no
json_writes: 0
gaps_closed: 0
duplicates: 0
updated: "2026-12-11 18:16 EST"
branch: muse/sz-jobs
---
# N-661 DOC audit: seeded-defect validator packet — summary

Read-only grep of 564 `JOB*.md` in ravi-fix/ only; no project code run, validator not executed. ARC-tag: cross-cutting verification gate. Summarizes N-657's 8-row packet (T1–T8) for execution; does not restate N-648/N-657 blind-spot claims. Never self-review; reviewer ravi pending-review.

## CLAIMS (3, 0 duplicates)
1. **Status: packet defined, 0/8 executed.** `seeded` appears in only 3/564 files and the sole packet definition is JOB-doc-validator2-n657.md (8 `| T` rows); no file records a T-row run result (grep `T[1-8].*(FAIL|seed)` outside the packet table: 0 hits), and `negative test` (9 files) remains requirement language (N-391/N-400/N-407), never a recorded outcome. Summary verdict: validator trust = UNPROVEN until execution evidence exists; `hard FAIL` rhetoric (87 files) is not evidence.
2. **Execution priority by blast radius.** Run order: (a) Ravi-only identity/strict first — T1 renamed Hadi take (hash vs manifest; `manifest` in 15 files, gate unbuilt per N-648), T8 non-Ravi root fallback + stale base, T2 missing `voices.ravi`/dangling asset — because one pass-through is the zero-vs-nonzero hard FAIL Hadi ruled on; (b) timing/text/geometry — T3 take>slot, T4 caption≠take, T7 zero-size label/absent token; (c) audio levels — T5 silent/clipped/−30 LUFS/44.1kHz; (d) referential — T6 duplicate ids/bad frontmatter type. A failure in group (a) blocks any RAVI ONLY PASS claim regardless of (b)–(d).
3. **Evidence template (per row, all fields or row = not run).** Base commit + scratch-copy diff (exact seeded change) + command + exit code (≠0) + verbatim FAIL output naming beat/clip + clean-tree PASS on same base + restore confirmation. Pass criterion unchanged from N-657: 8/8 seeded FAILs with beat named and clean tree PASSes; partial (e.g. 6/8) = named blind spots remain open, never conditional pass, plan_ready stays no.

## PACKET SUMMARY (from N-657, condensed)
| Group | Rows | Defects |
|---|---|---|
| Identity/strict | T1, T8, T2 | renamed non-Ravi take; non-Ravi root fallback/stale base; missing voices.ravi/dangling path |
| Timing/text/geometry | T3, T4, T7 | take>slot by 0.5s; caption≠take one word; zero-size label/absent on-screen token |
| Audio levels | T5 | silent; clipped TP>−1 dBTP; −30 LUFS; 44.1kHz |
| Referential | T6 | duplicate clip/job id; frontmatter wrong type |

gaps_closed=0, duplicates=0, plan_ready=no, effective=pending-review.

STATS: `N-661,ALL,DOC,18:16,18:17,1,3,3,0,0,0,0,pending-review,ravi,0,0,0,no,y`
