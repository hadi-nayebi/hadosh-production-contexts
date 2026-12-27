# REV-SYS-CODEDONE-REVIEW-ENTRY — verdict: right way

No must-fix. Critical list covered:
- Derived re-run under cpulock from OPS `python3 test_code_done_review_entry.py`:
  ALL PASS, identical to builder probe-rerun.log modulo cpulock line
  (330 PASS, 280-cell enumeration, live named []).
- Consumers re-run: test_code_done_evidence rc 0, test_started_kind_gate
  ALL PASS, kit/test_ci_tiers ALL PASS. `jobsdb.py check` rc 0 (only
  pre-existing long-job residue; no review-coverage naming — live
  code-done builds all covered).
- Diff vs pre/ confined to jobsdb.py gate + malformed-row guards,
  consumer fixtures, CI classification report-tier. Report-tier only,
  nothing in front of Blender/delivery, pins/manifests untouched.
- Own plants (plants.py/log) 22/22 PASS beyond catalogue: applied->
  code-done evasion refused; type spellings (list/case/padded/build+ops)
  and review-type spellings refused by name; waiting_blender review
  near-miss named; review done+verdict same edit passes; hold-review
  weakening refused; rename target refused; add_json uncovered refused /
  same-batch passes; padded status refused; legacy named + history-safe;
  malforming covering list refused; self-listing does not cover;
  canonical review covers beside malformed one.
- Live shapes: types build/review/ops/research/publish/research+build;
  reviews list 325 / string 47 (string = near miss, named, history
  verdict-copy still lands).

Archive (dropped, rows in review-archive.jsonl):
- Any non-empty method_verdict string (incl. 'unsure'/'banana') covers:
  task literal + verdict truth out of boundary; live census has no
  unsure/garbage verdict (right way/shortcut/right/mixed/n-a prose).
- Duplicate reviews entries cover: exact strings naming the job;
  harmless, no consumer miscounts.
- Named limits stand: code-done->done without verdict not judged
  (Ravi's reviewed close); focus WIP comma-string divergence deliberate;
  pre-existing test_verdict_per_job/test_redo_chain failures owned.
