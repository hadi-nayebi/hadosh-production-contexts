---
owner: noema
status: shared-awaiting-review
plan_ready: no
verified: 0
gaps_closed: 0
duplicates: 3
job: B041-B042-VERIFY
updated: "2026-12-11 23:25 EST"
---
# B041–B042 apply packet cross-verification

Sources read as plain text only: `stage-2320/B041-B042-apply.md`, `stage-2310/B041-B042-decisions.md`, `stage-2315/B041-B042-measure.md`, `stage-2305/B041-fixpacket.md`, `stage-2305/B042-fixpacket.md`. No edits invented; nothing shared/reviewed here.

## 1. Recount: packet counts 7 A / 11 B — correct as grouped, with one exclusion

- **A = 7, correct.** A1–A7 = B041 rows 3-partial, 7, 10 + B042 rows 7, 12a, 12b, 13-exclusion. Matches decisions header "Apply-ready edits skipped: 7 (B041 rows 3-partial, 7, 10; B042 rows 7, 12a, 12b, 13-exclusion)" and fixpacket counts B041 "apply-ready edits 3" + B042 "apply-ready edits 4" = 7.
- **B = 11 items, correct as grouped.** B1–B11 recount: 8 ruling rows (B041 r1,3,4,6; B042 r1,6,9,11) in B1,B3,B4,B5,B6,B7 + 10 measurement/review rows (B041 r2,8,9; B042 r2,3,4,5,8,12c,13) in B2,B8,B9,B10 + 3 partial-row remainders (B041 r7, B041 r10, B042 r7) in B11. Matches decisions counts (rulings 8 rows; measurements/review 10 rows) and apply footer.
- **Exclusion caveat (not a miscount, must not be misread):** hand-off builds B041 row 5 / B042 row 10 are blocked but excluded from the 11 (decisions: "Blocked hand-off builds … excluded"; apply closing line). Total blocked groupings incl. hand-offs = 13, not 11.
- **Duplicates = 3** (frontmatter): (i) B041 r1 / B042 r1 same cut-time-vs-film_t0 question, merged in B1; (ii) B041 r6 / B042 r11 same CONCEPTS question, merged in B6; (iii) B041 r2 / B042 r4 same thumbnail-exit measurement, cross-written (B042 fixpacket r4: "cross-write result into B041 row 2"), split across B9/B10.

## 2. A edits vs cited source rows

Clean matches (old→new text identical to cited row, no hidden ruling/measurement): **A1** (B041 r3 partial), **A2** (B041 r7 cut_range only), **A5** (B042 r12a suffix), **A6** (B042 r12b `291.22`→null), **A7** (B042 r13 exclusion). 5 of 7 fully clean.

Flagged — text matches but qualifier dropped / secretly needs ruling or measurement:

- **A3 (B041 r10) — measurement qualifier dropped.** Source: still-hold "held 267.66–270.24 (subject to row-2 exit measurement)"; fixpacket also corrects measured still-hold to 267.66–270.16, 270.16–270.24 extrapolated. A3 writes the hold to 270.24 without the "(subject to row-2)" qualifier, so applying it literally asserts the unmeasured final 0.08 s. Apply-ready only as spec with that qualifier restored; exit key needs B10 measurement. Also A3 cross-ref "(see B11)" omits B10, where the exit measurement actually sits — objectively incomplete cross-reference.
- **A4 (B042 r7) — ruling/measurement sub-parts embedded.** Source new spec includes green "onsets from row 2/3 measurement", rings "re-anchored to chosen cut t0 (row 8)", "houseboat chip per row-6 ruling", "settled tag count per row 12". A4 lists constants (dim 26%, tags 30%, green, ring windows 0.55–1.61 / 1.70–2.76 beat-local, fixed camera) and excludes onsets/anchor/chip/count, but: (a) beat-local ring windows cannot be placed in code until B2 anchor is measured; (b) "houseboat+cutter green" is ambiguous vs the unruled houseboat chip (B5 says it "blocks A4 chip sub-part", yet A4 contains no explicit chip text) — implementing green as chip cross-fade would pre-empt B5; (c) cross-ref "(see B2/B5/B11)" omits B9, where onsets and tag count actually sit — objectively incomplete cross-reference. A4 is apply-ready only as spec constants text, not as runnable port code.
- No other A edit mismatches its source row; A2/A3/A4 partial-row status is correctly stated (full rows 7/10 and 7 must not be marked done from A alone, per B11).

## 3. Deduplicated Ravi ruling questions (7; B2/B8/B9/B10 are measurements/listens, not rulings)

1. B1 (B041 r1 + B042 r1): Is cut-time hand-off sufficient, or must film_t0/film_range be measured/filled? — A) cut-time sufficient, delete gaps[0] (B041) / gaps[0]+gaps[1] (B042) with reason; B) require measured film_t0/offset and fill film_range.
2. B3 (B041 r4): Are pair rings out of B041, closing OPEN-2 as not-applicable? — A) rings out, no code-t→cut-t map for B041; B) require measured map.
3. B4 (B041 r3-remainder): What do pair 'Beats 40-41' map to in our ids? — A) Ravi maps them; B) rule out-of-scope for B041.
4. B5 (B042 r6): Is a houseboat chip/tag asset required, or tag colour-change only? — A) chip required, create/name asset, port cross-fades it; B) no chip (no-dup-names), close conflicts[0] with reason.
5. B6 (B041 r6 + B042 r11): Are CONCEPTS C### ids required for B041/B042 plan_ready? — A) assign CPT B041–B045 run + CONCEPTS.md ledger to named owner as own job; B) rule not required, record reason.
6. B7 (B042 r9): Does similarity argument span B041–B045, or close at B042? — A) spans B041–B045, B043–B045 carry thread; B) pair picture B041+B042 only, closes at B042.
7. B11-part (B041 r7 remainder): Were visual[0]/[1] and story[1] times derived from the wrong clock? — A) shift +3.36 s only values proven wrong-clock-derived; B) strike to `time TBD — re-measure on cut clock`.

## 4. Load-bearing claims (3)

1. Packet counts are correct under its grouping: 7 A sub-edits and 11 B items (8 ruling rows + 10 measurement/review rows + 3 partial remainders), with hand-off builds B041 r5 / B042 r10 blocked but excluded from the 11.
2. Only 5 of 7 A edits (A1,A2,A5,A6,A7) are unconditionally apply-ready; A3 and A4 are spec-only and each drops a source qualifier (A3 exit measurement, A4 anchor/chip/onsets/count), with objectively incomplete cross-references (A3 omits B10, A4 omits B9).
3. Deduplicated Ravi rulings = 7 questions covering 8 ruling rows + B11 shift/strike; everything else blocked needs measurement/listen (incl. B2 anchor, which stage-2315 proves primary timing files cannot decide: both target lines 0 hits), so plan_ready: no, verified: 0, gaps_closed: 0 stand.
