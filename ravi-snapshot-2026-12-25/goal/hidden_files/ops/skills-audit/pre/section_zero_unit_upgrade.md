# Section Zero Unit Upgrade

The full process for taking one unit of Section Zero / "Direction" to a locked version (Unit 1 pattern, Dec 22, 2026; scene-from-code since Dec 25). Use it for every unit. Read [Blender Film Atomic Changes](../blender_film_atomic_changes/SKILL.md) beside it for timing and partial renders.

**Builders: read "Checks by job type" below before you write code.** It lists, for your job, the checks your output must pass, what each means on screen, the command you run yourself before code-done, and the known-bads it must catch. Reviewers judge you against exactly these lines; nothing in it should surprise you at review.

## Before starting a unit

- Read `~/memory/topics/section-zero.md`, the repo's `section-zero/blender/AGENTS.md` and `production.json`. Current cut, locks and branch names live there, not here.
- Work on copies. Never edit Drive originals, another builder's branch, or a source blend you dump (never save it).

## Rules that apply to EVERY unit (Hadi's)

Film-wide standards (labels, arrows, grids, world-space placement, motion, pauses, music, exits) live in `../section_zero_standards/SKILL.md`. Read it before every unit; Hadi never repeats them.

1. **Narration is locked word for word.** Pause changes move whole voice takes; only silence goes between takes.
2. **Music: one continuous run per unit.** No cuts, loops, repeated beats, stretches or crossfades inside a unit; only volume changes. Seamless joins between units. Sound effects are separate sounds, never inside the music. Prove continuity sample-exact against the source, not by cross-correlation.
3. **Motion grammar.** Physical origins that make sense (words out of the book; not every number out of the CRT). True ballistic arcs (~16 frames, apex above start and landing), grow from a ~3% dot to 100% at the apex, keep the bounces. Check arcs in camera space.
4. **Pauses use researched values by type** (sentence 0.7–0.95 s, idea/section 1.1–1.5 s, rhetorical question ~1.6 s), never above the upper bound. Sources: `unit1-ravi-v4/pause-research.md`.
5. **The LANGUAGE MODELS sign never leaves** later workshop shots. Workshop from linked `kit/workshop_set.blend`; a unit that shows the dictionary links `kit/assets/dictionary.blend` itself.
6. **Phone first.** Text reads on a phone. No sound effects except the camera shutter at photo moments.
7. **Small, quality-raising changes only.** Style calls are Hadi's; list them. His verdict locks a unit, only after he has watched it.
8. **Decide objectively at the right level**: video-agnostic choices identical film-wide; environment look identical within the environment; exits per asset per unit, same asset type never exits differently nearby.
9. **One production method, shared kit.** Every video-agnostic part is made the same professional way in every unit, through `~/workspace/projects/section-zero-blender/kit/` (build_unit, arrow_layer, motion, fades, audio, encode, render preset...). Shared assets are linked library .blend files, never appended copies. Never write a second copy of kit logic.
10. **Scene from code.** A unit is generated from its declarative spec (`<unit>-build/spec/*.json`) by `kit/build_unit.py` in one headless run. A fix = spec edit (under 5 min) → regenerate → every-frame compare against the footage actually reused → render only changed frames.
11. **Chunks, for building too** (Hadi, Dec 25 21:03). A unit build is never all-or-nothing: the earliest chunk builds and drafts as soon as its own in-range inputs pass (`--range A-B`). A gap that only matters to a later chunk never holds an earlier one.
12. **No first drafts** (Hadi, Dec 25 16:48): every output is produced, self-checked against the lines below, reviewed, and iterated before it reaches Hadi.

## The process, step by step

1. **Dump** the source blend every frame (evaluated), accept it in plain Python.
2. **Inventory + method audit** from the dump: every visual item and animation, how it is built, pacing/density vs narration (events per 10 s, longest still, busiest overlap, emphasis within ~0.5 s of the word), verdict per row against professional practice.
3. **Hadi's direction** on taste calls (full-context questions), after he has watched drafts.
4. **Spec fill** (values read from the dump), plus the fills that need their own derivation: camera rig, hub height, boats map / story tables, props library, label rescale.
5. **Merge** reviewed fills into `spec/*.json`.
6. **GEN build** through `kit/build_unit.py`, chunk by chunk.
7. **Every-frame compare** GEN vs the source dump, with declared intended differences.
8. **Draft chunk** (render policy below), full-size still per chunk, joined film from Unit 1.
9. **Objective QA**: spelling vs transcript, ±1 frame sync, safe areas, clipping, flicker, black/duplicate frames, phone legibility, loudness (~−14.5 LUFS, TP ≤ −1 dBTP), clicks at joins, music across joins.
10. **Lock** after Hadi watches; final render waits in the final queue.
11. **Publish**: text to a new branch stacked on the cut branch as a draft PR; binaries to a Drive cut folder under the project root with SHA-256 in the repo handoff. Read both back.

