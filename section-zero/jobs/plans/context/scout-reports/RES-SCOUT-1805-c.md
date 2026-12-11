# RESOURCE SCOUT (c) — GitHub only — RES-SCOUT-1805 re-run, 2026-12-11 18:25–18:30 EST

Re-run: run 11 completed its GitHub search but the list was lost at timeout. All 9 items below re-verified by opening the file on branch `section-zero/opening-1d` (head 2b5818d2) via gh.py. Deduped against RESOURCES.md R-001–R-164. Cite counts = beat files under plans/context/B*.md naming the exact path (generic tokens excluded).

## 1. section-zero/AGENTS.md (opening-1d) — 19,419 B
Direction instructions for the whole video (DOC may cite direction decisions from it; never direction.json, R-145 old 1D build). DOC/H all beats, ARC all. Cites: 0 (distinctive token `section-zero/AGENTS` in 0 beat files; generic `AGENTS.md` matches 86 files but those are per-package files).
Instruction: "DOC/H all beats: also read section-zero/AGENTS.md (opening-1d) for direction decisions."

## 2. section-zero/direction/void/purpose-and-text/ (README.md, notes.py, purpose_scene.py, tour.py, fleet.py, higher.py, render.py, assemble.py, verify.py)
Boatness + purpose package beyond R-143 (speech.json only). Beat 45 narration after frame 9136; picture changes frame 9069; film cell expands at constant rate across 68-frame dot hold; fleet.py generates wireframe assets + boatness word asset. CODE/S B049–B058, ARC-5/6/7/8. Cites: 0.
Instruction: "CODE B049–B058: also read direction/void/purpose-and-text/purpose_scene.py + notes.py (boatness word asset, film-cell expansion from frame 9069)."

## 3. section-zero/direction/void/filmstrip/ (README.md, notes.py, render.py, depth_review.py, assemble.py, verify.py)
Two snapshots + boatness. Entry rule: actual dot plate on first new frame; film cell expands geometrically from within the dot, never opacity alone; one film cell per recalled snapshot with transparent sprocket openings; register live vectors to the photograph before peeling background. MP4 review starts 7 s before frame 9137. CODE/C B049, ARC-5. Cites: 0.
Instruction: "CODE/C B049: also read direction/void/filmstrip/README.md + notes.py (entry rule + snapshot film-cell recipe, frames 9137+)."

## 4. section-zero/direction/void/beat-45/ (beat.json, notes.py, review.json, scene.py, assemble.py, verify.py)
ChatGPT beat 45 = photo recovery + dial line ("On the cutter or the houseboat, a dial marked in knots…"), 5:04.567–5:09.967, 162 frames at 30 fps, status "for Hadi's review"; notes.py builds Beat-45-production.pdf; beat.json carries per-word seconds + voice_request id. CODE/C B049, ARC-5. Cites: 0.
Instruction: "CODE/C B049: also read direction/void/beat-45/beat.json + notes.py (word timings, production PDF recipe)."

## 5. section-zero/direction/void/shared-direction-first-three/ (README.md, notes.py, render.py, world.json, verify.py, verify_entry.py, verify_origin.py)
Revised order beats 45–47: 45 recovers the two-number photograph, 46 adds speed, 47 asks what boats share and stops on the original radial pose. Picture grows linearly from frame 9069 (5:02.300); narration handoff frame 9137. CODE/S B049–B051, ARC-5/6. Cites: 0.
Instruction: "CODE/S B049–B051: also read direction/void/shared-direction-first-three/README.md + notes.py (beats 45–47 revised order, 9069/9137 anchors)."

## 6. section-zero/direction/void/scene-choices/ (README.md, boards.py, render_options.py)
Computer-entry visual review. Hadi requested continuity with the workshop diagram; review first interior map beside last tabletop view; preserve origin, handedness, relative directions, colors, low houseboat/cutter pair. The three boards are studies awaiting Hadi's selection; locked film ends on centered dot 5:04.567. README links Drive PDF + scene A/B/C jpgs. S/C B048–B049, ARC-4/5. Cites: 0.
Instruction: "S/C B048–B049: also read direction/void/scene-choices/README.md (three entry boards awaiting Hadi's pick — studies, not footage)."

## 7. section-zero/direction/editable-cut/README.md + scenes/workshop-layers-01..15+.json
Reconstruction review player (12:16.033, 30 fps, index.html). Beats 036–047 editable as independent layers (camera, backdrop, table, tray, ceramic boats, projected grid, arrows, nameplates, snapshot inserts, narration, score); scenes/ JSONs hold visual layers + animation tracks. C/S B036–B047, ARC-3/4/5. Cites: 0 for README/scenes (review-*.json covered R-024/093/094).
Instruction: "C/S B036–B047: also read direction/editable-cut/README.md + scenes/workshop-layers-*.json (layer + animation tracks per beat)."

## 8. section-zero/direction/full-review/README.md
Review assembly. Three Drive exports as source media (opening 9137 frames, houseboat-to-house 4539 frames, five direction revisions from frame 4551); build.py + audio_pass.py; recognition.json + spec.json beside render scripts. DOC/S all beats (assembly method). Cites: 0 (timeline/restored-review/cont-script covered R-023/026/141).
Instruction: "DOC/S all beats: also read direction/full-review/README.md (assembly sources + build method) before citing a full-review script."

## 9. section-zero/qa/beat-02-cumulative-approval.json (464 B)
Cumulative approval record for B002. DOC B002, ARC-1. Cites: 0 (R-102 mentions it as a sibling only).
Instruction: "DOC B002: also read section-zero/qa/beat-02-cumulative-approval.json (cumulative approval; sibling of R-099/R-102 locks)."

## UNVERIFIED — do not register
- finishing-table.md (prior run's item): NOT FOUND on opening-1d in section-zero/, section-zero/direction/, direction/void/*, direction/final-editable/ (recursive trees grep empty). Path unknown — possibly another branch or a filename variant (full-review has finish_*.py, no finishing-table.md). Needs a targeted search; do not register from memory.

## Coverage
ARC steps served: 1, 3, 4, 5, 6, 7, 8 + all-beats items (1, 8). Emptiest steps hit: ARC-5/6/7/8 (computer + boatness + purpose), ARC-4 (3D/entry), ARC-3 (2D). All 9 items 0 cites in beat files.
