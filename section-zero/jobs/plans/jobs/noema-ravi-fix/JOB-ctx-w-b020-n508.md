---
id: N-508
beat: B020
kind: W
status: done-unreviewed
owner: noema
reviewer: ravi
effective: pending-review
plan_ready: no
json_writes: 0
gaps_closed: 1
duplicates: 0
updated: "2026-12-11 17:49 EST"
branch: muse/sz-jobs
---

# N-508 W B020 post-sync recheck (read-only text/grep, no project code run)

Preflight: PASS, not SKIP. Primary present: `assets-intake/oned/` (ends B020) + `assets-intake/computer/` checked; `sz-jobs/section-zero/jobs/plans/context/B020.md` stub read (plan_ready: no, TEACHES C016-020-5, sets up B021 two numbers/plane). Dedup: only prior B020 job is CODE N-459 (integrated-JSON fields/Ravi-voice/cues-empty); claims below are primary-source W facts not in N-459 or the stub. duplicates: 0.

ARC (sourced): 1D/one-number closing hinge → 2D — shot.json `sectionComplete: "1D / one number"`, `followingSection: "2D / directions in a plane"`; B020.md sets up B021. No ARC number asserted beyond that.

## Claims (max 3)

1. **Primary word-to-picture sync for the hinge exists and is word-anchored, closing the source gap CODE N-459 flagged in the fragment.** shot.json cues: "size"→brass keeper folds over green key, "era"→dated leaf tips + rust ribbon drops, "independently"→both hold, unbroken reading hold. alignment.json film times: size 117.413–117.773, era 118.033–118.233, independently? 118.313–119.033. So PLAN should port these three cues, not invent pulses; integration in live JSON still unverified (N-459). — src: oned/direction/closing-question/shot.json cues; alignment.json
2. **Primary beat clock/seam is exact and longer than the integrated copy N-459 read.** oned README: Beat 20 frames 3367–3613, 8.233s, final frame 3613; Beat 21 starts frame 3614 / 120.467s, "Give every word one more number. What would two numbers look like?" verification.json: firstSpokenWord 112.433, lastSpokenWordEnd 119.033, closingHold 1.433s, readerStationErrorPixels 0.0 at 1280 and 390. Any re-time must preserve the 1.433s question hold + B021 seam, not just fit the voice window. — src: oned/README.md:5-11; direction/closing-question/verification.json
3. **Terminology shifts downstream: B020 says "era", computer recap renames it "history" (later "age").** B020 spoken: "represent the galleon's size and era independently?" (transcript.txt:39; voice-recipe approvedText, independent transcription drops only possessive at sibilant). computer/Direction-section-transcript.txt 0:07: "one for size and one for history", 1:10 "size, age, and speed". On-screen/axis labels for B021+ must pick one term or explicitly bridge era→history, else B020's question appears unanswered. — src: oned/transcript.txt:39, direction/closing-question/voice-recipe.json; computer/Direction-section-transcript.txt:3,25

## Assessment
- claims: 3; sourced: 3; duplicates: 0; gaps_closed: 1 (primary cue-sheet existence); decision_changed: 0
- plan_ready: no — B020.md stub, live integration/Ravi review pending. Never self-reviewed; reviewer ravi, pending-review.

STATS: `N-508,B020,W,done-unreviewed,claims:3,sourced:3,duplicates:0,gaps_closed:1,plan_ready:no,effective:pending-review,reviewer:ravi,json_writes:0,branch:muse/sz-jobs`
