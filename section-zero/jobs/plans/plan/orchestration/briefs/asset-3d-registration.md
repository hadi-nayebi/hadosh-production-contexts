# Brief — lane asset-3d-registration

First line of every spawn message (census + orchestrate.py count workers by it):

    LANE: asset-3d-registration · TYPE: Asset builder · DELIVERABLE: U7/assets

## What this lane delivers

Roll the asset-kind fix through U7, then U5/U6, once the U7 pilot (~/workspace/goals/section-zero-polish-through-language-space/hidden_files/assets_line/U7_KIND_PILOT/PILOT.md, COST_ESTIMATE.md) passes review: register the existing 3D scene (U7 scene_u07.py, U5 scene_u05_v6b.py, U6 Blender slot machine) as the asset and render beats along the camera path instead of whole-panel plates; tags re-projected from proj.json; one scene per worker; contact sheet old vs new at matching timestamps; independent review including 'camera moves without popping'. Wire boats (U5/U6) have no 3D source: do not build them until main records a decision. No staging/registry edits until review passes.

Done when: U5-U7 whole-panel plates with 3D sources re-registered as scene renders, reviewed.

Lane opens when: U7 pilot contact sheet passed independent review (gate checked by orchestrate.py).

CPU-heavy: renders/browsers go through the shared slots (Blender lock, one browser). Never loop a capture.

## Rulings this brief carries (each with its source and its check)

- **R-SYSTEM** — We optimise the video AND how it is produced. Lane output counts only if it travels PDF → extracted assets (kind by need) → JSON scene/beat → generic compiler, so each asset can be swapped or A/B'd without disturbing its scene. Whole-panel plates, baked frames or video-specific compiler code do not count as output even if they reach the screen. _Source:_ Hadi 2026-12-20 01:51: "it's the video plus how it's being produced. Both of those is what you are optimizing for.". _Check:_ Reviewer fails any output that is a whole-panel plate, a baked frame, or compiler code naming this video; report lists the asset ids and JSON nodes it touched.
- **R-KIND** — Asset kind is decided by need: 3D/Blender when seen from several angles, under a moving camera, or persistent across beats; 2D when always face-on; 2.5D only for flat things in a moving camera; whole-panel plates never the film asset when the panel holds a 3D object. Each needs row records the beats that prove its kind. _Source:_ Hadi 2026-12-19 17:50, 2026-12-20 00:42; G/assets_line/ASSET_BRIEF.md "Asset kind is decided by need". _Check:_ Reviewer fails any needs row whose `kind_reason` is "file existed" or empty.
- **R-REUSE** — Reuse existing assets, especially early units; never remake what exists; new assets in stable units match the existing look. _Source:_ Hadi 2026-12-19 15:22 and 21:11 (FB/HADI-U1U2-95-ABTEST-20261219-2111.md). _Check:_ Reviewer compares against existing registry entry and look of neighbouring beats.
- **R-BLENDER** — Blender only through blender_lock.py (priority Hadi-gate > beat-fix > asset), ≤64 samples for previews, `--disable-autoexec` on intake .blend files. _Source:_ TOOLS.md; G/assets_line/blender_lock.py. _Check:_ Render log shows lock acquire/release.
- **R-NONMAKER** — Every build, asset batch or PDF version is reviewed by a non-maker within 30 min; never self-pass; a gate pass that looks wrong is a FAIL. _Source:_ Hadi 2026-12-16 21:41; G/review_line/REVIEWER_BRIEF.md. _Check:_ Verdict file reviewer id differs from maker id.
- **R-CHOREO** — Choreography first: one continuous camera path, panels/frames are keyframes landing transcript lines, camera angle matches the line, a beat continues from the previous beat's last frame. _Source:_ Hadi 2026-12-18 20:34; G/review_line/REVIEWER_BRIEF.md. _Check:_ Reviewer checks seams frame-to-frame.

## Every worker in this lane

- Before starting: list running workers / claims; if this unit+layer item is owned, take a different item or stop and say so.
- Scratch under ~/workspace/scratch/<lane>/, never /tmp for anything later steps need. No GitHub writes except the batched landing path (one Trees-API commit via plans/context/jobcommit.py), verified in fresh git.
- Report: items finished (ids, files), review state, what is blocked and why, landed vs queued. Queued is not landed.

- R-CONTINUITY (Hadi 2026-12-20 04:24): the same object stays one asset (one Blender source if 3D, same local centre) across beats/scenes/units; reviewers fail jumps in centre, scale or shape at seams. See ../RULINGS.md.

- R-BLENDER-FACTORY (Hadi 05:13): computer-space arrows = one shared Blender arrow family via the arrow factory, continuous camera; images only face-on. See RULINGS.md.
- Arrow factory: submit computer-space arrow/origin/grid/joiner shots as ONE JSON spec (continuous camera, halo, distance reveal) via `hidden_files/assets_line/arrow_factory/factory.py submit <spec.json> --prio <prio>`; format + rules in `hidden_files/assets_line/arrow_factory/FACTORY.md`; never start Blender yourself for factory work.

- R-ENTRY-FRAME (Hadi 14:07): capture the real-player frames where every asset you add/change is on screen and check it looks as intended; read its JSON animation + camera over its window; attach frames. R-U1U5-FIRST: U1–U5 first; U6+ assets/reviews only.

- **TIMING (R-JOB-TIMING, Hadi 2026-12-20 14:34):** append one start and one end line per step to `hidden_files/orchestration/timing/<your-job-id>.jsonl` — `{"ev":"start"|"end","step":"<step>","type":"<job type, e.g. asset_swap_2d, asset_create_blender, json_beat_edit, vb_gate, build_review, blender_queue_wait, staging_landing, live_publish, pdf_version, pdf_review>","kind":"active"|"wait","t":"<ISO with offset>","job":"<id>"}` (helper: `python3 ~/workspace/goals/section-zero-polish-through-language-space/hidden_files/orchestration/sw.py <log> start|end <step> [active|wait] [note]`, add "type" by hand or name the step as the type). Waiting (Blender queue, capture lock, landing budget, review) is its own step with kind "wait". `orchestration/job_times.py` turns these into JOB_TIMES.json, which drives ETAs and worker counts.
