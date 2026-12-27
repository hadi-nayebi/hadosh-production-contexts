# Where Unit 3's flaws are created: Blender-imitation inventory

Job SYS-BLENDER-MODEL-INVENTORY (research, system lane). Asked by Hadi on Dec 25, 2026 at 23:12: "find the source where these flaws are being created and kill it at the creation part".
Scope: `kit/`, `unit3-build/` (including `proof/`) and `draft/`, 119 Python files, scanned mechanically by `scan.py`. Out of scope: the unit1/unit2 legacy builds, origin-grid research and frozen CI copies.
Read-only. Nothing was changed. Under the pipeline freeze, retire and replace work lands between units unless a defect blocks Unit 3 C1.

## Verdict on Ravi's diagnosis

**Confirmed, with one correction.** Tonight's blockers came from two places.

**Source 1: a hand-written Python model of Blender that stands in front of the film.**

- The code says this was deliberate. `kit/preflight_build.py` opens with "Blender-side semantics modelled, not guessed". It sets "shift-left" as policy: run every check before the scarce Blender slot is spent.
- To check before Blender, we rebuilt Blender in Python:
  - transforms and parenting: `spec_eval`;
  - F-curves: `sparse_keys.eval_fcurve`, a port of Blender's C bezier solver;
  - the camera: `camera_rig_matrix`;
  - the whole `bpy` API: `dryrun_build`, with 111 Fake classes;
  - what the builder builds: the selftest name census and the preflight vocabulary lists.
- Every Blender feature that model lacks has two possible outcomes:
  - a **false failure** that blocks the film, as happened with delta transforms, the straight dolly and the transpose;
  - a **blind spot** that hides a real fault until the real build. The identity-matrix stand-ins hid both the composition errors and the B033 fault.
- The model grows by one patch per bite. The preflight docstring describes this itself: "Each individual class got a gate after it bit". The model can never converge on Blender, because it is a second Blender.

**Source 2: a requirement found by one job never reaches the job that consumes it.**

- B033 is the live example. It was known at 20:34, was written into the merge task but not the GEN task, reached the GEN task only at 22:32, and is still blocking the C1 save at 23:12.
- Stale generated files are the same failure applied to files. `grid.blend` was not rebuilt after `grid_asset.py` changed.

**Correction to the diagnosis:** the film checks that read the Blender-evaluated dump (screen floors, text overlap, label in-frame) are *not* this class. Only their pinhole projection is hand-coded. That projection is small, and it can be proven once against Blender's `world_to_camera_view`.

**Live warning, created tonight:** `U3-GEN-BUILD` added `camera_expected` to `check_expect.composition_targets` at about 23:02. It computes `W = camera_expected @ inv(spec camera) @ spec world`, which is one more layer of hand model on top of the hand model, written to make the composition check agree. The real fix for B033 is the build-side re-parent, which the same job also added as `build_unit.L6d_camera_children`. The every-frame compare of the built scene against the v6 dump already judges the result. This addition is exactly the creation point Hadi asked us to kill. It should be retired with the composition-from-spec check, not kept.

## Inventory: places that compute or fake Blender's result

