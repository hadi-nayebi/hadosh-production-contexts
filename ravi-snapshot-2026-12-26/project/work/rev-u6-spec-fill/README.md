# REV-U6-SPEC-FILL — verdict: right way

Scope reviewed: `unit6-build/extract_spec_u6.py` + `unit6-build/spec/` at GEN
1–1319 (C1 1–702 complete, C2 to 1319), values from accepted v5g dump,
retime map B, MF1–MF16. Spec not edited by this review.

## Evidence (rerun by reviewer, cpulock --job REV-U6-SPEC-FILL)

- Extract rerun `--end 1319`: rc 0, all 16 spec/pending/proof files
  byte-identical to before (`hashes-before.txt`, `extract-rerun.log`).
- Dry runs `kit/dryrun_build.py unit6-build/spec --range 1-702` and
  `--range 1-1319`: every layer ok except `L6c_grid`
  `FakeMatrix.Identity` dry-run stand-in gap (owner
  KIT-DASH-DRYRUN-IDENTITY, running) — not a spec defect. Props blend has
  since landed (U6-PROPS-LIB done): census 136 objects, L2/L4/L4b ok.
- Independent probe (`probe.py`/`probe.log`, reads dump directly):
  - Census exact: 501 = kept 136 + kit_arrow 112 + axis_dash 60 + arc 48
    + light_sweep 28 + leader_removed 9 + later_chunk 107 + camera 1.
  - Retime map B independently: GEN 2323 f, cuts 93, inserts 70,
    "house." v5g 1927 → GEN 1892.
  - Hub O: 13 fleet shaft origins coincide, spread 0.0 at GEN
    1/100/350/700/1319; sets hub = [3.935529232, 2.896189451, 1.785004735].
  - Grid: one local instance at Hub | local, window 1–1916
    (1892+24 exit), z_axis true with reason (Z introduced Unit 4), no
    house grid, no workshop library/sign (MF1/MF2/MF16).
  - Leaders: 9 removed, none in layout, declared
    removed_v6/must_not_draw_gen with GEN spans, ≤7 word labels (MF4).
  - House: must_not_draw_gen 1–1891 declared; 87 Home/house objects in
    later_chunk, none of the house fan in kept scope (MF3).
  - Hide runs match drawn (presence × alpha>0.01) for all 136 kept,
    zero mismatches (MF14); layout rest loc worst err 5e-10.
  - Anim vs dump on drawn frames: worst location 3.7e-5, scale 3.5e-5,
    colour 3.6e-4 (MF5 grow windows excluded). Sparse: C1 max
    39 keys/channel (227 ch), C1+C2 max 50 (541 ch, 1195 static,
    7964 keys) — no per-frame baking.
  - MF5 grow-from-dot applied Follow cutter/houseboat (665–681) and
    Voyage (1205–1221); Destination/Boatness later scope. No baked
    FONT rotation channels (MF10 constraint, props owner).
  - Arrows pending declared: 13 tip tracks in spec-pending, shaft_d
    TODO owner U5-ARROW-3D (running); arcs same owner. Props owner
    U6-PROPS-LIB (done at probe time). Sound spec = U6-AUDIO output
    plus _status only (MF15 clean bed, 2323 f).

## MUST-FIX

None. Critical list (spec fill + story order) covered above.

## ARCHIVE

1. Camera rig dolly timing wrong in C2 scope: reference move is GEN
   759–787, rig dolly spreads it LINEAR 758–1319 (extract rail sampling
   misses the move end). Not must-fix for this job: C1 consumer camera
   is static and exact (dolly 0 through 758), TODO row declares MF9 rig
   owner U6-CAM-RIG (running, tasked fit C1+C2 1–1319) and no C2 GEN
   job is scheduled; archive disposition job U6-CAM-RIG. Warning for
   that owner/parent: a later extract rerun (C3 fill) overwrites
   camera.json rig — preserve the cam-rig fill or merge after.
2. TODO owners U6-AXIS-DASH, U6-LIGHT-SWEEP, U6-SPEC-FILL-C2 named in
   TODO-FILL.tsv but absent from jobs.json. Axis dashes are drawn in C1
   (60/60 GEN 1–702), arcs by 1319 (owner U5-ARROW-3D live), sweep and
   later chunks after 1319. Parent must register U6-AXIS-DASH before
   U6-GEN-C1 builds, or C1 ships without axis dashes. Lesson written
   into section_zero_unit_upgrade Spec fill checks (owner live in
   register at code-done).
3. Stale prose after C2 extension: assets library_job "136 C1 layout
   objects" (136 is C1+C2; props census correct), intended-differences
   MF5 text says Voyage in later scope (applied), MF3 "C2+ fill".
   No consumer reads must_fix text (grep: only extract writes it);
   dropped.
4. Grid pulses [] declared "review call": constant contrast while on
   satisfies the grid grammar; pulse count is per-grid and judged on
   the draft Hadi watches. Dropped, flagged here.
