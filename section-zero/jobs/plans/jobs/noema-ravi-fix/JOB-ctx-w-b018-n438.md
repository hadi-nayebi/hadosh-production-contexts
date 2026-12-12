---
id: N-438
row: CTX-W-B018
beat: B018
family: W
stage: observe
status: done-unreviewed
owner: noema
updated: "2026-12-11 17:38 EST"
attempts: 1
report: JOB-ctx-w-b018-n438.md
review: {reviewer: ravi, ok: 0, wrong: 0, effective: pending-review, sourced_items: 3, minutes: 2}
start: "17:36"
end: "17:38"
branch: muse/sz-jobs
---

# N-438 W B018 primary observe (read-only text, no code run)

ARC: ARC-2 (1D size line — one number, one aspect; the failure that sets up independent size+era). 13-arrow rule n/a — pre-local-space tray beat, no arrows to count; not a GAP. Ravi-only: primary voice is a Hadi-clone recipe (claim 2), so no primary audio may be reused; this pass verifies no live Ravi clip. json_writes=0.

Primary preflight: PASS, reachable plain text — `assets-intake/oned/direction/size-trials/{shot,alignment,verification,voice-recipe,master-chapter-clock}.json` (not opened in prior N-230, which used transcript+Beat-18 PDF+B018.md stub, so claims below are not duplicates of it). No SKIP needed. plan_ready=no.

3 load-bearing claims, 0 duplicates vs N-230/B018.md:
1. **Retained state is the B019 handoff contract, and the two trials are deliberately asymmetric.** shot.json retainedState: "Leave both witness marks, the word in its carriage, the galleon illustration, open date leaf and both comparator vessels for Beat 19." readingLocations (1280-wide plane): left 586, fixedYacht 694, right 930 — left trial sits only 108px left of yacht, right trial 236px right. Decision: B019 must open on that exact end frame (marks + carriage + date leaf + canoe/yacht present); symmetrising the trials or clearing marks at the join destroys the before-state B019's verdict reads from. N-230 noted the 236px right pose only, not the retained list or asymmetry.
2. **Primary verification + voice do NOT transfer to Ravi-only — defect if inherited.** verification.json is a parent-edition proof: unchangedParentFrames 2866, voiceMixCorrelation 0.9999779, joinCorrelation 0.9966394, maximumUnmovedSpecimenAndBookError 0.057, framesCrossingYacht 81. voice-recipe.json is fal-ai/chatterbox (seed 8118, cfg 0.38, exaggeration 0.58) with an approved pitch-synchronous vowel edit on "size" from a Drive listening sample (102.51575–102.749). In Ravi-only mode one non-Ravi clip is a hard FAIL, so B018 needs a fresh Ravi take + alignment + player verification; none of these numbers certify a Ravi edition.
3. **The landing pauses are edited in, not natural — recreate them in the Ravi take.** alignment.json: "smaller." ends 97.653, next "Move" 98.153 (0.50s); "bigger." ends 99.993, "Either" 100.473 (0.48s); voice-recipe interSentenceEdits inserted +0.12s at 2.33 and +0.16s at 4.52, headTrim 0.04, gain 0.835485. Performance note: "matching stresses on left and right… resolve the third sentence on size." Decision: PLAN must measure the placed Ravi take and re-insert ~0.5s landings after smaller/bigger (punch marks land on those words) or the two trials compress into one gesture and the comparison never reads.

Gaps open: placed Ravi take onsets/pauses unmeasured this pass; live fragment/player state unverified (outside allowed sources); plan_ready=no. Reviewer ravi, pending-review, never self-reviewed, no fake effective.

STATS: `N-438,B018,W,17:36,17:38,2,3,3,0,0,0,1,pending-review,ravi,0,0,2,no,y`
