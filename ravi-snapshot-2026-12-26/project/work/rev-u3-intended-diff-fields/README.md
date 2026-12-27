# REV-U3-INTENDED-DIFF-FIELDS — verdict: right way (no must-fix)

Reviewed U3-INTENDED-DIFF-FIELDS against task/claim_proof/evidence
work/u3-intended-diff-fields/. Plants: plants.py/plants.log, plants2.py/plants2.log;
derived re-runs: probe-rerun.log, check-rerun.log beside this file.

## Critical list covered
- 11 fields / 8 entries, from own evidence: independent diff pre/ vs live at
  review start = exactly the 11 added fields, all other entries/top-level keys
  identical; live SHA then d1efad7c… = builder sha-after-edit. Each known_bad
  traces to the entry's own what/proof; emphasis/exit numbers verified against
  unit3-build/method_audit.json rows U3-45 (~40 f), U3-48 (13-19 f, 26 f),
  U3-57 (32 f), U3-02 (19 f), U3-03 (16 f) — exact.
- Known-bad first: before.log LIVE 490 incl. exactly the 11 named
  known_bad/pattern missing (re-derived by parsing LIVE list, plants.log).
- Re-pin honest: repin.sh uses draft/pin_compare.py --write only (pin_compare
  refuses non-PASS); repin.log unit+c01-c06 honest PASS, 5 inputs each,
  pinned_by U3-INTENDED-DIFF-FIELDS. Pre-pins vs pins: c01-c06 only the
  intended-differences input SHA changed (8c318637… -> d1efad7c…); unit pin
  also refreshed arrows.json + script SHA (that pin was already stale beyond
  intended, builder named intended staleness ac13f071… vs 8c318637…).
  Compare verdicts unchanged (honest PASS, same ranges in repin.log).
- Derived re-runs: from PROJ `python3 unit3-build/spec/check_skeleton.py`
  under cpulock (waited 38.9 s, wall 3m27) -> check-rerun.log: LIVE 479,
  intended 0, camera 477, leaders 2 — identical to after.log except the
  cpulock wait line. Before/after bucket diff: gone = exactly the 11 intended,
  no new problem (plants.log). Probe re-run diff vs probe.log: only lines
  explained by sibling U3-COMPARE-HARDEN editing intended-differences.json +
  compare_gen_u3.py at 08:07-08 EST and re-pinning unit/c01 under its own name
  during this review; all field/hostile/live-intended lines still PASS.
  repin.sh not re-run (writes pins; sibling owns re-pin now) — pin SHAs
  verified directly instead.
- Own hostile plants ALL PASS (plants2.log, beyond builder's 7): known_bad
  int/dict/non-empty list/bool/2-char, pattern 0/1-char, differences dict/str,
  non-object entry, duplicate/extra id, unhashable id list, compare weakened —
  each refused by name; live intended problems [].
- Boundary: no Blender, delivered files frozen, heavy steps cpulock
  (check rerun) / nice 15 short probes; nothing new in front of delivery.

## Named limits accepted (rule-12 form, not re-archived)
1. check_skeleton live not PASS: 479 = 477 camera-container + 2 leaders
   read-site, identical before/after, absent at U3-CHECK-SKELETON-LIVE.
   a/b/c absent (report-tier, pins honest PASS, no wrong data forward);
   owner U3-SKELETON-LIVE-CONSUMER-SHAPE (scheduled, depends LOCK-U3).
2. catalogue_u3.py OOM rc137 x3 (catalogue.log; last PASS Dec 25 21:26
   mutants 4776 holes 0, predates edit, not claimed); intended rule
   hostile-probed instead; owner U3-CATALOGUE-U3-OOM (scheduled, LOCK-U3).
3. Pins c02-c06 read stale at review end only because sibling
   U3-COMPARE-HARDEN (running, briefed to sequence/re-pin) edited the pinned
   inputs after this job's code-done; at code-done probe.log proved all 7
   pins live. That job owns the re-pin; not this job's defect.

## Archive (2 rows, dropped)
- Bucket-count command output quoted from job report, no stored count log
  (worker_build rule 1): numbers re-derived exactly in this review from
  before/after LIVE lists; derived entry log carries the source list.
- Unit-pin staleness note named intended only, arrows/script also stale
  (worker_build rule 1): honest re-pin refreshed all; no consumer read the
  stale unit pin as current (c01-c06 pins were live).
