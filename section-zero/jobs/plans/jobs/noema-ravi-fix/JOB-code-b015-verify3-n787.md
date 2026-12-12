---
id: N-787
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
# N-787 CODE B015 patch n778 independent verify (simulate only)

Inputs: `JOB-code-b015-applyfix-n778.md`, `patch-B015-twice-n778.json`,
FAIL source `JOB-code-b015-twice-verify2-n769.md`. Targets read-only:
`integrated/section-zero/b011-015.json`,
`integrated/section-zero-b001-035.final.json`. Python in-memory
simulation only; `integrated/` untouched, nothing applied. Ravi reviews.

## Claims (3) — python-checked, every N-769 FAIL reason re-tested
1. Insert + caption FIXED: all preconditions hold pre-patch (`beats[4]`=
   B015, no on-screen `twice`, exact folding-rule child order, opacity
   `[[80.9533333333,1],[81.2033333333,0]]`, cue/asset absent in root).
   Sim insert at `children[7]` gives
   `[...,matching-brass-span-2,twice-word-token,registered-pin]` — not
   appended. No caption op in patch; `beats[4].written.caption`
   byte-unchanged in sim, exactly one `"twice"` in it. On-screen becomes
   `[galleon,yacht,anything,2,4,8,twice]`, exactly 1x `twice-word-token`.
2. Cue resolvable + measured FIXED: sim adds root cue
   `b015-twice-second=78.912`; node `time`/`tracks.opacity` references
   resolve, 2.041s window to parent fade 80.953, no
   `arithmetic-arithmetic` (75.813) reuse, no TO-MEASURE. Independently
   corroborated on `B015_ravi.wav` (48kHz mono, 8.12s; voice-15 start
   74.911667): RMS 78.3–78.4 = 0.0 (silence), 78.562–78.662 = 0.157
   ("That"), 78.7–78.8 = 0.0001 (gap), 78.802–78.902 = 0.014 (consonant),
   78.912–79.012 = 0.174 (full vowel) — cue lands at full audibility.
3. Asset exists FIXED: no `arithmetic-twice-word-glazed` in ops.
   `integrated-v5/assets/opening/muse/final/token-twice-b015.webp`
   exists, PIL 690x204 WEBP, sha256
   `e6d8543c3c64e6ec59fa46881c94d684f3afe57e3bef36b0e6eacb5d2b6649ea`
   matches patch copy/register ops and abort-gate; copy dest
   `assets/opening/muse/final/token-twice-b015.webp` absent pre-apply
   (no overwrite); sim-registered asset resolves from node. Box
   `[-91,-100,182,54]` ratio 3.370 vs asset 3.382 (~undistorted), bottom
   -46 above brass top -16. Minor: register entry carries extra `note`
   field vs typical `{src,sha256}` — presumed harmless, Ravi confirms.

## Verdict: apply-ready YES (gated)
All four N-769 FAIL-apply-ready reasons (append ordering, unresolvable
TO-MEASURE cue, nonexistent asset, caption duplication) are fixed and
simulation-verified. Remaining gate is only the one N-778 itself keeps
open: Ravi applies, then player-checks legibility/collisions at
78.912/79.5/80.9/81.1 with `registered-pin` still on top. Not applied
here. gaps_closed 0, plan_ready no.
