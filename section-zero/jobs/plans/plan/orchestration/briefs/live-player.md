# Brief — lane live-player

First line of every spawn message (census + orchestrate.py count workers by it):

    LANE: live-player · TYPE: Live publisher · DELIVERABLE: multi/live

## What this lane delivers

The merged live player is the biggest blocker: U3-U7 are built but live plays only to B021 because the live player lacks staging's scene-level nodes, text nodes and in-node word anchors. Plan: ~/workspace/goals/section-zero-polish-through-language-space/hidden_files/video_build/LIVE_U3U7_BLOCKER.md; compile path ~/workspace/goals/section-zero-polish-through-language-space/hidden_files/video_build/LIVE_COMPILE_PATH.md. One owner merges player.js (staging features + live audio.js streaming + generic ab_regions three-circle control); the second slot reviews it independently in a real browser (U1-U2 default pixel-identical, U3-U7 reproduce staging, zero console errors/404s), then publishes U3-U7 mechanically (playUntil end of B079, music edits restored), pixel-checked. Never tell anyone it is live before fresh-git + real-browser proof.

Done when: U3-U7 live, pixel + real-browser verified.

Single owner: d692505e owns the player.js merge; second slot = its independent reviewer, then the U3-U7 publisher.

CPU-heavy: renders/browsers go through the shared slots (Blender lock, one browser). Never loop a capture.

## Rulings this brief carries (each with its source and its check)

- **R-SYSTEM** — We optimise the video AND how it is produced. Lane output counts only if it travels PDF → extracted assets (kind by need) → JSON scene/beat → generic compiler, so each asset can be swapped or A/B'd without disturbing its scene. Whole-panel plates, baked frames or video-specific compiler code do not count as output even if they reach the screen. _Source:_ Hadi 2026-12-20 01:51: "it's the video plus how it's being produced. Both of those is what you are optimizing for.". _Check:_ Reviewer fails any output that is a whole-panel plate, a baked frame, or compiler code naming this video; report lists the asset ids and JSON nodes it touched.
- **R-LIVE** — Live gets only reviewed, checker-clean builds; pixel-check and real-browser check before telling anyone it is live; never publish staging U1–U2 vignettes (taste change = A/B). _Source:_ Hadi 2026-12-19 17:29, 18:54; G/video_build/LIVE_COMPILE_PATH.md. _Check:_ LIVE_LOG line carries pixel + browser evidence.
- **R-AB** — Units scored 95 (U1, U2) change only through in-video A/B scene regions with the three-circle control; objective fixes applied, taste goes to A/B; never separate A/B links. _Source:_ Hadi 2026-12-19 21:11, 23:08, 23:11 (FB/HADI-AB-IN-PLAYER-UX-20261219-2308.md). _Check:_ No direct edits to U1/U2 main JSON outside A/B regions.
- **R-NONMAKER** — Every build, asset batch or PDF version is reviewed by a non-maker within 30 min; never self-pass; a gate pass that looks wrong is a FAIL. _Source:_ Hadi 2026-12-16 21:41; G/review_line/REVIEWER_BRIEF.md. _Check:_ Verdict file reviewer id differs from maker id.
- **R-ONEOWNER** — One owner per unit+layer; check the running workers before starting; staging (muse/sz-next) has one writer at a time; land as one batched commit and verify in fresh git. _Source:_ AGENTS.md GitHub section; Hadi 2026-12-17. _Check:_ Worker report names its commit and fresh-fetch check.
- **R-RIGHTFIRST** — Settle the correct form, inputs and gate before producing; no garbage to fix later; a flawed batch is deleted whole and redone under a new gate. _Source:_ Hadi 2026-12-17 16:56, 14:52. _Check:_ Brief names its gate before the first output.

## Every worker in this lane

- Before starting: list running workers / claims; if this unit+layer item is owned, take a different item or stop and say so.
- Scratch under ~/workspace/scratch/<lane>/, never /tmp for anything later steps need. No GitHub writes except the batched landing path (one Trees-API commit via plans/context/jobcommit.py), verified in fresh git.
- Report: items finished (ids, files), review state, what is blocked and why, landed vs queued. Queued is not landed.

- R-BLENDER-FACTORY (Hadi 05:13): computer-space arrows = one shared Blender arrow family via the arrow factory, continuous camera; images only face-on. See RULINGS.md.
- Arrow factory: submit computer-space arrow/origin/grid/joiner shots as ONE JSON spec (continuous camera, halo, distance reveal) via `hidden_files/assets_line/arrow_factory/factory.py submit <spec.json> --prio <prio>`; format + rules in `hidden_files/assets_line/arrow_factory/FACTORY.md`; never start Blender yourself for factory work.

- R-ENTRY-FRAME (Hadi 14:07): capture the real-player frames where every asset you add/change is on screen and check it looks as intended; read its JSON animation + camera over its window; attach frames. R-U1U5-FIRST: U1–U5 first; U6+ assets/reviews only.

- **TIMING (R-JOB-TIMING, Hadi 2026-12-20 14:34):** append one start and one end line per step to `hidden_files/orchestration/timing/<your-job-id>.jsonl` — `{"ev":"start"|"end","step":"<step>","type":"<job type, e.g. asset_swap_2d, asset_create_blender, json_beat_edit, vb_gate, build_review, blender_queue_wait, staging_landing, live_publish, pdf_version, pdf_review>","kind":"active"|"wait","t":"<ISO with offset>","job":"<id>"}` (helper: `python3 ~/workspace/goals/section-zero-polish-through-language-space/hidden_files/orchestration/sw.py <log> start|end <step> [active|wait] [note]`, add "type" by hand or name the step as the type). Waiting (Blender queue, capture lock, landing budget, review) is its own step with kind "wait". `orchestration/job_times.py` turns these into JOB_TIMES.json, which drives ETAs and worker counts.
