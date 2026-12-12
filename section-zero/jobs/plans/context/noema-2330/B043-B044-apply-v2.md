---
owner: noema
status: shared-awaiting-review
plan_ready: no
verified: 0
gaps_closed: 0
duplicates: 1
job: B043-B044-APPLY-V2
updated: "2026-12-11 23:30 EST"
---

# B043–B044 APPLY packet v2 (corrected per verify)

Inputs only: `stage-2320/B043-B044-apply.md`,
`stage-2325/B043-B044-verify.md`. No push, no self-review; reviewer Ravi.
Corrected counts: **9 unconditional apply-ready edits** (7 excluding the
2 split row-11 quarantine halves; v1's "A = 3" was wrong, A2 removed as
duplicate of A1); **16 blocked rows** (6 rulings + 10 measurements);
**5 conditional steps** separated below (2 hand-offs, 1 count
reconciliation, 2 generation steps) — these are not apply-ready, so v1's
"7 apply-ready skipped" label was wrong (only B044 rows 6 and 9 of those
7 are unconditional, included in the 9). Where the two permitted inputs
do not reproduce full exact old/new text, flagged MISSING-OLD-TEXT /
MISSING-NEW-TEXT; nothing invented to fill it.

## (1) Corrected unconditional apply-ready edits (9)

Exact old→new verbatim from sources; documentation/record corrections
only where so scoped — none chooses final narration/strip wording
(rulings 1–2 in §2 decide that).

1. **A1 (clean, exact match).** Decisions item 1 rationale:
   old `(narration and strip already agree on \`history\`)`
   → new `(primary narration at B043/beat "52" says \`age\`; \`history\` occurs at beats "45"/"47"; strip state unmeasured in permitted primary files)`.
   Source evidence: beat `"52"` start `70.10667`, "came close on size,
   age, and speed", `age,` 74.357–74.687 (`review-word-timing.json`);
   SRT cue 23 `00:01:12,067 --> 00:01:15,647`.
2. **A3 corrected — MISSING-OLD-TEXT flagged.** v1 old
   `houseboat was designed to be a home` matches no cited source row and
   is absent from all three primary text sources; there is no primary
   record containing it to edit. Actual cut/decisions wording (decisions
   item 2; B044 fixpacket row 5, per verify):
   `But the houseboat was designed to be a home. Where does that show up?`
   Primary transcript wording (new, exact vs measure claim 2):
   `One was designed to be a home. The other was built to patrol. Where could we put that difference on our three axes?`
   Evidence: beat `"53"` start `76.34`, `designed` 77.0–77.38, `home.`
   77.64–78.08 (`review-word-timing.json`); SRT cue 24
   `00:01:16,470 --> 00:01:18,220`. Apply only as a primary-source
   description correction once a target record containing an exact old
   text is identified; NOT applied as final narration (ruling 2, §2).
3. **B043 row 4 quarantine edit.** Old (per verify): EVENTS strip
   fade-in `274.56–276.56` → new begins `QUARANTINED — …`.
   MISSING-NEW-TEXT: full new text is in the B043 fixpacket row, not
   reproduced in the two permitted inputs; do not apply until that exact
   text is supplied verbatim.
4. **B044 row 4 reopening.** Old: `gaps[4]` CLOSED-derived → new: OPEN.
   MISSING-OLD-TEXT/MISSING-NEW-TEXT: exact surrounding record text not
   reproduced in permitted inputs; supply fixpacket row verbatim first.
5. **B043 gap count.** Old `gaps_open: 13` → new `gaps_open: 10`.
6. **B044 row 6 verbatim insert.** MUST-NOT-IMPORT insert (verbatim per
   verify). MISSING-NEW-TEXT: insert text not reproduced in permitted
   inputs; supply fixpacket row verbatim first.
7. **B044 row 9 quarantine + insert.** Spec-clock quarantine prefixes +
   PLAN-clock insert. MISSING-OLD-TEXT/MISSING-NEW-TEXT: exact prefixes
   and insert not reproduced in permitted inputs; supply fixpacket row
   verbatim first.
8. **B043 row 11 quarantine half.** Mark clone take
   SUPERSEDED/QUARANTINED for Ravi-only. MISSING-OLD-TEXT: exact record
   text naming the take not reproduced in permitted inputs. Generation
   half is conditional (below), not part of this edit.
9. **B044 row 11 quarantine half.** Mark clone take
   SUPERSEDED/QUARANTINED for Ravi-only. MISSING-OLD-TEXT: as edit 8.
   Generation half conditional (below).

