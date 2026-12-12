---
id: N-538
beat: B043
kind: W
status: done-unreviewed
owner: noema
reviewer: ravi
effective: pending-review
plan_ready: no
json_writes: 0
gaps_closed: 0
duplicates: 0
updated: "2026-12-11 17:54 EST"
branch: muse/sz-jobs
---

# N-538 W B043 primary recheck (glaze)

ARC: ARC-4 per N-260 (sourced hadi-chat 2026-12-11 16:35 via JOB-arc-tag-b036-048-n235.md, B043 argue similarity/3 axes). Not re-derived here.

Primary read (text/grep only, no code run): `assets-intake/glaze/{README.md,checkpoint.json,production-notes.md,scene/README.md,scene/registration.json}` + grep cutter/houseboat/size/history/speed over glaze *.md/*.json/*.py; sz-jobs `section-zero/jobs/plans/context/B043.md` (plan_ready:no, gaps_open:13); dedup vs `JOB-ctx-w-b043-n260.md`.

3 claims, 0 duplicates vs N-260:
1. **Assigned glaze primary cannot verify B043 at all — it ends at beat 37 and contains no cutter.** `glaze/checkpoint.json`: `"end_beat": 37`, frames 7298 @30fps; `production-notes.md` title "Grid-map continuity through Beat 37"; grep `cutter` over glaze text/code = 0 hits. B043 authority per B043.md remains `workshop/ending.py` (strip recipe), not glaze. Any B043 claim citing glaze as primary is a source error; recheck result is BLOCKED-on-correct-primary, not verified.
2. **Glaze pair logic is the inverse of B043 — do not import it.** Glaze comparison (`checkpoint.json` + production-notes): speedboat/houseboat "share size and history… differ in speed", "Brighten the pair while the voice names the comparison", signed height encodes speed difference. B043 (B043.md narration) is cutter/houseboat close on size, history AND speed. Reusing glaze brighten-and-diverge-in-speed semantics for B043 would teach the opposite of the line; B043 needs close-on-all-three (strip highlights), with purpose as the split (B044).
3. **Glaze has no cutter registration — its houseboat pin is a B034/35 tray pin, not B043 pair geometry.** `glaze/scene/registration.json` pins only speedboat [762.26,567.23] and houseboat [782.80,571.86], origin [688,489]; `scene/README.md` scopes it to Beat 34 (249f) / Beat 35 (210f). PLAN must not place B043 cutter/houseboat from these coordinates or treat the ~20.5px pin gap as the B043 closeness measure; B043 pair position must come from flower/workshop sources.

Gaps: correct B043 primary (workshop/ending.py etc.) not in glaze and not re-read this pass; strip timing/highlight, clock, live-unbuilt gaps from B043.md/N-260 remain open; plan_ready=no. json_writes=0. Never self-reviewed; ravi pending-review.

STATS: `N-538,B043,W,17:53,17:54,1,3,3,0,0,0,0,pending-review,ravi,0,0,1,no,y`