| # | Where | Imitates | Omitted / divergent | Register failures it caused | Already covered by a Blender-evaluated check? | Class |
|---|---|---|---|---|---|---|
| 1 | `kit/spec_eval.py` `object_basis` / `world_matrices` / `composition_expected`, used by `check_expect.composition_targets` (the in-session composition verify that blocks save) | depsgraph transform evaluation: loc/rot/scale, parent chain, parent inverse | delta transforms (fixed tonight); any constraint other than Track/Damped Track; drivers; non-XYZ delta rotation (now refuses) | **False failure:** 353 of 408 composition rows on the real C1 build, 86 objects (REV-U3-C1-INPUTS 22:32). It cost KIT-SPEC-EVAL-DELTA 37 min plus its review 11 min, and held the C1 save on the critical path from about 22:25 to 22:59. | **Yes.** The every-frame compare of the GEN dump against the v6 reference dump judges the same world matrices, on every frame, from Blender itself. | **RETIRE** as a save blocker. The composition expectation should come from the reference dump plus the declared intended differences, the same as the compare. For a unit with no reference, the spec model only tests the model. |
| 2 | `check_expect.composition_targets` camera layer, `camera_expected` (new 23:02) | camera-parented subtree following the built rig | a model of a model | none yet; created tonight | Yes, as #1 | **RETIRE** (do not land) |
| 3 | `kit/selftest_checks.py` `chk_camera`, using `spec_eval.camera_rig_matrix` | camera rig evaluation | models the rig as a straight dolly; the Unit 3 rig is a curved Bezier rail | **False failure** at frame 1022 inside selftest. That FAIL, with #4 and #5, is part of why selftest refused Blender. Cost KIT-SELFTEST-CHECKS-OFF-BLENDER 37 min plus review 13 min; KIT-CHECK-CAMERA-CURVED-RAIL scheduled at 15. | **Yes.** The built camera is in the GEN dump and the compare judges it against v6 to within a pixel. | **RETIRE** the keyed/rig path. The rig *fit* (`fit_cam_rig_u3`) stays as authoring, row 11. |
| 4 | `kit/check_expect.py` `placement_problems` (census `parentinv` vs layout `mpi`) | Blender's stored parent-inverse matrix | storage order: the census is column-major, the layout row-major, and the check has no transpose | **False failure** on the 4 re-parented objects (U3-SPEC-MERGE-2 selftest note). KIT-CHECK-EXPECT-MPI-TRANSPOSE scheduled at 15. Storing the layout "the other way" to satisfy the check would have put the objects 2 mm off. | Partly. The resulting world matrix is judged by the compare. | **REPLACE**: compare the census matrix with the matrix read from Blender in one convention. Or RETIRE, since the compare judges the result. |
| 5 | `kit/selftest_checks.py` name census and `preflight_build` FAILURE_MODES / main-call vocabulary / probe lists | what the builder will build and consume | a hand list that drifts every time the builder gains a layer | **False failure:** 68 hide rows and 63 animation owners read "unknown" after the arrow layer landed (KIT-CONSUMERS-ARROW-LAYER). Preflight showed 248–262 problems, mostly probe and vocabulary drift (KIT-PREFLIGHT-ARROW-GRAPH scheduled at 60; KIT-PREFLIGHT-CHUNK-ALLOW at 10). | **Yes.** The real build lists what it built, the builder's in-session verify and the `blend_census` of the saved file. | **REPLACE**: take the names from the saved build's census, not a hand list. |
| 6 | `kit/dryrun_build.py` (3,274 lines, 111 Fake* uses) plus `check_fake_bpy.py`, and Fake usage in `test_arrow_logic.py` and `selftest_builder_verify.py` | the whole bpy API and scene | matrices are the identity (`FakeMatrix`, line 150); no evaluation; API gaps patched one at a time | **Blind spot:** it could not catch the delta, B033 or grid-hub faults, so they surfaced only at the real build (22:20–22:59). It also cost its own patches: KIT-DRYRUN-SCANNER-ARROWS 35 min plus review 16, fake gaps inside KIT-WIRE-ARROW-LAYER (34 min), and preflight dry-run asserts in REV-KIT-SELFTEST-CHECKS-OFF-BLENDER. | **Yes**, a real short build. The C1 build takes about 4 minutes (REV-U3-C1-INPUTS note in the unit-upgrade skill). | **RETIRE** as proof of correctness. At most KEEP the spec-key coverage it gives, about 5 s, as information. The useful part, "which spec keys does the builder read", can be read from a real build's trace. |
| 7 | `kit/preflight_build.py` (2,737 lines) | every build layer, by reusing #6 and #8 | everything #6 omits | See #5 and #6. Historical: Unit 2 admission was "one layer at a time" (its own docstring), and Blender was blocked 16:31–18:33 (122 min) behind the gate stack. Preflight was one part of that stack; it is not separately measured. | Yes, by a real build | **RETIRE** as a gate (already information-only since 22:45). Replace with "run the real build early" (AGENTS.md, 22:58). |
| 8 | `kit/sparse_keys.py` `eval_fcurve`, a port of Blender's `berekeny` / `findzero` / `correct_bezpart` | F-curve bezier evaluation | float32 storage edges and handle recalculation modes, partly modelled (KIT-EVAL-FCURVE-EXACT scheduled) | Not proven to have caused a register failure tonight. Indirect: the round-1 fade handle of 0.02 against the measured 0.333 (U3-SPEC-FILL round 1 to round 2, 17 min) was a fit against a model curve; the cause is not proven. | Yes, for the result. The dump holds the evaluated channels. | **KEEP** for authoring (fitting keys needs an evaluator, and Blender cannot be called mid-fit cheaply), **but** fitted keys are proven against a Blender-evaluated dump, never against `eval_fcurve` itself. |
| 9 | `kit/fades.py` `fade_value` / `eval_problems` | the expected `sz_fade` value per frame | depends on the spec curve; compares against values Blender evaluated | none found | It *is* half Blender-evaluated: its values come from Blender | **KEEP**, with the same rule as #8 |
| 10 | Generated `.blend` libraries: `kit/assets/grid.blend` from `grid_asset.py`; `unit3-build/assets/u3_props.blend` from `extract_u3_props.py` plus `add_arrow_materials.py`; `desk_words.blend`; `dictionary.blend` | n/a (a derived artifact) | **no rebuild dependency.** Nothing regenerates or refuses a library older than its generator | **Missed fault:** `grid.blend` from 04:47 was older than `grid_asset.py` from 05:03. It lacked the Z spindle, the node groups and 3 of 4 materials. Latent about 17 h; found inside KIT-WIRE-ARROW-LAYER at 22:07 and rebuilt. | No | **REPLACE**: the build regenerates each library from its script, or records the generator hash in the library and refuses on a mismatch. Removing the stale state counts; detecting it is not enough (change 3). |
| 11 | `unit3-build/fit_cam_rig_u3.py`, `check_cam_rig_u3.py`, `spec_eval.camera_rig_matrix` as authoring | the camera rig as a spec | n/a: it fits the rig to the v6 dump (worst 0.0327 px) | none | Yes, by the compare | **KEEP** (authoring source; the proof is the built camera against v6) |
| 12 | Film checks: `check_screen_floors`, `check_text_overlap`, `check_label_inframe`, `screen_floors_geom` | pinhole projection only (`spec_eval.project`); geometry and visibility come from the dump | lens shift is refused; no sensor-fit modes | none | They are the Blender-evaluated checks | **KEEP**; prove the projection once against `bpy_extras.object_utils.world_to_camera_view` on one dump |

