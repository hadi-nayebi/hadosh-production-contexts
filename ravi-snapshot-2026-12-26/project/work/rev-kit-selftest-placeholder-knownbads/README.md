# REV-KIT-SELFTEST-PLACEHOLDER-KNOWNBADS

Verdict: **right way** — no must-fix. Archive: 2 rows dropped (empty-dir vacuous
probe; wrong-type dir TypeError), `archive_report.py --check` rc 0.

## Critical list covered

- Real product / claim match: diff vs builder `pre/` confined to
  `kit/selftest_checks.py` — `placeholder_todo_problems`, `_todo_planted`, one
  positive assert in `chk_spec_layers_authored`, two known-bad cases. No pins,
  manifests, draft or delivery touched; no Blender.
- Consumer semantics (rule 2): probe imports `chunk_scope` NOT_SPEC / POST_BUILD /
  `_todos` — one source, not a copy. Verified against `kit/chunk_scope.py`:
  NOT_SPEC catalogue/CONSUMED-PINS, POST_BUILD keyed `(stem, path)` exactly as the
  probe keys `(f[:-5], path)`, `_todos` skips `_` keys, TODO substring. SCOPE.json
  excluded as in `verify_scope`. Spec dirs are flat (find mindepth 2: no JSON).
- Known-bad first stands: `before.log` planted TODO in sets.json accepted
  (`refuse_placeholder` True), fills unread, before the change.
- Derived re-run: `hostile.py` re-run byte-identical to builder `hostile.log`
  (`hostile-rerun.log` beside this file): all six chunk copies + U1 + U2 clean,
  merged names exactly `arrows.json.overlap_episodes`, full real C1 copy plants
  named in sets.json and spec-hub-fill hub.point, prose/`_` notes/POST_BUILD/
  SCOPE not flagged, malformed JSON and missing dir named.
- Own plants (`plants.py`/`plants.log`, real temp copies, removed after): ALL PASS
  — top-level list/string TODO named, nested TODO named with lowercase `todo`
  not flagged (chunk_scope semantics), NOT_SPEC/SCOPE excluded with POST_BUILD
  sibling row named, fill nested-list and leading-space TODO values named, fill
  prose not flagged, live chunk trailing-slash clean.
- Information only, never a refusal: sole consumers are the selftest case itself;
  `build_unit.py` runs selftest as information beside the build
  (KIT-SELFTEST-CHECKS-OFF-BLENDER), CI build-checks is report-tier beside, not
  in front of Blender/delivery. Merged spec-layers FAIL naming the owned overlap
  TODO is the truthful judgment (owner U3-OVERLAP-EPISODES-OWNER scheduled).
- Builder named limits accepted on rule-12 evidence, not re-archived: fill prose
  TODO mid-string (one live instance, verified by grep, no consumer reads fill
  prose); known_bad_shapes catalogue boundary; merged FAIL owned.

## Named limit of this review

Full selftest re-runs (chunk 25/26, merged 24/26, U1 32/32) were not re-run:
the cpulock queue held 11+ minutes behind a sibling preflight CI run at the
review's 2x point (est 6, started 07:34 EST). Builder after-logs were read and
cross-checked (both new TODO known-bads caught in all three runs; merged
spec-layers FAIL names the unfilled TODO; sole chunk FAIL owner resolution,
owned), and the probe paths those cases exercise were re-run directly via
hostile + plants. Queue minutes, not work: hostile re-run 7 s, plants 0.68 s.
