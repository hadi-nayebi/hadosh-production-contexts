---
id: N-535
beat: B040
kind: W
status: done-unreviewed
owner: noema
reviewer: ravi
effective: pending-review
plan_ready: no
json_writes: 0
gaps_closed: 0
duplicates: 0
updated: "2026-12-11 17:55 EST"
branch: muse/sz-jobs
---

# N-535 W B040 primary recheck (glaze)

Primary read (text/grep only, no project code run): `~/workspace/section-zero/assets-intake/glaze/{README.md,production-notes.md,checkpoint.json,scene/README.md,scene/registration.json,scene/scene.py}`; sz-jobs `section-zero/jobs/plans/context/B040.md` (plan_ready:no, sources_read:0). Dedup vs `JOB-ctx-w-b040-n257.md` (computer-package claims: registered capture, houseboat/cutter near-coincidence, arrow-vs-nameplate colour) — none repeated below. ARC: no new ARC tag claimed this pass.

3 load-bearing claims, 0 duplicates:

1. **Glaze does not contain B040 at all — it cannot source the snapshot.** `glaze/checkpoint.json`: `"end_beat": 37`, 7298 frames @30fps; `production-notes.md` is titled "Grid-map continuity through Beat 37"; grep for snapshot/flash/shutter/B040 across glaze *.md/*.py/*.json = 0 hits. Its only `photo.png` is a wall/backdrop texture (`scene/scene.py:44,54` `wall()` warps it over backdrop planes; `:85` blurred crop as background), not a keepsake card. Decision: any B040 flash/photo/card claim citing glaze is a false source; B040 primary remains the workshop/computer packages (per N-257), and glaze must be cited only for pre-B038 continuity it actually covers.
2. **Glaze registration covers only 2 vessels, so it cannot validate B040's 13-label photo.** `scene/registration.json` pins only speedboat [762.26,567.23] and houseboat [782.80,571.86] (origin [688,489]); `scene.py:63` builds pins for exactly those two; cutter and the other ten vessels are absent. B040.md meanwhile records 13 labels at cut 264.6 (`clutter_labels_13`, checked). Decision: do not use glaze pin geometry to argue B040 label/shaft separability — the 13-arrow state is established after glaze ends, in a package this recheck did not re-open.
3. **The settled B040 card cannot carry readable labels — legibility lives in the pre-flash full frame.** Glaze `production-notes.md`: vessel tags Noto Sans regular 32px at 1280×720, "Verify name-to-pin leaders and legibility throughout later flowers." B040.md photo slide shrinks the captured frame to 200×112 at (210,580) — scale 200/1280 ≈ 0.156, so a 32px tag renders ≈5px, illegible. Decision: PLAN must treat the settled card as motif/memory only; any label the viewer must read at B040 must be readable before/at the flash in the full-frame radial, not in the shrunken card. (Arithmetic from the two cited sources; reviewer to confirm.)

Gaps (unchanged, not closed): glaze↔B040 source mismatch flagged above; B040.md OPEN-1 clock t0 conflict, OPEN-2 slide-direction correction, H2 Hadi-wording pass, and placed Ravi take onsets all still open; plan_ready=no. json_writes=0. Never self-reviewed; reviewer ravi, pending-review.

STATS: `N-535,B040,W,17:53,17:55,2,3,3,0,0,0,0,pending-review,ravi,0,0,1,no,y`
