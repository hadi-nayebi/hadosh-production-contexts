# U6-FILM-GATE-TABLE — chunk table + compare pin preparation (record pending)

## Done

- `draft/u6/chunks.json`: GEN basis, frames 2323, c01 1-702, c02 703-1319,
  c03 1320-1835, c04 1836-2323, beats from
  `work/u6-gen-inputs/chunks.json` (see build.log first line). Draft basis =
  GEN basis; the v5g retime lives inside `unit6-build/compare_u6.py`, so no
  film_gate retime record applies.
- `draft/u6/compare.json`: exact `draft/u3/compare.json` pin shape
  (film_gate PIN_KEYS, validate.log). Script `unit6-build/compare_u6.py`
  with its SHA-256, dump_dir `unit6-build/dump-gen`, gen_label `gen`,
  ref_label `v5g`, reference files/source SHA from `unit6-build/dump/v5g.*`,
  proof_job `U6-GEN-C1`. inputs_sha256 = the traced inputs 5 files the
  compare actually read (build.log), classified the way
  `draft/pin_compare.py` classifies, widened only to exclude the reference
  dump files in their own folder. args omits `--ref` because compare_u6.py
  defaults to `unit6-build/dump/v5g`, while film_gate would substitute the
  bare label `v5g`.
- Validation, from PROJ `python3 work/u6-film-gate-table/validate.py`:
  validate_chunks problems [], unit_frames 2323, draft_frames_argv built
  for c01, inputs shape/problem None, GEN seal None, reference source and
  files match the pin (validate.log). Known-bads, from PROJ
  `python3 work/u6-film-gate-table/probe.py`: gap, overlap, short frames,
  bad beat, missing chunk and unknown key all refused (probe.log).

## Not done: no PASS recorded, record pending redraw + interface fix

Compare on the current GEN dump (build.log): verdict FAIL, failures 3 —
kit-geometry-colour Shaft/Head houseboat and kit-geometry-origin Head mean,
each over the whole c01 range. That is the pre-redraw state (houseboat
alpha + Mean geometry); this job records no PASS and no film-checks.json
exists for c01.

film_gate cannot record even this FAIL today. From PROJ
`python3 draft/film_gate.py record u6 c01 every-frame-compare` refuses
(record-attempt.log): read_pin requires a `compare_gen_*.py` script name.
Behind that, three more interface gaps, each read in the consumer code:

- film_gate/pin_compare expect GEN and reference dumps in one dump_dir;
  here GEN is `unit6-build/dump-gen/gen.*` and reference is
  `unit6-build/dump/v5g.*`. From PROJ
  `python3 draft/pin_compare.py u6 unit6-build/compare_u6.py unit6-build/dump-gen gen v5g U6-GEN-C1 --by U6-FILM-GATE-TABLE`
  refuses on the missing reference header (pin-compare-attempt.log), and
  pin_compare also refuses any non-PASS honest run by design.
- compare_u6.py proof carries `frame_range`/`failures`, not the
  `frames`/`n_fails` film_gate proof_problem requires (validate.log shows
  the current proof judged FAIL with n_fails None).
- film_gate trace_problem expects reference dump files inside dump_dir;
  compare_u6 reads them from `unit6-build/dump/`, so they would read as
  unpinned inputs.

Owner needed (one job, proposed id U6-FILMGATE-COMPARE-INTERFACE, for Ravi
to register): make film_gate/pin_compare and compare_u6 agree — script
name, separate reference folder, proof fields — without copying the
compare or the reference dump. Until then this pin is preparation only;
its note says so.

## Exact record steps after redraw

After the C1 redraw + re-dump and the interface fix, from PROJ
`python3 draft/pin_compare.py u6 unit6-build/compare_u6.py unit6-build/dump-gen gen v5g U6-GEN-C1 --by U6-FILM-GATE-TABLE --write`
(if the interface fix renames the script or changes pin fields, that job
updates this command), then from PROJ
`python3 draft/film_gate.py record u6 c01 draft-frames` and from PROJ
`python3 draft/film_gate.py record u6 c01 every-frame-compare`.
Screen-floors records as an extra check with the command its owner job
supplies. Later chunks drawn from their own GEN blends need chunk pins
(`draft/u6/c02/compare.json` pattern) or a GEN dump covering their range;
the unit pin's dump-gen covers c01 only today (gen header in build.log).

## Limits

- The pin's inputs were traced on a FAIL run, not a pin_compare PASS run;
  re-pin after redraw replaces it. No census claim beyond the traced read
  list in build.log. The screen-floors census state was not re-run here.
