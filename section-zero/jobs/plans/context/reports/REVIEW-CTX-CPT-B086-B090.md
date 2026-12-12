# REVIEW-CTX-CPT-B086-B090 (row 2452) — reviews CTX-CPT-B086-B090 (row 2377) — 19:02–19:03 EST, ravi, OBSERVE only
Block written first into jobs/ctx/2377.md (19:03, provisional from report STATS), worker status done; amended 19:03: duplicates 0→1, end/minutes. Verdict: effective yes — 27 rows (9 concept / 9 teaches / 9 gap), all sourced, 3 bullets in one ## CONCEPTS per beat, json_writes 0.

## 5 verdicts
1. B086 quote + id — OK: final_script.json:896 "B086", :898 text verbatim, :897 kind trimmed. Citation nit: src "est>cut" is at :903, not :905 (:905 is "},").
2. B086a quote + id — OK: :906 "B086a", :908 "That step is a translation. Take the same step from house, and you land on casa.", :907 kind new, :913 src est.
3. B086c ARC lens — OK: HADI_ARC_20261211-1635.md:35 contains "Lens: enough equations → solve the unknowns; language gives many answers (circular definitions, translations) → training solves the directions" verbatim; narration :926/:928 verbatim.
4. B086e quote + OPEN 8 — OK: :946/:948 verbatim; ARC:104 = item 8 token-space placement (B086e now vs B094a).
5. B089 + missing B090/B091 — OK: :976/:978 verbatim; next "id" is B092 at :986. Walkthrough:1 is "B036 → house reveal" (worker right that it is silent for B086–B089).

Reused IDs: all 8 exist in earlier beat files (C076-080-4/-5/-6, C071-075-4, C061-065-3/-4, C051-055-5/-6).

## Extra checks (dispatcher 19:02)
(a) boat→barco vs house→casa — the script uses BOTH: B084 (:878) "In English, it's boat. In Spanish, it's barco." is the worked example (B083–B086, in cut); B086a (:908, kind new / src est, NOT in cut) adds house→casa as the reusable translation step. Worker's "house → casa" for B086a is correct. CTX-CPT-B081-B085's gap "house→casa vs script boat→barco" is half stale: the script carries house→casa at B086a; the true remaining question is only whether the cut/picture shows house→casa (it can't — B086a not in cut).
(b) Duplicate concept — YES, partial. C086-090-1 ("same idea keeps the same direction when its name changes (boat → barco)… becomes a method") restates C081-085-9 (B085 "Name changes, meaning stays") and C081-085-8 (B084 other-language word lands on same direction). Proposal: C081-085-9 SURVIVES for "name changes, meaning stays" (taught first, at B085); C086-090-1 is kept but narrowed to its new half only — "following a meaning across languages is a method (a step you can reuse)" — and B086 RELIES ON should cite C081-085-8/-9. Not a full merge: B086 does teach something B085 doesn't (meaning-following as a method → sets up translation step C086-090-2). Annotated in B086.md (concept bullet note + gap row marked STALE). CPT-MERGE should apply the narrowing in the register.

## Neighbours
- B085 (C081-085-9) — consistent in wording/chain (B085 SETS UP B086 translation; B086 TEACHES follow-meaning), except the overlap above and B086's stale "B083–B085 carry no ids".
- B092 (C091-095-1) — consistent: C086-090-9 "word directions combine… land on the same idea" feeds "definition lands near its word". B092's rows still say "B087–B089 no CPT ids yet" / "CTX-CPT-B086-B090 report absent" — now STALE; should cite C086-090-7/-8/-9 (not edited here: outside this job's beats).

## Duplicate "## CONCEPTS" headers — FALSE ALARM, no consolidation needed
Each of the 9 files has exactly ONE real `## CONCEPTS` header (B086.md:36, B087.md:36, B089.md:39 …) with 3 bullets. `grep -c "## CONCEPTS"` over-counts: every file's PASSES log line says "## CONCEPTS added (3 rows)", and B086.md:40 (gap row) contains the text "have no ## CONCEPTS". So B086 = 1 header + 2 mentions, B087 = 1 + 1. No rows duplicated, none lost, nothing moved.

## Maturity flips (raw→checked, 19:03)
B086 concept.C086-090-1 (with overlap note), B086a C086-090-2, B086c C086-090-4, B086e C086-090-6, B089 C086-090-9. No WRONG bullets. B086 gap row marked STALE (B081–B085 now have C081-085-1…9).

playbook fix: CPT workers on adjacent ranges dispatched in parallel (B081-085/B086-090/B091-095, all 18:56–19:01) each wrote "neighbour has no CONCEPTS" and minted overlapping ids — dispatch adjacent CPT ranges sequentially, or require a final re-read of neighbour beat files for C### ids just before writing RELIES ON; and header-count checks must use `grep -c "^## CONCEPTS"` (anchored).
