# U3-PREFLIGHT-SELFTEST-FAIL

Job: name the 3 failing builder-preflight selftest cases from the Dec 25
19:36 film CI (kept snapshot `work/ci-snapshot/20261226-003644-520518-23750`),
classify real defect vs snapshot defect, fix at the source. Boundary:
builder-preflight selftest 3 failures only; no pins/manifests/draft/delivery,
no Blender.

## The 3 failing cases (reproduced in the kept snapshot)

From PROJ `render-slot/cpulock --job U3-PREFLIGHT-SELFTEST-FAIL -- nice -n 15 env HOME=<snap>/_home PYTHONPATH=<snap>/_guard CI_SNAP_GUARD=<ci env> bash -c "cd <snap>/proj && python3 kit/preflight_build.py --ci"`
(log: `snapshot-before.log`, rc 1, `PREFLIGHT SELFTEST FAIL (3 failures)`):

1. `unit1 live spec passes every layer in one pass` FAIL
2. `unit2 live spec passes every layer in one pass` FAIL
3. `enum consumption: live builder modules classified, none unclassified` FAIL

Two causes, both real defects (neither is the snapshot lying):

### Cause A — unclassified getattr 'value' (all 3 cases)

Enum consumption in the snapshot reports exactly one problem:
`ci.py:711 getattr of unclassified attribute 'value'`
(`ci._docstring_ids` reads `getattr(b, 'value', None)` on an ast node;
`ci` is a transitive builder module because `build_unit` imports it for
the freshness gate). It fails live too — `ci.py:875` in the live
enum-consumption problem list — buried under the arrow-graph problems
owned by `KIT-PREFLIGHT-ARROW-GRAPH`. The classification table
`GETATTR_ATTRS` in `kit/preflight_build.py` simply never gained the
plain-Python ast attribute when `_docstring_ids` landed.

Fix: classify `'value'` in `GETATTR_ATTRS` with the reason beside it.
Regression: the enum-consumption selftest case itself.

### Cause B — census cannot read a symlinked .blend (cases 1-2)

Cases 1-2 also carry `L1_sets: dryrun gap: KeyError: 'Workshop
environment not in <snap>/proj/...'` (unit2: `'Workshop set not in ...'`).
Measured chain:

- The CI snapshot symlinks every `.blend` input by design
  (`kit/ci_snapshot.py` LINK_EXT, read-only inputs).
- `kit/blend_census.py._read` decompressed zstd blends by invoking
  `zstd -dc <path>`; the zstd CLI refuses a symlinked input
  (`Warning: ... is a symbolic link, ignoring`, rc 1 — measured on the
  snapshot's `kit/workshop_set.blend` symlink vs the live file rc 0).
- Census therefore raised, dryrun seeding read the library as empty,
  and `asset_place.link_collection` raised the KeyError naming the
  collection. Live direct paths passed, which is why only the
  snapshot CI saw it.

Fix at the source, in the consumer not the snapshot: `_read` already
holds the file bytes, so it now decompresses via stdin
(`zstd -dc` with `input=raw`). Path form (symlink, relative) no longer
matters, and the snapshot keeps its read-only-symlink design instead of
copying every blend. The job text said "if snapshot-only, fix
ci_snapshot"; evidence shows the snapshot contract is sound and the
census broke it, so the fix belongs in census.

Regression: new preflight selftest case `census via symlinked .blend
(snapshot shape) reads set`, plus `probe.py` here (symlink census ==
real-path census; truncated zstd / missing / non-blend refused by name).

Known-bad first: `snapshot-before.log` (3 failures, kept snapshot),
`probe-before.log` (symlink census FAIL, hostile shapes PASS).
`live-before.log`: live tree at job start fails 4 — the same
unit1/unit2/enum cases from the arrow-graph problems plus
`layer enumeration` count 15 vs the selftest's hard-coded 12. Those
are the arrow wiring, owned by `KIT-PREFLIGHT-ARROW-GRAPH`
(done-when: preflight --ci PASS); not this job's boundary, not touched.

## Proof after the fix

- `probe-after.log`: PROBE PASS (symlink census reads Workshop set +
  Workshop environment, equals real-path census; hostile refusals by name).
- `snapshot-after.log`: fresh CI snapshot of the live tree
  (`snap_proof.py`, HOME overlay + write guard, snapshot removed after),
  preflight --ci inside it: no `getattr 'value'`, no Workshop KeyError,
  census-symlink case present; remaining failures are the arrow-graph
  owner's, same as live.
- `live-after.log`: live preflight --ci re-run before code-done, then
  blend_census consumers look-census + builder-dryrun, same log.

## Named limits (rule 12)

- Live preflight --ci still FAILs on the arrow/grid/leader import
  graph (248+ classification problems + layer count 15 vs 12).
  Consumer census: the failing cases are unit1/unit2/enum/layer-count,
  all from modules wired in after the snapshot (arrow_layer et al.);
  owner `KIT-PREFLIGHT-ARROW-GRAPH` scheduled, est 60, done-when
  preflight --ci PASS. Must-fix (a) viewer-sees-wrong: absent (check
  code, no film input); (b) breaks Hadi's rule: the gate is red but
  owned and named, not hidden; (c) feeds wrong data downstream: no,
  it refuses. Disposition: owner job, not this boundary.
- Other zstd-by-path call sites (`unit3-build/read_keys_u3.py`,
  `unit3-build/sdna_u3.py`) have the same symlink refusal if ever run
  inside a snapshot. Census of CI checks: neither is a kit/ci.py check
  command (grep kit/ci.py: no read_keys/sdna entry), so no live CI
  input reaches them today. Disposition: dropped with reason here;
  fix the same way if either becomes a CI check.
