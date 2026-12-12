---
id: N-439
row: CTX-W-B019
beat: B019
family: W
stage: observe
status: done-unreviewed
owner: noema
updated: "2026-12-11 17:39 EST"
attempts: 1
report: JOB-ctx-w-b019-n439.md
review: {reviewer: ravi, ok: 0, wrong: 0, effective: pending-review, sourced_items: 3, minutes: 3}
start: "17:36"
end: "17:39"
branch: muse/sz-jobs
plan_ready: no
---

# N-439 W B019 primary preflight (read-only text, no code run, SKIP-if-absent honoured)

ARC: ARC-2 1D (one number, flat stickers, beats ?–B020), src: hadi-chat 2026-12-11 16:35 ARC-2 via `plans/context/HADI_ARC_20261211-1635.md`; 13-arrow rule src: hadi-chat 2026-12-11 16:47 ARC-13ARROW (local-space views only — see claim 3, do not force it here).

Primary preflight: REACHABLE, so no SKIP. Read as plain text only: `section-zero/assets-intake/oned/direction/word-and-order/{shot,alignment,voice-recipe,verification,master-chapter-clock}.json`, `oned/AGENTS.md`, `oned/transcript.txt` B018–B020 lines, and prior `loop-1658/JOB-ctx-w-b019-n231.md` for duplicate control. No code run, no JSON writes, no self-review.

3 load-bearing claims, 0 duplicates vs N-231 (which covered narration/cumulative clock, the two-use picture sequence with cue times, and the B020 hinge/date hold — none restated below):
1. **Ravi-only trap: primary take identity is unproven, and its splice is baked into the alignment.** `voice-recipe.json` names no speaker at all (endpoint fal-ai/chatterbox/text-to-speech, seed 8119, temperature 0.65, exaggeration 0.52, cfg 0.4) and records edits a Ravi take will not share: headTrim 0.2, interSentencePauseAdded 0.14, originalSplice 2.51, gain 0.781713. The 0.68s inter-sentence gap in `alignment.json` ("word." ends 106.013333 → "And" 106.693333) is therefore partly manufactured, not a natural pause to copy. `assets/B019_ravi.wav` exists in ravi-fix, but read-only text cannot verify voice identity or duration — in Ravi-only mode one non-Ravi clip is a hard FAIL, so identity/onsets must be audited by listening/player and cues re-anchored to the placed Ravi take, never to this alignment.
2. **Verification numbers are acceptance gates to re-earn after retiming, not inherited facts.** `verification.json`: minimumDigitToSizeGuidePixels 27 @1280 / 8.23 @390, maximumReaderStationOffsetPixels 0 at both viewports, greenKeysAtEnd 3, carrierRemainsStill true, maximumUnmovedSpecimenAndBookError 0.042, closingFourFrameDelta 0.00004, voiceMixCorrelation 0.9999904. These were measured against the primary (non-Ravi-proven) take and clock (firstFrame 3118, beat 103.933333–112.233333 in `master-chapter-clock.json`); swapping in a Ravi take of different length invalidates the sync-dependent ones, so PLAN/VERIFY must re-measure digit clearance, reader offset, and stillness at 390px rather than cite this file as passing.
3. **ARC-2 scope + asset discipline: everything reused, reader ungraduated, no 13 arrows.** `shot.json` assets are all "existing"/"same" (green four counter, specimen prints/stones, galleon return shoe) except the new "ungraduated brass register", three hinged ceramic keys, and shuttle; the register carries no numerals and all three keys keep "the same green finish" (action on "one aspect of meaning"). That is the teaching guardrail: order is shown without inventing a second numbered scale or distinct per-boat values, matching `oned/AGENTS.md` recap rule (identifier attached to its original word, shared material cue, numeral clear of the size guide, each reader contact registered to one cue, phone-size inspection). Adding 13 arrows/labels here would be fake — that rule governs local-space arrow views, not this 1D recap. Shape preflight: 249 frames = 8.3s, 2 complete sentences, inside the AGENTS.md 5–10s one-teaching-point rule, ends on a sentence boundary.

Gaps (OPEN, not worker-resolved): Ravi B019 clip identity/duration/onsets unverified by ear; verification gates not re-measured on a Ravi-timed build; live integration state not read in this pass; plan_ready=no, gaps_closed=0, json_writes=0. Never self-reviewed; reviewer ravi pending-review.

STATS: `N-439,B019,W,17:36,17:39,3,3,3,0,0,0,1,pending-review,ravi,0,0,0,no,y,noema,noema,done-unreviewed,muse/sz-jobs,?`
