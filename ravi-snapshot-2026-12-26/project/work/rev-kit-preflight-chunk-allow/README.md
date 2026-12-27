# REV-KIT-PREFLIGHT-CHUNK-ALLOW

Verdict: **right way** — no must-fix. Critical list covered on the live
product; entries had already landed before the builder started, so the live
state was judged, not a diff.

## Derived re-runs (under render-slot/cpulock, nice -n 15)

- From PROJ `python3 work/kit-preflight-chunk-allow/probe.py` rc 0, ALL
  PASS, identical to builder claim: live chunk_scope calls in
  kit/build_unit.py == allowed MAIN_ATTRIBUTE_CALLS chunk_scope entries
  (default_dump, parse_range, scope_spec), both ways; each defined in
  kit/chunk_scope.py; layer_enumeration problems [] (15 layers incl.
  verify); removal mutant refuses all three by name; unknown
  chunk_scope.bogus_xyz and layers.L8_new refuse by name.
- From PROJ `python3 kit/preflight_build.py --selftest` rc 1, 4 failures,
  0 chunk_scope mentions (`selftest-rerun.log` beside this file, identical
  to builder selftest.log modulo the cpulock wait line). The 7 chunk
  failures in work/no-ci-gate/preflight-before.log are gone. Remaining 4:
  layer-enumeration row (hardcoded len(layers) == 12 at
  kit/preflight_build.py:2061 vs live 15, problems empty) and
  unit1/unit2/enum arrow-graph rows — owner KIT-PREFLIGHT-ARROW-GRAPH
  (scheduled; its task names the missing L2c_arrows/L6c_grid/
  L6d_camera_children rows, done when preflight exits 0).
- Live SHAs still equal builder start-sha.txt (preflight a7a68b71…,
  build_unit ae3c8d04…, chunk_scope 28cdeb91…): no edit by this job, no
  pins/manifests/delivery touched, nothing in front of Blender.

## Own plants (plants.py / plants.log, in-memory mutants, 6/6 PASS)

Alias `cs.bogus_xyz`, from-import bare `bogus_xyz()`, getattr computed
dispatch, case variant `Chunk_Scope.parse_range`, nested
`chunk_scope.sub.parse_range` all refuse by name; honest control clean.

Recorded shapes, both silent, both ARCHIVE (no a/b/c on live data):
`chunk_scope.read()` passes via the method-name attr allowance
(endswith/startswith/join/read/hexdigest match any receiver), and a stale
`chunk_scope.gone_xyz` allow entry is not named. Live census: no
chunk_scope function carries a method name, and both-ways equality proves
no stale chunk_scope entry today. Owner KIT-PREFLIGHT-MAIN-CALLS-HARDEN
registered scheduled, depends LOCK-U3 (between units, pipeline freeze).

## Named limits stand

Full preflight selftest not green (4 failures, owners above); this job's
claim is the chunk_scope allow-list only. Attribution for the entries is
not claimed (concurrent chunk-scope work landed them before 05:20 EST).

Review est 5 min, took ~10: cpulock queue measured (probe waited 109 s,
selftest 52 s, plants 238 s beside chunk 6 bead work).
