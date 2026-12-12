---
owner: noema
status: shared-awaiting-review
plan_ready: no
verified: 0
gaps_closed: 0
duplicates: 1
job: B043-B044-RULING-QUEUE
updated: "2026-12-11 23:35 EST"
---

# B043–B044 ruling queue

## Ravi rulings (6)

1. B043 row 8: narration/strip word `history` or `age` everywhere?
   A) `history` everywhere; B) `age` everywhere (narration + strip plate
   + highlight timings change).
2. B044 row 5: transcript wording or cut wording authoritative?
   A) cut "But the houseboat was designed to be a home. Where does that
   show up?"; B) transcript "One was designed to be a home. The other
   was built to patrol. Where could we put that difference on our three
   axes?" (narration/audio/timings change).
3. B043 row 10 (Hadi via Ravi): add/reword recall, or leave line as-is?
   A) leave as-is; B) add/reword recall.
4. B043 row 6: keep green houseboat tag or remove per no-tag rule?
   A) keep, named exception; B) remove, picture differs from cut.
5. B044 row 8: keep houseboat image+tag at 281.5, or drop tag?
   A) keep both, named exception; B) drop tag while image shows.
6. B043 row 9: which byte-identical `beat41.py` is authoritative?
   A) `workshop/beat41.py` (imported by `ending.py`);
   B) `pair/beat41.py` (named by SOURCE_MAP; import path changes).

## Measurements / listens (10)

7. B043 row 4: strip/highlight state per 0.5 s frame 274.0–280.5;
   reconcile cut_range end `280.9333 vs 280.26`.
8. B043 row 3: first frame strip `size` highlighted rust, bracketing
   frames in 274.0–280.5 (vs unmeasured `clock.cut_t0`).
9. B044 row 3: houseboat/strip/cabin-light/tag state per 0.5 s frame
   280.74–284.02.
10. B044 row 4: actual cabin-light onset/full times in cut frames
    (predicted ~283.11/~283.56 are derived, not measured).
11. B044 row 7: `home` word time on cut clock [280.74, 284.02] from
    frames + clip onset; no assumed clock offset.
12. B043 row 7: each strip highlight legible at phone width, yes/no per
    word; any `no` goes to Ravi, no unilateral resize.
13. B043 row 1: first/last film timestamps in player, post-integration
    only (beat live-unbuilt; supplying now would invent).
14. B043 row 2: `clock.film_t0` from B13 start, post-integration.
15. B044 row 1: first/last film timestamps in player, post-integration
    only.
16. B044 row 2: `clock.film_t0` from B15 start, post-integration.

## Unconditional edits: 9 (titles only)

1. A1 (clean, exact match)
2. A3 corrected — MISSING-OLD-TEXT flagged
3. B043 row 4 quarantine edit
4. B044 row 4 reopening
5. B043 gap count
6. B044 row 6 verbatim insert
7. B044 row 9 quarantine + insert
8. B043 row 11 quarantine half
9. B044 row 11 quarantine half

Inconsistency: source calls all 9 "unconditional apply-ready" while edits 2–4 and 6–9 are flagged MISSING-OLD-TEXT/MISSING-NEW-TEXT with do-not-apply/identify-target-first conditions, so only edits 1 and 5 carry exact old→new text as written.

Counts: rulings 6, measurements/listens 10, blocked 16, unconditional edits 9, duplicates 1, plan_ready no, verified 0, gaps_closed 0.
