---
id: N-501
beat: B012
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

# N-501 W B012 post-sync recheck (read-only text/grep, no code run)

Primary reachable, no SKIP: `~/workspace/section-zero/assets-intake/oned/direction/numbers-only/{shot,alignment,voice-recipe,verification}.json`, `oned/AGENTS.md`, `sz-jobs/section-zero/jobs/plans/context/B012.md`. Dedup vs prior `JOB-ctx-w-b012-n433.md` (Hadi-voice trap, stale scan anchors, ARC-2/13-arrow shape — none restated). No ARC tag: no ARC source read this run. Never self-reviewed.

Max 3 load-bearing claims, 0 duplicates:
1. **verification.json verifies the OLD edition, not current/Ravi.** It records beat 12 at 50.3–55.9 (168f/5.6s), firstWord 50.46, lastWord 55.08, holdAfterSpeech 0.82, asrWords 18, mixCorrelation 0.999989, minimumSpokenMarginDb 21.1, pictureFramesDifferentFromPrevious 168, unchangedWorkshopLeft 0.0. That clock predates shot.json currentEditionClock 50.933333–56.533333, so these metrics cannot be cited as a pass for the current edition or any Ravi take; re-verify after placement.
2. **Context memory is stale and explicitly unready.** `plans/context/B012.md` (updated 2026-12-11 15:49): plan_ready no, passes_done 1, gaps_open 2, sources_read 0; teaches C011-015-2, relies on C001-005-2/-7, sets up B013–B015 (C011-015-3/-4/-5), with gaps: live b011-015 fragment not opened (404 that pass, ids/times unconfirmed) and Hadi chat words unread. Primary sync does not close either gap — gaps_closed 0, plan_ready stays no.
3. **Hinge timing to preserve at the B012→B013 join.** alignment.json: "numbers." ends 52.833333, "What" starts 53.493333 (0.66s inter-sentence gap; voice-recipe pauseEdit [2.16, 0.3]); "words?" ends 55.713333, leaving 0.82s hold to currentEditionClock end 56.533333 before nextSentence "Look at four and eight." (shot.json). Per oned/AGENTS.md hinge rule, measure both speech gaps from audible phonemes incl. tails after any voice replacement and re-anchor next chapter — do not assume the 0.66/0.82s survive a Ravi take.

Gaps OPEN: live fragment ids/times, Hadi-chat read, current-edition/Ravi verification. json_writes 0.

STATS: `N-501,B012,W,17:48,17:48,3,0,0,0,no,pending-review,ravi,done-unreviewed,muse/sz-jobs`
