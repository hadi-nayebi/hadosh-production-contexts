# SYS-U3-PATH-WALK — backward walk from DAILY-U3-C1 to every input

Walked 2026-12-25 20:23–20:27 EST, read-only, from the consuming code
(`draft/render_chunk.sh`, `draft/film_gate.py`, `draft/draft_core.py`,
`draft/assemble_draft.py`, `draft/chunk_stills.py`, `kit/build_unit.py`,
`kit/arrow_layer.py` as it stood mid-build, `unit3-build/spec/consumers.py`)
against `jobs.json` live at walk time. Register state moved during the walk
(U3-HUB-HEIGHT-2 started; SYS-CI-RENDER-DETECT / SYS-CI-LOCK-STARVATION went
code-done); statuses below are as last seen. Nothing was registered by this job.

## The chain as the code actually reads it

```
DAILY-U3-C1 deliver (chunk draft + full-size still + joined context + review)
 ├─ assemble_draft.py chunk   draft frames + manifest + unit wav (exact 4084f)
 ├─ assemble_draft.py joined  part mp4s + joined audio (exact joined length)
 ├─ chunk_stills.py           GEN eval dump + CHUNKS.json + GEN blend (+ film gate)
 ├─ render_chunk.sh u3 c01    draft/u3/chunks.json + GEN blend + blender.lock
 │    └─ film_gate.py -> kit/ci.py --require (film tier green + fresh)
 └─ GEN blend = kit/build_unit.py unit3-build/spec OUT.blend
      ├─ ci.require_fresh()          (build_unit.py main: film CI green BEFORE build too)
      ├─ selftest_checks.run(spec)   (build refuses if check selftest fails)
      ├─ L0 render / L1 sets+dictionary / L2 assets / L3 desk words
      ├─ L2c arrows+leaders (kit/arrow_layer) / L4 anim / L4b hide
      ├─ L5 look / L5b fades / L6 camera / L6b rigs / L6c grid / L7 sound strips
      └─ verify() + arrow_layer.verify_layer + INDEX.inputs recorded in scene['build']
```

DAILY-U3-C1's registered dependencies are only
`U3-GEN-BUILD, OPS-CI-FILM-RUN, U3-CHUNKS-JSON`. Most rows below are not in
that list, and several have no producing job at all.

## Table A — delivery inputs (backward from DAILY-U3-C1)