## Checks by job type

General rules that apply to every job type are in `../worker_build/SKILL.md` "Rules reviewers keep finding". The lines below are the job-specific ones. All commands run from `~/workspace/projects/section-zero-blender/`; heavy non-Blender steps through `render-slot/cpulock --job <JOB_ID> -- nice -n 15 <cmd>`, Blender sessions take `render-slot/blender.lock` only.

**The dry-run rule (every job whose output the builder reads: spec fill, merge, camera rig, hub, boats map, assets/props library, arrow layer, any kit layer).** You are code-done only when `python3 kit/dryrun_build.py <spec-dir> --range <A-B>` passes for the earliest chunk your output feeds (Unit 3: C1 = `--range 1-842`), run by you. If your output is not merged yet, copy `<unit>-build/spec/` to a temp dir, overlay your fill there, and dry-run the copy. Report every in-range failure, owned or not. Why: on Dec 25 the C1 dry run found 13 builder-read gaps no review had caught (camera key spacing below sparse_keys' 0.01 gap, markers as 3-tuples, `rigid_movers` `[]` vs `{}`, anim/hide rows on objects no library holds, a faded group linked unoverridable); see `unit3-build/C1-INPUTS.md`.

### Dump (`run_<unit>_dump.sh`)
- Checks: `unit2-build/check_dump.py <dumpdir> <tag> --frames N --sha <SHA> --inv <dump.json>` PASS; extras agreement gate; source SHA unchanged after the session.
- On screen: the reference everything is compared to; a wrong dump makes every later PASS wrong.
- Right way: evaluated every frame (not keys), presence + world matrix + colour channels; drivers, NLA, compositor and every enabled view layer accounted for; timeouts at 2× measured work.
- Known-bads: a disagreement you cannot explain (e.g. B002 leaf bbox) is reported as a named finding with an owner job, never dropped.

### Spec fill (`extract_spec_<unit>.py`)
- Checks: `unit3-build/spec/check_skeleton.py` PASS on the filled spec; reconciliation (`proof/spec_fill_reconcile.py`): every TODO marker filled or owned by a named job, channel accounting exact; the dry-run rule above.
- On screen: wrong values = the picture differs from what Hadi approved (Dec 25: fade opacity off up to 0.091 at f126–146; galleon leader anchored to a dead-era pin at scale 1e-5).
- Right way: **every derived value is read from the dump field it claims, handles included** (Crossfade keys' real handles, not re-fit invented ones). Anchors/parents chosen by same-era *visible* objects (presence + world scale), never nearest-name or hard-coded names. A pinned value is checked against the authoritative source it claims (clean-music bed, not the old Cut 16 score with the shutter baked in). Hand-measured frames are keyed to their footage (file + frame count + SHA).
- Known-bads you must catch yourself: a value synthesised instead of read; an anchor at scale < 1e-3 on its drawn frames; a pin to a superseded file; a literal frame inside a hold copied from notes. Regenerating the spec must not silently overwrite another job's fill outside the owned TODO paths (Dec 25: the fill rerun reset the faded `B021 | paper` group's animated declaration; merge had to re-add it) — preserve owner fills or name the overwrite for merge. Dump spellings are not builder spellings (keys-v6 handle type `ALIGN` vs Blender `ALIGNED`): normalise at extraction or name the rows merge drops.

### Camera rig (`fit_cam_rig_<unit>.py`, `check_cam_rig_<unit>.py`)
- Checks: worst projected error ≤ 0.05 px every frame; screen drift 0 px on every frame of every hold (check all frames, not start/mid/end); keys pass `kit/sparse_keys.validate_keys` (key x gap > 0.01, scale the domain if not); the dry-run rule.
- On screen: origin drifting during a "still" shot (screenshot #25); camera wobble.
- Right way: Unit 2 rig pattern (Bezier rails by arc length, one dolly property with hermite keys, aim remap, Damped Track); number of moves taken from the dump, not assumed.
- Known-bads: dolly key one frame late, rail moved across the path (not along it — along a straight rail is an equivalent), linear keys, Track To pole, wrong lens, hold creep. Copy into `spec/camera.json` only the keys the builder reads.

### Hub height / common planes (`hub_height.py`)
- Checks: `unit3-build/test_hub_height.py` ALL PASS; hub equality (axis z == hub z) over **every member of the plane for the plane's whole drawn life**.
- On screen: an axis or grid floating above or sunk into the tray (screenshots #5, #17, #24).
- Right way: surface height from the surface's own geometry (mesh + matrix), never from an object resting on it; plane members enumerated from origin/parent + drawn frames, not "objects touching the hub point"; per-item remainder carried as a declared field (clearance), never a loosened tolerance.
- Known-bads: history axis at its own seat; thicker rod at hub; floated axis that clearance equality alone passes.

### Story tables / boats map (`boats_map_fill.py`)
- Checks: rows validate (schema exact, story-equal pairs equal, lengths single-sourced from `spec/arrows.json`); real consumer `kit/arrow_layer.plan_arrows` accepts them; evaluated dump at settled frames agrees (angle, radius); the dry-run rule.
- Right way: parse the claimed source independently (AST, never import Blender code); state which side (fill validate vs consumer) owns each refusal, since the consumer ignores extra keys and accepts any angle.
- Known-bads: swapped pair, +360°, length = story radius, photo row, TODO string, NaN, bool, duplicate, missing boat.

### Assets / props library (`extract_<unit>_props.py`, `check_<unit>_assets.py`)
- Checks: census exact (objects, materials, collections, fonts resolve, only declared libraries linked, compared by stored path not basename); link smoke asserts (not prints) counts; arrow-layer material preflight against the library; the dry-run rule.
- On screen: a missing material pops or renders grey; a fade that pops because a linked group is not overridable/fade-prepared.
- Right way: **enumerate consumers from spec + builder code** (layout, anim, look, fades, leaders, hide owners, arrow materials) and account for every name the builder will look up: in the library, linked set, dictionary, built by a kit layer, or camera. Materials whose only users were excluded objects still go in if a kit layer needs them by name (fake user; they reach a shot only by explicit `libraries.load(link=True)` `dst.materials`, never through the collection link, so name the job that links them). An appended material carries v6's stored defaults = last-key end state: set library rest from frame 1 (evaluate the fcurves, don't trust the stored value) and prove it against `fc.evaluate(1)`. Faded groups go in the animated (overridable) root, not plain links; a library-side move needs the matching spec declaration (group `animated` + `animated_root.groups`) carried by the merge. Fade-wrapping a shared material is safe only when its other users have no sz_fade driven (missing sz_fade = solid); check them. Absence = render visibility / world scale, not a presence flag.
- Known-bads: undeclared object, duplicated collection, dangling font, renamed excluded object, same-basename wrong-path library, renamed material.

### Arrow / grid / leader layer (`kit/arrow_layer.py`) and any kit builder layer
- Checks: `kit/test_arrow_layer.py` ALL PASS; `kit/test_arrow_logic.py`; `python3 kit/dryrun_build.py --selftest`; the dry-run rule with the wiring applied on a temp copy. **Any kit module edit:** run directly the film-tier CI check(s) that exercise the module you touched — list them with `python3 -c "import sys;sys.path.insert(0,'kit');import ci;[print(c[1],' '.join(map(str,c[3]))) for c in ci.film_checks()]"` (31 checks, Dec 25) — and note that the edit re-stales film CI. Never run `kit/ci.py --help` (unknown options start full CI).
- On screen: missing leader, grey or faceted arrows, grid off the hub plane or non-uniformly scaled.
- Right way: **refuse or build every declared spec list and key** (`items` and `more_items`; unknown keys refused by name); every built mesh has a material route (declared, exists exactly once in the shot) and kit-standard shading (24 sides, smooth sides, flat caps); verify functions refuse NaN/non-uniform/reflected matrices; a required input file missing refuses by name.
- Known-bads: dropped list, missing material, axis colour on a boat, 16-seg flat cone, non-uniform grid, NaN hub matrix, missing hub fill.

### Spec merge
- Checks: zero TODO markers the builder reads (check_skeleton + dry run); every copied value byte-equal to its reviewed fill; only builder-read keys copied (no descriptive extras unless preflight accepts them); `python3 kit/preflight_build.py <spec-dir>` lists no failure; the dry-run rule for the earliest chunk.
- Right way: copy reviewed fills verbatim; drop channels whose owners the library excludes or a kit layer builds (anim/hide rows must not target arrow-layer-built objects); never re-derive a value during merge.

### GEN build (`kit/build_unit.py`, chunk by chunk)
- Checks before admission: film-tier CI fresh (`build_unit.py` calls `ci.require_fresh()`), `kit/preflight_build.py <spec-dir>` clean, dry run clean for the chunk. After: builder verify passes in-session; inventory of the built file.
- Right way: inputs reviewed and proven before the Blender session; one session applies them; print every failing frame (never a slice) and measure the cause with a record-only probe before changing anything; never blame the tool from inference.

### Every-frame compare (`unit2-build/compare_gen_fix1.py <dumpdir> --gen gen --ref <ref>`)
- Checks: selftest passes; every frame compared; intended differences declared per object/channel/span and judged by the transformed equality, never by exempting the span; compare both cameras' intrinsics; full basis (not max scale) for poses; channel identity unique.
- On screen: an unintended change slipping into a "matching" build.
- Known-bads: shifted object inside a declared span, recoloured member, mirrored camera, duplicate channel with wrong value first.

### Draft chunk (`draft/render_chunk.sh`, `draft/chunk_stills.py`, `draft/assemble_draft.py`)
- Checks: `draft/film_gate.py draft <unit> <chunk>` admits (runs `kit/ci.py --require`); `draft/selftest_draft.py` passes; chunk table `draft/<unit>/chunks.json` validates on the global step-3 grid; frame done = PNG structurally complete (IHDR matches preset, CRCs, IEND), never size; manifest binds every input that decides the picture (shot blend + linked libraries + scripts); audio sample-count exact.
- Render policy (Hadi, Dec 25 15:29): until lock, drafts only — every 3rd frame (global grid 1,4,7…) held 3× to 30 fps, 512×288, Cycles samples 1, same look; per chunk of ~15–30 s; full-size still per chunk for line/label quality; draft frames never reused in the final. Finals only for locked units, in the final queue. Register: every render job declares render_kind draft|final; a queued final is status held + final_queue true + hold reason.
- Known-bads: re-draw after a fix keeping old frames; audio of the wrong length; empty chunk picking a middle frame; NaN camera read as still.

## Audio, music and encode
- Unit audio through `kit/audio.py`; bed bit-identical to the clean source, shutter as its own strip. Joined audio appends sample-exactly.
- Music across every unit join: `kit/qa.py join_music(bed, voice, sr, join_s)`: a drop below ~−55 dB for over 1 s under voice is a FAIL. Check whether a fade is baked into the score before touching gain.
- Never round-trip YUV→RGB→YUV. Stream-copy only segments `kit.encode.classify()` calls bt709; untagged/601 goes through `kit.encode.normalize` once. A music-only volume change applies to the music stem, never the mix.

## Reporting to Hadi
- Short written text plus a voice note, every message.
- Own mistakes plainly; measure, don't guess; never fake a fix.
- Every unit sent comes with the joined film from Unit 1. Ask only for decisions that are his, in full context.

## Lessons (only what is not folded above)
- (REV-KIT-CHUNK-SCOPED-BUILD, Dec 25, 2026) Chunk scoping is BY OWNER, never by a list of row classes. When a chunk skips an object (map arrow rig Vector/Length/Shaft/Head/Arrowhead | <id>, a late leader and its rig objects, and their children), every row in EVERY layer that names that object (anim channels, hide rows, layout, look, fades, intended-differences) is dropped and declared in SCOPE.json; a kept row naming an object that is neither in a library nor built in range refuses by name. Before code-done, walk every scoped spec file and prove the intersection with the unbuilt-object set is empty, and plant one known-bad (an anim row on Vector | galleon kept in C1) that must refuse. 'Drawn' = dump presence AND world scale > 1e-3 with non-finite values refused, never presence alone (desk words carry presence 1 at scale 1e-4). Dump labels come from the unit, never hard-coded.
- Dec 23, 2026: when replacing a motion, audit every leftover key on that channel (both Unit 2 bugs were stale keys); run the blink, overshoot and exit-drift scans before QA.
- Dec 23, 2026: when an environment element becomes permanent, audit every later unit for it once and cost the re-render up front.
- Dec 23, 2026: when the right fix needs something not yet in hand, deliver the finished part marked partial; keep rejected work as REJECTED-*.
- Dec 25, 2026: a changed-frame count is a render scope only against the footage you will actually reuse, colour-normalised.
- Rendering proof is case by case: code, one frame, a short stretch, or a shared batch, whatever actually proves the update; write the choice per update.

Last restructured: Dec 25, 2026 21:3x (SKILL-CHECKS-IN-SKILLS, Hadi 21:13: checks known up front in the builder's skill). Reviewers: every finding is written into the matching job-type section here the same hour (worker_review rule).
