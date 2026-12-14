# FIX-B019 recap-* cue slice — prepared exec1031-1214 2026-12-14 10:32 EST (row 25182)

Source landed in-tree: plans/context/reports/REVIEW-B016-B021-SYNC-V99.md
(B019 baseline -3.53 s from recap-word/numbers; voice onset 113.06 both
modes; recap-one 104.393 vs "one" 113.59, offset -5.66 s).
B019 stale offsets are NON-UNIFORM (-5.54..-6.74, spread 1.20 s), so no
single shift lands all cues within 0.35 s. Per-cue word-anchored shift
= -offset (beat-local, never absolute film seconds):

| cue | measured offset s | shift s | residual s | within 0.35 |
|---|---:|---:|---:|---|
| recap-one | -5.66 | +5.66 | 0.00 | yes |
| recap-number | -5.74 | +5.74 | 0.00 | yes |
| recap-identify | -5.90 | +5.90 | 0.00 | yes |
| recap-and | -5.54 | +5.54 | 0.00 | yes |
| recap-assign | -5.98 | +5.98 | 0.00 | yes |
| recap-order | -6.42 | +6.42 | 0.00 | yes |
| recap-aspect | -6.74 | +6.74 | 0.00 | yes |

Residuals are analytic (shift defined from measured offset); acceptance
still requires re-measurement cue-vs-ASR |offset|<=0.35 per beat both
voice modes + frame checks at principal events + validator + stills,
different-worker review, producer does not flip own row.
Do NOT move recap-word/numbers (moved, in sync) or
recap-their/express/meaning (-0.5..-1.0 off baseline, new ravi-b019
pace, not counted as drift in source). Do NOT move B018 (in sync) or
B020 (separate closing-* slice next: -8.3 group + -2.3 group).
Order: apply after B016 size-* and B017 era-* slices land and are
reviewed. Blocker to apply: 48546 ESC-B016-CUEPATH-1020 dispatcher
dl10:50 EST naming cue compartment branch at head; nobody guesses,
no JSON from memory. json_writes=0 prepared only.
token exec1031-1214
