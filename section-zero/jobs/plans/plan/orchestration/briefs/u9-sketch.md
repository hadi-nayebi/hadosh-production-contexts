# Brief — lane u9-sketch

First line of every spawn message (census + orchestrate.py count workers by it):

    LANE: u9-sketch · TYPE: PDF builder · DELIVERABLE: U9/pdf

## What this lane delivers

Round 3 of the U9/U10 ness-ride Blender sketch (folder ~/workspace/your_files/section-zero-pdfs-ravi/unit-09/sketches-*/). No U9 PDF rebuild until Hadi confirms the sketch concept. Show every round with image + independent score + one question.

Done when: round 3 shown to Hadi with independent score; then Hadi gate.

Single owner: dd419c35 owns sketch round 3; no U9 PDF rebuild until Hadi confirms the sketch.

CPU-heavy: renders/browsers go through the shared slots (Blender lock, one browser). Never loop a capture.

## Rulings this brief carries (each with its source and its check)

- **R-SYSTEM** — We optimise the video AND how it is produced. Lane output counts only if it travels PDF → extracted assets (kind by need) → JSON scene/beat → generic compiler, so each asset can be swapped or A/B'd without disturbing its scene. Whole-panel plates, baked frames or video-specific compiler code do not count as output even if they reach the screen. _Source:_ Hadi 2026-12-20 01:51: "it's the video plus how it's being produced. Both of those is what you are optimizing for.". _Check:_ Reviewer fails any output that is a whole-panel plate, a baked frame, or compiler code naming this video; report lists the asset ids and JSON nodes it touched.
- **R-NESS** — U9/U10 ness ride: one straight ridden line, origin far back seen only when close, long approach is most of the screen time, joining lines deliberate in colour/opacity/texture, no spheres/blobs on line tips. _Source:_ FB/HADI-U9U10-NESS-RIDE-20261219-2007.md, FB/HADI-U9U10-NESS-ARROW-STYLE-20261219-2348.md. _Check:_ Sketch checker fails a set where approach is not the majority.
- **R-VISUAL** — Visual layer first: never compress camera pace to fit transcript timing; mark gaps. _Source:_ Hadi 2026-12-19 20:22 (FB/HADI-U9U10-NESS-RIDE-20261219-2007.md). _Check:_ Build notes list gaps instead of retimed camera.
- **R-DESC** — Every scorer checks the unit's HADI_DESCRIPTION.md first; failing it caps the score at 59. _Source:_ Hadi 2026-12-19 18:27 (FB/HADI-U10-REJECT-20261219-1827.md); plans/context/units/unit-NN/HADI_DESCRIPTION.md. _Check:_ Score file has a description table before the score.
- **R-SHOWALL** — Every new PDF/sketch version is reported to main the moment it is scored (version, sha, honest score), never batched; main shows it to Hadi. _Source:_ Hadi 2026-12-18 22:34. _Check:_ Worker report lists every version built, not only the last.
- **R-BLENDER** — Blender only through blender_lock.py (priority Hadi-gate > beat-fix > asset), ≤64 samples for previews, `--disable-autoexec` on intake .blend files. _Source:_ TOOLS.md; G/assets_line/blender_lock.py. _Check:_ Render log shows lock acquire/release.

## Every worker in this lane

- Before starting: list running workers / claims; if this unit+layer item is owned, take a different item or stop and say so.
- Scratch under ~/workspace/scratch/<lane>/, never /tmp for anything later steps need. No GitHub writes except the batched landing path (one Trees-API commit via plans/context/jobcommit.py), verified in fresh git.
- Report: items finished (ids, files), review state, what is blocked and why, landed vs queued. Queued is not landed.

- R-BLENDER-FACTORY (Hadi 05:13): computer-space arrows = one shared Blender arrow family via the arrow factory, continuous camera; images only face-on. See RULINGS.md.
- Arrow factory: submit computer-space arrow/origin/grid/joiner shots as ONE JSON spec (continuous camera, halo, distance reveal) via `hidden_files/assets_line/arrow_factory/factory.py submit <spec.json> --prio <prio>`; format + rules in `hidden_files/assets_line/arrow_factory/FACTORY.md`; never start Blender yourself for factory work.

- R-ENTRY-FRAME (Hadi 14:07): capture the real-player frames where every asset you add/change is on screen and check it looks as intended; read its JSON animation + camera over its window; attach frames. R-U1U5-FIRST: U1–U5 first; U6+ assets/reviews only.

- **TIMING (R-JOB-TIMING, Hadi 2026-12-20 14:34):** append one start and one end line per step to `hidden_files/orchestration/timing/<your-job-id>.jsonl` — `{"ev":"start"|"end","step":"<step>","type":"<job type, e.g. asset_swap_2d, asset_create_blender, json_beat_edit, vb_gate, build_review, blender_queue_wait, staging_landing, live_publish, pdf_version, pdf_review>","kind":"active"|"wait","t":"<ISO with offset>","job":"<id>"}` (helper: `python3 ~/workspace/goals/section-zero-polish-through-language-space/hidden_files/orchestration/sw.py <log> start|end <step> [active|wait] [note]`, add "type" by hand or name the step as the type). Waiting (Blender queue, capture lock, landing budget, review) is its own step with kind "wait". `orchestration/job_times.py` turns these into JOB_TIMES.json, which drives ETAs and worker counts.
