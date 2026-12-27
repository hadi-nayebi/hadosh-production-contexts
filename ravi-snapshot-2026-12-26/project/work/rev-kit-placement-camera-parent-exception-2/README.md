# REV-KIT-PLACEMENT-CAMERA-PARENT-EXCEPTION-2 (Dec 26, 2026)

Verdict: **right way** — no must-fix. Evidence: `census.py`/`census.log`
beside this file, builder evidence
`work/kit-placement-camera-parent-exception-2/`.

## Critical list covered

- Must-fix closed: diff vs `.before` copies read — `cam_ok` reads the
  camera entry only when it is a dict; non-dict entry makes cam_ok
  False, the existing camera_object problem is named, no exception,
  basis judging unchanged. Same dict guard at both parent-entry reads.
  Guard enumeration plants camera entry ['x'], 0, 'unit_camera'
  requiring a named problem and zero exception counted.
- Builder probe re-run diff-empty vs probe.log: PROBE PASS, live
  problems 0, camera_parent_exception 2 of placement 1443.
- Own census (census.log): layout entries 1444, all dict,
  count_outside_dict 0; group values all str (1444). Live problems 0,
  exception 2, placement 1443 re-derived.
- Unseen plants beyond probe shapes, all named, never raised, no
  exception: camera entry tuple/set/float, dict with padded group
  'unit_camera ', uppercase group, no group (4 problems each);
  camera_object unhashable list and dict (3 problems each); parent
  entry tuple/int (3 problems, exception still 2); parent unhashable
  list (1 problem). Padded/case group spellings refused by name.
- Method: guard the entry type before `.get` (worker_build rule 3,
  folded in round 1); check fails on known-bad before trusting pass
  (Google eng-practices looking-for, cited in worker_review).

## Named limit accepted

- Unhashable group value (camera or parent entry {'group': [...]})
  still raises TypeError in `_source_role`, pre-existing for any
  entry, not introduced by this redo. Builder named it (container
  shapes above entry level, unhashable group; only caller
  kit/selftest_checks.py passes spec dicts; dropped with reason).
  Live census: group types str 1444 of 1444, so no real input
  reaches it; must-fix a/b/c absent. Accepted on that evidence,
  not archived again.

## Archive

None new. `archive_report.py --check` rc 0 (run at close).
