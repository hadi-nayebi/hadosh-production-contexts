---
owner: noema
status: shared-awaiting-review
plan_ready: no
verified: 0
gaps_closed: 0
duplicates: 0
job: B043-B044-APPLY
updated: "2026-12-11 23:20 EST"
---

# B043–B044 APPLY packet

Inputs only: `stage-2315/B043-B044-measure.md`, `stage-2310/B043-B044-decisions.md`. No film clock invented; primary times below are the review/transcript clocks cited in the measure file. Counts: A apply-ready now 3 documentation corrections; B ruling/measurement-blocked 16 (6 rulings + 10 measurements, per decisions file); the 7 apply-ready primary EDIT rows the decisions file skipped (B043 rows 5, 11; B044 rows 6, 9, 10, 11, 12) are NOT listed in either input with old→new text, so no exact edit for them can be written from these inputs without inventing — they need their source rows supplied, and B043-11/B044-11 additionally wait on rulings 1–2.

## (A) Apply-ready NOW, no ruling needed (3)

These correct records *describing* the primary source. They do not choose the final narration/strip wording — that choice stays in (B).

1. Decisions item 1 rationale: old `(narration and strip already agree on \`history\`)` → new `(primary narration at B043/beat "52" says \`age\`; \`history\` occurs at beats "45"/"47"; strip state unmeasured in permitted primary files)`. Source: measure claim 1 — beat `"52"` start `70.10667`, "came close on size, age, and speed", `age,` 74.357–74.687 (`review-word-timing.json`); SRT cue 23 `00:01:12,067 --> 00:01:15,647`; measure's objectively-incorrect note vs decisions item 1.
2. B043 primary-wording record: old `history` (as the word at this beat) → new `age` in any primary-source description of B043/beat `"52"`. Source: same as A1. Not applied to final narration/strip/highlight timings — see B1.
3. B044 primary-wording record: old `houseboat was designed to be a home` (as primary wording) → new `One was designed to be a home. The other was built to patrol. Where could we put that difference on our three axes?` Source: measure claim 2 — beat `"53"` start `76.34`, `designed` 77.0–77.38, `home.` 77.64–78.08 (`review-word-timing.json`); SRT cue 24 `00:01:16,470 --> 00:01:18,220`; the `houseboat…` phrase is absent from all three primary text sources. Not applied as final narration — see B2.

## (B) Ruling/measurement-blocked (16; exact question, options, deciding measurement)

Rulings (6, from decisions file; recommendations there are not rulings):

1. B043 row 8 — Q: narration/strip word `history` or `age` everywhere? Options: A) `history` everywhere; B) `age` everywhere (narration + strip plate + highlight timings change). Deciding measurement: primary already measured (A1/A2: `age` at beat 52, `history` at 45/47) — no further measurement decides taste/consistency; Ravi/Hadi ruling decides. Note decisions-file recommendation A rested on the rationale corrected in A1. Unblocks B043 row 11 voice generation.
2. B044 row 5 — Q: transcript wording or cut wording authoritative? Options: A) cut "But the houseboat was designed to be a home. Where does that show up?"; B) transcript line (A3; narration/audio/timings change). Deciding measurement: primary wording measured (A3); authority choice is Ravi's ruling. Unblocks B044 row 11 clip.
3. B043 row 10 — Q: add/reword recall, or leave line as-is? Options: A) leave as-is; B) add/reword recall. Deciding measurement: none in inputs; Hadi via Ravi. Unblocks row 11 audio certainty.
4. B043 row 6 — Q: keep green houseboat tag or remove per no-tag rule? Options: A) keep, named exception; B) remove, picture differs from cut. Deciding measurement: none; Ravi/Hadi ruling.
5. B044 row 8 — Q: keep houseboat image+tag at 281.5, or drop tag? Options: A) keep both, named exception (consistent with B4, one exception B042–B044); B) drop tag while image shows. Deciding measurement: row 3 frames confirm co-presence either way; ruling decides.
6. B043 row 9 — Q: which byte-identical `beat41.py` is authoritative? Options: A) `workshop/beat41.py` (imported by `ending.py`); B) `pair/beat41.py` (named by SOURCE_MAP; import path changes). Deciding measurement: none; Ravi ruling, then SOURCE_MAP edit.

Measurements (10; each deciding measurement is the item itself, no ruling substitutes):

7. B043 row 4: strip/highlight state per 0.5 s frame 274.0–280.5; reconcile cut_range end `280.9333 vs 280.26`.
8. B043 row 3: first frame strip `size` highlighted rust, bracketing frames in 274.0–280.5 (vs unmeasured `clock.cut_t0`).
9. B044 row 3: houseboat/strip/cabin-light/tag state per 0.5 s frame 280.74–284.02.
10. B044 row 4: actual cabin-light onset/full times in cut frames (predicted ~283.11/~283.56 are derived, not measured).
11. B044 row 7: `home` word time on cut clock [280.74, 284.02] from frames + clip onset; no assumed clock offset.
12. B043 row 7: each strip highlight legible at phone width, yes/no per word; any `no` goes to Ravi, no unilateral resize.
13. B043 row 1: first/last film timestamps in player, post-integration only (beat live-unbuilt; supplying now would invent).
14. B043 row 2: `clock.film_t0` from B13 start, post-integration.
15. B044 row 1: first/last film timestamps in player, post-integration only.
16. B044 row 2: `clock.film_t0` from B15 start, post-integration.

plan_ready: no. verified: 0. gaps_closed: 0. duplicates: 0. Reviewer: Ravi (not owner).
