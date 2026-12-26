# Unit 1 vs Unit 2 vs Unit 3 — focus to first watchable (SYS-U1-VS-U3-TIMELINE)

Measured 21:12 EST Dec 25, 2026 from `hidden_files/ops/jobs.json` (start/finish stamps, verdicts, notes),
`dailies.json`, `jobs.json.focus.starts`, `throughput.py` baseline, `kit/ci.py`. Read only; nothing changed.
Worker-minutes = finish − start per job (jobs with no finish stamp count 0, so these are lower bounds;
three records with finish ≤ start or a finish after now are excluded).

## Side by side

| | Unit 1 GEN | Unit 2 GEN | Unit 3 GEN |
|---|---|---|---|
| Focus start | 00:06 | 02:04 | 16:31 |
| Old scene read (dump) | inside build, ~00:15 | 04:57 (INV-U2-DUMP) | 18:48–19:18 (admitted 18:33) |
| GEN scene built | 01:06 (60 min) | 10:34 (510 min) | **not yet** (281 min so far) |
| Render / draft start | 01:45 (**99 min**) | 13:27 (**683 min**) | **none** |
| First thing Hadi could watch | 02:06 preview (120 min) | 16:22 preview (858 min) | **nothing** |
| Jobs started in window | 46 | 284 | 164 |
| …of which gates/CI/register/dashboard | 3 (7%) | 116 (41%) | **96 (59%)** |
| Worker-min, all / gates+process | 271 / 24 (9%) | 1,499 / 536 (36%) | 1,334 / **635 (48%)** |
| Build verdicts shortcut : right (as recorded) | 0 : 33 | 64 : 74 | 33 : 33 |
| Gates to pass before render | round trip, gate (1,356 f), compare, letter proof | + CI (born 02:16), dry-run scanner (07:11), preflight (10:36) | + **31 film-tier CI checks** (58 total), `ci.require_fresh()` inside `build_unit.py`, draft film gate, register entry gate, cpu.lock queue |
| Builder already covered the unit's content? | built from scratch in ~50 min (sets, anim, dictionary, camera) | needed new layers 06:04–10:34 (fades, statics, labels, camera keys) | **no**: `build_unit.py` read no arrows/leaders/grid/boats_map spec |
| Blender busy in window | most of it | — | **≈50 of 281 min (~18%)**: dump 14+31 min, assets ~6 min |

## Did each Unit 3 step exist in Unit 1, and did it catch anything Hadi would see?

