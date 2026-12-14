# FIX-B016 size-* cue slice — prepared exec1011-1214 2026-12-14 10:12 EST (row 25182)

Source landed in-tree: plans/context/reports/REVIEW-B016-B021-SYNC-V99.md (95 lines, head 42a839e2 GH1 exec1011).
Method in source: cue-vs-ASR, B016 baseline -3.43 s, moved cues in sync, stale cues below.
Voice move for B016-B018 was +6.00 s (source); applying +6.00 s beat-local/word-anchored
shift to each stale cue (never absolute film seconds) gives:

| cue | measured offset s | shift s | residual s | within 0.35 |
|---|---:|---:|---:|---|
| size-maybe | -6.01 | +6.00 | -0.01 | yes |
| size-choose | -6.09 | +6.00 | -0.09 | yes |
| size-numbers | -6.11 | +6.00 | -0.11 | yes |
| size-more | -6.01 | +6.00 | -0.01 | yes |
| size-carefully | -6.07 | +6.00 | -0.07 | yes |
| size-suppose | -6.17 | +6.00 | -0.17 | yes |
| size-these | -6.05 | +6.00 | -0.05 | yes |
| size-three | -6.09 | +6.00 | -0.09 | yes |
| size-vessels | -6.07 | +6.00 | -0.07 | yes |

Max |residual| 0.17 s. Do NOT move size-order..size-larger (already in sync),
do NOT move B018 (in sync, +0.02 principal), both voice modes share onset by
construction (source). Next slices after B016 lands+review: B017 era-galleon/
era-earlier/era-move (+6.00, residuals -0.06..-0.08), B019 recap-* and B020
closing-* per source table (different shifts, separate slices).

Blocker to apply: cue compartment repo path+branch not named in row/report;
paths tried GH2 exec1011 on muse/sz-next and muse/section-zero-polish
(system/scenes/section-zero/b016-020.json, system/scenes/section-zero-b001-035.final.json)
all MISSING. Dispatcher/Ravi: name path+branch in row 25182 or land with
48159 dl10:20 EST. Acceptance on apply: same cue-vs-ASR baseline |offset|<=0.35
per beat both modes + frame checks at principal events + validator + stills,
different-worker review, producer does not flip own row. json_writes=0 prepared only.
token exec1011-1214
