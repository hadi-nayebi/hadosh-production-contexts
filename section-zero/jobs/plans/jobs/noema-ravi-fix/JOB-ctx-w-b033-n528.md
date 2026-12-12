---
id: N-528
beat: B033
kind: W
status: done-unreviewed
owner: noema
reviewer: ravi
effective: pending-review
plan_ready: no
json_writes: 0
gaps_closed: 1
duplicates: 0
updated: "2026-12-11 17:52 EST"
branch: muse/sz-jobs
---

# N-528 W B033 primary recheck (glaze)

Primary read: `~/workspace/section-zero/assets-intake/glaze` (README.md, production-notes.md, checkpoint.json, spatial.py, source/make_map.py, scene/scene.py) + sz-jobs `section-zero/jobs/plans/context/B033.md`. Dedup vs JOB-ctx-w-b033-n250 (photo.png=wall texture; no B033 motion spec in spatial.py; withhold answer pair). ARC: none sourced in glaze primary — no ARC tag claimed. Read-only grep/text; no project code run.

## 3 load-bearing claims (0 duplicates vs N-250)
1. **"Back to the tray" has a distinct registered target, separate from the kept picture.** `tray.png` is textured onto the ground plane `world=ground(rect,.11)` via `texplane(canvas,cam,tray,rect,world)` (scene/scene.py:42,97), while the opening board (`base` masked by `tray[:,:,3]`) fades out over t .3–2.05 (scene.py:110). So a B033 tray return must land on that tray plane with the board-fade already completed — re-showing the opening board marks would be a continuity error, and the tray is not the photo/wall surface.
2. **Glaze scene cannot stage the twelve-arrow pair search: only two pins/models exist.** `pins={n:pin(n) for n in ('speedboat','houseboat')}` (scene.py:63) and models load only for those pins (19 views each). The full arrow field lives in the map `words` data, which make_map.py loads by exec'ing an external, unsynced path `/mnt/data/cut31/words.py` (source/make_map.py:4-6,17). B033's "spot another pair" therefore needs the map plate/words source, not scene.py — and that source is absent from the synced glaze package (gap).
3. **Pair brightening is locked to the later comparison naming, not to B033's question.** production-notes.md: "Brighten the pair while the voice names the comparison" (comparison text in checkpoint.json: "They're similar in size and history. But the speedboat is faster…", comparison_take_frame 6249, end_beat 37). The highlight ellipse mechanism exists in make_map.py `select(...,highlight)` (:38), but firing it during B033's spotting question would pre-empt that locked comparison moment.

## Gaps
- Map `words.py` (full arrow field) absent — external `/mnt/data/cut31` path only.
- Kept-picture asset/shutter still unidentified (carried from N-250, not re-claimed).
- No B033 timing/camera-return spec in glaze (grep for B033/"keep that picture"/"back to the tray" in glaze .md/.py/.json: zero hits).
plan_ready: no. reviewer=ravi, never self-review.

STATS: `N-528,B033,W,17:51,17:52,1,3,3,0,0,0,0,pending-review,ravi,0,0,1,no,y`