The full scan is in `scan.json`: 119 files, 74 matching any pattern. The rows above are every file that *computes the expected result* or *fakes Blender*. The other matches are Blender-side builders (`build_unit`, `rigs`, `arrow_layer`, `grid_asset`, `retime_scene`), dump readers (`dump_u3_*`, `compare_*`) or test fixtures of the rows above.

## Requirements found but never written into the consuming job

| Requirement | Found | In the consumer's task | Gap / cost |
|---|---|---|---|
| Re-parent B033 photo and Flash (with children) to the built camera in GEN | 20:34: in the **U3-SPEC-MERGE** task ("re-parent to built camera in GEN"); also the props-library flag | **U3-GEN-BUILD** only at 22:32:59 (REV-U3-C1-INPUTS) | about 2 h unwritten. Its 55 composition rows have blocked the C1 save from 22:59, after the delta fix, until now (23:12+). Still open. |
| Hadi 21:19: Blender never waits on code tests (no `ci.require_fresh`, no audit or gate before the draft) | 21:19 | The U3-GEN-BUILD opening line still said "film CI must be green first ... Gate: AUDIT + GATE before draft" until Ravi's note at 23:00 | about 1.7 h stale in the consumer. Flagged by the handoff reviewers. No measured delay, because the job hadn't started. |
| Rebuild `grid.blend` when `grid_asset.py` changes | 05:03 (generator edited) | never; no job owned it | about 17 h latent; found at 22:07 |
| `spec_fill_reconcile.py` must follow the 21:53 merge (rig.moves / rig.keys) | 21:53 (merge changed the spec shape) | never. The skill listed it as passing until REV-SKILL-CHECKS-IN-SKILLS-2 at 23:10 | about 1.3 h; an owner job is being registered by SKILL-COMMANDS-RUNNER |
| K6 arrow-logic expectation must follow the spec fill (TODO_DUMP refusal reason changed) | about 21:31 (spec fill) | not written; an owner is named only in a review flag | open; information-only FAIL 1/807 |
| `<out>.preflight.log` stated in the skill but never wired | 22:31 (selftest job) | the reviewer reworded the skill at 22:45 | caught in review |
| Counter-example: 28 fake-user arrow materials must be loaded with `libraries.load(link=True)` | 21:18 | written into U3-GEN-BUILD at 21:18, the same minute | 0. It shows the rule works when followed. |

