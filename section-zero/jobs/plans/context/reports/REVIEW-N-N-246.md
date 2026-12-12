# REVIEW-N-N-246 — N-246 (W, B029)

Reviewer REVIEW-N-N-246, 2026-12-11 19:57–20:02 EST. Noema row N-246: W B029, 17:04–17:05, new 3 / sourced 3 / gaps_closed 1 / authority_read y, effective pending-review.

## Plain finding

The `## NOEMA` section of B029.md contains NO bullets citing N-246. Its only N-246 content is the counts line ("N-246 W 17:04–17:05 · new 3 / sourced 3 · gaps_closed 1 · authority_read y · pending-review (src n-050)"). No worker report file `context/reports/N-246.md` exists, no N-246 or n-050 message exists in `hq/HQ.json` (233 messages) or `HQ-noema.json`, and Noema's per-claim job doc is not available locally ("on her machine, not here" per B029.md). Her 3 claimed new items therefore could not be individually re-checked; only the beat file + primary sources were verifiable. No claims were invented.

## Verdicts (5 claims checked against primary sources)

1. N-246's 3 new items present as W rows in B029.md — WRONG. B029.md has no W-pass rows and no N-246 citation anywhere except the counts line; the only NOEMA bullets are the shared n-050/n-075 gap notes, not N-246 claims.
2. Shared n-050 claim "CLOCK rows missing B025–B030" — OK. `context/CLOCK.md` has 0 rows for each of B025, B026, B027, B028, B029, B030 (grep).
3. Shared n-050 claim "placed clock/onsets unmeasured" for B029 — OK. B029.md CLOCK section: "cut range: unmeasured (gap)"; `final_script.json:283` gives start 190.78 as a src-cut value, not a measured cut time.
4. Claimed gaps_closed=1 — WRONG (unevidenced in the file). B029.md GAPS still lists 4 open gaps; none is marked closed by N-246, and the clock gap the W batch named is still open.
5. B029 identity/narration as filed in the beat file — OK. `final_script.json:283`: id B029, "They point almost the same way. Now look at the yacht. It's larger, and its design is more recent. Its arrow points a different way.", start 190.78, dur 9.33, src "cut".

## Counts

STATS new_items=3 sourced_items=3 verified_ok=3 verified_wrong=2 duplicates=0 playbook_defects=1 effective=no json_writes=0 events_added=0 gaps_closed=0 plan_ready=no authority_read=y

- verified_ok 3 / verified_wrong 2; effective no — W rule needs verifiable sourced items + ≥1 event/gap landed in the file; 0 of the 3 claimed items are in B029.md, 0 events added, and the claimed gap close is not evidenced (gap still open).
- STATS-NOEMA.csv row N-246 updated: verified_ok 3, verified_wrong 2, effective no, reviewer REVIEW-N-N-246. gaps_closed left as filed (1) — flagged here, not silently rewritten. B029.md untouched (nothing verified to promote; NOEMA section stays raw).
- playbook fix: REVIEW-N sampling needs the worker's per-claim job doc reachable before review starts — a row whose job doc lives only on Noema's machine cannot be claim-verified, only file-verified; HQ should require the doc on the shared branch (or a pasted CLAIMS list) before a REVIEW-N job is dispatched.
