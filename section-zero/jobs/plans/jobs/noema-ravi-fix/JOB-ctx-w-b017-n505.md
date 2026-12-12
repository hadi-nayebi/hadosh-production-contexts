---
id: N-505
beat: B017
kind: W
status: done-unreviewed
owner: noema
reviewer: ravi
effective: pending-review
plan_ready: no
json_writes: 0
gaps_closed: 0
duplicates: 0
updated: "2026-12-11 17:48 EST"
branch: muse/sz-jobs
---

# N-505 W B017 post-sync recheck (read-only text/grep, no code run)

Primary preflight: PASS — `assets-intake/oned/` present (direction/era-question/, timeline.json, README.md, assets/era-question/) and `sz-jobs/section-zero/jobs/plans/context/B017.md` present. No SKIP. Dedup vs N-437 (rest gap, verification non-transfer, shadow inventory): 0 duplicates. No ARC tag: B017.md sources only CONCEPTS (TEACHES C016-020-2, RELIES ON C016-020-1, SETS UP B018), no ARC label. Ravi-only: primary voice-17 is a non-Ravi stem; no live Ravi clip verified here — one non-Ravi clip in Ravi-only mode is a hard FAIL. plan_ready=no, gaps_closed=0, reviewer ravi pending-review, never self-reviewed.

3 load-bearing claims, 0 duplicates vs N-437:
1. **Parenting, not positions, is the registration contract.** oned README.md:63: "The existing galleon station carries a separate foldout and clip. The two travel arms and pivot belong to ordinal-index so that a change to the station moves the guide, clip and indicator together." Decision: PLAN/EXECUTE must move the station/index coordinate only; nudging clip, arms, or pivot independently in live JSON breaks the together-move guarantee even if a still frame looks registered.
2. **Voice and score are separate stems with different spans, so Ravi swap is stem surgery.** timeline.json audio nodes: voice-17/era-voice-17 88.233–94.353 gain 1; score-17/era-score-17 88.233–95.533 gain 1 (full beat; files assets/era-question/{voice,score}-17.wav). README.md:63: cue era-earlier starts the fold, era-move starts the travel demonstration, "Each subsequent action finishes relative to its own spoken cue." Decision: replace only the voice stem, keep score span, and re-anchor era-earlier/era-move (and their relative finishes) to the Ravi take individually — a single global beat shift misaligns at least one action.
3. **Post-sync context is still a stub and its gaps_open: 0 must not be trusted.** sz-jobs plans/context/B017.md: "stub — CPT only; full C pass not yet run", plan_ready: no, passes_done: 0, sources_read: 0, gaps_open: 0, updated 2026-12-11 15:49. That zero contradicts known open items (placed Ravi take onsets, live fragment verification from N-437). Decision: dashboard/plan gates must treat B017 as unobserved-in-context (sources_read 0), not gap-free; a full C pass is still owed before plan_ready can flip.

Gaps open: Ravi take placement/onsets unverified; live ids/times unverified; B017 context C pass not run. plan_ready=no.

STATS: `N-505,B017,W,17:48,17:49,1,3,3,0,0,0,0,pending-review,ravi,0,0,0,no,y,noema,noema,done-unreviewed,muse/sz-jobs,?`
