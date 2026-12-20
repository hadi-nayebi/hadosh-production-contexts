# Brief — lane ab-era

First line of every spawn message (census + orchestrate.py count workers by it):

    LANE: ab-era · TYPE: A/B worker · DELIVERABLE: U2/live

## What this lane delivers

U1/U2 scored 95 (not locked). One A/B at a time per unit, packaged inside the main video as a scene region with the three-circle control. Existing: AB-U2-1 (twice area B013-B016; repoint B root to era-clean stills) and U1 AB-1 (scene U1-S1, B001-B004) under ~/workspace/goals/section-zero-polish-through-language-space/hidden_files/video_build/ab/. A variant must be equal or better in every aspect. Report the exact seek time and a screenshot of the circles for main to show Hadi.

Done when: one A/B per 95 unit packaged in the main video and shown to Hadi.

Lane opens when: merged player with A/B circles is live (gate checked by orchestrate.py).

## Rulings this brief carries (each with its source and its check)

- **R-SYSTEM** — We optimise the video AND how it is produced. Lane output counts only if it travels PDF → extracted assets (kind by need) → JSON scene/beat → generic compiler, so each asset can be swapped or A/B'd without disturbing its scene. Whole-panel plates, baked frames or video-specific compiler code do not count as output even if they reach the screen. _Source:_ Hadi 2026-12-20 01:51: "it's the video plus how it's being produced. Both of those is what you are optimizing for.". _Check:_ Reviewer fails any output that is a whole-panel plate, a baked frame, or compiler code naming this video; report lists the asset ids and JSON nodes it touched.
- **R-AB** — Units scored 95 (U1, U2) change only through in-video A/B scene regions with the three-circle control; objective fixes applied, taste goes to A/B; never separate A/B links. _Source:_ Hadi 2026-12-19 21:11, 23:08, 23:11 (FB/HADI-AB-IN-PLAYER-UX-20261219-2308.md). _Check:_ No direct edits to U1/U2 main JSON outside A/B regions.
- **R-REUSE** — Reuse existing assets, especially early units; never remake what exists; new assets in stable units match the existing look. _Source:_ Hadi 2026-12-19 15:22 and 21:11 (FB/HADI-U1U2-95-ABTEST-20261219-2111.md). _Check:_ Reviewer compares against existing registry entry and look of neighbouring beats.
- **R-LIVE** — Live gets only reviewed, checker-clean builds; pixel-check and real-browser check before telling anyone it is live; never publish staging U1–U2 vignettes (taste change = A/B). _Source:_ Hadi 2026-12-19 17:29, 18:54; G/video_build/LIVE_COMPILE_PATH.md. _Check:_ LIVE_LOG line carries pixel + browser evidence.
- **R-NONMAKER** — Every build, asset batch or PDF version is reviewed by a non-maker within 30 min; never self-pass; a gate pass that looks wrong is a FAIL. _Source:_ Hadi 2026-12-16 21:41; G/review_line/REVIEWER_BRIEF.md. _Check:_ Verdict file reviewer id differs from maker id.

## Every worker in this lane

- Before starting: list running workers / claims; if this unit+layer item is owned, take a different item or stop and say so.
- Scratch under ~/workspace/scratch/<lane>/, never /tmp for anything later steps need. No GitHub writes except the batched landing path (one Trees-API commit via plans/context/jobcommit.py), verified in fresh git.
- Report: items finished (ids, files), review state, what is blocked and why, landed vs queued. Queued is not landed.

- R-BLENDER-FACTORY (Hadi 05:13): computer-space arrows = one shared Blender arrow family via the arrow factory, continuous camera; images only face-on. See RULINGS.md.
- Arrow factory: submit computer-space arrow/origin/grid/joiner shots as ONE JSON spec (continuous camera, halo, distance reveal) via `hidden_files/assets_line/arrow_factory/factory.py submit <spec.json> --prio <prio>`; format + rules in `hidden_files/assets_line/arrow_factory/FACTORY.md`; never start Blender yourself for factory work.

- R-ENTRY-FRAME (Hadi 14:07): capture the real-player frames where every asset you add/change is on screen and check it looks as intended; read its JSON animation + camera over its window; attach frames. R-U1U5-FIRST: U1–U5 first; U6+ assets/reviews only.

- **TIMING (R-JOB-TIMING, Hadi 2026-12-20 14:34):** append one start and one end line per step to `hidden_files/orchestration/timing/<your-job-id>.jsonl` — `{"ev":"start"|"end","step":"<step>","type":"<job type, e.g. asset_swap_2d, asset_create_blender, json_beat_edit, vb_gate, build_review, blender_queue_wait, staging_landing, live_publish, pdf_version, pdf_review>","kind":"active"|"wait","t":"<ISO with offset>","job":"<id>"}` (helper: `python3 ~/workspace/goals/section-zero-polish-through-language-space/hidden_files/orchestration/sw.py <log> start|end <step> [active|wait] [note]`, add "type" by hand or name the step as the type). Waiting (Blender queue, capture lock, landing budget, review) is its own step with kind "wait". `orchestration/job_times.py` turns these into JOB_TIMES.json, which drives ETAs and worker counts.
