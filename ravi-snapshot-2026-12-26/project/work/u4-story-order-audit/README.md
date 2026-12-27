# U4-STORY-ORDER-AUDIT — evidence (census redo -3, Dec 26)

Read-only. No spec edits, no Blender, no pins/manifests/draft/delivery.
Reproduce (cwd PROJ `~/workspace/projects/section-zero-blender`):
`nice -n 15 python3 work/u4-story-order-audit/audit.py --known-bad` → `known-bad.log`;
`render-slot/cpulock --job U4-STORY-ORDER-AUDIT-3 -- nice -n 15 python3 work/u4-story-order-audit/audit.py`
→ `run.log` + `table.csv` (1318 rows) + `rigs.csv` (88 named EMPTY rigs)
+ `leader-counts.csv` (11 ranges); re-run byte-identical (`rerun.log`,
modulo the cpulock wait line);
`nice -n 15 python3 work/u4-story-order-audit/probe.py` → `probe.log` (PROBE PASS).

## Method (census)
Every drawn non-EMPTY object in `unit4-build/dump` gets a row:
inventory element objects (260 unique; `Arrowhead` in two groups,
judged once), 43 visible story objects the inventory patterns missed
(13 fine leaders, 11 vertical projections, 4 boat models, cutter
patrol 3, houseboat home 12), and census-added 1015 = 778 drawn-from-f1
workshop/tray continuity objects (introduced Units 1–3) + 237 late
objects round 1 never judged, each with an explicit introduction rule
by pattern (an unmatched late object refuses by name). Drawn EMPTY
rigs (88) are named in `rigs.csv`. Per-object drawn span, never the
aggregate `first_drawn`. Drawn = inventory definition (present + world
basis norm > 1e-3). Completeness proof in `run.log`: drawn keys 1356,
table rows 1318, named rigs 88, drawn minus rows minus rigs 0.
Introduction = beat onset (`takes_v2`) or word frame mapped through
the retime edits. Verdicts: **PASS 1128, EARLY 136, UNPLACED 54**
(round 1's 303 rows are unchanged inside the census; its counts were
PASS 200, EARLY 53, UNPLACED 50 on the partial table).

Known-bad first (`known-bad.log`): Unit 3 C1 `GridZ | spindle` (grid
appear f98, Z never introduced in Unit 3) and `Leader | galleon`
(enter f203, 1–5 boat shapes, 0 word labels) both classify **EARLY**
through the same `classify()`; boundary controls pass (probe.log).
Redo known-bad: `Principal measure` f76 and `Indicator | SIZE` f1356
were absent from round 1's table (`known-bad-redo-before.log`, count 0;
`--known-bad` FAILed on the old table) and are **EARLY** rows now.
Redo-3 known-bad: register `Ink | SPEED.001` / `.001#2` f1305 were
PASS under the unanchored heading pattern `Ink | SPEED`
(`known-bad-redo3-before.log`, KNOWN-BAD FAIL 2); the pattern is now
anchored to the exact heading names (`Ink | SPEED(#2)?`, 4 heading
rows) and both are **EARLY** register rows vs B045 f1324. Only those
2 table rows changed. Group counts: `counts.log`.

## EARLY findings (136 objects, 4 groups) — for U4-GEN-INPUTS to decide
1. **Speed-reference grid, 88 objects, drawn f76–128, introduced B037
   f143** ("Let this grid mark a reference speed."). Census members:
   Principal measure x2 f76, B037 Pivot f79, focus rings/pin f98,
   Drop warm core/edge x42 f128, plus round 1's 38 grid lines f77–100.
   The grid builds in the B036→B037 pause, after the Z axis is
   introduced (B036) but before narration names the grid. Decide:
   declare it part of the axis introduction, or delay the build to B037.
2. **Photo viewfinder, 12 objects, drawn f682, introduced B040 f692**
   ("Let's keep a picture of this pattern, too."). 10 f anticipation;
   retime row U4-28 cannot place (mapped 667 vs dump 682). Photograph
   itself f708 passes; shutter blades f696 pass inside B040.
3. **Register, 19 objects, drawn f1305–1318, introduced B045 f1324**
   ("Move it this way..."): register/jaws/brackets/coordinate ink/
   register ink at f1305, copper rivet f1318. Appears in the pause
   after B044's question; retime U4-38 cannot place (mapped 1294 vs
   dump 1305).
4. **Register highlights, 17 objects, emphasis before the word:**
   size 5 objects f1347–1356 vs "size" f1363; history 7 f1404–1413 vs
   "history" f1415; speed 5 f1453–1462 vs "speed" f1469 (word frames
   old F1374/1426/1480 mapped through retime edits; retime
   U4-39/40/41 cannot place). Sync defect already named in the
   Unit 4 inventory; GEN highlights land on the words.
5. No other element is drawn before its beat: Z axis/spindle/head
   f58 inside B036 ("pointing straight up from the tray"), readout
   third slot f20, digits 3/4 f234/371, cutter shaft/label f566/619
   inside B039, fourth slot f1531/1594 inside B046, trial direction
   f1643 inside B047, phosphor/interior f1865/1950 inside B048.

## Leaders/tethers (Hadi 01:05: only when many word labels need them)
Per-frame counts in `leader-counts.csv` (Fleet/Model shapes vs Word
labels on every leader frame):
- f1–16: 0 shapes, **12 word labels**, 6 leaders — the many-label
  stage inherited from Unit 3; leaders needed. PASS.
- f17–46: 0 shapes, **2 word labels**, 4 leaders (houseboat leader/
  thread, speedboat tether/copper) shrinking out f23–46. By the count
  these lines are not needed once only houseboat/speedboat labels
  remain; they are inherited continuity exiting, not a new
  introduction. U4-GEN-INPUTS decides: exit them with the ten tray
  names (by f16) or declare the slower exit.
- f574–1962 fine leaders: enter with the returning names (words
  5→8→11→13 as groups land f574/589/604/619), then 13 labels for the
  rest of the unit; boat shapes join later (cutter f983, houseboat
  home f1176–1289) without making 13 labels unambiguous. Needed. PASS.

## UNPLACED (54, named, never read as values)
- 45 clear plates: not_evaluated in the dump (compositor Mix Fac
  constant 0, never reach the picture per inventory); drawn span
  cannot be judged.
- 4 Echo objects: bevel channels unreadable f1865–1962 (never-read
  list), presence 1–1864; drawn span cannot be judged.
- `B047 | Right angle` + 4 census `Right angle` curves drawn f172–221
  at the speed-axis base:
  perpendicular is first named in B047 and inventory rows name right
  angles only at U4-44/U4-48; no narration introduction for the early
  mark in the sources. U4-GEN-INPUTS decides what it is (axis geometry
  or remove/declare).

## Named limits
- Introduction frames are beat onsets except the three register words;
  an element drawn inside its beat but before its exact word (e.g. Z
  heading f84) passes at beat level. Word-level sync is the GEN
  compare/inventory adjust list, not this audit.
- Drawn = presence + basis norm (inventory definition); material-alpha
  fades are not in the dump channels read here, so a faded-but-present
  label counts drawn. Word-label counts match the inventory spans.
- Rig/study empties (Speed study, Suspended XY, Three independent
  values, Shared corner, Make room, Phosphor projection) pass as
  non-visible rig; their visible members are judged on their own rows.
- LANGUAGE MODELS sign judged by presence 1–1962 (FONT basis limit,
  inventory named limit); it never leaves the workshop set.
- Nothing here starts Unit 4: LOCK-U3 + Hadi first. Findings are
  written into U4-GEN-INPUTS's task as its consumer requirement.
