# Unit 6 C1 must-fix repairs (H205)

Code-only, no Blender slot taken, no render. Measured minutes (task receipt
to each job's proof): job 1 = 6.6, job 2 = 4.7, job 3 = 4.5, total 15.8
against estimates 10 + 20 + 10. Numbers below are printed in `summary.log`
and the per-job logs beside this file.

## 1. U6-C1-HOUSEBOAT-ALPHA — fixed in spec, redraw pending

Root cause: channels 1440/1441 (`Head | houseboat`, `Shaft | houseboat`
alpha) had collapsed the v5g curve to its later plateau: 0.86 from frame 1.
v5g holds 1.0 through C1 and only fades to 0.86 later, so setting 1.0
everywhere would also have been wrong. Rebuilt both channels from the
retime-mapped v5g alpha over the drawn run; after: alpha 1.0 at frame 1 and
702, max |spec − v5g| 0.140005 before → 0 after, 1418 frames off before.
Sweep of all 137 channels with the same source: the same error class is
exactly these 2 channels; 26 are the intended MF3 house entrance shift, the
rest sit at refit tolerance (worst other 0.000200). Dry-run 1–702 PASS
(`dryrun-1-702.log`). The existing GEN dump still carries 0.86, so compare
still FAILs houseboat colour (worst 0.14000260829925537, 702 frames) until
the next Unit 6 Blender admission redraws it. Not declared away.
Evidence: `fix_houseboat_alpha.py`, `houseboat-alpha.log` (its "rebuilt
1..2046" label predates the final 1..2100 rebuild; values in the log are
the final ones).

## 2. U6-COMPARE-DECLARATIONS — declared narrowly, residuals stay visible

`compare_u6.py` gained three judged pair channels plus the origin-grid
pattern; `spec/intended-differences.json` now holds 303 entries (99 new:
58 kit-geometry Head/Shaft + mean edge, 26 presence-scale Pin/Nucleus,
3 origin-grid presence, 12 duplicate-of #2; 2 inert entries dropped).
Each declaration is a presence requirement judged on span, alpha, colour,
axis direction and origin (kit-geometry), translation/normalised Gram/
uniform scale (presence-scale), or exact base identity (duplicate-of).
Selftest plants PASS: good pairs pass; absent, undrawn, alpha-0, shifted
origin, shifted duplicate, absent grid and a malformed declaration each
FAIL/refuse by name (`compare-selftest.log`).

Compare rerun on the existing GEN 1–702 dump vs v5g: 173 FAIL entries
before → 89 after (`compare.log`, `compare-proof.json`). Remaining
families, all archive residuals except houseboat: fleet colour residual
44 (worst 0.00015777349472045898), drum 31, Follow/ID/Role base 12,
houseboat alpha on the old dump 2. No matrix, presence, naming, grid or
duplicate family remains. Archive residuals were kept visible, not
declared away; #2 duplicates are identity-judged so the same residual is
not double-counted. Camera worst 6.129398049115053e-07, worst matrix
2.07643024623394e-05.

## 3. U6-HIDE-PARTITION — 90 kit rows added, axis-dash kit blocker named

The verify listing diff truncated to five names; counts show the whole
kit layer was missing from the partition, not only Arc/Axis dash/Glow.
Added 90 kit-built rows to `spec/u6-hide-render.json` (243 → 333 objects),
windows taken from `spec/arrows.json` drawn_runs: Head/Shaft/Pin/Nucleus,
mean edge, Arc, Glow run. Proof in plain Python with the builder's own
`spec_eval.hide_plan` + `check_expect.hide_listing`: plan listing plus the
axis-dash residual equals the recorded build listing at every sample
frame (280, 202, 185, 262, 226); every kit row matches GEN C1 presence;
a shifted-window hostile plant breaks the listing (`hide-partition.log`).
Dry-run 1–702 PASS with L4b_hide ok (`dryrun-hide-1-702.log`).

Blocked, kit-side: Axis dash rows cannot live in the hide spec. Axis
dashes are built in the L6c grid phase after L4b_hide (their GN group
reads the camera), so a hide row fails L4b carrier resolution in dry-run
and real build alike (measured, then reverted). Residual is exactly the
3 axis dashes hidden outside 340–699. Fix for the kit owner: state axis
dashes in `build_unit.hide_plan` like leaders, with L4b skipping
not-yet-built carriers; verify_hide then judges them after L6c. Until
then verify_hide still needs the as-is skip for those 3 names only.
Origin grid likewise stays out: built in L6c, never hide_render.
