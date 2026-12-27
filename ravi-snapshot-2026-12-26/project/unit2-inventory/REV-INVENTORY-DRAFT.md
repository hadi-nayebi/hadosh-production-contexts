# REV-INV-U2-DRAFT: review of the Unit 2 inventory draft

- **Job:** REV-INV-U2-DRAFT (review, video, U2, request H133). It reviews INV-U2-DRAFT (`INVENTORY-DRAFT.md` / `.json`: 25 items, 98 rows, 6 right / 92 shortcut, completeness 85).
- **Reviewer:** subagent ce87876a, 2026-12-25, about 02:25–03:05 EST. No Blender was used and nothing was locked.
- **Evidence:** the shipped `unit2-final/Unit-02-FINAL.mp4` (frames extracted in one nice'd ffmpeg pass to `rev-draft/frames/`); the Cut-13 dump `unit2-ravi-v1/work/anim.json` and `scene.json`; `unit2-ravi-v1/changes-log.md`; `logs/apply_u2v1.json`; `apply_u2v1.py`; the pre-change kit `kit/selftest_fixtures/pre-presence/exits.pre-presence.py.bak`; `unit2-inventory/pacing/pacing.json`; `make_draft.py`.
- **Measurement note:** crops are 4× NEAREST for viewing only. All pixel measurements were taken on the full-resolution 1920×1080 arrays.

## Verdict on INV-U2-DRAFT: **SHORTCUT** (redo the listed corrections; no full rebuild of the draft needed)

The draft's structure and its right-way column are mostly correct, and all 98 row verdicts survive. But five factual claims that feed build jobs are wrong:

1. **Exit construction.** The draft says per-frame scale keys. In fact they are 2 sparse keys, and the real defect is something else.
2. **Remaining alpha fades.** The draft lists about 86 objects. In fact one group is left: the walnut cover, 29 objects.
3. **Density.** The draft's numbers compare different methods and timelines.
4. **"c. 1600" size.** The draft says 16 px. It measures 26 px, which passes.
5. **Flights missing the arc target.** The draft says five. It is seven.

It also misses one visible label-standard defect: the size-guide end words.

My completeness score: **73 / 100** (the draft claims 85).

## Cited professional practice

- **Visibility.** Blender Manual, Outliner › Restriction Toggles: "Disable in Renders — toggles the visibility of the object … in (only) the render". The Python API names this `Object.hide_render`, "Globally disable in renders". Absence should be this keyed toggle, not scale ≈ 0. Sources: https://docs.blender.org/manual/fi/4.3/editors/outliner/interface.html and https://docs.blender.org/api/latest/bpy.types.Object.html
- **Sparse keys.** Blender Manual, Graph Editor › F-Curve editing. "Bake Curve … replaces it with a set of sampled points, and removes the ability to edit the curve"; "Decimate … removing keyframes that influence the curve shape the least". Per-frame keys are baked data. Authored motion is sparse keys with Bezier ease. Source: https://docs.blender.org/manual/en/3.5/editors/graph_editor/fcurves/editing.html
- **Arcs and ease.** Thomas & Johnston's principles, as summarised on Wikipedia: "a thrown object moving along a parabolic trajectory", with slow in and slow out. The CG mapping is "arcs are curved motion paths, slow-in/out is F-curve tangents". Sources: https://en.wikipedia.org/wiki/Twelve_basic_principles_of_animation and https://interactiveprimer.com/concepts/computer-science/computer-animation/principles/the-twelve-principles
- **House standards** (Hadi): `section_zero_standards` (motion grammar, world-space rule, label sizes B, absence = keyed hide_render).

## Claims checked

| Claim in the draft | Result | Evidence |
|---|---|---|
| 594 colour curves = 297 faded + 297 Clear plate | **CONFIRMED** | anim.json has 1,867 fcurves; colour 594 (297 on real objects + 297 on Clear plate objects); hide_viewport 297, all on Clear plates; the scene has 297 Clear plate objects. RENDER-ROUTE / DISSOLVE-METHOD's phrase "594 Clear plate copies" is the wrong one. |
| v1 turned 7 exit groups into 14-frame shrinks | **CONFIRMED (count and frames)** | changes-log C11 and apply_u2v1.json. v1 frames: 430–444, 1088–1102, 1282–1296, 1419–1433, 1681–1695, 2248–2262, 2442–2456. Objects touched: 35/7/30/130/7/14/7 = 230. |
| Exits are "scale keys written per frame by apply_u2v1.py" | **WRONG** | `shrink_exit` calls kit `exits.exit_shrink` (pre-presence .bak, lines 58–63), which writes **2 sparse Bezier scale keys** (full → 0). The per-frame loop at line 369 only runs checks. The motion construction is right. |
| Exits are shortcuts | **CONFIRMED, for different reasons** | (a) **Scale-hide gap:** hide_render stays at the old fade end, so objects sit at scale 1e-5 and still renderable after the shrink: X1 11 f, X2 6, X3 9, X4 11, X5 1, X7 1, X6 0 (Cut-13 frames). 180 of the 225 scale curves bottom out at 1e-5. (b) **Leftovers:** the alpha curves remain, flattened to 1.0, and the 230 objects' Clear plate copies and keys remain. |
| Remaining entrance fades: 10 cards (38 objects) + walnut 29 + era clip 19; "double entrance" to confirm | **WRONG** | `fly()` in apply_u2v1.py (~l.150–180) sets each faded descendant's entrance alpha to 1.0 and moves hide_render to launch−1/launch. Real-object colour intervals: exit 230, flight entrance 76 (neutralised), other 29 = **walnut cover roll** (Cut-13 1478–1493). The era clip lies inside the A-ERA flight window and was also neutralised. **U2-FADES-KIT / U2-DISSOLVE scope is about 1 group**, to be confirmed by the FIX1 dump. |
| Flights keyed per frame | **CONFIRMED** | `key_loc`/`key_scl` run every frame of the 16 f flight with LINEAR interpolation; `land_bounces` is also per frame; a pre-launch scale of 1e-4 is keyed at L−1. Right way: sparse Bezier keys as in Unit 1 B001. |
| Density 1.0 vs 1.6 events/s; longest still 2.73 vs 2.57 s | **WRONG METHOD** | make_draft.py l.182–213 counts Unit 1 rows from the **Cut-13** inventory (73 rows, old timeline) against Unit 2 FINAL rows, and "still" means frames with no row (constant material rows count as cover). Pixel method from the shipped MP4s (pacing.json): **U1 8.41 vs U2 9.93 onsets / 10 s; longest still U1 3.47 s (795–898) vs U2 3.10 s (2621–2713)**; moving share 0.478 vs 0.463; max overlap 4 vs 4. The conclusion "keep the locked density" still holds. |
| Emphasis | **GAP** | U2 lands 31 of 46 named words on time, 14 generic, 1 with no emphasis ("canoes?" f1018), versus U1 15 of 18. Flag this for Hadi to judge after watching; do not change it on our own. |
| Boat label about 28 px vs 20 px | **WRONG NUMBER, still a FAIL** | "galleon" @f800: ascender 'l' 26 px, x-height 18 px, which is about 23–24 px cap-equivalent. That is about 15–20% over the 20 px standard (18 px floor). |
| "c. 1600" about 16 px vs 24 px | **WRONG, it PASSES** | Digits @f1800 are rows 110–135 = **26 px**; 'c' x-height 19 px. The readout floor is ≥24 px. Crop: `rev-draft/crop-c1600.png`. |
| Capped card arcs (9.8 px, 5.1 px rise) | **VIOLATE the motion grammar** | 7 of 11 flights miss the 80 px rise: print galleon 54.7, Card galleon 9.8, Card yacht 49.0, Card canoe 56.0, Rank canoe 66.8, Rank yacht 45.5, Rank galleon 5.1. In FINAL, Card galleon (f714–737) and Rank galleon (f1561–1577) appear **full size at the tray's top-left corner, partly cut off by the frame edge**, then slide diagonally down to land. There is no visible apex and no grow from a dot, and Rank galleon passes over the yacht card (f1573). The fix is a per-asset origin and a world-space Z apex that stays in frame in camera space (or a different sensible origin), never placement tuned to the camera. The objective standard decides this, so it is not a question for Hadi. |

## Frame spot-checks against FINAL (12 rows)

| Row | Frames | What I saw | Result |
|---|---|---|---|
| U2-05 canoe flight | 50, 57, 66 | At f50 the card is already full size near the top-left while the camera is still moving (camera keys 1–59); it lands by 57. No dot phase in these samples. | FAIL (grow/arc; confirm frame-by-frame in the dump) |
| U2-09/11/13 printed 2/4/8 | 150 | Present under each boat. | PASS (present) |
| U2-12 "galleon" label | 800 | 26 px ascender / 18 px x-height. | FAIL (size) |
| U2-23 exit X1 | 430, 437, 444, 450 | Full at 430, about half at 437, gone at 444 and 450. The shrink reads well. The scale-hide gap is not visible on screen but is a construction defect. | Motion PASS / construction SHORTCUT |
| U2-38 Card galleon arc | 714–737 | Corner drop, no apex. | FAIL |
| U2-42/44 swap + canoe glaze | 1018 | Order galleon/yacht/canoe; canoe card dark green. | PASS |
| U2-46 hold | 946–1036 | Pixels split it into 959–1000 and 1002–1037. It is not one 3.0 s hold. | Verdict right, duration WRONG |
| U2-64 Rank galleon arc | 1561–1577 | Full size at the corner, diagonal slide over the yacht card. | FAIL |
| U2-66 SIZE guide | 1660, 1800 | "SIZE" caps 25 px; "smaller"/"larger" are **lowercase**, x-height 18 / ascender 26. The standard is axis words 16 px CAPS, end words caps too. | FAIL (missed by the draft) |
| U2-68/69 gold arrow | 1660, 1681, 1688, 1690, 1695, 1696, 1700, 1706, 1712 | Full arrow at 1681; shrinks toward its left base at 1688–1690; gone at 1695 and stays gone through 1712. This is the v1 shrink. FA-J22's hold to 1697 / hidden at 1712 exists only in FIX1 (not rendered), so row U2-69's frames describe FIX1 and must be labelled as such. | PASS vs v1 / label row |
| U2-70 "c. 1600" | 1800 | 26 px. | PASS |
| U2-89/96/98 order keys, ribbon, [8] | 2330, 2650, 2745 | Keys at the stops, red ribbon under c. 1600, [8] tag present. | PASS (present) |

## Per-row verdicts (98 rows)

- **Right/shortcut verdict overturned: 0 rows.** I confirm all 92 shortcut verdicts and all 6 right verdicts.
- **Construction reason overturned: 7 exit rows** (U2-23, 47, 53, 57, 69, 87, 92). The shrink is 2 sparse Bezier keys, which is right. The rows stay shortcut because of the scale-hide gap, the leftover flat alpha curves and the leftover Clear plate copies. The right way is keyed Constant hide_render at the shrink end frame, with the dead curves and plates deleted.
- **Grammar violation added: 7 flight rows** that miss the 80 px apex: U2-12 (print galleon), U2-38/40/41 (trade cards), U2-60/62/64 (rank cards). U2-38 and U2-64 are visibly a corner drop. U2-05, 10, 14, 19 and 70 stay shortcut for per-frame linear keys.
- **Fade text corrected:** only U2-58 (walnut cover roll, 29 objects) still carries a real alpha fade. The "fade up" wording in U2-05/10/12/38/40/41/70 describes Cut 13, not v1.
- **Hold durations corrected (verdict still right)**, from pixel stills:
  - U2-28: 520–602 = 2.77 s
  - U2-46: 959–1000 + 1002–1037, two stills
  - U2-56: 1395–1408 = 0.47 s, not 2.9 s
  - U2-73: 1842–1909 = 2.27 s
  - U2-94: 2513–2583 = 2.37 s
  - U2-97: 2635–2708 = 2.47 s

## Gaps (missing items or rows)

1. **Size-guide end words** lowercase and oversized (I14 / U2-66). This is a label-standard fail.
2. **Clear plate copies** (297 objects plus 297 colour and 297 hide_viewport curves, compositor blend route). They need their own item and a removal row, not just a mention inside I24.
3. **Leftover flat alpha curves** on the 230 exit objects and 76 flight objects. They need a cleanup row.
4. **Scale-hide gap** (6 of 7 exit groups, 1–11 f). It needs its own row; the draft treats exits as a scale-keying problem.
5. **Landing bounces keyed per frame** (changes-log C9). No separate row.
6. **Flight collisions:** Rank galleon passes over the yacht card at f1573. No row.
7. **Emphasis misses:** 14 generic and 1 with none ("canoes?" f1018). They are not listed per word.
8. **Density section** has to be redone with the pixel method on both units.

## What this changes downstream (for the parent)

- **U2-FADES-KIT / U2-DISSOLVE:** scope is about one group (walnut cover, 29 objects), not about 86 objects.
- **U2-SPEC:**
  - exits: keep the 2-key shrink and add hide_render at the shrink end;
  - delete the Clear plates and the dead alpha curves;
  - flights: sparse Bezier keys plus per-asset origin and apex for the 7 capped flights;
  - labels: boat names down to 20 px; size-guide end words to CAPS at 16 px (SIZE as well).
- **Density:** no change. Flag the emphasis timing for Hadi to watch.

## Proposed lesson for worker_review (not applied; my task did not allow skill edits)

Compare density between units only with one method: pixel-based, from the shipped MP4s of both units. Never compare inventory rows from one timeline with rows from another.

## Evidence files (all in `unit2-inventory/rev-draft/`)

`frames/f_*.png`, `sheet-cardgalleon.jpg`, `sheet-arrow.jpg`, `sheet-open-exit.jpg`, `sheet-rank-late.jpg`, `sheet-labels.jpg`, `crop-galleon800.png`, `crop-c1600.png`, `crop-sizeguide.png`.
