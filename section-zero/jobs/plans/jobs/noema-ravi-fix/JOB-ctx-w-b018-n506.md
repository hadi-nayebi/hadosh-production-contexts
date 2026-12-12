---
id: N-506
beat: B018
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

# N-506 W B018 post-sync recheck (read-only text/grep, no code run)

Primary preflight: PASS — `assets-intake/oned/direction/size-trials/{shot,alignment,verification,master-chapter-clock}.json`, `transcript.txt:33-37`, and `sz-jobs/section-zero/jobs/plans/context/B018.md` (stub: TEACHES C016-020-3, RELIES ON C016-020-1, SETS UP B019 verdict; plan_ready no). Dedup vs JOB-ctx-w-b018-n438: its retained-state/asymmetry, parent-verification/voice-recipe, and edited-pause claims are not repeated. ARC-tag (sourced): 1D size line only — transcript asks where to move galleon to show earlier era, narration answers both moves only change size; pre-local-space, no 13 arrows.

3 load-bearing claims, 0 duplicates:
1. **Clock has fixed lead/hold padding a Ravi take must fit, not just sentence length.** master-chapter-clock beat 18: 95.533–103.933, 252 frames; verification: beatSeconds 8.4, firstSpokenWord 95.713 (≈0.18s lead), lastSpokenWordEnd 102.853, closingHold 1.08. Decision: place/measure Ravi audio inside that envelope (oned AGENTS: 5–10s beat, end on sentence boundary, measure speech gap at joins); a take filling the full 8.4s shifts the B019 join and eats the completed-thought hold.
2. **Phone-size clearance is the tight constraint, not desktop.** verification player: 1280w minimumClearance 8, left/rightWordCenter 586/930; 390w minimumClearance 2.438, centers 178.55/283.36, maxPivotCenterError 3.1e-05, frames 252 both. Decision: any carriage/punch/word asset change must be re-checked at 390w first — ~2.4px clearance leaves almost no margin before word/hardware collide on phone, per oned AGENTS phone-size rule for two-assignment demos.
3. **One-word identity is the teaching mechanism — never swap in a second word.** shot.json actions: brass pickup draws "the original ceramic name" onto rail, pivot+name travel left; "The other arrow opens. The same word and pivot cross the fixed yacht mark" right; "The specimen and its date stay unchanged"; finale light catches both marks in turn while "The single name stays at its second reading." Independent assets: existing ceramic galleon word, guide/flush sockets, directional arms+pivot, telescoping brass pickup, carriage lip/contact shadows, punch+two marks. Decision: PLAN/EXECUTE must reuse the single existing word node across both trials (oned AGENTS: single existing word stone, fixed comparison/date checked every frame); duplicating the word breaks the "either move" claim.

Gaps open: placed Ravi take timing/clearance unmeasured; live player state unverified (outside sources); plan_ready=no, gaps_closed=0. Reviewer ravi, pending-review, never self-reviewed.

STATS: `N-506,B018,W,3,0,0,0,no,pending-review,ravi,json_writes=0`
