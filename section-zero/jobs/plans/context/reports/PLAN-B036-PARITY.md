# PLAN-B036-PARITY (row 2440) — report

2026-12-13 06:28 EST, Ravi (subagent), json_writes 0, no GitHub direct.

## STATS
- Verified I1-I6 against CURRENT staging via local mirror work/inbox-val:
  b036-040.json blob 5468a6b7184eeade3a530ebf2af4c180e381d8b0 = stage
  state.json rem entry, stage head e2827bfdc969969c0f8089b9b200c764adcbf9bb.
  Stale muse/sz-beat-B036-parity branch not used.
- Current clock: beat film 264.051-269.788, voice-b036 264.149-268.375;
  prim-track local + 7.733333 = film (root clock hold segment).
- Result: 4 PASS (I1, I3, I4, I5), 2 FAIL (I2, I6). Fail items minted as
  ATOM-B036-GHOST-CHIPS-END row 12530 and ATOM-B036-PERP-DRAW-ANCHOR
  row 12540 (duplicate check: no existing ATOM covers either).
- Frame render attempted (review.py --time 264.0 269.0 --fps 6, fast lane),
  killed at 120 s cap, 0 frames; verdicts rest on JSON cites.

## CLAIMS
- I1 PASS: prim28 B035 dissolve opacity 1->0 film 264.149->264.669
  (voice+0.00..+0.52).
- I2 FAIL: ghost chips prims[76-87] opacity 1 at voice start, staggered
  out by film 264.669; I2 required ended at beat start. -> row 12530.
- I3 PASS: grid prims[29-46] rgb(38,95,82) a0.47, axes prims[47-49]
  rgb(37,87,69) a0.67, fade film 264.169->265.769 (voice+0.02..+1.62).
- I4 PASS: ink-history/ink-size prims[56-57], dark-brown (34,24,13)
  lettering on transparent ground, no plaque, fade with grid.
- I5 PASS: vec prims[58-63] cream rgb(248,226,179) w9 under orange
  rgb(153,77,31)/green rgb(29,87,76) w6, dotPx 4, origin->tipSB/tipHB.
- I6 FAIL: perp prims[69-70] draw film 267.916->268.416, but locked
  B036 line has no "perpendicular" (TRANSCRIPT_LOCKED.md:9). -> row 12540.
- Full cites: plans/context/B036.md ## PARITY I1-I6 (row 2440).
- No scene JSON edited by this row; one enqueued commit via jobcommit.py
  --files only changed files.
