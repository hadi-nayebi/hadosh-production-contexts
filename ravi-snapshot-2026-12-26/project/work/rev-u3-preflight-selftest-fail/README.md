# REV-U3-PREFLIGHT-SELFTEST-FAIL — verdict: right way

No must-fix. Reviewed 2026-12-26 ~07:52-07:55 EST against cause/fix/
claim_proof and `work/u3-preflight-selftest-fail/README.md`.

## Critical list covered
- 3 cases named on the kept snapshot: snapshot-before.log FAIL lines are
  exactly unit1 live, unit2 live, enum consumption (3 failures), each
  carrying `ci.py:711 getattr of unclassified attribute 'value'`, cases
  1-2 also Workshop environment/set KeyError in the snapshot path.
- Classification real vs snapshot: both real defects. Cause A fails live
  too (ci._docstring_ids ast .value, kit/ci.py:876 live); cause B is the
  census breaking the snapshot's read-only symlink contract, fixed in
  census (stdin decompression), not by copying blends in ci_snapshot.
- Diff vs builder pre/ confined to kit/blend_census.py _read stdin
  decompression and kit/preflight_build.py ('value' in GETATTR_ATTRS +
  census-symlink regression case). No pins/manifests/draft/delivery.
- Known-bad first: snapshot-before 3 failures; probe-before symlink
  census FAIL by name, hostile shapes PASS.
- Derived re-run: builder probe.py re-run identical modulo temp path
  (probe-rerun.log, PROBE PASS). cpulock queued 90 s behind a sibling
  (timeout, rc 124, measured); short probe then run direct at nice 15
  (0.46 s) per brief. Snapshot-after/live-after logs verified by needle
  census: getattr-value and Workshop KeyError absent as failures,
  census-symlink case PASS in both, remaining 4 failures are the
  arrow-graph/layer-count cases, owner KIT-PREFLIGHT-ARROW-GRAPH
  scheduled est 60 — named, not hidden. Consumers look_census_rc=0,
  dryrun_rc=0 in live-after.log. Full snapshot/dryrun re-runs not
  repeated under the measured cpulock queue (named limit).
- Own plants ALL PASS (plants.py/plants.log): symlink chain relative,
  dangling/dir/None/empty refused by name, zstd-magic garbage, empty,
  header-only, symlinked truncated all refused by name; getattr
  'value' census over kit/ = ci.py:876 + test_cpulock.py:312, both
  plain ast reads, so the classification hides no live RNA enum read.
- Named limits accepted on rule-12 evidence, not re-archived:
  arrow-graph owner scheduled; read_keys_u3/sdna_u3 zstd-by-path not
  kit/ci.py check commands (grep verified, no entry).

## Archive (2 rows, --check rc 0)
- Evidence command form (placeholder <snap> in README; code_done
  derived command narrower than its log) -> job
  SYS-ARCHIVE-GAP-BASELINE-DEC26B, repeat_key worker_build rule 1.
- 'value' name-blanket classification could cover a future RNA
  getattr -> dropped on live census (only ast sites today); revisit
  if a builder module gains getattr(..., 'value') on a bpy object.
