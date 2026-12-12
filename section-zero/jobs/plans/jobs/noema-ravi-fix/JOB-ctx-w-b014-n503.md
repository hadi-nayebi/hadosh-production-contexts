---
id: N-503
beat: B014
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

# N-503 W B014 post-sync recheck (read-only text/grep, no code run)

Primary preflight: PASS — `~/workspace/section-zero/assets-intake/oned` present (README.md, timeline.json, transcript.txt, direction/trade-labels/, assets/trade-labels/); `sz-jobs/section-zero/jobs/plans/context/B014.md` read (plan_ready no, gaps: live fragment ids/times, Hadi chat words). Dedup vs JOB-ctx-w-b014-n435 (which read direction/trade-labels/*.json only): claims below cite README/timeline.json/assets, 0 duplicates. ARC: 1D one-number/size-line (B014.md CONCEPTS C011-015-4, sets up B015 verdict); pre-local-space, no 13 arrows. Ravi-only: no live clip audited here; primary voice-14.wav must not be reused (per N-435 claim 3).

3 load-bearing claims, 0 duplicates, gaps_closed 0:
1. **Synced timeline.json already carries current-edition swap cues, word-anchored.** Cues: swap-watch 63.7133, swap-trade 64.6533, swap-labels 65.1333, swap-now 66.9533, swap-canoe 67.1733, swap-twice 67.6133, swap-yacht 67.9733, swap-question 68.9033, swap-canoes 70.1433, swap-cut 71.3333; swap-glint-0/1 are offsets from swap-twice (-0.1 / +0.27). Decision: PLAN reuses these cue names/relative offsets but re-anchors absolute times to the placed Ravi take — these onsets are the Hadi take's (N-435), so copying absolutes would mis-sync Ravi-only audio.
2. **Exchange is station-bound with an asymmetric -28 inset on the canoe side only.** timeline.json stationTransfer: canoe assembly from station-canoe to station-galleon, sourceInset -28, targetInset 0; galleon assembly station-galleon to station-canoe, sourceInset 0, targetInset -28. README: each station has one editable x; canoe/galleon carry print+glazed stone+transparent support+fired edge+cast shadow as one assembly; left inset leaves room for yacht, short brass tongue links inset to two; swap-trade drives transfer poses, two brass reflections + final canoe light have own spoken cues. Decision: any rebuild preserves the -28 canoe-side inset and whole-assembly carry; symmetric insets would collide with yacht/tongue geometry.
3. **B014 asset set is only 7 files, and its end pose is B015's reference — but B015 wording still conflicts in primary.** assets/trade-labels/: canoe-edge.png, galleon-edge.png, ruler-reflection.png, stone-reflection.png, tongue.png, voice-14.wav, score-14.wav (no separate slip/stone art — assemblies reuse earlier stations). README: next beat reference pose is fully open brass ruler beneath galleon at two, yacht at four, canoe at eight; next narration begins "We could make anything twice a yacht by putting its name over the eight" — but direction/size-order/final-1d.txt says "We could give anything twice yacht's number by putting its name over eight." Gap stays OPEN (not closed): B015 wording must be ratified before Ravi voice placement; B014 hold must land exactly galleon2/yacht4/canoe8.

Gaps open: placed Ravi take onsets; live b011-015 fragment ids/times; Hadi chat words; B015 wording conflict above. plan_ready=no, reviewer ravi pending-review, never self-reviewed.

STATS: `N-503,B014,W,17:48,17:48,<1,3,3,0,0,0,0,pending-review,ravi,0,0,0,no,y,noema,noema,done-unreviewed,muse/sz-jobs,?`
