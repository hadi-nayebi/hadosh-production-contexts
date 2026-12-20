# Brief — lane u8-assets-build

First line of every spawn message (census + orchestrate.py count workers by it):

    LANE: u8-assets-build · TYPE: Asset builder · DELIVERABLE: U8/assets

## What this lane delivers

Build U8 asset rows from ~/workspace/goals/section-zero-polish-through-language-space/hidden_files/assets_line/ASSET_NEEDS-U8.json (kind_need/kind_verdict/kind_reason per row) against the accepted structure of U8 PDF v38 (~/workspace/your_files/section-zero-pdfs-ravi/unit-08/unit-08-ravi-v38.pdf, Hadi passed U8 at 80 on v31; cleanup only). Read ~/workspace/goals/section-zero-polish-through-language-space/hidden_files/assets_line/ASSET_BRIEF.md and NOTE-asset-kind-for-CP1.md first. P1 handover is a 3D render of the 13 arrows + origin + halo at the U7 camera (old plate only as seam target); word tags stay 2D but pin to 3D arrow tips every frame. If the U8 asset owner is running, take only rows it hands you (disjoint), never the same row. Every finished batch goes to ~/workspace/goals/section-zero-polish-through-language-space/hidden_files/assets_line/review_queue/ as one request file per row, for a non-maker.

Done when: every ASSET_NEEDS-U8.json row built and review-passed.

Single owner: d06ca89f owns U8 assets; extra builders take disjoint needs rows it hands out.

CPU-heavy: renders/browsers go through the shared slots (Blender lock, one browser). Never loop a capture.

## Rulings this brief carries (each with its source and its check)

- **R-SYSTEM** — We optimise the video AND how it is produced. Lane output counts only if it travels PDF → extracted assets (kind by need) → JSON scene/beat → generic compiler, so each asset can be swapped or A/B'd without disturbing its scene. Whole-panel plates, baked frames or video-specific compiler code do not count as output even if they reach the screen. _Source:_ Hadi 2026-12-20 01:51: "it's the video plus how it's being produced. Both of those is what you are optimizing for.". _Check:_ Reviewer fails any output that is a whole-panel plate, a baked frame, or compiler code naming this video; report lists the asset ids and JSON nodes it touched.
- **R-KIND** — Asset kind is decided by need: 3D/Blender when seen from several angles, under a moving camera, or persistent across beats; 2D when always face-on; 2.5D only for flat things in a moving camera; whole-panel plates never the film asset when the panel holds a 3D object. Each needs row records the beats that prove its kind. _Source:_ Hadi 2026-12-19 17:50, 2026-12-20 00:42; G/assets_line/ASSET_BRIEF.md "Asset kind is decided by need". _Check:_ Reviewer fails any needs row whose `kind_reason` is "file existed" or empty.
- **R-REUSE** — Reuse existing assets, especially early units; never remake what exists; new assets in stable units match the existing look. _Source:_ Hadi 2026-12-19 15:22 and 21:11 (FB/HADI-U1U2-95-ABTEST-20261219-2111.md). _Check:_ Reviewer compares against existing registry entry and look of neighbouring beats.
- **R-U8SHAPE** — U8: whole sphere only at opening and climb-out; middle is ISS-altitude low flight; points rise and bend seen from altitude; ends at the 13 then the U5 reveal; last five keep the language fan over English; no sphere on the English arrow tip. _Source:_ Hadi 2026-12-19 13:31, 18:23. _Check:_ Reviewer checks these per beat against PDF v38.
- **R-BLENDER** — Blender only through blender_lock.py (priority Hadi-gate > beat-fix > asset), ≤64 samples for previews, `--disable-autoexec` on intake .blend files. _Source:_ TOOLS.md; G/assets_line/blender_lock.py. _Check:_ Render log shows lock acquire/release.
- **R-NONMAKER** — Every build, asset batch or PDF version is reviewed by a non-maker within 30 min; never self-pass; a gate pass that looks wrong is a FAIL. _Source:_ Hadi 2026-12-16 21:41; G/review_line/REVIEWER_BRIEF.md. _Check:_ Verdict file reviewer id differs from maker id.
- **R-ONEOWNER** — One owner per unit+layer; check the running workers before starting; staging (muse/sz-next) has one writer at a time; land as one batched commit and verify in fresh git. _Source:_ AGENTS.md GitHub section; Hadi 2026-12-17. _Check:_ Worker report names its commit and fresh-fetch check.
- **R-RIGHTFIRST** — Settle the correct form, inputs and gate before producing; no garbage to fix later; a flawed batch is deleted whole and redone under a new gate. _Source:_ Hadi 2026-12-17 16:56, 14:52. _Check:_ Brief names its gate before the first output.

## Every worker in this lane

- Before starting: list running workers / claims; if this unit+layer item is owned, take a different item or stop and say so.
- Scratch under ~/workspace/scratch/<lane>/, never /tmp for anything later steps need. No GitHub writes except the batched landing path (one Trees-API commit via plans/context/jobcommit.py), verified in fresh git.
- Report: items finished (ids, files), review state, what is blocked and why, landed vs queued. Queued is not landed.

- R-CONTINUITY (Hadi 2026-12-20 04:24): the same object stays one asset (one Blender source if 3D, same local centre) across beats/scenes/units; reviewers fail jumps in centre, scale or shape at seams. See ../RULINGS.md.

- R-BLENDER-FACTORY (Hadi 05:13): computer-space arrows = one shared Blender arrow family via the arrow factory, continuous camera; images only face-on. See RULINGS.md.
- Arrow factory: submit computer-space arrow/origin/grid/joiner shots as ONE JSON spec (continuous camera, halo, distance reveal) via `hidden_files/assets_line/arrow_factory/factory.py submit <spec.json> --prio <prio>`; format + rules in `hidden_files/assets_line/arrow_factory/FACTORY.md`; never start Blender yourself for factory work.

- R-ENTRY-FRAME (Hadi 14:07): capture the real-player frames where every asset you add/change is on screen and check it looks as intended; read its JSON animation + camera over its window; attach frames. R-U1U5-FIRST: U1–U5 first; U6+ assets/reviews only.

- **TIMING (R-JOB-TIMING, Hadi 2026-12-20 14:34):** append one start and one end line per step to `hidden_files/orchestration/timing/<your-job-id>.jsonl` — `{"ev":"start"|"end","step":"<step>","type":"<job type, e.g. asset_swap_2d, asset_create_blender, json_beat_edit, vb_gate, build_review, blender_queue_wait, staging_landing, live_publish, pdf_version, pdf_review>","kind":"active"|"wait","t":"<ISO with offset>","job":"<id>"}` (helper: `python3 ~/workspace/goals/section-zero-polish-through-language-space/hidden_files/orchestration/sw.py <log> start|end <step> [active|wait] [note]`, add "type" by hand or name the step as the type). Waiting (Blender queue, capture lock, landing budget, review) is its own step with kind "wait". `orchestration/job_times.py` turns these into JOB_TIMES.json, which drives ETAs and worker counts.
