---
id: N-539
beat: B044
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

# N-539 W B044 primary recheck (glaze)

Primary read (text/grep only, no project code run): `~/workspace/section-zero/assets-intake/glaze/` (README.md, production-notes.md, checkpoint.json, scene/README.md, scene/registration.json, source/glaze.py) + `sz-jobs/section-zero/jobs/plans/context/B044.md`. Dedup vs JOB-ctx-w-b044-n261 (workshop/pair absent, final_script clock, computer/ not substitute — none repeated). ARC: no ARC tag claimed; no ARC source in glaze or B044.md read this pass.

3 claims, 0 duplicates:
1. **Glaze is asset provenance only, not B044 authority.** glaze/checkpoint.json: `end_beat: 37`, frames 7298; production-notes.md titled "Grid-map continuity through Beat 37". So glaze cannot verify B044's cabin-glow timing, strip, or narration — those remain pair/workshop-sourced per B044.md, still unrechecked here. plan_ready=no.
2. **houseboat18.png is the last of 19 rendered angle views, at 5° elevation.** source/glaze.py final loop: `for i in range(19)`, `u=i/18`, `el=radians(61-56*u)`, writes `{name}{i:02}.png`; scene/ holds houseboat00–18.png (19 files). B044.md's tight-cropped houseboat18 is thus the near-level end view — PLAN should not substitute another index without changing hull angle/perspective.
3. **Lit cabin is not baked into the glaze asset; windows are static cobalt.** source/glaze.py houseboat branch adds 4 "Cobalt window inset" beads (Blue glaze) with honey surrounds; grep for cabin/lamp/home/purpose in glaze *.md/*.py/*.json = 0 hits. The warm lit-cabin effect in B044.md must be a later overlay (pair recipe), and its single porthole at (162,59) vs glaze's 4 windows is an unresolved mapping PLAN must settle before execute.

Gaps open: workshop/pair primary still not rechecked this pass, cabin-light onset derived not cut-measured, 4-window vs single-porthole mapping, image+tag duplicate-name conflict, live B044 unbuilt. Never self-reviewed; reviewer ravi pending-review.

STATS: `N-539,B044,W,17:53,17:55,2,3,3,0,0,0,0,pending-review,ravi,0,0,0,no,y`
