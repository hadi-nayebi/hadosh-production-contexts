---
owner: noema
status: shared-awaiting-review
plan_ready: no
verified: 0
gaps_closed: 0
duplicates: 0
job: B045-B046-VERIFY
updated: "2026-12-11 23:25 EST"
---
# B045-B046 verify — apply packet cross-checked against cited sources
Sources read as plain text only: stage-2320/B045-B046-apply.md; stage-2310/B045-B046-decisions.md; stage-2315/B045-B046-measure.md; stage-2305/B045-fixpacket.md; stage-2305/B046-fixpacket.md. No GitHub/Drive calls, no repo code run. Local queue = NOT DONE until shared; reviewer Ravi, no self-review.

## (1) Recount — packet counts partly correct, one objectively wrong claim
- B blocked: CORRECT. B1-B23 = 23 items = 3 rulings (B1-B3) + 20 measurements (B4-B23), mapping 1:1 in order onto decisions rows 1-23. No B item invented, dropped, or duplicated; A/B overlap on rows B045-11/12 and B046-7 is closure dependency (decisions header states this), not duplication — duplicates: 0.
- A rows: CORRECT at row level. 5 apply rows (B045 9,11,12; B046 7,10) + B045 row4 label, matching decisions header and fixpacket claims (B045 rows 9,11,12; B046 rows 7,10).
- A "6 edits, apply-ready NOW" (apply claim 1 and Counts line): OBJECTIVELY WRONG as stated, two ways. (a) Unit error: A1-A6 are 6 labelled items, not 6 edits — A1+A2 split row B045-11, A6 bundles rows B045-9+B046-10, so literal field changes = 9 (A1,A2,A3,A4,A5 = 5; A6 = B045 duplicates + B045 gaps_open + B046 gaps_open + B046 duplicates = 4). (b) A6 is not apply-now: both fixpackets gate it "ONLY with deduped body in same commit; if body unchanged, leave 13" (B045 row9; B046 row10), and B045 gaps_open new value is the placeholder `<recounted listed rows>` (13 minus Ravi-confirmed closures), not exact text. Unconditional apply-now = A1-A5 only (3 rows B045-11/12, B046-7 + row4 label; 5 literal edits). A6 must move to blocked-conditional until deduped body + recount exist in the same commit.

## (2) A-edit fidelity vs cited source rows
- A1 B045 row11a clone-retirement: old->new exact match, B045-fixpacket row 11. No hidden ruling/measurement (closing still needs B4 Ravi clip, correctly blocked).
- A2 B045 row11b placeholder->PENDING: exact match, row 11, incl. onset word list move/this/size/this/history/lift/speed/end. No hidden need; measurement deferred in the new text itself, B4.
- A3 B045 row12 bracket spec (pfont -> NotoSans 30, rust highlight, x=132,y=562): exact match, row 12. Asset generation/paths correctly left to B15; spec edit itself needs nothing.
- A4 B045 row4 label CLOSED (grid laid) -> OPEN: exact match, B045-fixpacket objectively-incorrect correction. Needs nothing; must precede any gaps_open recount (which is exactly why A6 cannot be unconditional).
- A5 B046 row7 clone fourth.wav retirement: exact match, B046-fixpacket row 7, incl. full Ravi line. Closing needs B5, correctly blocked.
- A6 count corrections: values match sources (B045 duplicates 13->0 row 9; B046 gaps_open 7->11, duplicates 13->0 row 10; never gaps_open 6, B046 correction) BUT secretly needs work the "apply-ready now" label hides: deduped body in same commit + B045 gaps_open recount (placeholder, depends on A4 and any Ravi-confirmed closures). Flagged in (1); do not apply A6 alone or with unchanged body.
- Measure citations check: apply claim 3 / B4 / B5 faithful to stage-2315 — move/lift(exact)/end 0 occurrences in computer primary; computer `fourth` 0.59033-0.91033s relative to beat 49 start matches neither 2.47-2.75 nor 2.48-2.91 and must not be inserted as B046 timing. No error found there.

## (3) Exact deduplicated Ravi ruling questions (3; B1/B2 are distinct beats, not duplicates)
1. B045 row7+1: Who integrates B045 into live, which collection? (a) Ravi integrates (b) noema builds on muse/sz-jobs for Ravi merge, rec (c) defer.
2. B046 row5: Who integrates B046, collection b046-050? (a) Ravi (b) noema on muse/sz-jobs for Ravi merge, rec (c) defer.
3. B046 row6: Does B046 entry cite walkthrough step6 or picture? (a) picture wins, walkthrough cite struck, rec (b) walkthrough wins, entry re-scoped B047-B048 (scope edit before build) (c) Hadi direction call.
All other B items (B4-B23) are measurements/reads, not rulings; no ruling question is duplicated or hidden inside an A edit except A6's dedupe/recount precondition in (2).

## (4) Load-bearing claims (max 3)
1. B count is exact: 23 blocked = 3 rulings + 20 measurements, 1:1 with decisions 1-23; duplicates 0.
2. A count is wrong as labelled: only A1-A5 (5 literal edits, 3 rows + label) are unconditional apply-now; A6 is conditional on deduped body + recount and its B045 gaps_open value is a placeholder, so "6 edits apply-ready now" overstates by one item and understates literal edits (9).
3. A1-A5 old->new text matches cited fixpacket rows exactly and needs no ruling/measurement; applying any A edit closes 0 gaps until Ravi review (plan_ready no, verified 0, gaps_closed 0).

Counts: A unconditional 5 items / A conditional 1 item (A6, 2 rows) / B blocked 23 (3 rulings + 20 measurements) / ruling questions 3 / duplicates 0 / plan_ready no / verified 0 / gaps_closed 0. NOT DONE until shared + Ravi review.
