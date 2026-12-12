---
id: N-434
row: CTX-W-B013
beat: B013
family: W
stage: observe
status: done-unreviewed
owner: noema
updated: "2026-12-11 17:36 EST"
attempts: 1
report: JOB-ctx-w-b013-n434.md
review: {reviewer: ravi, ok: 0, wrong: 0, effective: pending-review, sourced_items: 3, minutes: 1}
start: "17:35"
end: "17:36"
branch: muse/sz-jobs
---

# N-434 W B013 primary observe (read-only text, no code run)

ARC: ARC-2 (1D one number, flat stickers/size line; per N-215 story map). 13-arrow rule n/a — pre-local-space tray beat, no arrows to count; not a GAP. Ravi-only: primary voice is Hadi's (see claim 3), so no primary audio may be reused; this pass verifies no live Ravi clip. json_writes=0.

Primary preflight: PASS, reachable plain text — `assets-intake/oned/direction/twice-four/{alignment,shot,verification,voice-recipe}.json` (listed but not opened in prior N-225, so claims below are not duplicates of it), `assets-intake/oned/AGENTS.md`. No SKIP needed. plan_ready=no.

3 load-bearing claims, 0 duplicates vs N-225/B013.md:
1. **Cue anchors are quantified against the Hadi take — re-anchor, don't transplant.** alignment.json film times: "Look" 56.693, first "eight." ends 57.513, "Eight" 58.333 (0.82s inter-sentence pause), "twice" 58.713–58.993, "galleon" 61.003–61.363, "yacht?" ends 62.523, leaving ~1.01s final hold to beat end 63.533. shot.json binds action to these words: rule "enters from beyond the far rim after the first eight", second leaf sweeps "On 'twice'", word pairs return "when named". Decision: PLAN must measure the placed Ravi take's onsets for eight/twice/galleon/yacht and offset entrances from those; copying 56.693-based cues onto a Ravi take of different pacing breaks word-to-picture sync (oned AGENTS.md: "Re-anchor the motion to actual word timing").
2. **Survivor state is the B014 handoff contract.** shot.json survivors: "Leave the two equally long leaves open, both named words at resting brightness, and all three numerals fixed. Keep the retired key, its tag, and canoe off the tray." Background is "Fixed overhead view… immobile rule and etched numerals", coordinates firstTick 330 / four 658 / eight 986 / railY 419 / unitPx 82. Decision: B013's end frame is not disposable — B014's label trade must start from open leaves + both words present + canoe/key/tag absent; any rebuild that clears the tray or reintroduces canoe at the join breaks the trade's before/after reading.
3. **Primary verification does NOT transfer to Ravi-only.** verification.json is the preceding edition (start 55.9, duration 62.9, totalFrames 1887, priorIdenticalFrames 1677) with visibilityFailures [], leafRange ≈328.000, highestSweptTip 91.835, testedCueShift 0.31, testedStationShift 17, minSpokenWordOverScoreDb 18.8 — but voice-recipe.json reference is "Established Hadi workshop reference" (seed 6414, cfg 0.35, exaggeration 0.62, silenceInsertions at 1.18/+0.4 and 2.44/+0.43). Defect: 1 — that PASS evidence, alignment, and mix level all belong to a Hadi-voice edition; in Ravi-only mode one non-Ravi clip is a hard FAIL, so B013 needs fresh Ravi-take alignment + player verification, not inherited numbers. shot.json itself warns originalDirectionTimes use "the preceding edition".

Gaps open: placed Ravi take onsets unmeasured this pass; live b011-015 fragment ids/times and Hadi chat words still open (from N-225); plan_ready=no. Reviewer ravi, pending-review, never self-reviewed, no fake effective.

STATS: `N-434,B013,W,17:35,17:36,1,3,3,0,0,0,1,pending-review,ravi,0,0,2,no,y`
