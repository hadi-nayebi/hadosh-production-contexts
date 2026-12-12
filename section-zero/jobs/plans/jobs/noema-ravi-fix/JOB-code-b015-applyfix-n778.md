---
id: N-778
beat: B015
kind: CODE
owner: noema
reviewer: ravi
status: done-unreviewed
claims: 3
verified: 0
wrong: 0
duplicates: 0
gaps_closed: 0
plan_ready: no
---
# N-778 CODE B015 apply-ready fix (patch only, simulate)

Fixes every N-769 FAIL-apply-ready reason in `patch-B015-twice-n778.json`
(supersedes n759). `integrated/` untouched; python in-memory simulation
only. No self-review; Ravi reviews/applies.

## Claims (3) — python-simulated, all PASS in sim
1. Insert + caption: node inserted at folding-rule `children[7]`
   (after `matching-brass-span-2`, before `registered-pin`), not appended;
   exact child-order precondition aborts on mismatch. Caption op removed:
   `beats[4].written.caption` already carries the full caption, sim
   confirms it byte-unchanged (no duplicate).
2. Cue measured + resolvable: `b015-twice-second=78.912` added to root
   cues by patch op. Measured on `B015_ravi.wav` (voice-15 start
   74.911667): "That" onset 78.562, "twice" consonant from 78.802,
   vowel rise 78.922; cue at full audibility, 2.041s window to parent
   fade 80.953. No `arithmetic-arithmetic` (75.813) reuse, no TO-MEASURE.
3. Asset exists: dropped nonexistent `arithmetic-twice-word-glazed`;
   uses existing `token-twice-b015.webp` (690x204,
   `integrated-v5/assets/opening/muse/final/`, sha256 `e6d8543c…6649ea`
   verified in sim) with copy+register ops and sha abort-gate. Box
   resized to asset ratio `[-91,-100,182,54]` (bottom -46, above brass
   top -16). Sim: exactly 1x `twice-word-token`, on-screen
   `[galleon,yacht,anything,2,4,8,twice]`, asset resolves in root.

Remaining gate (not claimed): Ravi player-check legibility/collisions
78.912–81.203. gaps_closed 0, plan_ready no.
