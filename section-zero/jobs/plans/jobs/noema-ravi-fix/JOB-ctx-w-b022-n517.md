---
id: N-517
beat: B022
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

# N-517 W B022 primary recheck (read-only text/grep, no project code run)

Preflight: PASS, not SKIP. Primary present: `assets-intake/computer/` (README, Direction-section-transcript.txt, pins.json, world.json, workshop-reference.json) + `sz-jobs/section-zero/jobs/plans/context/B022.md`. Dedup vs JOB-ctx-w-b022-n238 (oned/glaze wording, placed clock, glaze axis labels): claims below are computer-downstream/routing facts not in N-238. duplicates: 0. ARC: no ARC number asserted — neither source read here labels one.

## Claims (max 3)

1. **Assigned computer primary does not contain B022; it is downstream only.** computer/README.md: "Beats 45–76 … follow the two photographs into local boat space…" Grep for B022/longer-history/more-recent in computer text/json/srt returns only galleon coordinate entries. Decision: computer cannot verify B022 wording/picture/timing; do not cite it as B022 primary (B022 primary routing remains as N-238 found). This closes the routing ambiguity for this assignment. — src: computer/README.md:3; grep 2026-12-11
2. **Downstream recap depends on B022/B023 establishing "history" as the second number, in that word.** Direction-section-transcript.txt 0:07: "We gave each boat two numbers, one for size and one for history. Together, they gave its arrow a direction." 0:24: "With size, history, and speed…" So B022's question must land "history" (not only era/age synonyms) as a number-like axis, or the computer-entry recap is unintelligible. B022.md CONCEPTS agrees structurally: TEACHES C021-025-2 (galleon history question), RELIES ON C021-025-1 (second number), SETS UP B023 era direction. — src: computer/Direction-section-transcript.txt:3,7; B022.md CONCEPTS
3. **Computer galleon coordinates are workshop/world provenance, not B022 placement — three different values, none usable for B022.** pins.json galleon [907.24,356.78] (12 workshop pins, README geometry provenance, byte-identical source), workshop-reference.json galleon [818.24,206.78] and [816.25,280.04], world.json galleon [1.996,-0.045,-0.2] (13 lifted world points). Importing any of these into B022's size-line/history move would be a category error; B022 galleon position must come from its own beat sources. — src: computer/pins.json; workshop-reference.json:21,71; world.json:39; README geometry provenance

## Assessment
- claims: 3; sourced: 3; duplicates: 0; gaps_closed: 1 (computer-vs-B022 routing); decision_changed: 0
- plan_ready: no — B022.md still sources_read:0, gaps_open:4, CLOCK no row, STABLE unsynced, EVENTS empty. Never self-reviewed; reviewer ravi, pending-review.

STATS: N-517,B022,W,17:50,17:52,2,3,3,0,0,0,1,pending-review,ravi,0,0,1,no,y