## Counts by root class

| Root class | Items | Classification |
|---|---|---|
| A. Hand model of Blender evaluation used as an expectation or gate (#1, #2, #3, #4) | 4 | 3 RETIRE, 1 REPLACE |
| B. Fake-Blender stand-ins used as proof (#6, #7) | 2 (about 6,000 lines plus fixtures) | 2 RETIRE as proof |
| C. Hand-maintained duplicate of the builder's own knowledge (#5) | 1 (2 places) | 1 REPLACE |
| D. Generated artifact without a rebuild dependency (#10) | 1 incident, 4 libraries exposed | 1 REPLACE |
| E. Requirement not written into the consumer's task | 6 incidents (plus 1 counter-example) | process: a requirement goes into the consumer's task the same minute it is found |
| F. Authoring evaluators, proven against Blender (#8, #9, #11) | 3 | KEEP |
| G. Film checks on the Blender-evaluated dump (#12) | 1 group (4 files) | KEEP |

Totals: **12 inventory rows: 5 RETIRE, 3 REPLACE, 4 KEEP.** Plus 6 unwritten-requirement incidents.

## Top 5 by cost (measured where the register allows; worker-minutes include queue time)

1. **#1 `spec_eval` composition (delta)**: 353 false failures. KIT-SPEC-EVAL-DELTA plus review cost about 49 worker-min and about 34 min of critical-path hold on the C1 save. It needed one real build to discover.
2. **Unwritten B033 re-parent (class E)**: about 2 h unwritten in the consumer, and the C1 save blocked from 22:59 to now. It is the current blocker.
3. **#6/#7 dry-run plus preflight stand-ins**: about 85 worker-min of their own patches tonight (scanner 35 + review 16 + wiring fake gaps, part of 34). They hid every position-class fault until the real build. Two jobs are scheduled to patch them further (60 + 10 min).
4. **#3/#4/#5 selftest model faults (straight dolly, transpose, name census)**: drove the selftest-off-Blender job and its review (about 50 worker-min), plus three scheduled fix jobs (15 + 15 + consumers).
5. **#10 stale `grid.blend`**: latent about 17 h; found by chance inside the wiring job. Had it not been found, C1 would have drawn the wrong grid (no Z spindle).

Caveats:
- Worker-minutes are lower bounds from the register and include lock-queue time.
- `U3-SPEC-MERGE-2` shows 316.9 min, which is a known register clock fault (UTC stamps labelled −05:00), so it is not used.
- The keyword pass behind the costs is in `register_hits.json` and is broader than the attributed rows above.

## How to kill it at creation (proposal for Ravi; lands between units under the freeze unless it blocks C1)

1. **Blender, or a Blender-evaluated dump, is the only model of Blender.**
   - No new Python code may compute an expected transform, camera or visibility. It reads the reference dump, or the GEN dump plus the declared intended differences.
   - Retire #1, #2, #3 and #6/#7 as proof. Keep authoring evaluators (#8, #9, #11) only where their output is proven against a dump.
2. **The first real build is the dry run.** Run a real, short, crude chunk build early in every unit, as already written in AGENTS.md at 22:58. That replaces the stand-in layer instead of adding to it.
3. **Names come from the build, not a list.** The census of the saved build feeds selftest and inventory (#5).
4. **Generated libraries carry their generator's hash.** The build regenerates the library, or refuses on a mismatch (#10).
5. **Same-minute requirement rule.** A job that discovers a requirement for another job writes it into that job's task via jobsdb before it reports. The reviewer's done-check is "the requirement is in the consumer's task", not "noted in my review".

**For C1 tonight**, only one item touches the critical path: the composition save blocker (#1/#2).
- The honest root fix is already in progress: the build-side B033 re-parent (`L6d_camera_children`).
- The `camera_expected` addition to the check should be judged as a model-on-model cover. If it is not needed once the re-parent lands, it should not stay.
