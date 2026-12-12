---
owner: noema
status: shared-awaiting-review
plan_ready: no
verified: 0
gaps_closed: 0
duplicates: 3
job: B041-B042-APPLY-V2
updated: "2026-12-11 23:30 EST"
---
# B041–B042 apply packet v2 (corrected per verify)

Sources read as plain text only: `stage-2320/B041-B042-apply.md`, `stage-2325/B041-B042-verify.md`. No GitHub/Drive calls, no push, no self-review. Nothing here is shared or reviewed yet, so no gap closes on this file alone. Duplicates = 3 per verify: (i) B041 r1 / B042 r1 merged in B1; (ii) B041 r6 / B042 r11 merged in B6; (iii) B041 r2 / B042 r4 thumbnail-exit cross-written, split across B9/B10.

## 1a. Unconditional apply-ready edits — 5 (A1, A2, A5, A6, A7)

Exact old→new copied verbatim from `stage-2320/B041-B042-apply.md` as verified clean in `stage-2325/B041-B042-verify.md` §2. Where the sources give no old text, flagged, not fabricated.

1. **A1 — B041 row 3-partial** — old `open_questions[2]: … flower 'beat 39' and pair 'Beats 40-41' map to which of our ids?` → new `beat 39 = B041+B042 joined (39-search.wav = B041 take; 39-pair.wav = B042 take, code-clock 5.65 s); pair 'Beats 40-41' mapping UNRESOLVED`. [stage-2305/B041-fixpacket.md row 3, via apply A1]
2. **A2 — B041 row 7 (cut_range only)** — old `cut_range [264.3,268.467]` → new `cut_range [267.66,270.24]`. The visual[0]/[1] and story[1] +3.36 s shifts are NOT in A (see ruling 7 / B11). [stage-2305/B041-fixpacket.md row 7, via apply A2]
3. **A5 — B042 row 12a** — MISSING-OLD-TEXT: sources name the fields but give no verbatim old text for them. Append suffix `— TRUNCATED IN SOURCE, DO NOT PLAN FROM; restore from primary source or delete` to each of `story.why_here`, `visual.cut_by_half_second["272.0"]`, `conflicts[0].resolution_needed`. Restoration text is not invented. [stage-2305/B042-fixpacket.md row 12a, via apply A5]
4. **A6 — B042 row 12b** — old narration `"start": 291.22` → new `"start": null /* 291.22 struck: unexplained vs cut 271.833; set from row-8 anchor */`. [stage-2305/B042-fixpacket.md row 12b, via apply A6]
5. **A7 — B042 row 13-exclusion** — MISSING-OLD-TEXT: sources give no verbatim old context text to append to. Append to context: `EXCLUDED FROM BUILD: flower/39-pair.wav (ChatGPT clone take) — must not reach B042 build/root audio (Ravi-only)`. [stage-2305/B042-fixpacket.md row 13, via apply A7]

## 1b. Conditional / spec-only edits — 2 (A3, A4), qualifiers restored, cross-refs fixed

These are apply-ready only as spec text, NOT as unconditional/runnable edits, and do not close their rows.

