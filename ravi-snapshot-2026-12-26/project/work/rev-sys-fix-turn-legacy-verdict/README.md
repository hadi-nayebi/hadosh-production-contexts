# REV-SYS-FIX-TURN-LEGACY-VERDICT — verdict: shortcut (1 must-fix)

## Must-fix (c: feeds wrong data to dashboard / process reviewer)
Fix-turn candidate gate is a substring test, `throughput.py:284`
`"right" not in str(j.get("method_verdict") or "").lower()`, while the
same module's single verdict classifier `_verdict_class` (line 187:
startswith "right" -> right; "shortcut" in prose -> shortcut) already
exists for first-round counting. Live register holds 4 fix/redo video
jobs whose method_verdict is a long shortcut prose containing the word
"right" — U3-KIT-STAGING-2, U3-KIT-STAGING-3, U3-KIT-STAGING-5,
U3-SPEC-SKELETON-2 — each with reviewed_by and verdict time in a real
window (Dec 25 15:24-16:46 EST); all four are counted as verified
fixes (turns 22.0/6.0/16.9/24.0 min; wide-window fix_n 33 includes
them, plants.log census). The builder's "shortcut fix: not counted"
probe used the plain spelling 'shortcut' only. Redo scope: gate on
`_verdict_class(j.get("method_verdict")) == "right"` and probe the
live prose spellings (shortcut-with-right, mixed, not-right-way).
Lesson written into worker_build Lessons same hour.

## Covered right way
- Known-bad first stands: before.log live 535.6 n=1 + synthetic legacy
  540.0, 24h+1s counted, missing reviewer unnamed, verdict-before-start
  -60.0.
- Derived re-runs: probe re-run byte-identical to after.log (rc 0);
  census re-run fix-turn line identical (med None, n=0, excluded
  [RD-AUDIO]); count diffs only register growth (reviewed_by 438->439,
  this review job in legacy-marker ids, awaiting_review 1->0).
- Boundary both sides: lag exactly 24h counted, 24h+1s excluded+named
  (builder probe + test); reviewer own plant lag 24h-1s counted,
  verdict == start counted 0.0, start-1s excluded+named.
- Own plants ALL PASS (plants.py/log): task text mentioning legacy
  still counted (task never read), sorted excluded list, non-review
  reviewed_by keeps target-finish behaviour, hostile review_verdicts
  list shape no crash.
- Diff vs pre/ confined to throughput.py + test_throughput_first_round.py.
- Consumers re-run direct at nice 15, each <5 s: test_throughput_first_round
  ALL PASS, test_throughput ALL PASS (1014 checks), roles/test_roles
  248/248. No other live consumer reads fix_turn (grep: only staged/old
  copies).
- Builder named limits accepted on rule-12 evidence, not re-archived
  (marker-not-structured-field, mixed batch strictens/reports,
  catalogue not run for a metric classifier).

## Archive (3 rows, dropped)
- README/code_done quote "23 PASS lines"; after.log has 22 PASS lines
  (grep -c). No consumer reads the count; probe itself re-runs exact.
- Legacy marker regex \blegacy\b misses underscore/joined spellings
  (not_reviewed_legacy, REV-LEGACYVERDICT counted in plants INFO);
  live census: every legacy marker live is hyphen/space form, and the
  builder's named marker limit already covers markerless batches.
- No-finish fix with verdict >24h after start would count (lag rule
  needs t_finish; plants INFO 2880.0): live census 49 candidates, the
  one counted no-finish candidate turns 67.4 min, none over 24h.
