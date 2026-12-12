---
id: N-502
beat: B013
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

# N-502 W B013 post-sync recheck (read-only text/grep, no code run)

ARC: ARC-2 sourced — B013.md TEACHES C011-015-3, RELIES ON canoe 2/yacht 4/galleon 8, SETS UP B014 trade; primary transcript.txt:25 "Look at four and eight. Eight is twice four. Was there anything in the word galleon that meant twice a yacht?" Pre-local-space, 13-arrow n/a.

Primary preflight: PASS — `assets-intake/oned/{transcript.txt,timeline.json,README.md,direction/twice-four/shot.json,assets/twice-four/}` + `sz-jobs/section-zero/jobs/plans/context/B013.md` all readable. No SKIP. Dedup vs JOB-ctx-w-b013-n434 (cue re-anchor / survivor handoff / Hadi-verification non-transfer): 0 duplicates below.

3 load-bearing claims:
1. **Two clocks in primary; README edit section is stale.** shot.json `currentEditionClock`: beat 13, 56.533333–63.533333, 210 frames (7.0s); timeline.json `twice-four-cut` 63.5333333333, `fold-look` 56.6933333333. But README.md:121/169 still says Beat 13 starts 55.90, frames 1677–1886, ends 62.90 (preceding edition). Decision: PLAN/seek must use currentEditionClock/timeline cues, never README 55.90 — a 0.633s offset misplaces every fold cue.
2. **Equal-leaf proof is arithmetic, hinge-parented.** README.md:171: "Each leaf spans 328 px, exactly four of the established 82 px intervals. The first tick, hinge and far end sit at 330, 658 and 986"; "The rail hinge is local to station-yacht"; penumbra track = landing shadows, opposedLight holds light direction while upper leaf turns. 658−330=986−658=328=4×82. Decision: any rescale must move 330/658/986/82/328 together and keep hinge parented to station-yacht, else picture no longer proves 8=2×4; AGENTS.md (oned): register tool to unlabeled first tick + named values, pin distinguishable, numerals clear, check at phone size.
3. **Cue/track wiring + separable audio assets.** timeline.json: `brass-unfold-angle` 0 at fold-measure-twice → 180 at fold-open (=fold-measure-four+0.28), held to size-maybe; `brass-rule-height` −36 at fold-look-eight → 419 at fold-seated (=fold-measure-eight−0.07, +0.09 overshoot 419.8); README.md:169 fold-look-four/eight illuminate digits, tool enters on fold-look-eight, word groups enter at fold-galleon/fold-yacht. Assets are 9 separate files incl. `voice-13.wav` vs `score-13.wav` (fold-voice-13/fold-score-13). Decision: Ravi-only swap replaces voice-13 only, score stays; retiming must preserve relative offsets fold-seated/fold-open, not absolute times.

Gaps open (unchanged, gaps_closed=0): live b011-015 fragment ids/times unconfirmed, Hadi chat words unread (B013.md gaps_open:2); placed Ravi take onsets unmeasured. plan_ready=no, reviewer ravi pending-review, never self-reviewed.

STATS: `N-502,B013,W,17:48,17:48,1,3,3,0,0,0,0,pending-review,ravi,0,0,2,no,y`
