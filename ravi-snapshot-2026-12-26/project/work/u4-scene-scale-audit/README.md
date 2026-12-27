# U4-SCENE-SCALE-AUDIT — Unit 4 world scale vs locked Unit 3 (Dec 26, 2026)

Read-only prep the first Unit 4 build consumes. Rules
(section_zero_standards): every object at its real 3D location and
size from scene geometry, one world frame, only the camera moves;
workshop look identical in the workshop; arrow thickness
world-constant, head proportion judged in world on grown frames.

Evidence: `audit.py`, `scale.csv` (1516 rows), `known-bad.log`,
`run.log`, `rerun.log` (re-run diff-empty, CSV unchanged).

## Method

Settled size is the median world-matrix basis (column norms) over
grown drawn frames, basis max at least 0.98 of the drawn max; the
window is disclosed here and the grown count is in `scale.csv`.
World dims are geom bbox dims times settled basis where the geom
dump has the mesh. The locked reference is the pool of all
reference_chunks 6 Unit 3 GEN chunk dumps; a same-name counterpart
takes its settled basis from the chunk with most grown drawn
frames, named per row in `scale.csv`. Ratio PASS is every axis
inside the tolerance in `audit.py`; outside is FAIL-SCALE, or
FAIL-SCALE-ANISO when axes diverge from each other. No drawn
counterpart is NAMED-NEW: measured absolute, never silently passed.
Grid membership comes from the origin-grid audit table and workshop
membership from the workshop-look audit table, assembly-derived,
not keyword-invented.

## Known-bad first, PASS

Plants through classify()+judge() together (known-bad.log): planted
2x boat FAIL-SCALE, one-axis card FAIL-SCALE-ANISO, NaN and string
basis NONFINITE, extra Fleet member judged NAMED-NEW, lowercase
fleet and Hull synonym near-miss named, grid rig RIG, never-drawn
card NEVER-DRAWN. Unit-scale plants: 0.01 FAIL-UNIT-SCALE, 1.0
PASS, absent NAMED-ABSENT, NaN NONFINITE. Locked reference
u3-gen keys 1582, drawn-measured 1120, self-PASS 986 (the rest
rigs); self-judge scope stated — the independent scale evidence is
the live common-name median below.

## Census

keys 1516, judged 1168, named_unjudged 348, sum 1516,
difference 0. Families: arrow 68, boat 4, card 40, grid 121,
near-miss 43, other 563, workshop 677. Verdicts: FAIL-SCALE 30,
FAIL-SCALE-ANISO 21, NAMED-NEW 317, NEVER-DRAWN 160, PASS 800,
RIG 188. Named unjudged reasons: NEVER-DRAWN 160, RIG 188.
Near-miss 43 named in run.log (Model speedboat/houseboat, Clear
plate longship family, leader/filament/pin boat-name members).

## Findings

- Same world scale overall: common_counterpart 948, ratio_axes
  2844, ratio_median 1.0000, within_tol_axes 2639. The workshop is
  exact: family workshop judged 648, pass 648, fail 0, ratio_min
  1.0000, ratio_max 1.0000.
- Boat shapes: judged 4, pass 0, fail 2, new 2. Fleet Speedboat
  ratio 1.3716 and Fleet Houseboat ratio 1.3388 against their
  locked fleet scale; Fleet Cutter and Fleet Houseboat.001 are
  NAMED-NEW. Focus boats sit bigger than the locked fleet scale.
- Cards: judged 27, pass 15, fail 10, new 2, ratio_med 0.9703.
  The fails are five Rim/Glaze pairs at ratio 0.8211 to 0.9454:
  per-boat card rig scale, not one card size.
- Arrows: judged 29, fail 12, new 17. The fails are Shaft members:
  shaft basis encodes data length and focus thickness, so a
  same-name basis ratio is not a scale defect by itself. World
  proportion on grown frames holds: arrow_heads 16, head_len_med
  0.1540, head_base_med 0.1320, shafts 13, shaft_d_med 0.0179,
  shaft_len_med 1.2174, head_len_over_shaft_d 8.5866.
  arrow_head_rigs_empty 13 (Head rigs, cones are Arrowhead rows).
- Grid: judged 104, pass 27, fail 4, new 73 (the speed grid is
  new in Unit 4). grid_extent span 6.1380 4.1020 1.3090 from
  member centres; family wdim_max_max 6.7200. The fails are the
  tray Focus ring pair at ratio 2.0396 and 2.0397 with flat z ratio
  0.0184 and 0.0182.
- Other fails named in run.log: Focus ring pair at ratio
  1.5321 to 1.6870 and Porcelain pin.002 1.5321 (focus emphasis
  scale), readout punctuation Ink brackets/comma at ratio 0.6207
  to 0.6634, Ink digit at 1.2321, Photo frame family at 0.7694,
  Ink HOUSEBOAT/SPEEDBOAT at 1.1695 and 1.1820, and data-length
  members (Shaft, Leader thread, Copper line) whose basis is
  length, not scale.
- World extent of judged members: span 17.6700 9.8407 6.8563.
- Unit scale settings: unit_scale_settings_found 0 in either
  dump, verdict NAMED-ABSENT. Same scale is proven by the
  common-name ratio_median 1.0000, not by a settings record.

## Decisions written into U4-GEN-INPUTS

(1) GEN workshop from the linked set at locked scale; scale check
re-proves workshop ratio 1.0000. (2) Focus boat scale declared per
scene (Speedboat/Houseboat bigger than locked fleet scale) or
matched to locked fleet scale; Cutter and the second houseboat scale declared
with them, same kind consistent in neighbours. (3) Card scale
declared from the kit label builder per boat, label pixel size
proved by the label check, never a silent per-boat rig scale.
(4) Arrow thickness world-constant and head proportion proved in
world on grown frames; shaft length is data, judged separately
from thickness. (5) Focus ring/pin emphasis scale declared or
matched to locked scale. (6) Grid extent declared per grid and
dissolved inside frame (camera-framing decision stands).
(7) GEN sets and proves unit scale settings explicitly at build;
dump absence never inherited. (8) Readout/photo/ink scale
differences decided by their label/photo consumers, named here
so they are not carried silently.

## Named limits

Settled window is grown frames only; continuously scaling members
can have few grown frames (card rows in scale.csv), so settled
basis is a grown-state size, not a whole-span size. FONT, CURVE
and EMPTY members have no geom dims: basis only, no world dims.
Reference chunk choice is most-grown-frames per name; a member
whose locked size changes across chunks is judged against its
most-grown chunk, named in scale.csv. Local geom dims are static;
animated geometry scale beyond basis is not judged. Unit scale
settings are absent from both dumps. Label pixel sizes and camera
framing are their own audits, out of scope here.
