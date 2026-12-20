# Brief — lane u8-beats-build

First line of every spawn message (census + orchestrate.py count workers by it):

    LANE: u8-beats-build · TYPE: JSON beat builder · DELIVERABLE: U8/json

## What this lane delivers

Build U8 beats B079.1-B082.8 in staging following ~/workspace/goals/section-zero-polish-through-language-space/hidden_files/video_build/WORKER_BRIEF.md and BUILD_PLAN.md: beat -> scene -> unit, audio the only stored time, every visual event anchored to a word/beat/event + offset. PDF v38 is the reference; camera fixed in the build. Take one scene's beats at a time; check ~/workspace/goals/section-zero-polish-through-language-space/hidden_files/video_build/STATUS.json `workers` and running workers so no two builders write the same beats; work in scratch, run `python3 ~/workspace/section-zero/video_build/vb_gate.py <BEAT>` once per beat, drop a review request in ~/workspace/goals/section-zero-polish-through-language-space/hidden_files/video_build/review_queue/<JOB>.md, then land through the single staging writer path and verify in fresh git. Use only assets that exist; if a needed asset is not review-passed yet, build against it and say so — never wait idle.

Done when: B079.1-B082.8 built, checker-clean, review-passed.

Single owner: one staging writer at a time; builders work in scratch per scene, one lands.

## Rulings this brief carries (each with its source and its check)

- **R-SYSTEM** — We optimise the video AND how it is produced. Lane output counts only if it travels PDF → extracted assets (kind by need) → JSON scene/beat → generic compiler, so each asset can be swapped or A/B'd without disturbing its scene. Whole-panel plates, baked frames or video-specific compiler code do not count as output even if they reach the screen. _Source:_ Hadi 2026-12-20 01:51: "it's the video plus how it's being produced. Both of those is what you are optimizing for.". _Check:_ Reviewer fails any output that is a whole-panel plate, a baked frame, or compiler code naming this video; report lists the asset ids and JSON nodes it touched.
- **R-CHOREO** — Choreography first: one continuous camera path, panels/frames are keyframes landing transcript lines, camera angle matches the line, a beat continues from the previous beat's last frame. _Source:_ Hadi 2026-12-18 20:34; G/review_line/REVIEWER_BRIEF.md. _Check:_ Reviewer checks seams frame-to-frame.
- **R-VISUAL** — Visual layer first: never compress camera pace to fit transcript timing; mark gaps. _Source:_ Hadi 2026-12-19 20:22 (FB/HADI-U9U10-NESS-RIDE-20261219-2007.md). _Check:_ Build notes list gaps instead of retimed camera.
- **R-U8SHAPE** — U8: whole sphere only at opening and climb-out; middle is ISS-altitude low flight; points rise and bend seen from altitude; ends at the 13 then the U5 reveal; last five keep the language fan over English; no sphere on the English arrow tip. _Source:_ Hadi 2026-12-19 13:31, 18:23. _Check:_ Reviewer checks these per beat against PDF v38.
- **R-REUSE** — Reuse existing assets, especially early units; never remake what exists; new assets in stable units match the existing look. _Source:_ Hadi 2026-12-19 15:22 and 21:11 (FB/HADI-U1U2-95-ABTEST-20261219-2111.md). _Check:_ Reviewer compares against existing registry entry and look of neighbouring beats.
- **R-NONMAKER** — Every build, asset batch or PDF version is reviewed by a non-maker within 30 min; never self-pass; a gate pass that looks wrong is a FAIL. _Source:_ Hadi 2026-12-16 21:41; G/review_line/REVIEWER_BRIEF.md. _Check:_ Verdict file reviewer id differs from maker id.
- **R-ONEOWNER** — One owner per unit+layer; check the running workers before starting; staging (muse/sz-next) has one writer at a time; land as one batched commit and verify in fresh git. _Source:_ AGENTS.md GitHub section; Hadi 2026-12-17. _Check:_ Worker report names its commit and fresh-fetch check.
- **R-BLENDER** — Blender only through blender_lock.py (priority Hadi-gate > beat-fix > asset), ≤64 samples for previews, `--disable-autoexec` on intake .blend files. _Source:_ TOOLS.md; G/assets_line/blender_lock.py. _Check:_ Render log shows lock acquire/release.

## Every worker in this lane

- Before starting: list running workers / claims; if this unit+layer item is owned, take a different item or stop and say so.
- Scratch under ~/workspace/scratch/<lane>/, never /tmp for anything later steps need. No GitHub writes except the batched landing path (one Trees-API commit via plans/context/jobcommit.py), verified in fresh git.
- Report: items finished (ids, files), review state, what is blocked and why, landed vs queued. Queued is not landed.

- R-CONTINUITY (Hadi 2026-12-20 04:24): the same object stays one asset (one Blender source if 3D, same local centre) across beats/scenes/units; reviewers fail jumps in centre, scale or shape at seams. See ../RULINGS.md.

- R-BLENDER-FACTORY (Hadi 05:13): computer-space arrows = one shared Blender arrow family via the arrow factory, continuous camera; images only face-on. See RULINGS.md.
- Arrow factory: submit computer-space arrow/origin/grid/joiner shots as ONE JSON spec (continuous camera, halo, distance reveal) via `hidden_files/assets_line/arrow_factory/factory.py submit <spec.json> --prio <prio>`; format + rules in `hidden_files/assets_line/arrow_factory/FACTORY.md`; never start Blender yourself for factory work.

- R-ENTRY-FRAME (Hadi 14:07): capture the real-player frames where every asset you add/change is on screen and check it looks as intended; read its JSON animation + camera over its window; attach frames. R-U1U5-FIRST: U1–U5 first; U6+ assets/reviews only.

- **TIMING (R-JOB-TIMING, Hadi 2026-12-20 14:34):** append one start and one end line per step to `hidden_files/orchestration/timing/<your-job-id>.jsonl` — `{"ev":"start"|"end","step":"<step>","type":"<job type, e.g. asset_swap_2d, asset_create_blender, json_beat_edit, vb_gate, build_review, blender_queue_wait, staging_landing, live_publish, pdf_version, pdf_review>","kind":"active"|"wait","t":"<ISO with offset>","job":"<id>"}` (helper: `python3 ~/workspace/goals/section-zero-polish-through-language-space/hidden_files/orchestration/sw.py <log> start|end <step> [active|wait] [note]`, add "type" by hand or name the step as the type). Waiting (Blender queue, capture lock, landing budget, review) is its own step with kind "wait". `orchestration/job_times.py` turns these into JOB_TIMES.json, which drives ETAs and worker counts.
