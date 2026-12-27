# KIT-SELFTEST-INFO-STANDIN

## Decision: keep all 13 cases, fix the fake at its source (no retirement)

The stand-in does not duplicate a Blender-evaluated check. Every bpy layer and
`verify`/`AL.verify_layer` are stubbed; the fake bpy only carries the factory
reset call and the scene dict. What the cases judge is plain-code sequencing in
`build_unit.main()`: a FAIL or crash from `kit/selftest_checks` is recorded as
information (`<out>.selftest.json`, `scene['build']['selftest']`,
`blocks_build: false`) and the build proceeds through every layer. No
Blender-evaluated check (verify in-session, compare, film_gate) judges that
sequencing, so retiring cases would lose the only proof of Hadi's 21:19
Dec 25 rule "Blender never waits on code tests". AGENTS 23:12 (hand-written
Python imitations of Blender are retired, not patched) does not apply: nothing
here imitates Blender scene behaviour.

### All 13 cases classified keep/retire

| # | case | class | why |
|---|---|---|---|
| 1a | selftest FAIL: build proceeds through factory reset and all layers | keep | core sequencing claim |
| 1b | side file records FAIL, both failing checks, blocks_build False | keep | information travels with build |
| 1c | scene['build'].selftest records same FAIL | keep | second record site |
| 1d | log says information only | keep | operator-visible record |
| 2a | selftest raises: build proceeds | keep | crash is information too |
| 2b | side file records CRASH with error | keep | crash record |
| 3 | selftest PASS: build proceeds, PASS recorded | keep | harness sound, no false refusal |
| 4a | REAL Unit 3 C1: build proceeds | keep | real chunk_scope/refuse_placeholder/ci/selftest_checks wiring |
| 4b | REAL C1 side file carries real verdict + every failing check | keep | real verdict travels, not stubbed |
| 5 | build_unit never imports preflight_build/dryrun_build | keep | red preflight cannot stop launch |
| 6 | KNOWN-BAD old verdict assert refuses before factory reset | keep | harness catches original behaviour |
| 7a | no assert on selftest verdict in build_unit.py | keep | refusal path removed structurally |
| 7b | no skip flag for selftest/check | keep | no spelling-list bypass |
| 8 | layers derived from main() (new) | keep | guards the drift that broke 1a/1c/2a/3/4a/4b |

## Cause, measured (before.log)

`SELFTEST-INFO PROOF FAIL 7/13` (7 pass, 6 fail), rc 1. Every failure is the
same root: layers run stop at `L6b_rigs`, then `KeyError: 'objects'` (stub
spec) / `AttributeError: 'types.SimpleNamespace' object has no attribute
'objects'` (real C1). `L6d_camera_children` was wired into `main()`
(U3-GEN-BUILD, U3-BEAD-ON-ARROW) after this test's hand-listed `LAYERS`
tuple was written, so the real L6d ran against the fake bpy / stub spec.
The claim_proof known-bad is extending the fake bpy scene key by key; that
would re-drift on the next layer.

## Change (kit/test_selftest_info.py only; pre/ copy beside this file)

- `layer_names(kitdir)` derives the layer set from `build_unit.py` itself:
  L* functions `main()` calls, in call order (AST). A layer wired into
  `main()` is stubbed and asserted automatically.
- It refuses by name when main()'s calls are not exactly the module's L*
  definitions minus helpers (L* functions another layer calls, today
  `L2c_link_arrow_materials` inside `L2c_arrows`), naming missing / extra /
  duplicated, so deleting a layer call from `main()` cannot shrink the
  expected set silently. No `main()` also refuses by name.
- `run_main` stubs the derived layers of the kit it is given (live or mutant
  copy); stub returns `{}` (`'cam'` for L6_camera), since consumers are
  stubbed too.
- Case 8 asserts the derived set. Total now 14 cases.
- No change to `kit/build_unit.py` selftest behaviour, no Blender, no pins /
  manifests / draft / delivery touched.

## Proof

- Known-bad first: `before.log` (above), run under cpulock (waited 330.5 s in
  the queue; work itself ~79 s).
- After: `after.log` rc 0, `SELFTEST-INFO PROOF PASS 14/14`, derived layers
  L0_render, L1_sets, L2_assets, L3_desk_words, L2c_arrows, L4_anim,
  L4b_hide, L5_look, L5b_fades, L6_camera, L6b_rigs, L6d_camera_children,
  L6c_grid, L7_sound. Re-run right before code-done: `rerun.log` rc 0,
  PASS/FAIL/derived/real lines diffed identical in the same cpulock batch
  (`run_after.sh`; batch cpulock waited 333.3 s, work ~169 s).
- Hostile probes (`probe.py`, temp kit copies only, `probe.log` rc 0,
  `PROBE PASS 5/5`): live derivation includes L6d, no duplicates; mutant
  main without the L7_sound call refused by name; mutant new layer L9_probe
  (raises if run real) derived + auto-stubbed and a selftest FAIL still
  proceeds; mutant helper called from main refused by name; build_unit.py
  with no main() refused by name.
- Runner judge: `judge.log` (skills-audit `run_skill_commands.py judge`)
  rc 1 with 8 PROBLEM lines, none naming test_selftest_info (grep found no
  selftest problem line; the 8 are other skills' not-run commands). The
  skill line naming this command still says "(currently fails; owner
  KIT-SELFTEST-INFO-STANDIN)" and the stored film-check run still records
  rc 1, so judge treats it as owned, not a problem. Named limit below.

## Named limits (rule 12)

1. Skill line + owners entry go stale once this passes and CI re-runs:
   `section_zero_unit_upgrade/SKILL.md` selftest-info row says currently
   fails / owner this job, and `skills-audit/commands-owners.json` maps the
   command to this job. Consumer census: that one skill line (grep
   test_selftest_info in custom-skills, 2026-12-26). Must-fix test: (a) Hadi
   sees nothing wrong in the film; (b) no rule broken while the job is open
   (owner named, judge clean for this command); (c) no wrong data feeds a
   later step until the job closes and a film CI run records rc 0, at which
   point the line is wrong prose. Disposition: dropped from this job's
   boundary (test stand-in cases only); the closing/CI step must update the
   line and owners entry together, because editing the line now, while the
   stored film run still says rc 1, would make judge flag a failing command
   with no owner named. Flagged for Ravi at close.
2. Case 4's real selftest verdict is whatever live checks say (before.log:
   FAIL 20/26, owner-resolution + placeholder known-bads on the scoped C1
   spec). This test asserts the verdict travels and the build proceeds, not
   that the checks pass; those failures belong to their own check jobs.
   Must-fix (a)/(b)/(c) absent for this job: it neither hides nor re-judges
   them (side file carries every failing check, asserted in 4b).
3. `layer_names` judges call presence/order in main(), not conditional
   execution: a layer call moved under a false condition would still be
   derived and stubbed, and `proceeded` would fail because the stub never
   ran — so the failure direction is loud, not silent. No live input does
   this today (all layer calls in main() are unconditional statements,
   build_unit.py main()).
