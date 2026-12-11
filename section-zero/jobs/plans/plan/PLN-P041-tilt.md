# PLN-P041 — B021 tilt + sticker→3D rise: re-plan (instruction doc)

- Job J0063 (PLAN), written 2026-12-11 02:27–02:58 EST by the P041 PLAN worker.
- Upstream docs: `plans/B021-025.md` (v2.2/v2.3: F1, F9, F10, rows #10/#10a/#10b/#16/#16b), `plans/execute/HANDOFF-P001.md`, `plans/condensed/CND-2.md` §4–6, J0041 outputs in `plans/jobs/J0041-tilt16b/`.
- Downstream jobs: **P058** = P041-T tool, **P059** = P041-R renders, **P060** = P041-E JSON + proxy (EXECUTE), **P061** = P041-V VERIFY. All four are listed in `plans/QUEUE.md`.
- Evidence for every number here: `plans/jobs/J0063-p041-plan/` (scripts `p041_*.py`, proxy renders `tA/tB`, `p041_stickers_vs_3d.jpg`).

## 1. What is live and what is wrong (128.0–129.73 s, the B021 tilt)
Live is v31+ (fd2c6e7). The B021–025 label, yacht and pulse fixes are live. The tilt itself is still ChatGPT's:
- 14 double-image frames (127.5–130.5): sticker cards and baked ghost boats over the 2D stills (CND-2 §4).
- Luma step −4.2 at 128.0, and ±5 per 0.133 s inside the move. Target ≤ 2.5.
- Two room plates overlap for 0.3 s.
- **New finding (this plan):** the live `tilt-pose` keys are measured, not eased. Tray speed per 30 fps frame jumps 5.2 → 11.5 → 12.0 → 5.1 px. That is stop-start motion and a never-copy defect. Peak 12 px/frame against our 6 px/frame camera standard (B021-025 #13).
- Tag drifts ≈0.4 px/frame with the camera (CND-2).

## 2. Measured facts this plan rests on (J0063, today)
| question | measured | how |
|---|---|---|
| Can fewer tray keys + warp replace renders? | **Barely.** Best-fit homography from the nearest key: 41 keys → max error 1.00 px; 21 keys → 1.91 px; 9 keys → 5.3 px. The tray is a 3-D dish (rim 0.22 high), so a planar warp leaves parallax. | `p041_warp.py` on `tiltcam16b.K_of` + tray mesh |
| How many tray views does the new eased camera truly need? | **26 of the 29 missing grid stills** (frames ≤ 0.5 px error at slow speeds, ≤ 1.0 px above 3 px/frame). Worst frame 0.91 px. Only 13, 16 and 40 are skippable. | `p041_grid.py` |
| Per-frame stills without warping | 48 new stills at 0.5 px, 40 at 1.0 px | `p041_nowarp.py` |
| Cost of one tray still (Cycles 24 spp, current recipe) | **1:46** render under normal load (test A) | heavy lane, 02:39–02:41 |
| Cheaper recipe: 8 spp + OIDN denoise | **1:33**. On this 1.5-CPU VM OIDN costs ~60 s, so almost no saving. Matches tray-00 (mean luma +0.08, MAD 1.34). | test B |
| Grain between two 24 spp renders of one pose | MAD 1.78 per pixel, 8-px block p99 0.60 levels: fine grain only, no low-frequency flicker | A vs tray-00 |
| Luma between neighbouring new stills | tray max step 0.03, book 0.39 levels (target ≤ 2.5) | `raw/tray-00..11`, `book-00..36` |
| Room, guide, tray shadow | Each is ONE source image re-projected through the table plane (`make_room16b.py`, `make_flat16b.py`), so pose i is an exact homography of pose 0 | code read |
| Eased camera on screen arc length | smoothstep over 128.000–129.733 s: peak **5.90 px/frame**, monotone up then down, no dips | `p041_arc.py` |
| Sticker art vs ceramic models | Different designs (e.g. sticker galleon ≠ ceramic galleon), side illustrations vs a high 3-D view: no shared silhouette, no shared geometry | `p041_stickers_vs_3d.jpg` |

**Conclusion.** "Fewer key stills" saves only 3 tray renders, about 5 min. The real savings and fixes come from:
- turning 123 room/flat images into 3 images + one warp each;
- not needing boat views before the flip;
- proxies first;
- one still per heavy hold.

I render all 29 missing grid stills, not 26. The set then stays uniform and independent of the time curve, so a later retime (time-insert, curve tweak) never needs new renders.

## 3. Decisions (objective, no Hadi question)
**D1 — One camera, one pose table.** A pose table maps each 30 fps frame 3840–3892 (128.000–129.733 s) to p via **smoothstep on the tray's screen arc length**, with K(p) from `tiltcam16b.K_of`.
- Standard: ease in/out on arc length, so screen speed follows the ease curve (Thomas & Johnston, slow-in/slow-out; constant-velocity reparametrisation is standard in camera animation).
- Same start, end and duration as live, so nothing else retimes.
- The table is a decision, so it lives in JSON: `tracks.tilt-pose` gets per-frame keys plus a `why` naming the curve. The generator script is kept in the job folder.

**D2 — Planar layers = one image + one warp (2.5-D camera projection, the standard for flat plates).**
- Root `warps.tilt-table`: plane z = 0, 53 mats, one per frame of the pose table. Used by:
  - the room plate: single `room-clean-55`, which is already still 0;
  - the guide cards;
  - the tray shadow.
- `warps.tilt-trayfloor`: the tray floor plane at its real height. Used by:
  - the 1-D stickers and their shadows before the flip;
  - `coordinate-tags/*`;
  - the tray labels (P048's handwritten labels follow it too).
- Effects: no second room plate ever (overlap 0 by construction), no switching, no luma step from plates. Tag error vs tray is limited only by the floor-plane fit.
- J0041's 41 room plates and 82 flat images become **verification references**, not assets.

**D3 — 3-D objects = rendered views on the 41-pose grid, shown with warp-to-frame, no cross-fade.**
- Tray: 12 done + 29 to render. Book: 37 done + 4 to render. Boats: only the poses after their flip (§D4).
- New generic player option `views.interpolate = "warp"`:
  - shows ONLY the nearest still, warped toward the frame pose by its existing per-still H (the same maths as "blend");
  - never two stills at once, so no double image and no judder from repeated stills at the slow ends.
- Generic, reusable, a few lines: P041-T.
- Fallback if P041-T fails review: `interpolate` off (nearest still). That leaves ≤ 1 px switch steps at mid-speed, which verify must measure.

**D4 — #10 sticker→3-D = "lift and flip" card turn, swapping faces at edge-on.**
- Why not a morph or match-move: there is no shared topology and no shared silhouette. A silhouette match-move is impossible, and a 2-D morph would smear.
- The standard: when two forms cannot be matched, hide the switch inside a motion where neither form is readable:
  - Dmytryk's "cut on movement" (*On Film Editing*, 1984);
  - Murch, *In the Blink of an Eye* (2001), on concealing the edit in action;
  - in motion graphics, the card-flip face swap at 90°, where only the edge is visible.
- Thomas & Johnston (*The Illusion of Life*, 1981) give the anticipation, follow-through and slow-in/out used below.
- It meets Hadi's material rule: the stickers "rise with the camera at B021 into 3D forms" (story.rules, 2026-12-10 20:43).
- It meets F1: no frame shows a sticker and its 3-D version both above 10 % opacity × visible area.

Per boat (local timing; stagger canoe +0, yacht +2 frames, galleon +4 frames = 67/133 ms):

| t (scene s) | what | JSON |
|---|---|---|
| 128.000–128.067 | anticipation: sticker scale 1 → 0.98 | sticker node `scale` |
| 128.067–128.500 | **rise with the camera**: scale 0.98 → 1.06; shadow offset +6 px, softer, opacity ×0.6 | sticker + shadow, ease-out |
| 128.500–128.633 | flip out: `turn` 0 → 90° (4 frames, ease-in); its shadow `stretchX` cos-matched | sticker `turn`, shadow `stretchX` |
| **128.633** | **swap at edge-on** (frame 3859): sticker opacity 1 → 0, 3-D views node 0 → 1 on the same frame | opacity step keys |
| 128.633–128.800 | flip in: 3-D views `turn` 90 → 0° (5 frames, ease-out); 3-D shadow `stretchX` 0 → 1 | views `turn`, shadow |
| 128.800–129.100 | land and settle on the tray: 2 % overshoot, 3-D contact shadow tightens; position = the 2-D target ± 2 px | follow-through |

The camera peaks at ~128.87 s, so the swap sits in the fast part of the move: cut on action. The `turn` and `stretchX` properties already exist in `player.js`, so no player change is needed for D4. The live "numbers" pulse peaks at 127.79 s, before the rise, on a tag at rest.

**D5 — Render recipe unchanged** (Cycles 24 spp, no denoise, threads 2, transparent, same .blend files and scripts). The 12 tray and 37 book stills done stay consistent, and tray-00 equals the 1-D frame. **One still per heavy hold** (1:46 < 120 s). Boats: ~20 renders per hold (≈4.5 s each).

**D6 — Proxies first.** A full proxy set (50 % resolution, 8 spp, no denoise ≈ 10 s/still, same names and rects ×2) drives the JSON and a review proxy BEFORE the finals land. Finals then swap in one-for-one (same file names, same rects).

## 4. Execution list
Branch `muse/sz-b021-tilt` from live head (rebase on P048 if it has merged; lock b021-025 + root + b016-020). New assets go to `system/scenes/assets/opening/muse/b021-025/J####-tilt/`. Every row logs TIMINGS with the real clock.

| # | job | what (exactly) | lane / lock | estimate (median source) |
|---|---|---|---|---|
| T1 | P041-T | `player.js` views: add `interpolate:"warp"` (nearest still only, warped by `mix3(I,H,a)` or `mix3(inv(H),I,1−a)`, switch at a = 0.5; no cross-fade; cumulative follow-warp unchanged). Document in the header comment. | branch `muse/sz-tool-viewswarp` | TOOL 3:13 (n=15) + identity CHK 2:00 (n=75) ≈ 5–8 min |
| T2 | P041-T | identity: 10 frames B001–035 md5-identical old vs new player (warm_png); unit scene: 3 stills + H, sampled a = 0.25/0.49/0.51/0.75 shows one image only | fast lane | CHK 2:00 |
| R1 | P041-R | tray stills grid 12–40 (29), `run_tray.sh` changed to ONE still per hold, resumable (skips existing) | heavy, 29 holds ≈ 1:46 each | 29 × 1:46 ≈ **51 min** render (measured test A); wall depends on queue |
| R2 | P041-R | book stills 37–40 (4) in one hold | heavy | 4 × ~12 s ≈ 1 min (J0041 BL-S rows 7–14 s/still) |
| R3 | P041-R | boats #10a: canoe, ceramic galleon, J0014 ceramic yacht; grid poses ≥ the first pose after 128.633 s (from the pose table, ≈ idx 14–40, ~27 poses) × (boat + shadow pass), `boat_bl.py` with `place_boats.py` (2-D target positions) | heavy, ~20 renders per hold | 27 × 3 × 2 × ~4.5 s ≈ **12 min** (J0041 rows 01:22–01:26: ~4 s/pass) |
| R4 | P041-R | proxies for R1+R3 first (50 %, 8 spp), names `*-px`; then the finals | heavy | ≈ 29 × 10 s + 160 × 1.5 s ≈ 9 min |
| R5 | P041-R | crop to alpha bbox, record rect, webp q92 (finals and proxies) | none | IMG-C 1:00 per batch |
| E1 | P041-E | `pose_table.json` (53 frames: t, p, K, nearest grid index, fractional pose, warp error per frame); generator kept in job folder | none | TOOL 3:13 |
| E2 | P041-E | root `warps.tilt-table` + `warps.tilt-trayfloor` (53 mats each); room/guide/tray-shadow nodes → single image + `follow{warp}`; remove ChatGPT `cer-camera-*` room/tray stills and `teaching-handoff` cross-fade from 127.5–131 | root lock | JSON-M 4:30 (n=20) ×2 |
| E3 | P041-E | `tracks.tilt-pose` → per-frame keys from E1 (fractional grid index); tray, book and boat views nodes on it with `interpolate:"warp"` (proxies first) | root + b021-025 | JSON-M 4:30 ×2 |
| E4 | P041-E | stickers/tag/labels: `follow{warp:"tilt-trayfloor"}` from 128.0; sticker rise/flip keys per D4 (b016-020 sticker nodes + b021-025 views), stagger 0/2/4 frames; re-bind the 429f26c/930405f ceramic-yacht views (excluded in CND-2) to the new views node | b016-020 + b021-025 | JSON-M 4:30 ×3 |
| E5 | P041-E | validator 0/0/0, smoothness 0; review proxy 126–133 s (captions + header, PROXY ASSETS) → Drive review-clips; self-look at a contact sheet | fast lane / warm | RND-R 1:23 (n=53) + CHK 2:00 |
| E6 | P041-E | when R1/R3 finals land: swap `*-px` → finals (asset paths only), re-run E5 | — | JSON-1 + RND-R ≈ 3 min |
| E7 | P041-E | commit; EXE log `plans/execute/EXE-P041.md` with asset paths and the pose table | — | PUSH 0:42 |

Parallel: T1, R1–R4 and E1 start at once. E2–E5 need E1 and the proxies (R4). E3 needs T1 merged into the job branch (or the fallback). E6 needs R1/R3 finals. Total wall, assuming the FIFO queue is not crowded: ≈ 60–75 min, dominated by R1. Proxy review ready in ≈ 25–30 min.

## 5. Verification list (P041-V runs only this, plus the universal validator/identity checks)
| # | check | pass |
|---|---|---|
| V1 | validator / smoothness | 0/0/0, 0 |
| V2 | identity outside 127.4–131.2 s (10 frames, warm_png vs live head) | md5-identical |
| V3 | double image, 30 fps, 127.5–131.0 | **0 frames** with a sticker and its 3-D version both > 10 % (opacity × visible width from JSON sampling + visual sheet); was 14 |
| V4 | room plates | 0 frames with two room/tray plates > 10 % (one room node only); was 0.3 s overlap |
| V5 | luma | full-frame mean luma step ≤ 2.5 between 5 fps frames 127.5–131.0, and ≤ 1.0 between 30 fps frames; was −4.2 / ±5 |
| V6 | camera motion | tray-corner track: speed rises then falls once, peak ≤ 6.0 px/frame, no frame-to-frame speed change > 1.0 px/frame, no repeated frame while moving; was 12 px/frame with jumps |
| V7 | lock to tray | tag, labels and pre-flip stickers vs tray-floor features: error < 2 px every frame; tag at rest before 128.0 |
| V8 | warp error | per-frame tray warp error from the pose table ≤ 0.5 px where speed < 3 px/frame, ≤ 1.0 px elsewhere |
| V9 | flip | swap frame: sticker and 3-D width each ≤ 10 % of full; never both visible > 10 %; stagger 2/4 frames; landing within 2 px of the 2-D targets; the shadows obey the same rule |
| V10 | plate fidelity | warped room / guide / tray-shadow vs J0041 references (41 + 82): mean abs diff ≤ 2.0 levels, p99 ≤ 8 |
| V11 | legibility | tag and labels contrast ≥ 7:1 (floor 4.5) every readable frame; size per STANDARDS |
| V12 | phone + motion | 412×915 screenshots every 0.2 s from 127.0 to 132.0; 30 fps contact sheet; reviewer looks at every frame (no ghosting, no pops, no slide against the tray) |
| V13 | review proxy | 126–133 s with captions/header, BEFORE/AFTER against live, uploaded to Drive review-clips and watched in full |
| V14 | effectiveness | table: double frames 14 → 0, luma −4.2/±5 → ≤ 2.5, plate overlap 0.3 s → 0, peak speed 12 → ≤ 6 px/frame, tag drift 0.4 px/frame → < 2 px error |

PASS → integrate with a 🎬 card ("Beat 21: one smooth camera, stickers turn into 3-D") → CONDENSE. FAIL items become fixes; they don't block the items that pass.

## 6. Risks and notes for the executors
- **Heavy-lock leak found while planning (02:31–02:39):** the warm `review.py serve` restarted by J0067 inside a render_slot hold inherited fd 9, the heavy lock, and held it. Every heavy render was blocked about 8 min. J0063 restarted it outside render_slot at 02:39. Start the server only with fd 9 closed or outside render_slot. This needs a DISPATCH / review.py fix (flagged to Ravi).
- R1 is long only because Cycles costs about 4 s per sample on this VM. Don't change the recipe in the middle of the set (it would break consistency with stills 0–11 and with the 1-D frame).
- The yacht is the J0014/J0029 ceramic **motor** yacht (the model behind 429f26c/930405f, see HANDOFF-P001 #3). Executors confirm the .blend path from J0014's EXE log; never use ChatGPT's stretched sprites.
- IMG-C (n=2) and JSON-1 (n=4) medians are small-n. Treat those estimates as rough.
- P048 (handwritten tray labels, J0065) edits the same labels. E4 follows whatever label nodes are on live at rebase time and adds `follow{warp}` only.
- No ChatGPT or embedded code is run. Blender opens with `-Y`.
