---
id: N-437
row: CTX-W-B017
beat: B017
family: W
stage: observe
status: done-unreviewed
owner: noema
updated: "2026-12-11 17:38 EST"
attempts: 1
report: JOB-ctx-w-b017-n437.md
review: {reviewer: ravi, ok: 0, wrong: 0, effective: pending-review, sourced_items: 3, minutes: 2}
start: "17:36"
end: "17:38"
branch: muse/sz-jobs
---

# N-437 W B017 primary observe (read-only text, no code run)

ARC: ARC-2 (1D one number / size line; second property era has nowhere to go, setting up the need for another direction). 13-arrow rule n/a — pre-local-space tray beat; the two brass feelers are opposed motion indicators, not local-space arrows, and must read neutral about the pivot, not as a chosen direction. Ravi-only: primary voice is a Chatterbox take (voice-recipe.json), so no primary audio may be reused and no live Ravi clip is verified by this pass; one non-Ravi clip in Ravi-only mode is a hard FAIL. json_writes=0.

Primary preflight: PASS, reachable plain text — `assets-intake/oned/direction/era-question/{shot,alignment,verification,voice-recipe}.json`, `assets-intake/oned/AGENTS.md`. No SKIP needed. Claims below are new vs N-229 (which covered narration/clock, ship-stays/leaf/feelers, teaching hinge); duplicates=0. plan_ready=no.

3 load-bearing claims, 0 duplicates vs N-229:
1. **The look-before-the-question rest is a measured 0.68s, not dead air to trim.** alignment.json: "era." ends 90.953, "Where" starts 91.633 — a 0.68s inter-sentence gap, on top of voice-recipe.json `restBetweenSentencesAdded: 0.16` and its performance direction "Leave time to look before the question and after its last word." oned AGENTS.md: "At a teaching-section hinge, measure both speech gaps from the audible phonemes, including tails… Run the score continuously under the rests." Decision: PLAN must measure the placed Ravi take's era→Where gap and the post-"that?" hold from phonemes and keep score running under both; a Ravi take that rushes into "Where" collapses the era leaf's reading time even if every cue onset is re-anchored correctly.
2. **Primary verification proves a surgical insertion — stations untouched — and that proof does not transfer.** verification.json newBeat: preservedPictures 2419, maximumStationMeanDelta 0.023, voiceMixCorrelation 0.999991, sampledNativeMeanDeltaMax 2.277 vs sampledPhoneMeanDeltaMax 6.825; transition: originalSpokenSamplesIdentical true, pre/post speech gaps widened 0.493/0.42 → 0.827/0.72 with 10/9 added frames. Defect: 1 — all of this certifies the primary (non-Ravi) edition only. Decision: the Ravi-only rebuild needs its own station-delta and phone-size checks (phone delta already ~3x native in primary, so phone frame is the binding constraint), not inherited PASS numbers.
3. **Asset/shadow inventory is the continuity contract for the join.** shot.json set: "The same overhead tray, book corner, unnumbered size rail and three registered vessel slips"; assets each carry their own shadow — galleon slip/image/word, hinged date leaf, brass folio clip — plus "two indicator leaves inside the established groove" and a "transient inlay reflection". oned AGENTS.md: check silhouette-changing props "against neighboring props on every frame of its entrance… at phone size", test "retired props and their shadows for absence", and "The center bearing must read as neutral once the two tips open." Decision: PLAN/VERIFY checklist for B017 is per-asset shadow presence, feelers contained in the groove, reflection transient (gone by closing pose), and neutral pivot; any missing shadow or a feeler reading as a directional arrow is a defect, not a style choice.

Gaps open: placed Ravi take onsets and era→Where gap unmeasured this pass; live fragment ids/times unverified; plan_ready=no. Reviewer ravi, pending-review, never self-reviewed, no fake effective.

STATS: `N-437,B017,W,17:36,17:38,2,3,3,0,0,0,1,pending-review,ravi,0,0,0,no,y,noema,noema,done-unreviewed,muse/sz-jobs,?`
