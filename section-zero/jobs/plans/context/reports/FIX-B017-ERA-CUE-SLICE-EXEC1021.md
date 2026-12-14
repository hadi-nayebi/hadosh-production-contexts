# FIX-B017 era-* cue slice — prepared exec1021-1214 2026-12-14 10:21 EST (row 25182)

Source landed in-tree: plans/context/reports/REVIEW-B016-B021-SYNC-V99.md
(B017 baseline -3.44 s, 8 moved cues spread -3.52..-3.42; era-earlier
90.253 vs "earlier" 99.78, offset -6.08 s; voice onset 97.99 both modes).
Voice move for B016-B018 was +6.00 s (source); applying +6.00 s
beat-local/word-anchored shift to each stale cue (never absolute film
seconds) gives:

| cue | measured offset s | shift s | residual s | within 0.35 |
|---|---:|---:|---:|---|
| era-galleon | -6.06 | +6.00 | -0.06 | yes |
| era-earlier | -6.08 | +6.00 | -0.08 | yes |
| era-move | -6.06 | +6.00 | -0.06 | yes |

Max |residual| 0.08 s. Do NOT move other era-* cues (moved, in sync),
do NOT move B018 (in sync, +0.02 principal), both voice modes share
onset by construction (source). Order: apply after B016 size-* slice
(plans/context/reports/FIX-B016-SIZE-CUE-SLICE-EXEC1011.md) lands and
is reviewed; then B019 recap-* / B020 closing-* separate slices
(non-uniform shifts, per-cue word anchoring needed).

Blocker to apply: cue compartment repo path+branch still not named
in row/report; root cue table path in source is Ravi-local
(work/compartments/wt/...) and fragment/root paths tried GH2 exec1011
on muse/sz-next + muse/section-zero-polish were MISSING; 48159
head-land dl10:20 EST missed, still absent at head 7285abfc GH1
exec1021. Dispatcher/Ravi: name path+branch in row 25182 or land it
with 48159/48252 by dl10:40 EST (r-559). Acceptance on apply: same
cue-vs-ASR baseline |offset|<=0.35 per beat both modes + frame checks
at principal events + validator + stills, different-worker review,
producer does not flip own row. json_writes=0 prepared only.
token exec1021-1214
