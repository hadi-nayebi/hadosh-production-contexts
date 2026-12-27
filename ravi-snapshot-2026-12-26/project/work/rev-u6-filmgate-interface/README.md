# REV-U6-FILMGATE-COMPARE-INTERFACE — review of U6-FILMGATE-COMPARE-INTERFACE

Verdict: **shortcut** (one must-fix below; redo scope is exactly that item).
Measured: ~6 min review wall time (start epoch 1798345308 to 1798345669,
including the 91 s film-gate test run under cpulock). Code-only, no
blender.lock, no live record touched: `draft/u6/compare.json` SHA-256
fc59bf80… and `draft/u6/c01/film-checks.json` 026292b9… identical before
and after this review; all plants ran in a /tmp stub tree.

## MUST-FIX (c: feeds a false PASS into delivery)

**Duplicate/literal pin args override the split-ref requirement.**
`draft/film_gate.py` read_pin requires a split pin's args to contain
exactly one `--ref {ref_prefix}` and no bare `{ref}`, but it does not
refuse a second `--ref` with a literal value, nor any literal non-flag
arg. The real consumer `unit6-build/compare_u6.py` parses with argparse
(last `--ref` wins), so a pin shaped

    args = ['{dump_dir}', '--gen', '{gen}', '--ref', '{ref_prefix}',
            '--ref', 'unit6-build/dump-gen/gen', '--out', '{out}']

judges GEN against GEN. Own plant (stub tree, argparse stub compare
with compare_u6's parsing semantics, honest split FAILs): duplicate
`--ref` literal GEN prefix recorded **PASS rc 0**, no refusal; the trace
judge does not require reference files to be read, so nothing downstream
catches it. Census: 9/9 live pins carry the canonical args
(`{dump_dir} --gen {gen} --ref {ref}|{ref_prefix} --out {out}`), and
pin_compare only ever writes that shape — so the fix costs nothing:
refuse by name any args template that is not exactly that canonical
shape for its split/one-folder kind (or equivalently: each of
--gen/--ref/--out exactly once, values only the matching placeholder,
only positional {dump_dir}). Add the duplicate-literal plant (and a
duplicate --gen/--out literal) to `test_split_ref_compare`. The same
hole exists for one-folder pins (`--ref gen` after `--ref {ref}`); fix
both in the one validation. Birthplace: the new split-args check in
read_pin validates presence of the right token, not the whole template;
the builder-facing line belongs in section_zero_unit_upgrade
"Every-frame compare"/film-checks area (not written here: this review
was scoped to this README only — parent/redo job to land it).

## Verified right (independent reruns, not builder logs)

- Film-gate tests: from PROJ
  `render-slot/cpulock --job REV-U6-FILMGATE-COMPARE-INTERFACE -- nice -n 15 python3 work/u6-filmgate-interface/run_film_gate_tests.py`
  rc 0, **260/260**, including all split-ref/pin_compare/live-pin plants.
- Compare selftest: from PROJ `python3 unit6-build/compare_u6.py --selftest`
  rc 0 PASS. Proof `n_fails`/`frames` on all paths read in code:
  input-malformed FAIL n_fails 1 frames [0,0]; retime-outside FAIL 1
  [g0,g1]; judged PASS/FAIL n_fails=len(fails) frames [g0,g1].
- Live pins dry: `python3 work/u6-filmgate-interface/live_pins.py` rc 0 —
  9 OK (U2, U3 unit + c01–c06 one-folder bare `v6` unchanged, U6 split
  `unit6-build/dump` argv-ref `…/unit6-build/dump/v5g`), U4 no pin,
  refusal "no compare pin …/draft/u4/compare.json" unchanged.
  Census: 6 live compare scripts; accepted set = compare_gen_*.py +
  own compare_u<N>.py; the one outside name (unit3-build/compare_extras2.py)
  refuses. Own spelling plants refused: compare_u06.py, compare_U6.py,
  unit06-build/compare_u6.py, compare_extras2.py; compare_u6.py and
  compare_gen_u6.py accepted for u6.
- Own stub plants, all refused/failed by name, no PASS written: stale
  script SHA ("edited after it was pinned"), edited split reference
  ("reference dump files differ … ref.mw.f32"), bare `{ref}` on a split
  pin ("must pass exactly one --ref {ref_prefix}"), wrong-unit
  compare_u8.py for u9 ("not a regular unit9-build/… or compare_u9.py").
  Honest split run recorded FAIL. `proof_problem` PASS + non-empty
  failures refuses ("proof verdict 'PASS' (n_fails 0)").
- Interface read end to end: optional ref_dump_dir (absent = dump_dir,
  pre-U6 pins byte-shape unchanged), compare_u<N>.py SHA-pinned in
  record/required_problem, compare_inputs/trace_problem/
  inputs_shape_problem/required_problem/post-run dump check all judge
  reference files in the declared ref_dump_dir; pin_compare
  --ref-dump-dir writes ref_dump_dir + `--ref {ref_prefix}`, no-flag
  argv/pin shape unchanged in code, non-PASS honest run writes no pin
  (selftest plant + live pin-before.sha == current pin SHA fc59bf80…).
- Recorded live state honest: draft/u6/c01/film-checks.json
  every-frame-compare verdict FAIL rc 1, exactly 3 failures (houseboat
  Shaft/Head colour, Mean Head origin, frames 702), proof FAIL
  n_fails 3 frames [1,702]; no PASS anywhere. draft/u6/compare.json
  declares ref_dump_dir/--ref {ref_prefix}/script+SHA, note still
  PREPARATION ONLY. Limit: no pre-change pin copy exists to diff
  "declared fields only" byte-wise; judged from shape + note + the
  unchanged pin-before.sha.
- test_preset DOF caveat confirmed outside this change:
  kit/render_preset.py:30/45 `scene.get('sz_camera_dof', …)` (sibling
  Unit 4 DOF change, file mtime before this job) vs selftest_draft
  fake_scene SimpleNamespace with no `.get`; full selftest_draft.py
  stops in test_preset before any film-gate test. Owner is that
  sibling change (fix fake_scene or preset); this job's film-gate
  subset is 260/260 via the runner. Not a must-fix here, but the full
  draft-selftest stays red until the sibling owner lands it.

## ARCHIVE

- pin_compare writes a pin from a PASS/n_fails-0 proof that carries a
  non-empty `failures` list (it checks verdict/n_fails/job only);
  film_gate record then refuses it by name, so no false PASS reaches
  delivery. Disposition: lesson — mirror proof_problem's failures
  check in pin_compare when the must-fix redo touches this interface.
- ref_dump_dir equal to dump_dir with `--ref {ref_prefix}` is accepted
  and judges the same files; pin_compare --ref-dump-dir with the same
  folder writes that non-canonical-but-valid shape. Dropped: no wrong
  data, operator-declared.
- proof `failures` falsy non-list (0/"") with n_fails 0 passes
  proof_problem. Dropped: verdict/n_fails/frames still judged; no
  consumer reads the shape beyond truthiness.

spelling_shape_evidence: claim "compare script names compare_gen_*.py |
compare_u<N>.py per unit; split pin args --ref {ref_prefix}"; census
6 live compare scripts (1 outside set, refused) + 9 live pins (9/9
canonical args, 0 duplicate/literal); unseen plant duplicate
`--ref <literal GEN prefix>` outcome accepted_finding (recorded PASS)
— the must-fix above.
