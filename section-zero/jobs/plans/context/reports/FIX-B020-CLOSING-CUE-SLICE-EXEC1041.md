# FIX-B020 closing-* cue slice — prepared exec1041-1214 2026-12-14 10:41 EST (row 25182)

Source landed in-tree: plans/context/reports/REVIEW-B016-B021-SYNC-V99.md
(B020 baseline -2.43 s, 5 moved cues -2.49..-2.35; voice onset 123.21
both modes; closing-build 112.853 vs "build" 123.61, offset -8.32 s).
B020 stale cues form TWO groups, so no single shift lands all within
0.35 s. Per-cue word-anchored shift = -offset (beat-local, never
absolute film seconds):

| cue | measured offset s | shift s | residual s | within 0.35 |
|---|---:|---:|---:|---|
| closing-build | -8.32 | +8.32 | 0.00 | yes |
| closing-map | -8.30 | +8.30 | 0.00 | yes |
| closing-size | -8.28 | +8.28 | 0.00 | yes |
| closing-era | -8.24 | +8.24 | 0.00 | yes |
| closing-meaning | -2.28 | +2.28 | 0.00 | yes |
| closing-all | -2.24 | +2.24 | 0.00 | yes |
| closing-words | -2.26 | +2.26 | 0.00 | yes |

Group check: build-group spread 0.08 s (mean shift +8.285, max residual
0.045); meaning-group spread 0.04 s (mean +2.26, max residual 0.02) —
per-cue shifts above are the exact form, group means also pass 0.35.
Residuals analytic; acceptance requires re-measurement cue-vs-ASR
|offset|<=0.35 per beat both voice modes + frame checks at principal
events + validator + stills, different-worker review, producer does
not flip own row.
Do NOT move closing-what..closing-independently (moved, in sync) or
B018 (in sync). Order: apply LAST, after B016 size-*, B017 era-*,
B019 recap-* slices land and are reviewed. Blocker to apply: 48546
ESC-B016-CUEPATH-1020 dispatcher dl10:50 EST naming cue compartment
branch at head; nobody guesses, no JSON from memory.
json_writes=0 prepared only.
token exec1041-1214
