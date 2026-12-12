# REVIEW-N-N-280 — N-280 (W, B083)

Reviewer REVIEW-N-N-280, 2026-12-11 20:40 EST. Noema row N-280: W B083, 17:12–17:14, new 3 / sourced 3 / gaps_closed 1 / authority_read y, effective pending-review.

## Plain finding

The `## NOEMA` section of B083.md (lines 57–63) contains NO bullets citing N-280. Its only N-280 content is the counts line at line 61 ("N-280 W 17:12–17:14 · new 3 / sourced 3 · gaps_closed 1 · authority_read y · pending-review (src n-055)"). No worker report file `context/reports/N-280.md` exists, and Noema's per-claim job doc is not available locally ("her job docs (per-claim detail) are on her machine, not here" per B083.md). Her 3 claimed new items therefore could not be individually re-checked against any primary source; no claims were invented. Per the REVIEW-N rule, a counts-only NOEMA line with no bullets citing the N-id verifies as 0/0, effective no.

## Verdicts

No verifiable claims exist to check — 0 ok / 0 wrong. The claimed gaps_closed=1 is unevidenced in the file: B083.md GAPS still lists 2 open gaps, none marked closed by N-280.

## Counts

STATS new_items=3 sourced_items=3 verified_ok=0 verified_wrong=0 duplicates=0 playbook_defects=1 effective=no json_writes=0 events_added=0 gaps_closed=0 plan_ready=no authority_read=y

- verified_ok 0 / verified_wrong 0; effective no — 0 of the 3 claimed items are in B083.md as N-280 bullets, 0 events added, and the claimed gap close is not evidenced (both gaps still open).
- STATS-NOEMA.csv row N-280 updated: verified_ok 0, verified_wrong 0, playbook_defects 1, effective no, reviewer REVIEW-N-N-280. gaps_closed left as filed (1) — flagged here, not silently rewritten. B083.md untouched (nothing verified to promote; NOEMA section stays raw).
- playbook fix: a REVIEW-N job cannot claim-verify a row whose per-claim job doc lives only on Noema's machine; HQ should require the doc on the shared branch (or a pasted CLAIMS list) before dispatching REVIEW-N jobs.
