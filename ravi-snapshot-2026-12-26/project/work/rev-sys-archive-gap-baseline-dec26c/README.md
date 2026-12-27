# REV-SYS-ARCHIVE-GAP-BASELINE-DEC26C verdict: right way

Critical list covered:
- Known-bad first on builder evidence: before.log 4 SKILL GAP lines,
  census split 8 + 4; census-before.log FAIL naming three missing
  baselines, unmerged variant keys, missing source line.
- Diff vs pre/ confined to archive_report.py (canon_key strips leading
  'new' novelty tokens, idempotent, lone 'new' stays), test cases,
  gap-baselines.json (four census-bound baselines 8/12/6/17, prose key
  migrated canonical with t/count/fix unchanged), worker_research audit
  checklist at skill top, worker_review step 6 repeat_key rule. Nothing
  in front of Blender/delivery; report-tier only.
- Live re-derivation: archive_report --check rc 0, zero SKILL GAP lines
  at 332 rows; four keys total = count_at_fix (8/12/6/17), since 0/0/2/0
  (worker_research unseen already 2 since baseline from sibling reviews
  -- the re-fire-at-3 signal working, builder named limit 1); baseline
  keys 10 all canonical. Probe re-run diff-empty (10/10: baseline
  removal re-fires one merged gap, 3 variant rows re-fire, off-by-one /
  no fix_job / unregistered fix_job / empty evidence / bool count /
  new-prefixed key all named rc 1). test_archive_report re-run under
  cpulock diff-empty, FAILURES none, catalogue 65 mutants.
- Unseen-spelling census (census.log): novelty-prefixed raw keys 79,
  all 'new:' form, count_outside claimed strip 0; distinct raw 212 ->
  canon 210 (only census-near-miss and fail-closed merges, no false
  merge). Reviewer plants builder did not contain: NEW:/new-space/
  (new)/new:new:/padded forms all merge idempotently; 'newer:' and
  'newly found' do not merge (archive, live count_outside 0);
  canon_key(None) raises but every caller guards isinstance str and
  live non-string repeat_keys 0 (archive).
- Source fixes judged, not baseline text alone: checklist names finite/
  type plant per field, full-source census with count_outside, claimed
  set + unseen plant, repeat_key spelling rule; worker_review unseen
  re-baseline carries census reason (7 since gate, lesson 6/dropped 1,
  no must-fix escape). Named limits accepted on builder evidence.

Archive: 2 rows dropped with live-census reasons (newer/newly prefix
not stripped; canon_key non-string raises behind guarded callers).
