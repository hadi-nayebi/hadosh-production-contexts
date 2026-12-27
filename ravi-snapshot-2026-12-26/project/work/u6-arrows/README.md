# U6-ARROWS — Unit 6 tip arrows into live spec (Dec 26, 2026)

Merged into `unit6-build/spec/`:
- `arrows.json` (new): 28 tip arrows (fleet 13 + house 12 + house mean + mean +
  step original) from `spec-pending/spec-full-2323-pending/u6-arrows-pending.json`
  tracks/runs verbatim (scalar tip component -> one CONSTANT key), hub_spans
  [[1,2323,Hub | local]], material Glass • object emission, plus `axis_dashes`
  verbatim from `spec-pending/u6-axis-dash-fill.json` (U6-AXIS-DASH fill merged
  here so arrows.json is complete). Facing pending NOT merged here (GEN-owned;
  live spec already carries u6-facing.json from the sibling full-spec merge).
- `anim.json`: shaft/head Object.color channels for all 28 arrows (kit names
  Shaft | id / Head | id), dump colour on GEN timeline, RDP linear refit,
  MF3 house alpha zero before GEN 1892. Other owners untouched.
- `TODO-FILL.tsv`: shaft_d + axis_dashes.owner rows removed (done); mean_edge_fade
  re-owned U6-ARROW-EXTRAS, arcs re-owned U6-ARCS.
- `kit/arrow_layer.py` verify_looks: grid-only plan (no arrows planned, none
  built) passes instead of empty-evidence assert (crude fault 2); built-but-
  unplanned fails by name. Cases added to kit/test_arrow_layer.py.

shaft_d derivation: kit head_len = 8.5*shaft_d set to the v5g evaluated head
length (median head z-column, alpha>0.5). The v5g head is already the x2 upgrade
with stable overlap factor baked per arrow, so kit head = v5g head size, overlap
shrink constant per arrow (never per-frame flicker), round shaft thickened from
the sub-pixel v5g rod to standard proportion. Exits per asset as v5g alpha fades
in colour channels; absence by drawn_runs hide_render.

Evidence (from PROJ):
- `python3 work/u6-arrows/build_u6_arrows.py` -> build.log (28 items, colour
  channels + static, axis_dashes 3)
- `python3 work/u6-arrows/probe.py` -> probe.log PROBE PASS (plan census, house
  earliest GEN 1892, anim_problems none, colour owners complete, house alpha
  zero before word, known-bads refused by name, verify_looks grid-only)
- `python3 kit/test_arrow_layer.py` -> test_arrow_layer.log PASS
- `python3 kit/dryrun_build.py unit6-build/spec --range 1-702` -> dryrun-c1.log:
  L2c_arrows ok, L6c_grid ok; only failures L4_anim/L4b_hide/L6e_facing
  Average glint / Common origin (props library 136 vs 243 declaration,
  owner U6-PROPS-LIB-2; not arrows). No Blender run (as-is loop owns slot).

Remaining picture gaps (exact):
- 48 arcs GEN 1065-1350 not built (no kit curve layer) owner U6-ARCS.
- Pin/Nucleus 13+13, Arrow base caps 28, Mean shaft/tip edge lines (MF6 fade
  exit GEN 1353), house-mean shrink exit: not in kit tip rig, owner
  U6-ARROW-EXTRAS.
- Shaft screen floor: world-constant shaft, no distance driver; far frames can
  read under the line floor (MF12 driver not in kit tip rig) owner
  U6-ARROW-EXTRAS.
- Intended-difference entries for kit arrow geometry vs v5g names: GEN/compare
  owner (compare_u6), not written here.
- Dryrun C1 not full PASS until props library lands (U6-PROPS-LIB-2).
