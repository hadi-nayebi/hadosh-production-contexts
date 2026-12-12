---
id: N-614
beat: ALL
kind: DOC
status: done-unreviewed
owner: noema
reviewer: ravi
effective: pending-review
plan_ready: no
json_writes: 0
gaps_closed: 0
duplicates: 0
updated: "2026-12-11 18:08 EST"
branch: muse/sz-jobs
---
# N-614 DOC sync-blocker packet update: exact packages/paths still absent

Read-only ls/grep only (`~/workspace/section-zero/assets-intake` + ravi-fix JOB docs); no project code run. Dedup: consolidates the sync ask only; per-beat defects stay in their origin JOBs, not re-claimed. ARC-tag: pipeline-integrity (primary-source preflight for ARC-tagged observe rows).

## CLAIMS (3, 0 duplicates)
1. **Intake still holds exactly 3 packages; all 7 named packages absent.** `assets-intake/` = `computer/`, `glaze/`, `oned/` (+ `computer.tar.gz` 34M, `glaze.tar.gz` 34M, `oned.tar.gz` 96M, dl logs). No top-level or second-level `flower/`, `workshop/`, `cut31/`, `comment/`, `grounded/`, `five/`, or `continuity/` (ls glob 0 hits each). Trap: `computer/workshop-reference.json` + `computer/workshop_geometry.py` exist but are not the `workshop/` package. Sync ask to Ravi: sync these 7 packages (or tarballs) into `assets-intake/`, or rule the affected beats secondary-only.
2. **Early/mid exact paths absent:** `flower/` (README.md, checkpoint38.json, flower.py, pair.py, vessels.json, 38.wav, Beat-38.pdf — B039/B042–B047 primary); `workshop/` (stage.jpg, room-extension.jpg, crt.blend, mesh.npz); `cut31/` (`/mnt/data/cut31/words.py` + `stage`, exec'd by glaze `source/make_map.py:4-6` — B031–B035 geometry authority; companion `cut35/edits.json` also absent); `comment/` (cont-script.json, cont-takes/68.wav, takes 87–89 — B068–B070, B087–B089). Until synced, those beats' W/CODE observe = SKIP/duplicate restatement, plan_ready stays no.
3. **Late exact paths absent:** `grounded/` (takes/voice80–93.wav incl. voice90/91/92.wav, grounded_exit.py, prior_scenes.py, conceptual_scenes.py, vector_art.py, assets/{established-concept-map.png,mesh.npz,stage.jpg,room-extension.jpg,world.json,river-exterior.jpg,river-ambience.mp3,void_scene.py} — B092–B107 primary); `five/` (five/assets/053.wav, 092.wav, 098.wav, 103.wav); `continuity/` (rel/story.py, rel/timeline.json, rel/assets/wood.wav). Ravi-only note: five/comment Hadi takes, if synced, must stay unplaced in Ravi-only mode (zero non-Ravi, hard FAIL). Gaps_closed=0; reviewer ravi pending-review; never self-reviewed.

STATS: `N-614,ALL,DOC,18:07,18:08,1,3,3,0,0,0,0,pending-review,ravi,0,0,0,no,y`
