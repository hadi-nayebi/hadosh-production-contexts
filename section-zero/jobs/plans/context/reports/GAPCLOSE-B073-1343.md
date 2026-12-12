# GAPCLOSE-B073-1343 row 6988 beat B073

Recount: gaps_open 33 -> 0 (completeness.py open_gap_lines + score_beat B073: score 1.0, plan_ready False -> True, needed_gaps 33 -> 0).

## Scorer pattern (why DECIDED lines counted)
31 of 33 counted lines (B073.md:140-143,147-149,154-157,162-167,174-177,183-186,192-197) sit under the `## GAPS` heading at B073.md:135 (section runs to line 203). open_gap_lines counts EVERY bullet in a `## GAPS` section unless closed_ok (stamp word + outside source) or waiver_ok. These DECIDED/fact bullets cited only B073.md itself (stripped as self-claim, L-266) or carried no stamp, so they counted open despite being decisions. Not a heading bug like L-273: the heading is genuinely `## GAPS`; the fault is decision rows filed inside a GAPS section with self-only cites. Line 139 in the same section did NOT count (DECIDED + final_script.json cite = closed_ok). Other 2: line 304 `**arc-open-closed**` keyed by OPEN inside the bold key, cite arc.md:52 not resolvable as outside file; line 550 OPEN (stale caption size) genuinely unstamped duplicate of the withdrawn copy at line 547.

## Closures
All 33 counted lines stamped in place `✅ CLOSED by GAPCLOSE-B073-1343 — <decision> src: <outside file>:<line>`, duplicates stamped identically per copy. Outside sources sed-verified: final_script.json:705 (exact narration), doc_comments.json:285 (cutter comment anchored B043, none on B073), B074.md:24 (patrol answer), B074.md:201 (4.8-5.4 band), B072.md:29 (house label), B072.md:197 (caption CPS), B072.md:595 (caption card placeholder), HADI_ARC_20261211-1635.md:32 (ARC-9) and :52 (purpose grouping), CLOCK.md:118 (B073 cut voice), assets-intake/grounded/audit.md:13 (primary rewording D03), jobs/ctx/5022.md:16 (ATOM-B073-2 done/unblocked).
Genuinely open items decided as revertible PLAN defaults: ARC-9 order = keep cut order inside duplicated tour; clock-method = key AUDIO silencedetect onset; stale caption size = non-blocking bookkeeping, 28163 B card stands.
`## GAPCLOSE-B073-1343 closures` section appended with 15 plan.* rows, maturity: raw. grep 'src: src/' B073.md = 0.

gaps_closed=33 duplicates_stamped=all copies plan_ready=yes (score_beat) json_writes=0 maturity: raw
