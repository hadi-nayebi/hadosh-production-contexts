---
owner: noema
status: shared-awaiting-review
plan_ready: no
verified: 0
gaps_closed: 0
duplicates: 0
job: B043-B044-DECISIONS
updated: "2026-12-11 23:10 EST"
---

# B043–B044 decisions needing Ravi ruling or measurement (blocking-first)

Counts: rulings 6, measurements 10, apply-ready skipped 7 primary EDIT rows.
Apply-ready edits skipped (not listed below): 7 — B043 rows 5, 11; B044 rows 6, 9, 10, 11, 12 (B043-11/B044-11 generation steps still wait on rulings 1–2 below; 2 further apply-ready edits embedded in measurement rows B043-4/B044-4 and B043's `gaps_open: 13`→`10` correction are likewise not listed separately).

1. B043 row 8 (RULING Ravi/Hadi) — Q: Narration/strip word: `history` or `age` everywhere? Options: A) `history` everywhere; B) `age` everywhere (narration + strip plate + highlight timings change). Recommendation: A (narration and strip already agree on `history`). Unblocks: B043 row 11 Ravi-voice generation.
2. B044 row 5 (RULING Ravi) — Q: Transcript wording or cut wording authoritative? Options: A) cut line "But the houseboat was designed to be a home. Where does that show up?"; B) transcript line (narration, audio, timings change). Recommendation: A (two script sources carry cut line). Unblocks: B044 row 11 Ravi clip locate/commission.
3. B043 row 10 (RULING Hadi via Ravi) — Q: Add/reword recall, or leave line as-is? Options: A) leave as-is, no recall added; B) add/reword a recall. Recommendation: A until Hadi says otherwise (no source supports a reword). Unblocks: final narration certainty for B043 row 11 audio.
4. B043 row 6 (RULING Ravi/Hadi) — Q: Keep green houseboat tag, or remove per no-tag rule? Options: A) keep tag, record named exception; B) remove tag, picture differs from cut. Recommendation: A (cut is C-pass reference). Unblocks: B043 build picture spec vs cut.
5. B044 row 8 (RULING Ravi/Hadi) — Q: Keep houseboat image+tag at 281.5, or drop tag? Options: A) keep both, record named exception; B) drop tag while image shows. Recommendation: A, consistent with B043 row 6 (one exception covering B042–B044). Unblocks: B044 build picture spec; row 3 frames confirm co-presence either way.
6. B043 row 9 (RULING Ravi) — Q: Which byte-identical `beat41.py` copy is authoritative? Options: A) `workshop/beat41.py` (what `ending.py` imports); B) `pair/beat41.py` (what SOURCE_MAP names; import path must change). Recommendation: A, edit SOURCE_MAP to match. Unblocks: SOURCE_MAP authority edit if copies drift.
7. B043 row 4 (MEASURE) — Q: Strip/highlight state at each 0.5 s frame, 274.0–280.5? Options: A) C-pass frame table replacing quarantined EVENTS row; B) keep quarantined row, do not plan from it. Recommendation: A, also reconcile cut_range end `280.9333 vs 280.26` from same frames. Unblocks: strip timings for row 5 hand-off, row 7 frames.
8. B043 row 3 (MEASURE) — Q: First frame where strip `size` is highlighted rust? Options: A) measure onset in 274.0–280.5 frames, cite bracketing frames; B) keep `clock.cut_t0` from final_clock, unmeasured. Recommendation: A. Unblocks: measured `clock.cut_t0`.
9. B044 row 3 (MEASURE) — Q: Houseboat/strip/cabin-light/tag state per 0.5 s frame, 280.74–284.02? Options: A) C-pass frame table, correct EVENTS to observed times; B) keep uncorrected EVENTS rows. Recommendation: A. Unblocks: rows 4, 7, 10 hand-off timings.
10. B044 row 4 (MEASURE) — Q: Actual cabin-light onset/full times in cut frames? Options: A) measure via row 3 (predicted ~283.11/~283.56 until then); B) keep derived values marked closed. Recommendation: A (derived is not measured). Unblocks: closing `gaps[4]`, hand-off cabin glow.
11. B044 row 7 (MEASURE) — Q: `home` word time on cut clock [280.74, 284.02]? Options: A) measure from row-3 frames + row-11 clip onset; B) convert workshop clock by assumed offset. Recommendation: A (no offset in sources). Unblocks: home-anchor re-anchor edit, hand-off timing.
12. B043 row 7 (MEASURE) — Q: Each strip highlight legible at phone width? Options: A) render row-4 highlight frames at phone width, record yes/no per word; B) assume 49px/30px plate legible. Recommendation: A; any `no` poses plate-size/contrast change to Ravi, no unilateral resize. Unblocks: plate spec confirmation or a follow-on ruling.
13. B043 row 1 (MEASURE, post-integration) — Q: B043 first/last film timestamps in player? Options: A) measure after Ravi integrates built beat; B) supply value now. Recommendation: A (beat live-unbuilt; B would invent). Unblocks: `film_range` in shared context.
14. B043 row 2 (MEASURE, post-integration) — Q: B043 `clock.film_t0` from same player measurement? Options: A) set to row-1 start time; B) derive from cut/spec clocks. Recommendation: A. Unblocks: `clock.film_t0`.
15. B044 row 1 (MEASURE, post-integration) — Q: B044 first/last film timestamps in player? Options: A) measure after Ravi integrates built beat; B) supply value now. Recommendation: A (unbuilt; B would invent). Unblocks: `film_range` in shared context.
16. B044 row 2 (MEASURE, post-integration) — Q: B044 `clock.film_t0` from same player measurement? Options: A) set to row-1 start time; B) derive from cut range [280.74, 284.02]. Recommendation: A. Unblocks: `clock.film_t0`.

plan_ready: no. verified: 0. gaps_closed: 0. duplicates: 0. Reviewer: Ravi (not owner).
