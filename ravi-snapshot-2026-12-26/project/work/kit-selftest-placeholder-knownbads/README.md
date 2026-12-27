# KIT-SELFTEST-PLACEHOLDER-KNOWNBADS

## Cause, measured

Registered Dec 25 22:31 EST: selftest on the scoped C1 chunk copy failed 8 checks vs 3 on
the merged spec, 4 extra placeholder known-bad misses. Re-measured Dec 26 ~07:25 EST
(`before-chunk.log`, `before-merged.log`, `probe-before.log`): chunk copies have since been
regenerated with the full layer files, so the four fades-placeholder mutations are now
caught on every chunk copy and the merged spec (23/24 both, sole FAIL owner resolution,
owner `KIT-PLACEMENT-CAMERA-PARENT-EXCEPTION`).

The remaining hole, per the job's claim (`planted TODO in an in-range chunk file must FAIL
the placeholder probe`): the placeholder probe only read the four fades sources
(`spec_eval.placeholder_problems`). `before.log` (knownbad.py): a TODO planted in
`sets.json` of a full C1 chunk copy was accepted (`refuse_placeholder` True), and no
selftest code read the adjacent `spec-*-fill.json` files at all. Meanwhile the consumer,
`kit/chunk_scope.py`, refuses any TODO left in a builder-read file in range — the selftest
judged the chunk copy more loosely than the builder.

## Change (kit/selftest_checks.py only; diff vs pre/ confined to the probe + 2 cases)

- `placeholder_todo_problems(d)`: walks the copy's own builder-read files with
  chunk_scope's own semantics (imported, one source: every `*.json` except
  `chunk_scope.NOT_SPEC` and the `SCOPE.json` record; `_` note keys skipped;
  `chunk_scope.POST_BUILD` rows exempt) plus adjacent `spec-*-fill.json`. Fills are
  evidence documents whose prose may mention TODO (live: `spec-hub-fill.json` consumers
  note "...; TODO_DUMP refused"), so there only an unfilled value counts: a string
  starting with TODO. Malformed JSON / missing dir are problems by name.
- Positive: `chk_spec_layers_authored` asserts no TODO problems on the actual spec.
- Two new known-bad cases: TODO planted in an in-range chunk file; TODO planted in an
  adjacent `spec-*-fill.json`. Both must FAIL (be named).
- Information only: selftest already runs beside the build
  (KIT-SELFTEST-CHECKS-OFF-BLENDER); nothing here refuses Blender or delivery.
  No pins/manifests/draft/delivery touched; no Blender.

## Proof (heavy steps under render-slot/cpulock)

- Known-bad first: `before.log` planted TODO accepted before the change.
- `hostile.py` / `hostile.log`: ALL PASS — live census all six chunk copies + U1 + U2
  clean; merged spec names exactly `arrows.json.overlap_episodes` (the owned unfilled
  TODO, owner `U3-OVERLAP-EPISODES-OWNER`); full real C1 copy + fills clean, planted
  TODO in `sets.json` named, planted TODO in `spec-hub-fill.json` hub.point named;
  fill prose TODO, `_` notes, POST_BUILD rows and SCOPE.json TODO not flagged;
  malformed spec/fill JSON and missing dir named.
- Selftest after (`after-*.log`): C1 chunk copy 25/26 (sole FAIL owner resolution,
  owned), merged spec 24/26 (owner resolution + spec-layers naming the overlap TODO,
  owned), Unit 1 32/32 PASS. Both new known-bad cases caught in all three runs.

## Named limits (rule 12)

- Fill prose mentioning TODO mid-string is not flagged. Census: exactly one live
  instance (`spec-hub-fill.json` consumers note) and it is prose, not a value; the only
  builder-read fill field is `hub.point` (kit/arrow_layer.py), and an unfilled value
  there starts with TODO and is caught. Must-fix (a) viewer-sees-it-wrong and (b)
  breaks Hadi's rule are absent; (c) wrong data downstream is absent because no
  consumer reads fill prose. Disposition: dropped with reason, no owner job.
- known_bad_shapes catalogue not run: its own boundary excludes the kit checks
  themselves; hostile probes above cover the shapes this probe can meet (planted,
  prose, note keys, POST_BUILD, malformed, missing).
- Merged-spec spec-layers now FAILs on the overlap TODO. That is the truthful judgment
  (in full range it is unfilled); owner `U3-OVERLAP-EPISODES-OWNER` already scheduled.
  Chunk copies scope it out and pass, which is the chunk judging like the full spec.
