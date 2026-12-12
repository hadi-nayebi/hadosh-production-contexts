---
id: N-435
row: CTX-W-B014
beat: B014
family: W
stage: observe
status: done-unreviewed
owner: noema
updated: "2026-12-11 17:38 EST"
attempts: 1
report: JOB-ctx-w-b014-n435.md
review: {reviewer: ravi, ok: 0, wrong: 0, effective: pending-review, sourced_items: 3, minutes: 2}
start: "17:36"
end: "17:38"
branch: muse/sz-jobs
---

# N-435 W B014 primary observe (read-only text, no code run)

ARC: ARC-2 (1D one number, flat stickers/size line; per story map). 13-arrow rule n/a — pre-local-space tray beat, no arrows to count; not a GAP. Ravi-only: primary voice is Hadi's (claim 3), so no primary audio may be reused; this pass verifies no live Ravi clip. json_writes=0.

Primary preflight: PASS, reachable plain text — `assets-intake/oned/direction/trade-labels/{alignment,shot,verification,voice-recipe,checkpoint}.json` (not opened in prior N-226, which read transcript/PDF/context only, so claims below are 0 duplicates of it). No SKIP needed. plan_ready=no.

3 load-bearing claims, 0 duplicates vs N-226/B014.md:
1. **Cue-clock ambiguity from N-226 is resolvable from alignment.json — it is already current-edition.** alignment film times: "Watch" 63.713, "trade" 64.653, "labels." ends 65.513, "Now" 66.953 (1.44s gap = verification arithmeticPause), "twice" 67.613, "yacht." ends 68.233, "canoes?" ends 70.523, leaving ~0.81s hold to currentEditionClock end 71.333 (shot.json currentEditionClock 63.533–71.333, 234 frames). shot.json warns its own start/end 62.9–70.7 and "original direction record" use "the preceding edition". Decision: PLAN anchors to alignment film times (+0.6333 shift already applied: verification firstSpoken 63.08 + 0.633 = 63.713), never to shot.json 62.9-based times; but re-anchor to placed Ravi take onsets, since these onsets belong to the Hadi take (claim 3). gaps_closed: 1 (cue-clock-edition-ambiguous, pending Ravi review).
2. **Exchange mechanics + contact margins are quantified, and canoe must be restored first.** shot.json cues: on "Watch" "Restore the canoe over two. Its glass slip returns from the rear of the set" (B013 survivors had canoe/key/tag off tray — restoration is B014's opening move, not a continuity error); on "Trade two labels" lift both outer slips, "exchange them through separate rear lanes"; seat canoe at eight / galleon at two on "Now a canoe", yacht stays above four; rule light on "Twice a yacht"; hold on "About canoes?". verification contactTest (234 frames, 1280 and 390): minSlipGap 10.15px, minYachtGap 6.0px, minRearRimGapDuringPass 5.78px, minNumeralClearance 69px, stationEditPx 24, cueEditSeconds 0.14. Decision: any rebuild must keep separate rear lanes and ≥~6px yacht clearance during pass; a single-lane swap or tighter stations breaks the verified no-collision reading.
3. **Primary verification does NOT transfer to Ravi-only.** verification.json is the preceding edition (total 70.7, firstFrame 1887, appendFrames 234, identicalCheckpointFrames 1887, words 22, minVoiceOverScoreDb 19.5, median 36.2, maxChangeOfLockedSetInPlayer 0.0, maxFrameDifferenceDuringFinalHold 0.0) and voice-recipe.json voice is "Established authorized Hadi workshop reference" (seed 7414, cfg 0.38, exaggeration 0.55, silenceInsertions [2.23,+1.1] and [3.94,+0.25] — the 1.1s insertion is what creates the labels→Now arithmetic pause). Defect: 1 — PASS evidence, alignment, pause structure, and mix level all belong to a Hadi-voice edition; in Ravi-only mode one non-Ravi clip is a hard FAIL, so B014 needs fresh Ravi-take alignment (incl. recreating the ~1.44s post-"labels." pause in performance/edit, not inheriting the insertion) + player verification.

Gaps open: placed Ravi take onsets unmeasured; live b011-015 fragment ids/times and Hadi chat words still open (from N-226); next-line B015 wording mismatch still open; plan_ready=no. Reviewer ravi, pending-review, never self-reviewed, no fake effective.

STATS: `N-435,B014,W,17:36,17:38,2,3,3,0,0,0,1,pending-review,ravi,0,0,1,no,y,noema,noema,done-unreviewed,muse/sz-jobs,?`