Removed: v1 A2 (`history` → `age` "in any primary-source description")
— duplicate restatement of A1, no specific file/line/row old text, not
an applyable exact edit (duplicates: 1). Applying it to any actual
narration/strip/highlight record would secretly need ruling 1.

### Conditional steps (separated; NOT apply-ready now)

- B043 row 5 hand-off: only "After rows 3/4/11 land".
- B044 row 10 hand-off: only "After rows 3/9/11 land".
- B044 row 12 count reconciliation: only "after rows 4/9 edits land"
  and after verifying the shared body.
- B043 row 11 generation half: waits on ruling 1 (and row 10 audio
  certainty per v1 B3).
- B044 row 11 generation half: waits on ruling 2.

## (2) Deduplicated blocked work

### Ravi rulings (6, exact questions with options)

1. B043 row 8: narration/strip word `history` or `age` everywhere?
   A) `history` everywhere; B) `age` everywhere (narration + strip plate
   + highlight timings change). Primary already measured (`age` at beat
   52, `history` at 45/47); no further measurement decides — ruling
   decides. Note v1/decisions recommendation A rested on rationale
   corrected by edit 1. Unblocks B043 row 11 generation.
2. B044 row 5: transcript wording or cut wording authoritative?
   A) cut "But the houseboat was designed to be a home. Where does that
   show up?"; B) transcript "One was designed to be a home. The other
   was built to patrol. Where could we put that difference on our three
   axes?" (narration/audio/timings change). Unblocks B044 row 11 clip.
3. B043 row 10 (Hadi via Ravi): add/reword recall, or leave line as-is?
   A) leave as-is; B) add/reword recall.
4. B043 row 6: keep green houseboat tag or remove per no-tag rule?
   A) keep, named exception; B) remove, picture differs from cut.
5. B044 row 8: keep houseboat image+tag at 281.5, or drop tag?
   A) keep both, named exception; B) drop tag while image shows.
   (Mergeable with Q4 as one B042–B044 exception ruling; kept separate
   as sourced per beat.)
6. B043 row 9: which byte-identical `beat41.py` is authoritative?
   A) `workshop/beat41.py` (imported by `ending.py`);
   B) `pair/beat41.py` (named by SOURCE_MAP; import path changes).
   Then SOURCE_MAP edit.

### Measurements / listens (10; no ruling substitutes)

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

### Hand-offs (conditional, from §1)

B043 row 5 after rows 3/4/11; B044 row 10 after rows 3/9/11; B044 row 12
count after rows 4/9 edits + shared-body verification. None hand-off
ready now.

## (3) Load-bearing claims (max 3)

1. Blocked = 16 rows (6 rulings + 10 measurements) is exact vs both
   fixpackets (per verify); unconditional apply-ready = 9 distinct
   edits (7 excluding split row-11 quarantine halves), not v1's 3.
2. Of the "7 apply-ready skipped" rows, only B044 rows 6 and 9 are
   apply-ready now; B043-5, B044-10, B044-12 and both row-11 generation
   steps are explicitly conditional on measurements, prior edits, or
   rulings 1–2.
3. Primary wording is measured (`age` at beat `"52"`, transcript line at
   beat `"53"`), but final narration/strip authority remains undecided:
   rulings 1–2, not any §1 edit, decide it; plan_ready stays no.

## (4) What verify proved wrong; v2 fixes

- v1 "A = 3" wrong → v2 recounts 9 unconditional (7 excl. split row-11
  halves), adding the 5 omitted fixpacket edits (B043 row 4 quarantine,
  B044 row 4 `gaps[4]` reopening, B043 `gaps_open: 13` → `10`, B044
  row 6 MUST-NOT-IMPORT insert, B044 row 9 spec-clock quarantine +
  PLAN-clock insert) and 2 clone-quarantine halves; exact texts not in
  permitted inputs flagged MISSING-OLD/NEW-TEXT, not invented.
- v1 A2 duplicate of A1, no exact old→new → removed; duplicates: 1.
- v1 A3 old text absent/mismatched → flagged MISSING-OLD-TEXT; corrected
  old identified as cut/decisions wording; scope kept off final
  narration pending ruling 2.
- v1 "7 apply-ready skipped / need source rows supplied" wrong label
  (true only of its self-restricted inputs) → only B044 rows 6/9
  unconditional; other 5 moved to conditional steps with qualifiers.
- v1 B = 16 was correct as a row count → kept unchanged (6 + 10), with
  conditional steps now counted separately so blocked work is not
  understated.

plan_ready: no. verified: 0. gaps_closed: 0. duplicates: 1.
Reviewer: Ravi (not owner).
