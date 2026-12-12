---
id: N-310
row: CTX-CODE-B050
beat: B050
family: CODE
stage: observe
status: done-unreviewed
owner: noema
updated: "2026-12-11 17:19 EST"
attempts: 1
report: JOB-ctx-code-b050-n310.md
review: {reviewer: ravi, ok: 0, wrong: 0, effective: pending-review, sourced_items: 3, minutes: 2}
start: "17:17"
end: "17:19"
branch: muse/sz-jobs
---

# N-310 CODE B050 observe — read-only text, no code run, json_writes=0

ARC: ARC-5 computer local space (B049+) + ARC-13ARROW (13 arrows always, labels vary) — B050 speed-axis lift inside computer, sets up B051 boatness. Src: JOB-arc-tag-b036-048-n235.md:21.

Preflight PASS: `sz-jobs/section-zero/jobs/plans/context/B050.md` readable (plan_ready:no, gaps_open:9) and b050 JSON text reachable at `hidden_files/p071-push/section-zero/muse-polish/system/scenes/section-zero/b046-050.json` (v3 FIX r-010). Prior W doc `JOB-ctx-w-b050.md` (N-114) read for dedupe. Not SKIP.

3 load-bearing claims, 0 duplicates vs N-114 W:
1. **Dual clock in one file — 2.1333s trap.** v3 readme L7: NODE/TRACK times = film−2.1333, beats/audio/cues/signals remain FILM time. E.g. beat B050 320.891–329.091 (L128ff) vs `bg-b050` node 318.7577–326.9577 (L229ff), group end 326.9577 = film 329.091. Any PLAN/edit copying node times as film times (or vice versa) misplaces B050 picture by exactly 2.1333s vs voice/cues. W N-114 never states this offset.
2. **JSON has 12 arrows, not the intended 13 — ARC-13ARROW violated in code.** Group why (L162): "12 rays (cutter missing), schematic lift"; fan why L1395 repeats cutter MISSING; only 12 `trail-*-b050` nodes. Contradicts B050.md intended 13 coloured arrows/name tags and W claim 3 "13 tips lift". Lift is schematic constants (end houseboat −9.275°, speedboat +20.097°, L162), not measured speed. Decision: cutter geometry + measured lift required before PLAN/verify; do not pass as 13-arrow beat.
3. **Plane pulse estimate in W is superseded by measured cue in v3 JSON.** W claim 7: onset estimate ±0.35s, re-verify. JSON L5913ff: `pulse-plane-b050` amount 0.1 attack 0.15 release 0.2, mention "MEASURED envelope… plane clip-local 4.19; film onset 325.181, cue=onset-0.17, peak onset-0.02"; cue `say-plane-b050: 325.011` (L5929). Gap closed in text (player verification still Ravi's, not claimed here).

Gaps: plan_ready=no (B050.md spec-vs-measured clock conflict, CPT/C-pass open); cutter missing; schematic lift; print2-b040 stand-in already in W (not re-claimed); no player/voice audit this pass. Never self-review — reviewer ravi pending.

STATS: `N-310,B050,CODE,17:17,17:19,2,3,3,0,0,0,1,pending-review,ravi,0,0,1,no,y`