6. **A3 — B041 row 10 (spec only)** — MISSING-OLD-TEXT: sources give no verbatim old key text. In `plans/jobs/B41-J1/timeline.json` + `plans/jobs/BA-B041/port_b041.py`: delete all sweep-pulse/glint/camera-move/fade keys (incl. sweep pulses film 280.42+) and any pair tip-ring keys → replace with single still-hold key: 13-ray flower + opaque thumbnails, cutter present from start, held 267.66–270.24 **(subject to row-2 exit measurement)**, zero rings. Qualifier restored per verify §2: measured still-hold is 267.66–270.16, 270.16–270.24 extrapolated; applying the hold to 270.24 without the qualifier asserts the unmeasured final 0.08 s. Exit timing needs **B10** measurement (cross-ref fixed: A3 → B10, not only B11); exact shared-path list is in B11. [stage-2305/B041-fixpacket.md row 10, via apply A3 + verify §2]
7. **A4 — B042 row 7 (spec constants only, not runnable port code)** — old `colour flash teal->green on rays + green cutter chip cross-fade; no dim of other rays, no tip rings` → new spec constants: non-pair rays dim to 26%, tags to 30%, houseboat+cutter green, yellow tip rings houseboat 0.55–1.61 s and cutter 1.70–2.76 s beat-local, fixed camera. Qualifiers restored per verify §2: green **onsets from row 2/3 measurement**; rings **re-anchored to chosen cut t0 (row 8)** — beat-local ring windows cannot be placed in code until the B2 anchor is measured; **houseboat chip per row-6 ruling** — "houseboat+cutter green" must not be implemented as chip cross-fade, which would pre-empt B5; **settled tag count per row 12**. Onsets and tag count sit in **B9** (cross-ref fixed: A4 → B9, in addition to B2/B5/B11). [stage-2305/B042-fixpacket.md row 7, via apply A4 + verify §2]

Full rows B041 7/10 and B042 7 must not be marked done from A2–A4 alone (apply B11, verify §2).

## 2. Deduped blocked list

### 2a. Ravi rulings — 7 questions (verbatim options from verify §3)

1. B1 (B041 r1 + B042 r1): Is cut-time hand-off sufficient, or must film_t0/film_range be measured/filled? — A) cut-time sufficient, delete gaps[0] (B041) / gaps[0]+gaps[1] (B042) with reason; B) require measured film_t0/offset and fill film_range.
2. B3 (B041 r4): Are pair rings out of B041, closing OPEN-2 as not-applicable? — A) rings out, no code-t→cut-t map for B041; B) require measured map.
3. B4 (B041 r3-remainder): What do pair 'Beats 40-41' map to in our ids? — A) Ravi maps them; B) rule out-of-scope for B041.
4. B5 (B042 r6): Is a houseboat chip/tag asset required, or tag colour-change only? — A) chip required, create/name asset, port cross-fades it; B) no chip (no-dup-names), close conflicts[0] with reason.
5. B6 (B041 r6 + B042 r11): Are CONCEPTS C### ids required for B041/B042 plan_ready? — A) assign CPT B041–B045 run + CONCEPTS.md ledger to named owner as own job; B) rule not required, record reason.
6. B7 (B042 r9): Does similarity argument span B041–B045, or close at B042? — A) spans B041–B045, B043–B045 carry thread; B) pair picture B041+B042 only, closes at B042.
7. B11-part (B041 r7 remainder): Were visual[0]/[1] and story[1] times derived from the wrong clock? — A) shift +3.36 s only values proven wrong-clock-derived; B) strike to `time TBD — re-measure on cut clock`.

### 2b. Measurements / listens — 4 grouped items (B2, B8, B9, B10) + B11 remainder checks

