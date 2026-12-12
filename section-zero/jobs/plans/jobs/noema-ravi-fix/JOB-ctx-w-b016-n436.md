---
id: N-436
row: CTX-W-B016
beat: B016
family: W
stage: observe
status: done-unreviewed
owner: noema
updated: "2026-12-11 17:38 EST"
attempts: 1
report: JOB-ctx-w-b016-n436.md
review: {reviewer: ravi, ok: 0, wrong: 0, effective: pending-review, sourced_items: 3, minutes: 2}
start: "17:36"
end: "17:38"
branch: muse/sz-jobs
plan_ready: no
---

# N-436 W B016 primary observe (read-only text, no code run)

ARC: ARC-2 (1D one number / size line; per N-215 story map). 13-arrow rule n/a — pre-local-space tray beat, no arrows to count; not a GAP. Ravi-only: primary voice is Hadi's (claim 3), no primary audio may be reused; this pass verifies no live Ravi clip. json_writes=0.

Primary preflight: PASS, reachable plain text — `assets-intake/oned/direction/size-order/{alignment,shot,verification,voice-recipe}.json` (not opened in prior N-228, which read transcript+PDF only, so claims below are not duplicates of it), `assets-intake/oned/AGENTS.md`. No SKIP needed. plan_ready=no.

3 load-bearing claims, 0 duplicates vs N-228/B016.md:
1. **Current-edition word clock + sentence gaps — re-anchor to Ravi take, don't transplant.** alignment.json film times: "Maybe" 80.173, "carefully." ends 81.913, "Suppose" 82.333 (0.42s gap), "size." ends 84.973, "Now" 85.493 (0.52s gap), "larger." 86.813–87.233, leaving 1.0s hold to beat end 88.233 (shot.json currentEditionClock 80.033–88.233, 246 frames). Decision: PLAN must measure placed Ravi take onsets for Maybe/Suppose/size/Now/larger and offset entrances from those (oned AGENTS.md: "Re-anchor the motion to actual word timing"); copying 80.173-based cues onto a Ravi take of different pacing breaks sync, and the two inter-sentence gaps are where rule-retire/guide and index moves breathe.
2. **Phrase-bound actions + prop identity are the continuity contract.** shot.json binds: "Maybe we could choose" → "Close the same brass rule at its hinge and slide it away" (same rule, not a swap); "the numbers more carefully" → unnumbered guide over old markings; "these three vessels" → canoe/yacht/galleon on three separate lanes; "in order by size" → "three increasingly long illustrated hulls against a common baseline"; "farther right means larger" → brass index canoe→yacht→galleon, hold. Decision: common baseline is load-bearing (length comparison fails without it), and rule identity/hinge-close must survive any rebuild; a fresh guide appearing without retiring the calibrated rule reintroduces ratio reading N-228 flagged.
3. **Primary verification does NOT transfer to Ravi-only.** verification.json is preceding edition (beat16 79.4–87.6, firstWord 79.54, lastWord 86.6, holdAfterSpeech 1.0, asrWords 23, minimumSpokenMarginDb 19.4, crossing widths [108,161,208], minMovingSlipSeparation 56.5, stationEdit -19, startCueEdit 0.12) and voice-recipe.json speaker is "Established authorized Hadi voice" (seed 8116, cfg 0.36, exaggeration 0.56, pauseEdit [5.15,0.18], delivery stress "right and larger"). Defect: 1 — PASS evidence/alignment/mix belong to Hadi-voice edition; Ravi-only one non-Ravi clip is hard FAIL, so B016 needs fresh Ravi alignment + player verification, not inherited numbers. shot.json warns originalDirectionTimes use "the preceding edition".

Gaps open: placed Ravi take onsets unmeasured; live b016-020 fragment ids/times and 2/4/8 clearance in player unverified (from N-228); plan_ready=no. Reviewer ravi, pending-review, never self-reviewed, no fake effective.

STATS: `N-436,B016,W,17:36,17:38,2,3,3,0,0,0,1,pending-review,ravi,0,0,0,no,y`
