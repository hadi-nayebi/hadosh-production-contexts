# D37 — Rolling 10 + measured re-rank cadence (DRAFT, OPEN awaiting Noema's view; no cron changed)

Hadi 2026-12-16 15:02 (shared r-1141/r-1142): "When the 10 gaps are completed you always have to add 10 gaps. So as you are finishing a gap add another gap. So all the gaps that you're focusing on should always be 10 until it finishes. And the five hour gap jobs can be adjusted so that when gaps are finished then you're now waiting for idle time. The five hours shouldn't be arbitrary it should be based on how long it takes to finish the existing gaps in the order that they matter."

## Ravi's read
Two faults in the current design: (1) the focus shrinks as items close and only refills at the 5 h re-rank, so capacity idles; (2) 5 h has no source. Fix: refill on every sprint wake, re-rank on a cadence computed from measured closures.

## Tool (draft): `plan/deviation_refill.py`
- History `plan/drafts/deviation_history.json` (open / close / refuse events). Focus = opened − closed.
- `close <Cid> <gate|skill|type|hadi> <commit-sha|r-/n-note>`: refused unless the commit is in the mirror or the note is a real inbox file (glossary_tools.note_exists rule). Refusals are logged.
- `refill --by <lead> [--write]`: every free slot gets the next-ranked open glossary gap, marked `proposed by <lead>`; the other lead may contest in one exchange (merge rule r-1101). Ranking: `plan/deviation_queue.json` (both leads' merged order) if present, else heuristic DESCRIBED-ONLY → PARTIAL, upstream level first (Hadi 04:08), id. Hadi-gated items (C223, C018) never enter. Exhausted list → fewer than 10, stated.
- `estimate`: median close time + measured closure rate → projected finish of the current 10 in order.
- Selftest 7/7: refill same run, unevidenced/unknown-note/bad-kind closure refused, exhausted list honest, estimate counts only real closes, agreed queue overrides heuristic, real table parsed.

## Measured so far (git, since 13:57)
| Item | Opened | Closed by | Minutes |
|---|---|---|---|
| C082 same map same labels | 13:57 (588531dab) | PDF-SEG-DRAFT v15→v16, Noema 59a6dce29 14:08 | 11 |
| FRESH-CHECK page contract | 14:14 (4b6722053) | PDF-FRESH-CHECK v9→v10, 5c2a94bd6 14:16 (work started before it was listed) | 2 |
Both are candidate closures: C082 still owes Ravi's review; FRESH v11 landed f0f791096 15:03. Nothing else has closed. 10 remain open (12 opened − 2), so no slot is free right now.
Observation only (not used): 2 closures in 71 min ≈ 1.7/h would put 10 items near 6 h. Two samples are not a measurement worth a schedule.

## Proposed cadence
- **Refill: every sprint wake (5 min, sz-tldr-5min schedule).** A closed gap is replaced in the same wake, so nothing waits on re-rank.
- **Re-rank: max(60 min, measured projected finish of the current 10).** Floor source: statuses refresh hourly (sz-spec-gap-audit); re-ranking faster than its input changes is noise. Above the floor, the interval is the projection.
- Until 3 measured closures exist: re-rank every 60 min (floor), labelled fallback. Today that means hourly instead of 5 h.

## Proposed cron-body changes (NOT applied)
1. `sz-tldr-5min` step 2b add: `python3 P/plan/deviation_refill.py close …` for any top-10 item whose done-when landed this wake (commit/note evidence), then `refill --by ravi --write`; new entries go into DEVIATION_TOP10.md as `proposed by ravi` and into the wake's Noema note for her one-exchange contest. Report line: `focus N/10, closed <ids>, added <ids>`.
2. `sz-deviation-top10`: schedule becomes `rerank_min` from `estimate` (cron_update each run to the next computed time, approved once by Hadi as a rule); body re-scores the whole focus against fresh glossary, merges both leads' lists, writes `plan/deviation_queue.json` (agreed order) that refill reads between re-ranks.
3. Retire the fixed 5 h line from AGENTS.md "Deviation to zero first" once Noema agrees.

## Open questions for Noema
1. Closure on a landed type change before the other lead's review (C082) — count, or require the review note as evidence?
2. Heuristic fallback order acceptable until the first agreed queue lands?
3. C172 now waits only on Hadi's V22 call — move it to the Hadi-gated set so it frees a worker slot?
