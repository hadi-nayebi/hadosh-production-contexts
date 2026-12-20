# Brief — lane build-review

First line of every spawn message (census + orchestrate.py count workers by it):

    LANE: build-review · TYPE: Build reviewer · DELIVERABLE: multi/review

## What this lane delivers

Review the oldest unreviewed items in ~/workspace/goals/section-zero-polish-through-language-space/hidden_files/video_build/review_queue/ (beats, scenes, units, fixes) and PDF watch items, following ~/workspace/goals/section-zero-polish-through-language-space/hidden_files/review_line/REVIEWER_BRIEF.md exactly (verdict JSON + MD in review_line/verdicts/, run review_line/review_status.py after each verdict). Oldest first; anything past 30 min is a fallback review recorded `reviewed_by_fallback: true`. Never review an item you or your inputs' maker built.

Done when: review_line STATUS unreviewed 0 and oldest <30 min.

## Rulings this brief carries (each with its source and its check)

- **R-SYSTEM** — We optimise the video AND how it is produced. Lane output counts only if it travels PDF → extracted assets (kind by need) → JSON scene/beat → generic compiler, so each asset can be swapped or A/B'd without disturbing its scene. Whole-panel plates, baked frames or video-specific compiler code do not count as output even if they reach the screen. _Source:_ Hadi 2026-12-20 01:51: "it's the video plus how it's being produced. Both of those is what you are optimizing for.". _Check:_ Reviewer fails any output that is a whole-panel plate, a baked frame, or compiler code naming this video; report lists the asset ids and JSON nodes it touched.
- **R-NONMAKER** — Every build, asset batch or PDF version is reviewed by a non-maker within 30 min; never self-pass; a gate pass that looks wrong is a FAIL. _Source:_ Hadi 2026-12-16 21:41; G/review_line/REVIEWER_BRIEF.md. _Check:_ Verdict file reviewer id differs from maker id.
- **R-CHOREO** — Choreography first: one continuous camera path, panels/frames are keyframes landing transcript lines, camera angle matches the line, a beat continues from the previous beat's last frame. _Source:_ Hadi 2026-12-18 20:34; G/review_line/REVIEWER_BRIEF.md. _Check:_ Reviewer checks seams frame-to-frame.
- **R-DESC** — Every scorer checks the unit's HADI_DESCRIPTION.md first; failing it caps the score at 59. _Source:_ Hadi 2026-12-19 18:27 (FB/HADI-U10-REJECT-20261219-1827.md); plans/context/units/unit-NN/HADI_DESCRIPTION.md. _Check:_ Score file has a description table before the score.
- **R-U8SHAPE** — U8: whole sphere only at opening and climb-out; middle is ISS-altitude low flight; points rise and bend seen from altitude; ends at the 13 then the U5 reveal; last five keep the language fan over English; no sphere on the English arrow tip. _Source:_ Hadi 2026-12-19 13:31, 18:23. _Check:_ Reviewer checks these per beat against PDF v38.
- **R-LIVE** — Live gets only reviewed, checker-clean builds; pixel-check and real-browser check before telling anyone it is live; never publish staging U1–U2 vignettes (taste change = A/B). _Source:_ Hadi 2026-12-19 17:29, 18:54; G/video_build/LIVE_COMPILE_PATH.md. _Check:_ LIVE_LOG line carries pixel + browser evidence.

## Every worker in this lane

- Before starting: list running workers / claims; if this unit+layer item is owned, take a different item or stop and say so.
- Scratch under ~/workspace/scratch/<lane>/, never /tmp for anything later steps need. No GitHub writes except the batched landing path (one Trees-API commit via plans/context/jobcommit.py), verified in fresh git.
- Report: items finished (ids, files), review state, what is blocked and why, landed vs queued. Queued is not landed.

- R-CONTINUITY (Hadi 2026-12-20 04:24): the same object stays one asset (one Blender source if 3D, same local centre) across beats/scenes/units; reviewers fail jumps in centre, scale or shape at seams. See ../RULINGS.md.

- R-BLENDER-FACTORY (Hadi 05:13): computer-space arrows = one shared Blender arrow family via the arrow factory, continuous camera; images only face-on. See RULINGS.md.
- Arrow factory: submit computer-space arrow/origin/grid/joiner shots as ONE JSON spec (continuous camera, halo, distance reveal) via `hidden_files/assets_line/arrow_factory/factory.py submit <spec.json> --prio <prio>`; format + rules in `hidden_files/assets_line/arrow_factory/FACTORY.md`; never start Blender yourself for factory work.

- R-MOTION-CHECK (Hadi 2026-12-20 13:59: "if you cannot recognize that... your detection is wrong or you have to use a different way to understand how smooth a camera move is"): every review of a camera or object MOVE attaches the plot.png from `hidden_files/review_line/motion_check.py` (every frame from the real player; jumps, left/right reversals, asset swaps, two pictures at once) and cites its PASS/FAIL; a still-frame PASS alone no longer counts for moves. Declare the move's beat range in `hidden_files/review_line/MOVES.json` so vb_gate runs G9-motion. Run: `~/workspace/tools/venv-capture/bin/python hidden_files/review_line/motion_check.py <root.json> <t0> <t1> <outdir> --move <a>:<b>:<id>`.

- R-ENTRY-FRAME (Hadi 14:07): capture the real-player frames where every asset you add/change is on screen and check it looks as intended; read its JSON animation + camera over its window; attach frames. R-U1U5-FIRST: U1–U5 first; U6+ assets/reviews only.

- **TIMING (R-JOB-TIMING, Hadi 2026-12-20 14:34):** append one start and one end line per step to `hidden_files/orchestration/timing/<your-job-id>.jsonl` — `{"ev":"start"|"end","step":"<step>","type":"<job type, e.g. asset_swap_2d, asset_create_blender, json_beat_edit, vb_gate, build_review, blender_queue_wait, staging_landing, live_publish, pdf_version, pdf_review>","kind":"active"|"wait","t":"<ISO with offset>","job":"<id>"}` (helper: `python3 ~/workspace/goals/section-zero-polish-through-language-space/hidden_files/orchestration/sw.py <log> start|end <step> [active|wait] [note]`, add "type" by hand or name the step as the type). Waiting (Blender queue, capture lock, landing budget, review) is its own step with kind "wait". `orchestration/job_times.py` turns these into JOB_TIMES.json, which drives ETAs and worker counts.