| Input | Consumer (file:line) | Producing job | Blocks 1st draft |
|---|---|---|---|
| Chunk draft frames f_0001… step 3, 512×288 | assemble_draft.py:118-127; draft_core.py:223 frame_problems | DAILY-U3-C1 itself via render_chunk.sh | yes |
| Chunk manifest.json (blend SHA + every library/image/font/script input hashed) | draft_core.py:468 manifest_problems; render_chunk.sh prep/bind | render_chunk.sh/draft_preset.py at render time | yes |
| draft/u3/chunks.json (c01 1–842 … tiling 1..4084) | draft_core.py:244-261 load_table | U3-CHUNKS-JSON scheduled (dep U3-DUMP only; its task says re-snap AFTER GEN boundary — no GEN dep, so it can run before the thing it must re-snap from) | yes |
| GEN .blend | render_chunk.sh BLEND arg; assemble --blend SHA | U3-GEN-BUILD scheduled — **no task text**, deps KIT-BUILD-ARROWS-GRID, U3-CAM-RIG, U3-SPEC-FILL, U3-HUB-HEIGHT-2 only | yes |
| Blender slot (render-slot/blender.lock) | render_chunk.sh flock -n, exit 3 | Ravi admission (no job; procedural) | yes |
| Film gate admit | film_gate.py -> kit/ci.py --require; render_chunk.sh exit 4 | OPS-CI-FILM-RUN **held**, blocked_by SYS-CI-RENDER-DETECT (code-done, no review registered), SYS-CI-LOCK-STARVATION (code-done, no review registered), U3-PREFLIGHT-SELFTEST-FAIL (scheduled). SYS-CPULOCK-PRIORITY running also edits kit/ci.py, which re-stales freshness — sequencing of the rerun vs that edit is unowned | yes |
| Unit wav, exactly 4084 frames / 6,534,400 samples | assemble_draft.py:107-127 _audio; draft_core.py:617 audio_problems | RD-AUDIO scheduled (dep U3-DUMP) — **not a DAILY dep**. sound.json mix is its recipe; no builder code calls kit/audio.build_unit_audio (L7 reads strips only, strips=[]) | yes |
| Joined Units 1–3 audio, exact joined length | assemble_draft.py:149-176 assemble_joined refuses length mismatch | U3-JOINED-AUDIO scheduled — **not a DAILY dep**. Worse: for a C1-only daily the joined total is 4104+842=4946f, but U3-JOINED-AUDIO builds the full 8188f; **no input/job exists for partial joined audio**, and assemble_joined will refuse the full-length wav against a C1-length video | yes |
| Joined part videos (U1 GEN, U2 GEN preview, U3 chunk) | assemble_joined parts | U1/U2 exist (your_files/unit2-gen/); U3 part = chunk draft above | yes |
| Full-size still frame choice | chunk_stills.py:255-278 needs --dump GEN eval dump prefix + draft/CHUNKS.json (global, U3-C1 1–842) + --blend; prints gate+Blender command, renders nothing | **GAP: no job produces a GEN eval dump** (kit/eval_state.py on the GEN blend). CHUNKS.json global re-snap on GEN dump also unowned (U3-CHUNKS-JSON writes draft/u3/chunks.json, a different file) | yes (still is in DAILY's task) |
| Review of the daily before Hadi sees it | DAILY task text ("review, deliver") | Inside DAILY itself — no separate reviewer job; no-first-drafts rule wants a second pair of eyes | yes (rule) |
| dailies.json entry + ETA | DAILY task | DAILY itself | no |

## Table B — GEN build inputs (kit/build_unit.py layers)

| Spec input | Consumer | Producing job | Blocks |
|---|---|---|---|
| render.json (name, frames, look/exposure/gamma, film_transparent, world, markers, scene_props) | build_unit.py:93 L0 | U3-SPEC-FILL running | yes |
| sets.json library.path/collection = kit/workshop_set.blend (exists) | L1:109-110 | done earlier (linked set, LANGUAGE MODELS sign) | yes |
| sets.json groups.rigid_movers (empty) + layout.objects[root] place_like | L1:115-119 | U3-SPEC-FILL | yes |
| dictionary_rig.json asset=kit/assets/dictionary.blend (exists), control_object, owners, rig.*.control_keys | L1:129-139; L4:259 owners | U3-SPEC-FILL (values); asset done earlier. U3-LEAF-BBOX scheduled (turning-leaf bbox mechanism) is **not a dep of anything**, though the leaf is on screen in chunk C1 | yes |
| assets.json library = **unit3-build/assets/u3_props.blend — DOES NOT EXIST**; groups/animated_root/procedural=[] | L2:141-163 link_collection + override hierarchy | **GAP: no U3-ASSETS job exists in the register at all.** SPEC-FILL-MAP.md:100,102 assume "U3-ASSETS extraction census" and label census "after U3-ASSETS". Extraction must also exclude v6 arrows/grid/leaders (arrow_layer refuses carried v6 grid, arrow_layer.py:613-617, and existing arrow names :483), prepare fade materials in-library (L5b:538-545 linked-unprepared fails), expose look/DATA channels, carry fonts/images | **yes — hardest gap** |
| assets.json desk_words decision=omit | L3:184-189 | U3-SPEC-FILL | yes |
| arrows.json map_arrows.items[12] + defaults.seat.hub_z; history_axis[2]; history_axis_placement | arrow_layer.py:107-185 plan_arrows (via L2c build_unit.py:244) | U3-SPEC-FILL filled items; **history shaft_d still 0.014 in spec** (Ravi decision 0.018 / hub-2 owns the value) and placement z still literal 0.107 — merge into spec unowned (see below) | yes |
| boats_map.json boats = **TODO string** {boat, angle_deg, length} story values | arrow_layer.py:122-155 refuses TODO/missing/duplicate/length mismatch | **GAP: no job.** U3-SPEC-FILL step 7 explicitly leaves "boats_map story rows" and its claim boundary excludes "story re-derivation"; no other job owns it. (Known gap class: builder arrows/grid — KIT-BUILD-ARROWS-GRID running now builds the consumer, which makes this TODO a hard refusal) | **yes** |
| leaders.json items[3] + more_items[1] (galleon, local coords ~1e4–1e5) | arrow_layer.py:217-227 plan_leaders, :544-557 build_leaders via kit/leader_rig + labels.animate_leader | U3-SPEC-FILL filled; **plan_leaders TODO-checks more_items but returns items only — the galleon leader is silently not built**; whether its locals are parent-scale artefacts is unstated in the builder task | yes |
| sets.json grid.instance {name, origin z=**0.086**, size=**[2.976,1.690]**, appear/leave, pulses=[{frame,origin_scale}…]} | arrow_layer.py:187-214 plan_grid refuses: size must be scalar, pulses list of int frames, origin must equal hub fill point | **GAP (merge):** spec still carries v6 grid values. U3-HUB-HEIGHT-2 running produces spec-hub-fill.json; hub fill says "fill for U3-SPEC-FILL to copy into spec/ (this job never edits spec/)", while U3-SPEC-FILL step 7 leaves hub height to the hub job. Each side says the other copies. Grid size/pulse-shape conversion has no owner at all | **yes** |
| spec-hub-fill.json hub.point (next to spec dir) | arrow_layer.py:231-248 hub_fill_problems reads at build time | U3-HUB-HEIGHT-2 running (round 2; history axis rides hub — known gap, now owned). No review job registered for round 2 | yes |
| layout.json objects[1549] (parent/loc/rot/scale for movers+desk; rest = verify composition) | L1/L3 place_like; verify:614-668 composition vs spec | U3-SPEC-FILL. Note: layout constraints/modifiers/materials/data/custom_props are **not applied by any layer** — they must already be true in the extracted library (see U3-ASSETS gap). Label facing likewise: no facing field anywhere in spec; facing must come from library constraints, and check_label_inframe's facing table has no producing job (U3-GATE-SPEC scope mentions wiring, not the table) | yes |
| layout.objects[*].label_rescale (0 declared) vs assets.json label_rescale = TODO string | spec_eval.py:142, check_expect.py:568 read layout-level factor | **GAP:** census needs u3_props.blend (U3-ASSETS, missing); assets-level TODO has no consumer | yes if any label needs it — unknown until census |
| anim.json channels+static (747 OBJECT + 274 MATERIAL), rigs=[] | L4:256-305; L6b:583 (unknown rig job refuses) | U3-SPEC-FILL | yes |
| u3-hide-render.json objects/always_* | hide_plan build_unit.py:307-318 (dynamic layer name), L4b:329 | U3-SPEC-FILL; intended_diff_frames TODO (roundtrip) | yes |
| look.json params[847] | L5:502-515 ensure_look_input (linked material unprepared = fail by name) | U3-SPEC-FILL values; library preparation = U3-ASSETS gap | yes |
| fades.json groups[6] | L5b:518-565 kit/fades apply_spec + material prep | U3-SPEC-FILL values; in-library fade mix nodes = U3-ASSETS gap. KIT-DRAWN-OPACITY scheduled (opacity source for checks) is not in the chain | yes |
| camera.json object/data + rig.* = **13 TODO rows** | L6:568-581 rigs.camera_dolly_rig | U3-CAM-RIG code-done + REV-U3-CAM-RIG scheduled; values sit in spec-camera-fill.json ("copy rows verbatim") — **merge into spec/camera.json unowned**, same circular pattern as hub. reframe_for_map_true_xy TODO depends on boats_map (gap above); proof.worst_px TODO roundtrip | **yes** |
| sound.json strips=[] | L7:606-611 | U3-SPEC-FILL; GEN blend is silent by design, audio joins at assembly | no |
| INDEX.json inputs (dump hashes pinned; spec files and library blends NOT pinned) | main:837 recorded into scene['build'] | U3-SPEC-FILL | no |
| intended-differences.json | spec_eval.py:233 placeholder refusal; GEN compare (below) | U3-SPEC-FILL; history-rod thickness change (0.028→0.018) must be declared here — owner unstated | yes for compare |
| GEN every-frame compare vs v6 dump + gate PASS | U3-GEN-BUILD claim_proof enumeration; DAILY task "gate PASS" | **GAP: no task text on U3-GEN-BUILD, no compare job, no U3 gate job in the chain.** U3-GATE-SPEC scheduled (G8–G11 wiring) and AUDIT-U3-METHOD-2 scheduled (pre-render method audit) exist but nothing depends on them; compare tool for U3 (unit2-build/compare_gen_fix1.py is U2-shaped) unowned | yes (proof before draft) |
| Dryrun/preflight of the filled U3 spec | kit/dryrun_build.py run_spec (now incl. L2c/L6c), kit/preflight_build.py layer enumeration | CI rows builder-dryrun/builder-preflight run --ci (selftest + live **Unit 2** spec); **no job runs either against the U3 spec** before GEN admission | yes (discovery-in-Blender risk) |
| Reviews of spec-fill / builder / hub-2 / CI fixes | no-first-drafts + right-way rule | Only REV-U3-CAM-RIG registered. Others presumably registered at code-done, but then GEN deps (build jobs, not reviews) read ready before review | yes (rule) |

## Known gaps from the brief — where they stand

1. **Builder had no arrows/grid/leaders layer** — KIT-BUILD-ARROWS-GRID running;
   kit/arrow_layer.py exists and build_unit.py:20,244-253,836 wires L2c/L6c/verify.
   But its new consumers (boats_map.boats, sets.grid.instance, leaders.more_items,
   history_axis_placement, spec-hub-fill.json) immediately expose the unfilled/
   unmerged spec rows above.
2. **No spec-fill job** — U3-SPEC-FILL running; spec is largely filled live
   (TODOs remaining: camera rig 13 rows, boats_map.boats, assets.label_rescale,
   arrows.overlap_episodes, camera reframe/proof, hide intended_diff_frames).
3. **No GEN-build job** — U3-GEN-BUILD registered but taskless, with deps that
   omit assets extraction, boats_map, merges, CI green, compare/gate, reviews.
4. **Hub history axis** — U3-HUB-HEIGHT-2 running with Ravi's 0.018 decision;
   spec values (shaft_d 0.014, placement z 0.107, grid origin z 0.086) not yet
   merged, and the merge itself is unowned.

## Spec fields with no consumer (checked against consumers.py + grep of kit/draft/unit3 checks)

Documentation/provenance only (harmless, but they read as filled work):
`_status, layer, job, how, patterns, kit, rules, known_bad, method, present,
pending, refused, tray, proof, counts, order, reference, new_layers_vs_u2,
attr_contract, schema*` (*schema/property are read by fades check),
render.json `preset, fps, resolution, percent, view_transform, motion_blur,
compositor, view_layers, v6_*, camera, intended` (render preset is kit code,
not spec), `anim.pending/refused`, `fades.no_gen_fade`,
`assets.unit2_props_carryover`, `layout.delta_objects/excluded_placement`
(excluded_placement states boats/pins/arrows XY come from boats_map — the
missing input), `intended-differences.also_carried_not_counted`,
`leaders.defaults/print`, `arrows.overlap_episodes` (TODO with superseded
0.904/0.612 shrink numbers; only world_sizing/test references),
`assets.label_rescale` (TODO; real consumer reads layout-level),
`catalogue-allow.json` + `CONSUMED-PINS.json` (skeleton checker only).

**consumers.py blindness:** its ALIASES table has no `arrow_layer`, the hide
layer is a dynamic name, and boats_map/grid/more_items/placement never enter
the consumed set (327 reads, zero boats_map). check_skeleton pins derive from
consumers.py, so the newest builder inputs are exactly the unpinned ones.
Updating consumers.py is in no job's stated scope.

## Ranked gaps blocking the first draft

1. **U3-ASSETS extraction does not exist as a job** and u3_props.blend does not
   exist. Everything in L2/L5/L5b/layout-verify waits on it.
2. **boats_map.boats story values** — TODO, no owner, hard refusal in arrow layer.
3. **Merge step unowned** (camera fill → camera.json; hub fill → sets/arrows/
   history values; grid size/pulses shape conversion). Two jobs each say the
   other copies.
4. **GEN proof unowned**: taskless U3-GEN-BUILD, no compare/gate/audit deps,
   no U3 dryrun/preflight run, no GEN eval dump (also blocks still choice).
5. **DAILY deps incomplete**: RD-AUDIO, U3-JOINED-AUDIO, partial-joined audio,
   still dump, separate review — none are dependencies; OPS-CI-FILM-RUN held
   behind three jobs, two code-done without reviews, one scheduled, plus
   cpulock edits re-staling CI freshness.
6. **consumers.py not updated for arrow_layer** — skeleton pins miss new inputs.

Not blocking C1: U3-PHOTO-REEXPOSE (before C5), U3-CARD-CLEARANCE,
U3-SCREEN-FLOORS (running), KIT-DRAWN-OPACITY, taste questions, LOCK-U3.

## Not traced

- Inside kit/grid_asset.py, leader_rig.py, labels.py, rigs.py, asset_place.py
  beyond their call sites (their own inputs, e.g. grid.blend internals, label
  font files, are assumed from Units 1–2).
- Whether leaders.more_items galleon locals are correct under parent scale.
- Live contents of workshop_set/dictionary/grid blends (existence only).
- The cpu.lock queue: a heavy grep queued >2 min behind other workers during
  this walk and was abandoned in favour of targeted reads — same contention
  SYS-CPULOCK-PRIORITY owns.