| Unit 3 step (jobs, worker-min) | In Unit 1? | Caught a viewer-visible defect? |
|---|---|---|
| Dump, assets, boats map, cam rig | yes (in build) | inputs; cam rig makes tray drift 0.0 px (screenshot #25) |
| Hub height (4, 42) | no | **yes** — round-1 fill would float history axis 0.034 above grid for 174 frames |
| Spec fill (3, 87, redo running) | yes (extract_spec) | **yes** — fade error up to 0.091 opacity f126–146; galleon leader anchored wrong |
| Arrow/grid/leader builder (4, 69) | no (Unit 1 has none) | **yes** — galleon leader missing, arrows had no colour route |
| Screen floors (1, 92) | no | v6: galleon leader 1.19 px, carrack thread 1.24 px under 1.5 px floor (**not yet reviewed**) |
| Screenshot trace (6, 30), label-in-frame (4, 53) | no | mapping/check only; nothing rendered yet |
| Whole-repo CI green + CI reruns (9, 159) | no | **no** — 18:17 run 48/51, "none film-facing"; film run 19:36–20:11: 1 pass, 1 fail, 26 never ran, 0 film defects |
| Film-only gate / CI snapshot / draft gate (10, 101) | no | no — cure for the CI block above |
| Kit staging scanner ×5 + merge staging ×3 (15, 74) | no | no — staging code then retired non-importable |
| Text-overlap check, rejected twice (4, 44) | no | no — nothing wired; redesigned |
| CPU-lock priority/starvation/migrate + render-detect, 3 build rounds (9, 54) | no | no — repairs queue created by shared lock + CI |
| Claim-proof quality/claim gate (7, 40) | no | no — dropped 19:09 as checks-on-checks |
| Register claim-proof at entry (2, 41) | no | no (register hygiene) |
| Dashboard debt union/duplicate (9, 39) | no | no — superseded; false debt still shown |
| First-round-causes research, ops cause notes, draft policy (14, 59) | no | no |

## Ranked cut list — Unit 3 paid for these, they never changed a frame

| # | Step | Worker-min | Wall cost to film |
|---|---|---|---|
| 1 | Whole-repo CI green chain + reruns before Blender | 159 | **Blender blocked 122 min** (16:31→18:33) on non-film failures |
| 2 | Film-only gate / snapshot / draft-gate rebuild | 101 | needed only because of #1 |
| 3 | Kit staging scanner (5 rounds) + merge staging (3) | 74 | 0 — code retired after |
| 4 | CPU-lock priority + render-detect (9 jobs) | 54 | queue still on: spec fill ~35 queue / 45 work min |
| 5 | Text-overlap check (2 rejected rounds) | 44 | 0 |
| 6 | Register claim-proof at entry | 41 | 0 |
| 7 | Claim-proof quality / claim gate | 40 | 0 |
| 8 | Dashboard debt chain | 39 | 0 |
| 9 | Process research / cause notes / draft policy | 59 | 0 |
| | **Total** | **≈611** | plus 122 wall-min of idle Blender |

## The three biggest root causes

1. **Unit 3's content is new to the builder, and the gap was found forward, one link at a time.**
   The builder "matured" only for what Units 1–2 contain. Unit 3 is 3D arrows on a grid from a hub, leaders
   and a boats map — exactly Hadi's screenshot faults — and `build_unit.py` read none of it. That needed nine
   new links (arrow layer 54 KB/144 tests, hub rule, props library, boats map, spec fill/merge, scanner, wiring),
   discovered at 19:30, 19:35, 19:52, 20:28 and 20:34 instead of one backward walk at 16:31. And the build was
   all-or-nothing, so chunk C1 (frames 1–842; boats only from 1376) waited on the whole unit
   (KIT-CHUNK-SCOPED-BUILD launched 21:07). Unit 2 showed the same thing: builder layers 06:04–10:34.
2. **The gate stack grew between units and now sits in front of the film.** Unit 1 passed ~4 checks. Unit 3 must
   pass 31 film-tier CI checks (58 total; CI did not exist until 02:16), and `build_unit.py` itself refuses to run
   on stale CI, so every kit edit re-stales the gate. The kit grew to 68 modules / ~31,000 lines, 54 touched on
   Dec 25. Cost: 122 min of Blender blocked before the dump, and a 34-min film CI run where 26 of 28 checks never
   ran and none found a film defect. Gates/process went from 7% of jobs (Unit 1) to 59% (Unit 3).
3. **Rework plus one shared CPU.** Shortcut-to-right builds went from 0:33 (Unit 1) to 33:33 (Unit 3). Every heavy
   step queues on one lock on 1.5 CPUs: spec fill ~35 queue vs 45 work min; screen floors ~37 vs 41; assets
   smoke 361.5 s wait for ~4 s work; CI arrow-logic 1,410 s wait. Three VM replacements (16:40, 18:46, 20:46)
   killed CI run 2, dump run 1 and the spec-fill check chain. Blender was busy about 18% of the window.

Not covered: Unit 1 also had prep before its focus (GATE-U1 Dec 24 22:33, INV-U1 23:48), so its 99 min is
not all its work; Unit 2's window overlaps Unit 1's render and lock (to 05:16); Unit 1 verdicts were recorded
in short form and may be lighter reviews than Unit 3's; worker-min misses jobs without finish stamps.
