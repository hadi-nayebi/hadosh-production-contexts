# U4-C2-ROWS — C2 values for the Unit 4 spec merge (frames 681–1298, 1962 basis)

Output: `unit4-build/spec-c2-fill.json` (97 entries; spec/ untouched; U4-SPEC-MERGE is the single writer).
All commands run from PROJ under `render-slot/cpulock --job U4-C2-ROWS -- nice -n 15`.

| step | command | log |
|---|---|---|
| build fill (prints every value + source) | `python3 work/u4-c2-rows/build_c2.py` | `work/u4-c2-rows/build.log` |
| per-row proof (v3 vs fill) | `python3 work/u4-c2-rows/check_c2.py` | `work/u4-c2-rows/check.log` (ROWS 18 BAD 0) |
| known-bad fills + hostile shapes | `python3 work/u4-c2-rows/probe_c2.py` | `work/u4-c2-rows/probes.log` (PROBES ALL OK, 12 cases) |
| builder dry run, fill overlaid vs unfilled base | `python3 work/u4-c2-rows/dryrun_c2.py` | `work/u4-c2-rows/dryrun.log` |
| owner census for C2 requirement rows (worker_build rule 13) | `python3 work/u4-c2-rows/owner_census_c2.py` | `work/u4-c2-rows/owner_census.log` |
| README numbers from the stored fill | `python3 work/u4-c2-rows/facts_c2.py` | `work/u4-c2-rows/facts.log` |

## Entry shape (for U4-SPEC-MERGE)
`{row, op, target (spec file), select, value, reason}`; op semantics in the fill's `ops` dict and implemented in
`work/u4-c2-rows/c2lib.py apply()` (reference implementation the check uses). Ops: replace_channel and replace_runs
(same semantics as rows-B / rows-A), add_difference, set, assert (no write, must hold), splice_keys (look.json: replace
keys only inside window 681–1298, so C1/C3 keys untouched and the merge stays rerunnable), requirement (no write; names
the one owner job, rule 13).

## Rows
- **SO-2** viewfinder (B040 subtree: B040, 4 corners, Tag | 02, Ink | 02, 02 | enamel) first drawn f692 = B040 onset
  (take-onset word frames); grow f691→696 (ease shape kept), full on the flash f696, hide runs [[692,701]]. The literal
  "+10 f whole shift" was rejected: it would push the grow end past the exit key f701 and move the flash/shutter (VP-3).
- **CF-4** declared intended difference `shutter-blades-from-edges` (696–707).
- **VP-3** assert shutter sample 1115243 = (696−1)·1600+3243.
- **PS-2 + REFV5-3** already merged by U4-SPEC-MERGE (spec 20:32 UTC): print parent None at v5 loc
  (−4.477056, 5.294462, 3.042743), rot XYZ (1.431170, 0, 0), keys ×2.96661. Fill asserts it: spec world matrix vs dump-v5
  at f750 err 1.1e-07. Camera children in spec = B040, Flash only. Correction to PS-2's wording: the "02" counter (Tag/Ink/enamel 02)
  is a child of the viewfinder in the v3 dump, drawn with the corners 682–701, never with the print, so it stays with the viewfinder.
- **BT-3** print grow end key 719→718 → settle f717 (≤ end of "picture" f717, beat-timing-audit rule); v3 settle 718.
- **IMG / U4-PHOTO-C2** capture_frame 697 (derive_capture_frame on v3, blades 0 at 696–697, enter 698, full 701, clear 705);
  capture_source written; image names B033→B040-exposure-{draft,final}.png. Re-expose + apply owner U4-GEN-C2.
- **NE-3** declared `question-stillness-b041` (775–898). **NE-5** kept (houseboat shape f1176 on "houseboat" f1184).
- **NE-4** focus colour on spoken words (rows-A colours, 20 f ramp): houseboat in at B042 "houseboat" f911, out at B043
  "cutter" f991, back at B043 "houseboat" f1080; cutter in at B042 "cutter" f935, out at B044 "houseboat" f1184.
  48 splice entries (edge, line, glow C6, tablet; Body+Bounce; RGB). Axis pulses on size f1100 / history f1114 / speed f1139
  → owner U4-KIT-GRID-AXES (same channels as NE-1).
- **RD-C2C3** 7 dense channels → sparse exact keys (Houseboat bounce 34→8, Home scale 88→5, Patrol scale 243→5), worst
  motion change 2.4e-06.
- **RD-J16** cutter leader is kit item `B039 | Fine leader cutter` (more_items), no keyed channels: assert.
- **U4-G11-PATROL** v3 cutter-model clearance 94.3 px (worst f992 vs Arrowhead.011); boat-move bound from Unit 3 angles
  44.4 px → ≥ 8 px expected, no Delta offset; GEN re-proof owner U4-GEN-C2.
- **NE-6, PA-3, ROUNDTRIP** requirements to U4-GEN-C2 (look census on built C2; stillness 1290–1294 v3 max change 0.0,
  0 presence flips, re-prove on GEN dump; worst_px / intended_diff_frames from the GEN C2 compare).

## Kit changes needed
None for C2 values in this fill. NE-4 axis pulses ride the NE-1 kit route owned by U4-KIT-GRID-AXES (already a kit job).

## Limits (named)
1. NE-4 colour keys splice only inside 681–1298; colour state entering C2 is whatever C1 (rows-A) leaves at f680
   (context for both boats): consistent with the plan, but judged in the built picture by U4-GEN-C2 (NE-6).
2. PATROL clearance is a bbox bound on v3 + a move bound, not a GEN-dump measurement; re-proof owned by U4-GEN-C2.
3. BT-3 settle is the kit F-curve evaluation of the spec keys; the GEN-dump re-proof (judge_named) belongs to U4-GEN-C2.
4. Dry run (dryrun.log): both the filled copy and the unfilled base copy of the current spec (20:32 UTC merge) stop at the same
   pre-existing refusal, 'Map | houseboat | line | glow C6' material owner with no declared source library, so the fill's
   own layers were not exercised past that point by the builder dry run. Owner: U4-SPEC-MERGE (told in its task). check_c2.py
   applies every entry with the merge semantics and proves each row instead.
5. ROUNDTRIP values cannot exist before a GEN C2 dump; they stay TODO for the gate until U4-GEN-C2 fills them.
6. Took longer than the 20-min estimate (started 15:23 EST): cause = spec merge landed REFV5-3 mid-job (PS-2 rewritten to
   asserts) and the quadratic-time exact sparse fit on the Patrol channels (243→5) under nice 15 beside the C1 Blender build.
