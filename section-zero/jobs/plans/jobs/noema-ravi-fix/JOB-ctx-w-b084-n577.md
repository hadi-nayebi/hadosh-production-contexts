---
id: N-577
beat: B084
kind: W
status: done-unreviewed
owner: noema
reviewer: ravi
effective: pending-review
plan_ready: no
json_writes: 0
gaps_closed: 0
duplicates: 0
updated: "2026-12-11 18:03 EST"
branch: muse/sz-jobs
---

# N-577 W B084 primary recheck (dedup vs N-281)

Primary reachable, read text/grep only, no project code run: `assets-intake/computer/language_space.py:8-36,86-150`, `concept_map.py:12-18`, `verify_language.py:11-35`, `ending-revision.md:22-27,45`, `Direction-review.srt:381-397`; `sz-jobs/section-zero/jobs/plans/context/B084.md` (not in live video, narration raw/src none, C frames unkeyed). ARC: only as sourced in B084.md hadi_direction[3] LANG (language space, translation first job) — no new ARC claim; OPEN items not resolved.

3 load-bearing claims, 0 duplicates vs JOB-ctx-w-b084-n281:
1. **End-state continuity: both callouts stay up; English heading moves away.** `language_space.py:136-150`: English heading lifts by [-120,+39]px over t 0–.24; `boat` show=ease(t,.035,.12) saturates and never fades in beat 72, `barco` joins at t .40–.50, both held to the cut — fade only in beat 73 (t .12–.54). `ending-revision.md:24-25` states the intent: keep English boat callout visible as Spanish appears, separate English heading from its callout. Decision: PLAN/B085 entry inherits boat+barco both readable with heading displaced; do not fade `boat` out on `barco` arrival or let heading/callout collide in close view.
2. **Primary verify does not prove B084 label sync/coexistence.** `verify_language.py:24-35` checks only: 12 language labels in-frame/non-overlapping at beat 73 t=.98, and `'barco' in record` at beat 72 t=3.95s/duration. It never asserts `boat`+`barco` simultaneously visible, heading separation, or onset-vs-spoken-word (SRT: barco spoken 4:24.44, beat starts 4:21.64). Decision: PLAN verify must add both-labels-held + heading-clear + Ravi-onset checks; a green verify_language is not a B084 pass.
3. **Local fan is 12 concepts, not 13 — OPEN vs 13-arrow rule.** `language_space.py:8-22` FAMILIES = wood/stone, boatness/house/brick, patrol/sport/transport, size/age/location/speed (12; boatness -49°, length 321, height factor .82); `concept_map.py:12-17` LAYOUT likewise 12, and `verify_language.py:12` asserts TARGET set == LAYOUT set. Every language chart repeats this identical 12-fan. Conflict with the 13-arrow local-view rule noted in N-281 stays OPEN for Ravi/Hadi — PLAN must neither invent a 13th local arrow nor silently drop the rule; flag which count the built fan uses.

Gaps: C cut frames unkeyed (incl. shared-origin vs separate-fans, N-281), placed Ravi onsets unmeasured, 12-vs-13 OPEN, plan_ready=no, json_writes=0, reviewer ravi pending-review (never self-review).

STATS: `N-577,B084,W,18:00,18:03,3,3,3,0,0,0,0,pending-review,ravi,0,0,1,no,y`