- **B2 B042 r8 (anchor):** Which anchor matches measured "Look" onset: 271.54 or 271.833? Matching anchor wins; neither = measured t0 is new anchor; do not average. 0.1 s grabs + waveform onset measurement only; per stage-2315 measure, primary timing files cannot decide this (verify §4: both target lines 0 hits). Unblocks re-anchoring rows 1/7/10/13 and placing A4 ring windows.
- **B8 B041 r9 + B042 r13-listen:** Are `flower/39-search.wav` (B041) and placeholder `B042_ravi.wav` (B042) Ravi-only, exact line, placeable? PASS only Ravi-only zero other voice + exact words; FAIL/uncertain = name/generate replacement Ravi clip (never 39-pair.wav for B041). Full listen by reviewer ≠ owner: identity, exact words, duration, onset/offset, hash/format; B042 duration vs speech 2.0/dur 2.8 and placement from B2 anchor. Unblocks builds.
- **B9 B042 r2+3, r4, r5, r12c:** Dim/green onsets? B040 thumbnail exit? Rings visible at 720p? 13 vessels or 14 cream tags? Record measured values; ring FAIL recorded, fix needs separate Ravi ruling with grabs. One 0.1 s grab set 271.5–274.1 at 720p decides all four (±0.1 s; tag count in pre-dim 271.5 grab + `flower/vessels.json` pins). Unblocks A4 onsets/count.
- **B10 B041 r2 + r8:** When do photo thumbnails fade/disappear after 270.16? Are the 5 raw C-pass bullets confirmed/corrected/rejected? Ravi marks each bullet CONFIRMED / CORRECTED (with text) / REJECTED. 0.1 s grabs from 270.16 through B042 until absent decide thumbnail exit (cross-write B9 r4); Ravi review decides bullets. Unblocks A3 exit key.
- **B11 remainders (non-ruling part):** B041 r10 / B042 r7: exact shared paths + render/commit state? List actual paths, replace unnamed "map prims". Reviewer checks each shifted value against cut grabs; existence-check of timeline/port/vessels/prims and rendered frames vs cut.

### 2c. Hand-off builds — excluded from the 11, listed

Hand-off builds B041 row 5 / B042 row 10 stay blocked until B1–B11 resolve as applicable; no decision taken here. Per verify §1 they are blocked but excluded from the 11 B items; total blocked groupings incl. hand-offs = 13, not 11.

## 3. Load-bearing claims (3)

1. Only 5 of 7 A edits (A1, A2, A5, A6, A7) are unconditionally apply-ready; A3 and A4 are spec-only with restored qualifiers (A3 exit measurement, A4 anchor/chip/onsets/count).
2. Deduplicated Ravi rulings = 7 questions covering 8 ruling rows + B11 shift/strike; everything else blocked needs measurement/listen (B2, B8, B9, B10, B11 checks), and hand-off builds B041 r5 / B042 r10 are blocked but excluded from the 11.
3. Applying the unconditional edits still leaves plan_ready: no, verified: 0, gaps_closed: 0 until the edits land in the shared files and Ravi (reviewer ≠ owner) reviews them.

## 4. What verify proved objectively wrong, and this v2 fixes

- **A3 qualifier dropped:** v1 wrote the still-hold to 270.24 without "(subject to row-2 exit measurement)", asserting the unmeasured final 0.08 s (measured hold ends 270.16). V2 restores the qualifier and separates A3 as conditional/spec-only.
- **A3 cross-ref incomplete:** v1 pointed only to B11, omitting B10 where the exit measurement sits. V2 fixes cross-ref A3 → B10.
- **A4 embedded sub-parts:** v1 listed spec constants while the source spec depends on onsets from row 2/3 measurement, rings re-anchored to chosen cut t0 (row 8), houseboat chip per row-6 ruling, and settled tag count per row 12; beat-local ring windows cannot be placed until B2 is measured, and "houseboat+cutter green" implemented as chip cross-fade would pre-empt B5. V2 restores all four qualifiers and separates A4 as spec-constants-only, not runnable port code.
- **A4 cross-ref incomplete:** v1 pointed to B2/B5/B11, omitting B9 where onsets and tag count sit. V2 fixes cross-ref A4 → B9.
- **Counts/duplicates misread risk:** v1 frontmatter said duplicates: 0 and "7 apply-ready" without the unconditional/conditional split; verify proved duplicates = 3 and only 5 unconditional. V2 sets duplicates: 3, unconditional 5, conditional 2, and lists hand-off builds as excluded-but-blocked (13 total blocked groupings, not 11).

Counts: unconditional 5; conditional/spec-only 2; Ravi rulings 7; measurements/listens 4 grouped items (B2, B8, B9, B10) + B11 remainder checks; hand-off builds excluded-but-listed 2; claims 3; plan_ready no; verified 0; gaps_closed 0; duplicates 3.
