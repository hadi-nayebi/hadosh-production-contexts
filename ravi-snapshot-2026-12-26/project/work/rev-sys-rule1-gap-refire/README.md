# REV-SYS-RULE1-GAP-REFIRE — verdict: shortcut

3 must-fix groups, all reviewer plants through jobsdb.update on a temp
register (plants.py / plants.log beside this file, PLANTS FAIL 8).
Redo scope is exactly these three; everything else covered right way.

## Must-fix (c — feeds wrong data: unbound counts enter code-done)

1. **Unit-suffix numbers unbound or fragment-bound.** Integer+unit
   claims extract nothing: `chunk 842f`, `timeout 2x measured` enter
   code-done over an empty log. Decimal+unit binds on the integer
   fragment: `wall 775.7s`, `joined 180.2s`, `worst -24.6px` pass
   over a log printing only 775 / 180 / 24. Live census: 16 derived
   claims carry digit+unit spellings (U4-DUMP-PREP 560s/1200s/18s/2x,
   DAILY-U3-C2 842f/28.067s, U3-CARD-CLEARANCE -24.6px). The 08:33
   wrapper row claimed `775.7 s` with a space; the register's own
   spelling is `775.7s`. Extractor and log-token boundary must treat
   number+unit as one token (identifier digits f490/C1 stay
   unextracted; honest printed unit forms must pass).
2. **E-notation fragment-bound.** `bound 2e-6 exact` and
   `sampled max 5.83e-05` pass over a log printing only standalone
   6 / 5 / 05. Live claims carry 2e-6, 5.83e-05, 2e-06
   (KIT-EVAL-FCURVE-EXACT, U3-BEAD-ON-ARROW). The README named limit
   ("scientific notation extracts its tail digits and refuses unless
   printed standalone; stricten only") is false: it loosens.
   Extract e-notation as one token, printed form in the log.
3. **Strengthening bind silently skips missing-log new entries when
   the recorded record is already invalid.** The `os.path.isfile`
   guard skips binding and the validity check only runs when the
   before record is valid, so appending `PASS 23 lines` with a
   nonexistent log to an invalid record passes. Live: 1 invalid
   recorded record (SYS-WRANGLER-STATE-PATH, code_done is str); any
   record whose log file is later deleted becomes invalid the same
   way. A missing/wrong-shape log on a new entry is a named refusal
   whatever state the recorded record is in. (Valid-record control
   refuses correctly; duplicate unbound entry refuses.)

Lesson written into worker_build Lessons same hour
(REV-SYS-RULE1-GAP-REFIRE): enumerate extractor spellings from the
live claim census; never silently skip binding.

## Covered right way

- Known-bad first stands: before.log PROBE FAIL 8 (four verbatim live
  rows accepted), after.log PROBE PASS 0; my re-run of probe.py
  diff-empty vs after.log. Honest/identifier/basis shapes pass;
  coincidence shapes (1479, a479f, 726.60 vs 726.6) refuse.
- Diff vs pre/ confined to jobsdb.py (binding + comment + template),
  test_code_done_evidence.py, gap-baselines.json (rule 1 baseline
  count_at_fix 12, t 08:40:24), worker_build SKILL.md gate sentence.
- History never re-judged, monotonicity intact (probe + plants:
  legacy close, weakening refusal, duplicate-entry refusal).
- Census re-run: derived entries 255 (246 at code-done; register
  growth), unbound claim numbers 102 both times — new entries since
  the gate landed added 0 unbound. Catalogue re-run PASS 125/31.
- Consumers re-run: test_code_done_evidence.py FAILURES none,
  test_code_done_review_entry.py ALL PASS, archive --check rc 0
  (rule 1 total 12, 0 since fix), jobsdb check OK 1333 jobs, only
  pre-existing residue. Wrong-type claim/log plants refuse by name,
  no crash.
- Builder named limits accepted except the e-notation one (must-fix
  2): token-presence-not-proof, omission, README-prose/derived_none,
  date/time strictening.

## Archive (5 rows, --check rc 0)

- Unit-suffix and e-notation holes: repeat_key unseen spellings,
  disposition job SYS-UNSEEN-SPELLINGS-GAP (already registered).
- Strengthening skip: lesson disposition (worker_build line above).
- .74 / word numbers / underscore / sign-blind extraction shapes:
  dropped with census (.74 and underscore 0 live claims, word
  numbers 2, sign-blind needs positive twin printed).
- Add-record-to-code-done/done-no-record route passes unbound
  (plant INFO): census 0 code-done-no-record, 298 done-no-record;
  disposition job SYS-CODEDONE-ADD-RECORD-BIND (depends LOCK-U3),
  registered this review.

Note: unseen-spellings SKILL GAP now seen 7 (dropped 4 / job 3);
owner SYS-UNSEEN-SPELLINGS-GAP scheduled. The redo's extractor
enumeration from the live claim census is that gap's source fix in
miniature; baseline belongs to whichever job lands it.
