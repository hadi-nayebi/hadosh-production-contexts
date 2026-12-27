# U3-REBIND-C04-BEAD: chunk c04 rebound on the reviewed bead fix

Run Dec 26, 2026 06:25-07:11 EST. Bead undrawn in c04 (2189-2948);
provenance only. No manifest/pin/classification hand-edited; delivered
C5 files untouched (SHAs in `c5-untouched.log`, unchanged).

## Stale before (`stale-before.log`, `stale_before.py`)
Manifest u3_props 22a5d50d vs live a81f68da STALE; pin script daad52b4 vs
live 31661ee2 STALE; pin inputs arrows.json + intended-differences.json
STALE. After (`stale-after.log`): every manifest input, pin script and
pin input same as live.

## Steps
- Dry run PASS: from PROJ `python3 kit/dryrun_build.py unit3-build/spec --range 2189-2948`
  (`dry-c04.log`, under cpulock).
- Build+dump one Blender session queued on blender.lock behind c03
  (`session.sh`/`session.log`): build 2189-2948 rc 0, blend
  `unit3-build/Picture-03-GEN-c04.blend` SHA-256
  c7fe841368f329130ace305b1985734db4713fd122c2b6401dafd494041173d4;
  dump 2159-2978 rc 0, keys 1651, not_evaluated 0 (`dump-c04.log`).
  Composition bad 32 is information-only (camera rig + bead lift rows,
  same class as C6).
- Compare PASS: from PROJ `python3 unit3-build/compare_gen_u3.py unit3-build/dump-gen-c04 --gen gen --ref v6 --out work/u3-rebind-c04-bead/compare-c04.json`
  fails 0, frames 2159-2978, judged matrix 641305 / presence 760960 /
  colour 657056 / head_geometry 7243 / boat_arrow 7243 / leader 1265,
  camera worst 3.55e-05 px (`compare-c04.log`).
- Re-pin: `draft/pin_compare.py u3 ... --by U3-REBIND-C04-BEAD --chunk c04 --write`
  honest PASS, 5 inputs (`pin-c04.log`). Hostile wrong proof label
  refused by name rc 4 (`pin-hostile.log`).
- Draft redrawn 254 frames step3/40%/samples1 via render_chunk.sh
  (slot-wait retries in `draft-wait.log`); draft-frames PASS recorded
  by render_chunk (`draft-c04.log` tail).
- every-frame-compare recorded PASS, no caller command (`record-c04.log`).
- unit-gate recorded FAIL G11 only, 19 failing + 5 flagged pairs, every
  pair printed (`record-gate-c04.log`, structured `gate-c04.json`).
  Never re-recorded PASS.

## Card re-classification (per-pair probe, never the gate message)
`classify_pairs.py` derives pairs from the gate's structured g11 json
plus per-pair probe detail (overlap frames, card speed, settled gap):
19 class B (1-2 frame overlaps at 66-88 px/frame fly-in, plus the
speedboat/hovercraft-pin landing-bounce apex f2583-2584; settled gaps
21.2-570.7 px once landed) + 5 class C (clearance only, worst moving
gaps 0.7-7.4 px), class A 0, class D 0 (`classify-pairs.log`,
`pairs.json`). Same pairs/gaps as the pre-rebind classification.
`film_gate.py classify u3 c04 --by U3-REBIND-C04-BEAD --review REV-U3-REBIND-C04-BEAD --pairs work/u3-rebind-c04-bead/pairs.json`
RECORDED (`classify.log`): unit-gate FAIL delivered for Hadi judgment,
judgment pending-hadi. The 19B+5C judgment is still Hadi's.

## Verify (`verify_final.py`, `verify-final.log`)
Manifest blend+7 inputs, pin script+5 inputs, draft-frames PASS,
every-frame-compare PASS, unit-gate FAIL and classification all bound
to live blend c7fe8413 and current manifest; dump sealed to live blend,
frames 2159-2978, not_evaluated []; 254 draft PNGs.

## Limits
G11 judges card bbox rect vs pin/head points, not card-vs-card or
leader threads (same as C4/C5/C6). Classification reasons derive from
the probe; class A refusal in classify_pairs.py is transient<=3 frames
+ settled-late gap >=8 px.
