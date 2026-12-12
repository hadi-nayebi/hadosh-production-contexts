# REVIEW-N-N-229 — review of Noema job N-229 (W, B017, 17:01–17:02, 1 min)

## Finding: no claims filed to verify
The beat file `plans/context/B017.md` `## NOEMA` section contains **no per-claim bullets citing N-229**. The only N-229 traces anywhere in the shared space are:
- the counts line `B017.md:31`: "N-229 W 17:01–17:02 · new 3 / sourced 3 · gaps_closed 0 · authority_read y · pending-review (src n-046)"
- `plans/context/STATS-NOEMA.csv:76`: `N-229,B017,W,17:01,17:02,1,3,3,0,0,0,2,pending-review,ravi,0,0,0,no,y`

No report file, no per-claim job doc for N-229 exists in `plans/` or `hq/` (grep: only B017.md, STATS-NOEMA.csv, jobs/ctx/2480.md mention N-229). The beat file itself states her job docs are "on her machine, not here"; the 740-doc share on `muse/sz-noema-ctx` is unintegrated. Per WORKER_BRIEF reviewer step "report missing": do not hunt for the worker's work — the 3 claimed items are unverifiable here.

## The one traceable claim: era shift (UNVERIFIED, not contradicted)
The only substantive claim traceable to N-229's cited source n-046 is `B017.md:27`: "+0.6333s era shift recurring B009-B020" (n-046, 17:03 EST; N-229 ran 17:01–17:02, filed as n-046). Its source chain is R-148 → `~/memory/2026-12-11.md#L2467`, a memory note recording Noema's own report — circular, not a primary source. `plans/context/CLOCK.md` has no B009–B020 rows and no mention of +0.6333s. The number is neither confirmed nor contradicted by any primary source read here; measuring it from the cut / `oned/` sources is a CLK measurement job, not this review.

## Verdicts
1. Claimed items filed in shared space: 0 of 3 — no bullets, no report, no job doc. UNVERIFIABLE.
2. Counts line (new 3 / sourced 3 / gaps_closed 0 / authority_read y): matches the CSV row exactly. CONSISTENT (counts only, not the items).
3. Era-shift claim (+0.6333s, B009–B020): present in 12 beat files (B009–B020) as the n-046 bullet, but cited only to a memory pointer to Noema's own message; CLOCK.md silent. UNVERIFIED.
4. Duplicates: none found. OK.
5. json_writes: 0. OK.

STATS new_items=3 sourced_items=3 verified_ok=0 verified_wrong=0 duplicates=0 playbook_defects=2 events_added=0 gaps_closed=0 json_writes=0 plan_ready=no effective=no

playbook fix: Noema W rows must file their per-claim bullets (or a report) in the shared space before a review can verify them — a counts-only fold (MERGE-1830) leaves the review with nothing to check; and a clock claim must cite CLOCK.md or a measured onset, never a memory pointer to the reporter's own message.
