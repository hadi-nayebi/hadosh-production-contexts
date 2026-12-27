# KIT-PREFLIGHT-CHUNK-ALLOW

Task: `kit/preflight_build.py` MAIN_ATTRIBUTE_CALLS missing
`chunk_scope.parse_range` / `scope_spec` (7 failures since
KIT-CHUNK-SCOPED-BUILD). Add the calls KIT-CHUNK-SCOPED-BUILD-2 actually
lands; preflight passes on live build_unit.py; an unknown call still refuses.
Boundary: MAIN_ATTRIBUTE_CALLS allow-list only; build_unit.py and
chunk_scope.py logic out of scope. Nothing in front of Blender/delivery.

## Finding: already landed before this job started

At job start (2026-12-26 05:20 EST) the three entries were already in
`MAIN_ATTRIBUTE_CALLS` (kit/preflight_build.py:162-163):
`chunk_scope.parse_range`, `chunk_scope.scope_spec`,
`chunk_scope.default_dump`. Start SHAs in `start-sha.txt`
(preflight a7a68b71…, build_unit ae3c8d04…, chunk_scope 28cdeb91…);
unchanged at code-done (diff of sha256sum vs start-sha.txt: identical).
No edit by this job — adding them again would be a duplicate. This job
proves the claim on the live files and registers its review.

## Proof

Derived, from PROJ `python3 work/kit-preflight-chunk-allow/probe.py`
(run under `render-slot/cpulock --job KIT-PREFLIGHT-CHUNK-ALLOW -- nice -n 15`;
`probe.log`, re-run right before code-done `probe-rerun.log`, identical
modulo the cpulock wait line, rc 0 both):

- Every `chunk_scope.*` call in live `kit/build_unit.py` enumerated by AST:
  default_dump, parse_range, scope_spec — exactly the allowed
  chunk_scope entries, both ways (no missing, no stale extra).
- Each is defined in `kit/chunk_scope.py`.
- `preflight_build.layer_enumeration()` on live files: problems `[]`,
  no chunk_scope problem; 15 layers incl. verify.

Hostile (in-memory mutants only, live files untouched):

- Entries removed (pre-fix state): layer_enumeration refuses all three
  calls by name as unclassified dispatch.
- `chunk_scope.bogus_xyz` substituted in main(): refused by name.
- `layers.L8_new` substituted in main(): refused by name.

Consumer: from PROJ `python3 kit/preflight_build.py --selftest`
(under cpulock, `selftest.log`) rc 1 with 4 failures, none chunk_scope
(`grep -c chunk_scope selftest.log` = 0; the 7 chunk failures in
work/no-ci-gate/preflight-before.log are gone). Remaining failures are
outside this boundary: hardcoded layer count 12 vs live 15, and the
arrow-layer enum classification (unit1/unit2/enum rows) owned by
KIT-PREFLIGHT-ARROW-GRAPH. Attribute-dispatch known-bad row PASSes.

## Named limits

- Full preflight selftest is not green; see owners above. This job's claim
  is the chunk_scope allow-list only.
- Entries landed before this job (concurrent chunk-scope work); attribution
  is not claimed. Reviewer: judge the live state, not a diff.
