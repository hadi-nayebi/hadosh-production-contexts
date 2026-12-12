---
id: N-624
beat: B011
kind: DOC
status: done-unreviewed
owner: noema
reviewer: ravi
effective: pending-review
plan_ready: no
json_writes: 0
gaps_closed: 0
duplicates: 0
updated: "2026-12-11 18:11 EST"
branch: muse/sz-jobs
---
# N-624 DOC audit: B011 Hadi-clone fix packet summary (read-only grep JOB*.md, no project code run)

ARC: 1D name-tag — one number as identifier, sets up B012 numbers-only trouble (per N-450/N-500). Synthesis only; origin claims cited, not re-claimed as new evidence.

## Claims (3, 0 duplicates)
1. **Defect is proven, two layers.** Primary `voice-11` is definitively Hadi-clone: fal-ai/chatterbox recipe, "Same authorized Hadi reference as beat 10", seed 6411, placed 47.833–50.573 (N-500 claim 1). Compounding it, B011–B015 had no `voices.ravi` and RAVI ONLY fell back via root `order=[ravi,hadi,previous]` (JOB-B011-015.md:26) — so the clone was reachable by design, a hard FAIL under zero-non-Ravi, never conditional pass.
2. **Local fix packet is complete and independently verified for B011.** Ravi take `B011_ravi.wav` / `ravi-b011`, exact wording; first take FAILed slot-fit (speech 2.292s > 2.28s slot), regenerated speed160: speech 1.927s, headroom 0.353s, LUFS -20.3, TP -5.1, sha256 `87fbdc83…eb69` matching manifest/patch/integrated copy (JOB-B011-015 verify table; JOB-VERIFY-ravi-zero.md:32-33, all 21 B011–B031 sha/slot fit). Patch adds `voices.ravi` with Hadi asset unchanged; integrated copy carries root `order=["ravi"]`, strict=true (JOB-INTEGRATE-ravi-zero.md:38-39).
3. **Packet ≠ live PASS; three residuals keep plan_ready=no.** (a) Default `asset` is still `voice-11-revised` (Hadi) with Ravi as alternate and the Ravi take is a placeholder excluded from the re-measure set — any fallback/default player path replays Hadi (N-450 claim 2; N-615 claim 3b). (b) Root strict is proven only on the integrated copy, not live head; listen-in-player still owed (N-615 claim 3a; JOB-B011-015 checklist). (c) Clock split: tag cues fire ~2.8s before beat/voice and cue words "single/beautifully" are absent from placed narration — word-sync unclaimable (N-450 claim 1). Ravi action: confirm strict selection of `ravi-b011` on live head (or make default strict), player listen/audit clip identity, rule/retime cue clock.

gaps_closed=0, duplicates=0, plan_ready=no, json_writes=0, reviewer=ravi pending-review, never self-review.
STATS: `N-624,B011,DOC,18:10,18:11,1,3,3,0,0,0,0,pending-review,ravi,0,0,0,no,y`
