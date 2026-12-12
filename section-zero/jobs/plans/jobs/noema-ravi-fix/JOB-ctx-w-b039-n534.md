---
id: N-534
beat: B039
kind: W
status: done-unreviewed
owner: noema
reviewer: ravi
effective: pending-review
plan_ready: no
json_writes: 0
gaps_closed: 1
duplicates: 0
updated: "2026-12-11 17:55 EST"
branch: muse/sz-jobs
---

# N-534 W B039 primary recheck (glaze)

Preflight: `assets-intake/glaze/` present; `sz-jobs/section-zero/jobs/plans/context/B039.md` present. Read-only text/grep; no project code run. Dedup vs JOB-ctx-w-b039-n256 (flower absent / clock conflict / ARC-4 blur): none repeated. ARC: not asserted — neither glaze nor B039.md sources an ARC tag this pass. plan_ready=no, reviewer ravi pending-review, never self-review.

3 claims, 0 duplicates:
1. **Glaze is B039's predecessor, not its primary — exact handoff at frame 7298 (gap closed).** glaze/checkpoint.json: `end_beat: 37`, `frames: 7298`, comparison line is the speedboat/houseboat question; production-notes.md title: "Grid-map continuity through Beat 37". B039.md PICTURE: flower/checkpoint38.json frame_interval [7298,7517] with B039 speech. So glaze ends precisely where the B039 flower package begins; it cannot primary-verify B039's 13 rays/grow/stagger. Assigning glaze as B039 primary is a package-boundary error — flower/ is still the required source (cf. N-256 blocker, not repeated as a claim).
2. **Inherited final-camera geometry is primary-sourced in glaze and binds B039's fixed camera.** glaze/scene/README.md: camera drops to 5-degree downward pitch, tabletop near 31% of frame, tray rim y=477–697, floating grid centred y=241 (720px frame), elevated grid = reference speed, both arrows share its origin, opposite signed arrow heights. B039.md: camera fixed `cam=s.camera(1)`, no move in beat. PLAN check: live B039 must preserve rim/grid-centre numbers above; any drift is an inheritance break from glaze, not a B039-local choice.
3. **Label/speed-encoding continuity rules for the later flower are stated in glaze and match B039 plate spec.** production-notes.md: vessel tags Noto Sans regular 32px at 1280×720, names singular and lower case, keep current 2D label offsets, "Verify name-to-pin leaders and legibility throughout later flowers"; signed height above/below reference plane encodes speed; effects stay behind vessels, names and teaching marks. B039.md plates: NotoSans Regular 32 — consistent. PLAN must check all 13 B039 plates for singular/lowercase, leader legibility, and effects-behind-labels; glaze gives the rule, flower/live frames give compliance (not checked here).

Gaps: flower/ primary still required for B039 recipe verification; live player frames/screen positions unchecked; Beat-38.pdf unread; plan_ready=no.

STATS: `N-534,B039,W,17:53,17:55,2,3,3,0,0,0,1,pending-review,ravi,0,0,1,no,n`
