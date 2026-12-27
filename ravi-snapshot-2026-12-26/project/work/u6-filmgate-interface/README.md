# U6-FILMGATE-COMPARE-INTERFACE — film_gate compare interface for Unit 6

## Change (narrow, at the interface)

- `draft/film_gate.py`: a pin may declare `ref_dump_dir` (optional; absent = reference
  in `dump_dir`, every pre-U6 pin unchanged) and the unit's own `compare_u<N>.py`
  script beside `compare_gen_*.py` (still SHA-pinned; any other name, another unit's
  `compare_u<M>.py`, or a SHA mismatch refuses by name). A split pin must pass
  `--ref {ref_prefix}` (new placeholder = `<ref_dump_dir>/<ref_label>`); a bare
  `{ref}` label or no `--ref` refuses by name. `compare_inputs`, `trace_problem`,
  `inputs_shape_problem`, `required_problem` and the record post-run check all judge
  reference files in the declared `ref_dump_dir`. `proof_problem` also refuses a
  PASS proof carrying a non-empty `failures` list.
- `draft/pin_compare.py`: `--ref-dump-dir DIR` runs the compare with
  `--ref DIR/<label>`, traces/excludes reference files there, and writes the pin
  with `ref_dump_dir` + `--ref {ref_prefix}`. Without the flag the pin shape and
  argv are exactly as before. A wrong script name refuses by name before running;
  a non-PASS honest run still writes no pin.
- `unit6-build/compare_u6.py` (not renamed): proof now carries `n_fails` and
  `frames` on every verdict path (input-malformed: `n_fails` 1, `frames` [0, 0]).
- `draft/u6/compare.json`: gained the declared fields only (`ref_dump_dir`
  `unit6-build/dump`, args `--ref {ref_prefix}`, refreshed `script_sha256`,
  `pinned_by`/`pinned_at`); note still says PREPARATION ONLY, no PASS.
- `draft/selftest_draft.py`: new `test_split_ref_compare` (stub split tree):
  honest FAIL records FAIL, honest PASS records and delivers, malformed
  `ref_dump_dir` shapes / bare-label args / wrong-unit script / stale SHA /
  edited split reference / split dump file as input / unpinned read in the split
  folder / unknown pin key all refuse by name; `pin_compare` split, one-folder,
  non-PASS and wrong-name forms; live Unit 3 and Unit 6 pins validate.

## Proof (logs beside this file)

- Live record, from PROJ `python3 draft/film_gate.py record u6 c01 every-frame-compare`:
  rc 1, `FILM CHECK u6 c01 every-frame-compare: FAIL (rc 1)` (record-live.log).
  Proof verdict FAIL, n_fails 3, frames [1, 702], failures 3 — houseboat Shaft/Head
  colour and Mean Head origin, each frames 702. No PASS recorded; the FAIL record
  in `draft/u6/c01/film-checks.json` is the honest state until the redraw.
- Live pin attempt, from PROJ `python3 draft/pin_compare.py u6 unit6-build/compare_u6.py unit6-build/dump-gen gen v5g U6-GEN-C1 --ref-dump-dir unit6-build/dump --by U6-FILMGATE-COMPARE-INTERFACE`:
  rc 4, honest compare exited 1, pin file unchanged (pin-compare-live.log,
  pin-before.sha).
- Film-gate tests, from PROJ `python3 work/u6-filmgate-interface/run_film_gate_tests.py`:
  ALL PASS: 260/260 film-gate checks (film-gate-tests.log). The full
  `draft/selftest_draft.py` stops earlier in `test_preset` (selftest-draft.log):
  a sibling `kit/render_preset.py` DOF change reads `scene.get('sz_camera_dof')`
  and the selftest fake scene has no `.get` — outside this job, owner is that
  change; the film-gate subset above is the part this job touches.
- Live pins dry validation (no record writes for other units), from PROJ
  `python3 work/u6-filmgate-interface/live_pins.py`: live pins OK 9 (Unit 2,
  Unit 3 unit + c01–c06 one-folder pins with bare `v6` ref argv unchanged,
  Unit 6 split pin), Unit 4 still has no compare pin and refuses as before
  (live-pins.log).
- Compare selftest, from PROJ `python3 unit6-build/compare_u6.py --selftest`:
  compare_u6 selftest PASS (compare-u6-selftest.log), including new asserts that
  a PASS proof carries n_fails 0 / frames and a FAIL proof counts its failures.

## After the redraw

Re-pin from the PASS run, from PROJ `python3 draft/pin_compare.py u6 unit6-build/compare_u6.py unit6-build/dump-gen gen v5g U6-GEN-C1 --ref-dump-dir unit6-build/dump --by <JOB> --write`,
then record draft-frames and every-frame-compare for c01 as usual.

## Limits

- Script-name acceptance is exactly `compare_gen_*.py` or `compare_u<N>.py` for
  that unit — not any pin-declared name — so the `compare_extras2.py` refusal
  stands. No census claim; the known-bad shapes are the selftest plants above
  (the catalogue wrapper needs a file-backed pin, so shapes were planted through
  the real record path instead).
