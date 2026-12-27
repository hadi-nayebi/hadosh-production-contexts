# Unit 3 GEN vs Hadi's 30 screenshots (Dec 24, 2026 20:24): trace by fault CLASS

Job U3-SCREENSHOT-TRACE-2 (research, read-only), Dec 25, 2026 ~17:55 EST. Narrow redo of
U3-SCREENSHOT-TRACE after review REV-U3-SCREENSHOT-TRACE (shortcut, 17:48): G1 fix replaced,
G4 counts and class corrected, #25 now a gap (G11), MIN_HEAD_PX wording corrected. Everything else kept.
Job U3-SCREENSHOT-TRACE-3, Dec 25, 2026 ~17:58 EST: plain-words summary rewritten after
REV-U3-SCREENSHOT-TRACE-2 (shortcut); gaps heading, G11 and jobs table now say the jobs are
registered (scheduled), not done. Tables and gap analysis unchanged.
Question (Hadi, 17:37): does the Unit 3 remake apply the 30-screenshot feedback?

---

## Plain-words summary (suitable to read to Hadi)

Yes, your thirty screenshots are part of the Unit 3 remake. Every one of them has been checked
against Unit 3, not only the ones you took in Unit 3.

Three of them were taken in Unit 3:

- Number 5: the oversized arrowhead on the history axis called RECENT, which sinks into the tray
  and shows as a half disc, like an umbrella.
- Number 6: the huge teardrop-shaped arrowhead on the history axis called EARLIER.
- Number 7: the string that ends in empty tray instead of at its word, and the thread under the
  carrack that draws a doubled line because it casts a shadow.

Separately, while checking those, we found one more fault you did not screenshot: the boat
arrowheads also dip slightly into the tray.

The fixes for these are planned in the rebuild. The shared code for them has passed review, and its
tests fail on the measurements recorded from the old version. Nothing has been rebuilt yet: the
proof on the real scene comes after the Unit 3 scene read and the rebuild.

For the other screenshots, I sorted them by kind of fault and asked whether that kind can happen in
Unit 3. Every kind can. Some are already handled. Eleven still have no fix or no test yet:

1. The grid and the arrows' starting point are at two heights. Fix: every arrow that starts at the
   grid's centre sits at one shared height, and the grid is raised to exactly that height, so the
   grid sits on the arrows again.
2. The photograph on the tray was taken of the old scene, so it would not match the new tray.
   Fix: retake it from the new scene.
3. The grid checks that caught your grid faults are not yet part of any Unit 3 test run.
4. Name cards flying in pass over arrowheads for a moment. When they land, nothing is covered.
   Whether cards may pass over heads while flying is a motion choice to look at in the draft.
5. Labels leaving before the sentence about them has finished. No test yet.
6. Text or brackets sliding into a card before the card opens. No test yet.
7. Labels pushed out of frame, or facing an old camera angle. No test yet.
8. Two moments where the picture comes early, before its word: the SIZE tag pulses about
   1.3 seconds before "bigger" is said, and the canoe and kayak drop to the size axis just before
   "in size". These come from the earlier Unit 3 audit, which was rejected, so they will be
   measured again from the fresh scene read. They need to be marked as intended fixes, otherwise
   the comparison would copy the old timing.
9. Arrowheads too small to read, and lines thinner than a pixel and a half. No measurement yet.
10. The desk words, where overlapping letter outlines show as holes and broken letters. The fix
    is a font file with the overlaps removed, already in the shared assets, but the Unit 3 check
    that the desk words use it is not written yet.
11. The camera path that let the origin wander on screen. Nothing checks the Unit 3 camera yet.

Two of your screenshots, the long still pictures, are already open taste questions for you, to be
shown with the drafts. Each of the eleven gaps now has a job in the plan. They are planned, not
done. All Unit 3 numbers from the old version are from before its retiming, and get measured again
from the fresh scene read.

**Rule used:** each screenshot is judged by its fault CLASS, not by which unit it was taken in.
A class counts as applicable to Unit 3 when Unit 3 has the kind of object or moment that could
show the fault. **GAP** means the class applies to Unit 3 and the rebuild either has no handling
for it, or has handling but no check that proves it on the GEN build.

Sources read: `origin-grid/stability/FRAME-AUDIT.md` (items 1–30, groups A–F, X1–X9), `FRAME-AUDIT-U5.md`,
`FRAME-AUDIT-U6.md`, `WORLD-AUDIT.md` (Unit 3 rows 1–8), `F2-FONT-SCAN.md` (Unit 3 table),
`CHECKS-BASELINE.md` + `checks-baseline/u3-g8-11.json` (G8–G11 measured on v6), `G11-FRAME-CHECK.md`
(Unit 3, 17 pairs), `GATE.md`, `FIX-SPEC.md`, `motion_audit.py` FRAME_SPECS['u3'], `kit/film_frame.py`,
`kit/fonts/README.md`, `kit/grid_asset.py` (FLOOR_PX), `kit/arrows.py` (MIN_HEAD_PX), `kit/timing.py`,
`unit3-build/INVENTORY-GEN.md` (Dec 24 section), `FIX-PATTERNS.md` (P1–P5c), `spec/intended-differences.json`,
`spec/sets.json`, `spec/leaders.json`, `SPEC-FILL-MAP.md`, `unit3-ravi-v3/work/project/opening/exposure.py`,
the job register (open Unit 3 jobs), the asks ledger Dec 24 rows and the memory topic's Dec 24 entry.
`METHOD-AUDIT.md` was used only as a pointer; its counts were rejected and are not used here.

Frame numbers for v6 are pre-retime where they come from FRAME-AUDIT/CHECKS-BASELINE; every window
is re-derived from the fresh U3-DUMP before use.

---

## Answer in short

- **Yes for the faults Hadi saw inside Unit 3** (#5 RECENT "umbrella" head, #6 EARLIER teardrop head,
  #7 tether ending in empty tray + doubled carrack thread shadow). The boat heads dipping 0.024 u into
  the tray is X2, found beyond the 30, not a screenshot. Each has a fix pattern (P1–P4), a declared
  intended difference in the spec (`axis-head-size-lift`, `boat-head-lift`, `tether-live-anchor`,
  `thread-shadows-off`), and kit modules that passed review the right way in staging (arrow_seat /
  world_sizing / arrow_pair / leader_rig; their move into `kit/` is on its second round,
  KIT-MERGE-STAGING-2). Their tests (`kit/test_staging.py` V6_AXIS, V6_BOAT, V6_TETHER, V6_THREAD) fail
  on measurements recorded from v6 (FRAME-AUDIT / FIX-PATTERNS), not on the v6 file. **Not built yet:**
  the per-frame proof on the real scene runs on U3-DUMP and the GEN build.
- **Partly for the classes he saw in other units.** Unit 3 already passed several of them in v6
  (grid upright in world space, grid present while arrows are on), and the GEN build keeps the same
  construction. But the checks that would prove this on GEN (motion_audit G8–G11) are **not yet in any
  registered Unit 3 gate job**, and their Unit 3 window is still written in pre-retime frames.
- **11 gaps found.** Two are real defects that v6 already has or that the rebuild would create:
  - **G1 hub height.** The grid lies on the tray while the arrow tails sit higher. v6 already fails the one-hub check, by 0.038 u (3.8 px, pre-retime). The seat rule raises the arrows further, so the grid must be lifted to one common hub height (fix below).
  - **G2 photo.** The B033 photograph is a picture rendered from the *old* scene. Once boats move to their true positions and the renderer changes, the photo will no longer match the 3D tray behind it. That is the same class as screenshot #15.
  - The other nine are missing checks, missing spec entries or a missing job. All eleven are listed at the end, each with its registered (scheduled, not done) job.

Tally of the 30 screenshots (by class, for Unit 3):

| Verdict for Unit 3 | Screenshots | Count |
|---|---|---|
| Seen in Unit 3, handled + proving check designed | 5, 6, 7 | 3 |
| Class applies, handled, check exists but must be wired into a U3 gate (G3) | 8, 9, 12, 14, 16, 18, 20, 21, 28 | 9 |
| Class applies, **GAP** (no handling or no proving check) | 4, 10, 11, 13, 15, 17, 22, 24, 25, 26, 27, 29, 30 | 13 |
| Class applies, handled as an existing Hadi taste question (no defect claim) | 19, 23 | 2 |
| Class applies, handled by asset + check (fonts / desk words) | 1, 2, 3 | 3 |
| **Total** | | **30** |

(3 + 9 + 13 + 2 + 3 = 30. Several screenshots share one gap: for example #17, #24, #26 and #27 all hit G1, the hub. So 13 screenshots map onto 9 of the named gaps (G1, G2, G4–G9, G11); G3 covers the 9 "check exists" rows and G10 the 3 font rows, which is why there are 11 gaps in total.)

---

## The 30 screenshots, one row each

Columns: **#** (Hadi's number) · where he saw it · class · root cause (FRAME-AUDIT) · can it occur in Unit 3, and is it present in v6 · how the GEN rebuild handles it · the check that proves it on GEN · verdict.

| # | Seen in | Class | Root cause | Unit 3: possible? present in v6? | GEN handling | Proving check on GEN | Verdict |
|---|---|---|---|---|---|---|---|
| 1 | U1 desk words "WORDS" | F letter faces (overlapping contours) | R7 Fraunces even-odd fill | Yes. F2 scan: Unit 3 v6 carries `B001 \| Words` enamel/sides (RW) and `B003 \| First numbers` (2,3) in Fraunces, not hidden | Desk words come only from `kit/assets/desk_words.blend`, which Unit 1 GEN repointed to `kit/fonts/Fraunces_700Bold-merged.ttf` (proof `unit1-build/proof/fonts-repath.json`, letters render proof). `spec/assets.json desk_words` is TODO_DUMP: Unit 1 declaration if the words are visible in v6, otherwise omit as in Unit 2 | `check_expect.desk_words_plan` refuses a missing block. Builder font census must show every Fraunces datablock → merged file (see G10: the U3 assertion is not yet written) | Handled; check to name in gate (G10) |
| 2 | U1 desk "R" | F | R7 | as #1 | as #1 | as #1 | Handled; G10 |
| 3 | U1 "1, 2, 3…" | F | R7 | as #1 (`B003`, glyphs 2 and 3) | as #1 | as #1 | Handled; G10 |
| 4 | U2 "Right means larger" leaves after 0.67 s | E subject leaves before its phrase ends | R6 exit authored right after growth, not held to phrase end + ~1 s | Yes: Unit 3 has many labels and tags that exit or shrink (five boats shrink to tags, overlap shrink, words). v6 not measured for this rule | Exits decided per asset per unit (standards). The rejected audit proposed `exit-shrink-14f`, but it is not in `spec/intended-differences.json` | **None.** No table compares each object's exit with the end of the phrase that names it | **GAP G5** |
| 5 | U3 f≈600 RECENT head "umbrella" | D size from one rule | R5 blanket ×2 upgrade, no lift | **Seen in U3** (cone 0.24 u, ~0.10 u below tray) | P1; intended diff `axis-head-size-lift`; kit `arrow_seat` / `world_sizing` / `arrow_pair` (right way, round 9; kit merge on round 2) | Per frame on GEN (planned): cone min z − tray z ≥ −1e-4 and head length/shaft = 8.5 ±2%. Known-bad: recorded v6 values (V6_AXIS) fail both | Handled (planned) + check designed |
| 6 | U3 huge teardrop EARLIER head | D | R5 | **Seen in U3** | P1 | as #5 | Handled + check |
| 7 | U3 tether ends in empty tray (7a); carrack thread double line (7b) | C stale anchor; shadow flag | R4 hard-coded `TETHER_FIX`; inconsistent `visible_shadow` | **Seen in U3** | P3 Stretch To leaders (`kit/leader_rig`), intended diff `tether-live-anchor`; P4 `thread-shadows-off` | Per frame: line end to word attach point ≤ 1e-4 (v6 fails by 0.24 u at f3757); `visible_shadow` false for every leader (v6 carrack/houseboat true) | Handled + check |
| 8 | U4 grid fades on a word while the fan stays | B grid life tied to a word | R3 | Yes: Unit 3 grid and fan. v6 G10 baseline: "arrows are never on without the grid" | One master grid (`sets.json grid`, `kit/assets/grid.blend`), timing per grid from the dump (`appear` / `leave` / `pulses`) | motion_audit G10 with the u3 window (alpha_min 0.9, scale_min 0.9). The window is written pre-retime as f101–4084, so it must be re-derived; no U3 gate job is registered yet | Check exists; **G3** |
| 9 | U4 44 s with no grid | B | R3 | as #8 | as #8 | as #8 | G3 |
| 10 | U4 cutter model sits on the houseboat pin | C placement with no clearance check | R4 | Class possible: Unit 3 boat-name cards land near heads and pins. v6 (pre-retime) G11: 17 pairs, all during card entry f2553–2593. G11-FRAME-CHECK Unit 3: **10 class B** (real but transient pixel overlap while cards fly in or bounce on landing, #0–#9) and **7 class C** (box or clearance only, pixels clear, #10–#16). **No settled defect.** The long span on `Rim \| speedboat` / `Head \| hovercraft` is 2 overlap samples in the landing bounce; settled gap +6.9 px with the cone fully clear (class C, not a defect) | `map-true-xy` moves boats, pins and arrows, so every clearance changes | G11 must rerun on GEN with the frame look. Undecided motion choice: may cards pass over heads while flying in (the 10 B pairs)? | **GAP G4** |
| 11 | U4 underline/bracket slides into SPEED before the card widens | C element enters a slot before its container opens | R4 ordering | Yes: Unit 3 has bracket pair cards `[6, 2]` and `[8, −5]`, plus caption pills | No spec entry orders card opening before content moves in | **None.** G11 checks covers against tips and pins only, never text against text or brackets | **GAP G6** |
| 12 | U4 grid gone while the 13-arrow fan is the subject | B | R3 | as #8 | as #8 | as #8 | G3 |
| 13 | U4 labels pushed off frame by camera move; rotation frozen to old camera | C/E label vs camera move | Handoff move frames labels out; facing not updated | Yes: Unit 3 has two camera moves, labels facing the camera by keyed rotation (`follow_lens`, OK-text), and a possible reframe from `map-true-xy` | The audit's `text-face-constraint` is not in the spec. `camera.json.rig.reframe_for_map_true_xy` only checks that boats stay in frame | **None** for labels and cards staying inside the frame, or facing the live camera | **GAP G7** |
| 14 | U5 no grid while the fan at O is the subject | B | R3 | as #8 | as #8 | as #8 | G3 |
| 15 | U5 3D arrows don't match the tray photo | Photo rendered from another scene/camera than the 3D it pairs with | B040 swapped for an exposure from another render | **Yes, and the rebuild would create it.** `exposure.py:14–26` packs `cam1385.png`, rendered by the old fast compositor from the v6 scene. GEN moves boats to true XY (`map-true-xy`) and renders in Cycles, so the photo would show old positions and the old look | `print-world` only moves the print into world space; the picture on it is unchanged | **None** | **GAP G2** |
| 16 | U5 no grid (second shot) | B | R3 | as #8 | as #8 | as #8 | G3 |
| 17 | U5 dashed axes at O while tails slide to FAR; grid dims | A two hub sources (+B dimming) | R2 (+R3) | **Yes, present in v6.** CHECKS-BASELINE G9 FAIL: grid at tray z 0.086, tails at z 0.124, so 0.038 u / 3.8 px off on f1377–4084 (pre-retime). Per-arrow seats from P1/P2 (0.134 axis, 0.148 boats) would put tails at two heights at one XY, the same fault in miniature | Spec has no `Hub \| <origin>` object (`kit/film_frame.hub`) and no common hub height. `sets.json grid.instance.origin` fill says "audit hub 0.000, verify", which v6 G9 contradicts | G9 (1e-4 u, unchanged) and film_frame.check_scene would fail GEN until one common hub height with the grid at it is set | **GAP G1** |
| 18 | U5 grid stands like a wall | A camera-derived frame | R1 | Possible (Unit 3 grid + camera). v6 G8 PASS 0.00° | Grid master instanced with world axes; no camera input (`kit/film_frame`); `map-true-xy` AST no-camera check | G8 in the U3 gate (G3) | G3 |
| 19 | U5 frozen picture 7.1 s + 5.4 s mid-sentence gap | E hold / pause over ceiling | R6 | Yes. v6 pauses were audited and the long gaps trimmed in retime. GEN uses the v6 takes as placed (`pauses` empty). Long stills with speech remain: ~0:48–0:55 (6.7 s) and the last ~7.8 s | Both long stills are Hadi taste questions Q1/Q5 (TASTE-QUESTIONS, redo running). No mid-sentence gap above 0.95 s in the v6 inventory | `kit/timing.in_range` table from the inventory; GEN audio must match the v6 strips sample for sample (gate audio check) | Handled (taste) |
| 20 | U5 grid seen face-on as a disc | A | R1 + camera roll | as #18 | as #18 | G8 + camera reproduction | G3 |
| 21 | U5 huge yellow sphere at hub | D marker sized from px at another depth | R5 | Markers exist (map pins). WORLD-AUDIT Unit 3: no pin or marker violation. v6 pins keep world size | Pins come from the v6 assets at world size; no per-frame scale | Compare GEN vs v6 every frame (world size unchanged). G8 for the disc half (same as #20) | G3 (pins clean) |
| 22 | U5 bend arrives late after "bend" is spoken; bad zoom | E visual off its word | R6 timing map | Yes: the rejected audit found two Unit 3 rows off their word, to be fixed in the rebuild | Audit candidate `emphasis-on-word` is **not** in `spec/intended-differences.json` (only seven fixes are there) | **None** on GEN. The compare would judge "same as v6", which keeps the wrong timing | **GAP G8** |
| 23 | U5 camera still when it should move | E hold | R6 | as #19 | Taste Q1/Q5 | as #19 | Handled (taste) |
| 24 | U5 grid/axes not through the arrows' tails | A one hub | R1 + R2 | as #17 (present in v6) | as #17 | as #17 | **GAP G1** |
| 25 | U5 origin wanders on screen | E camera path does not hold the origin | camera_lookback path | Yes: two Unit 3 camera moves, plus a possible reframe for `map-true-xy` | Planned only: fit a camera rig to the v6 camera (Unit 2 precedent: rails + Damped Track, reviewed via `unit2-build/scratch/rev-u2-cam-rig/`). v6 camera was not flagged. No check yet; job `U3-CAM-RIG` registered after round 2 (scheduled, not done) | **None yet.** A rig-vs-eval-dump reproduction check and a per-frame on-screen origin drift check do not exist for Unit 3 | **GAP G11** |
| 26 | U6 fleet tails 37.7 px off the grid; drum cards over balls | A hub (+C clearance) | R1 + R2 (+R4) | Hub: as #17. Clearance: as #10 | as #17 / #10 | as #17 / #10 | **GAP G1 / G4** |
| 27 | U6 hub / tilt (second shot) | A | R1 + R2 | as #17 | as #17 | as #17 | **GAP G1** |
| 28 | U6 grid leaves while the fan is still the subject | B | R3 | as #8 | as #8 | as #8 | G3 |
| 29 | U6 heads seen end-on read as balls | D readability of heads | Camera along the arrows + tip spheres | Yes: Unit 3 arrows now get fixed world sizes (`arrow-world-size`), so the old per-frame pixel sizing is removed. No tip balls in Unit 3 (`Ball\|Tip` patterns optional) | P5c says readability is verified, not forced: measure each head on screen against MIN_HEAD_PX 14×11 per frame | **Not built.** In `kit/arrows.py` MIN_HEAD_PX is used by the old camera-sizing code (`:655`) and as the floor the overlap shrink must not go below (`overlap_factors`, `separate_tray_heads`, `:994`–`:1377`); neither measures a GEN head on screen. `kit/world_sizing.py:6` says readability "is MEASURED (head px vs kit MIN_HEAD_PX)", but no code does that measurement, which is exactly this gap | **GAP G9** |
| 30 | U6 sub-pixel lines break into dashes | D minimum line width on screen | No on-screen floor | Yes: rods 0.014 u, leaders and threads in a wide tray shot | Grid lines have `grid_asset.FLOOR_PX = 1.5`. Nothing for shafts, rods, leaders or threads | **None.** Drafts at 512×288 can't show it; only the full-size still per chunk is looked at by eye | **GAP G9** |

---

## Found beyond the 30, Unit 3 only (not counted in the 30)

| Item | Evidence | Handling |
|---|---|---|
| X2 boat heads dip 0.024 u | FRAME-AUDIT | P2 `boat-head-lift` + check (handled) |
| X3 houseboat thread shadow | FRAME-AUDIT | P4 (handled) |
| X4 `HOUSE_LEADER_END` hard-coded | FRAME-AUDIT | P3 constraint (handled) |
| v6 G9 FAIL 0.038 u f1377–4084 | CHECKS-BASELINE Unit 3 row | **GAP G1**. It contradicts INVENTORY-GEN "Dec 24" item 5 ("tails on hub 0.000"), which is true in XY only |
| v6 G11 long span `Rim \| speedboat` / `Head \| hovercraft` | 2 overlap samples in the landing bounce (B); settled +6.9 px, cone fully clear (C, not a defect) | Covered by G4 rerun on GEN; no layout fix |
| Camera-placed groups (WORLD-AUDIT Unit 3 rows 2, 7, 8) | 3 violations | P5a `map-true-xy`, P5b `print-world`, P5c `arrow-world-size` (handled; print placement is a Hadi taste question Q3) |

---

## Gaps, by name, with the job that closes each (registered, scheduled, not done)

**G1 — One hub vs seat height (screenshots 17, 24, 26, 27).**
- **The conflict (v6 numbers pre-retime).**
  - The grid is drawn on the tray at z 0.086; the boat-arrow tails at the hub are at z 0.124. v6 already fails G9 (grid origin = tails within 1e-4 u in 3D) by 0.038 u, 3.8 px, worst speedboat f3733.
  - The seat rule (P1/P2) says each cone's lowest point must be at or above the tray (axis z − base_r ≥ tray z). Applied per arrow it gives 0.134 for the axis rods (base_r 0.048) and 0.148 for the boats (base_r 0.062): tails at two heights at one XY, which is the fault of screenshots 17/24 in miniature, and the grid still below both.
  - There is no `Hub | …` object in the spec.
- **Two constructions, decided by the standard.** `section_zero_standards`: a grid that is shown "sits exactly on its arrows' hub and shares the one Z and XY plane"; lesson 17:48: meet the seat floor with one common hub height, grid lifted to it, never loosen the one-hub check.
  - *Rejected:* grid on the tray, tails at per-arrow seats, G9 relaxed to a plane test with a declared vertical offset. It puts the grid off its hub and loosens the check; that is what Hadi rejected.
  - *Chosen (objective):* the seat rule is an inequality, so one common height satisfies it for every arrow. **Hub height = tray z + the largest unshrunk base_r among the arrows whose tails are at that hub** (boats: 0.086 + 0.062 = 0.148, to confirm from the dump). Every such arrow's tail sits at the hub, rod and head lifted together; the grid master instance is placed at that same hub point. G9 stays exactly as it is (1e-4 u). Smaller heads, and heads shrunk by the ×0.612 overlap shrink, sit higher than the floor, which still satisfies it; the height is fixed for the hub's life, never re-lifted per frame (a per-frame lift would move tails off the hub).
  - *Precedent:* CHECKS-BASELINE U4 `B037 | Suspended XY` failed G9 by 0.004 u "grid at z 0.120 while the tails are at 0.124, before the lift": the project already lifted a grid to its hub rather than relaxing the check.
- **Which arrows share the hub.** Confirmed: the boat arrows (G9 measures their shaft tails at `Grid • divisions`; FRAME-AUDIT: tails at (0.1, −0.58)). To confirm from U3-DUMP: whether the EARLIER/RECENT history-axis rods start at the same point; if they do, they ride at the common height too (their cone bottom 0.148 − 0.048 = 0.100, above the tray); if they start elsewhere, they keep their own seat (0.134), since the one-hub rule is about arrows at that hub.
- **What the viewer sees.** The grid floats a little above the tray surface, about 0.06 u (≈6 px at the f3733 scale where 0.038 u = 3.8 px; estimate), with every arrow tail exactly at its centre and no cone dipping into the tray. Today the tails float about 4 px above a grid lying on the tray.
- **Job (registered, scheduled, not done):** build `U3-HUB-HEIGHT`: spec `Hub | tray` at (hub XY, tray z + max base_r of the arrows at it), `map_arrows.defaults.seat` → hub height, grid instance origin = hub; G9 unchanged. Known-bads: v6 (tails 0.124 vs grid 0.086) fails G9; per-arrow seats (0.134/0.148 at one XY) fail G9; a common height below tray + max base_r fails the seat check. Then review.

**G2 — B033 photo shows the old scene (screenshot 15).**
- The print's image is `cam1385.png` from the old compositor and the old boat positions.
- **Job (registered, scheduled, not done):** build `U3-PHOTO-REEXPOSE`. Re-render the exposure from the GEN scene at the shutter frame with the final Cycles preset, as part of the final queue, plus a draft-size version for drafts. Add a spec entry naming the source (GEN blend SHA + frame + camera). Check: photo pins vs 3D pins after projection ≤ 2 px at the hold frame. Known-bad: the v6 photo after `map-true-xy`.

**G3 — No Unit 3 gate job runs G8–G11 (screenshots 8, 9, 12, 14, 16, 18, 20, 21, 28; the R8 blind spot).**
- motion_audit `FRAME_SPECS['u3']` exists (grid `Grid • divisions`, window f101–4084 pre-retime, Rim/Map pin/Head patterns).
- The Unit 2 gate (`gate_u2_gen.py`) did not include it, and no `GATE-U3-*` job is registered.
- **Job (registered, scheduled, not done):** build `U3-GATE-SPEC`. Write the U3 GEN gate = Unit 2 gate pattern + motion_audit G8–G11 + film_frame.check_scene. Re-derive the u3 window and object-name patterns from the fresh dump and the GEN names. Known-bads: v6 G9 / G11 results.

**G4 — Card clearance (screenshots 10, 26).**
- v6 Unit 3 (pre-retime), per G11-FRAME-CHECK: 17 pairs, all while cards fly in and land, f2553–2593. **10 class B** (#0–#9: real pixel overlap, transient) and **7 class C** (#10–#16: box or clearance only, pixels clear). **No settled defect**: the speedboat-card / hovercraft-head pair overlaps only on 2 samples of the landing bounce, then rests at +6.9 px with the cone fully clear.
- Not a layout defect today. It is a gap because positions all change with `map-true-xy`, and no Unit 3 gate reruns G11 with the frame look.
- **Job (registered, scheduled, not done):** research `U3-CARD-CLEARANCE`, after the GEN build: G11 on the GEN eval dump plus a frame look at each hit, sorted A/B/C/D as in G11-FRAME-CHECK. Only class A (settled pixel overlap while the layout is meant to be read) gets a layout fix. Class B flights over heads are an open motion choice (may a card fly over a head on its way in?), shown in the draft and judged there, not fixed blind.

**G5 — Exit before the phrase ends (screenshot 4).**
- **Job (registered, scheduled, not done):** build `U3-EXIT-PHRASE-CHECK`. A table of every exit/shrink against the end of the narration phrase that names the object (word timings + v6 dump presence). Flag exits before phrase end + ~1 s unless the next subject replaces it. Known-bad: the Unit 2 "Right means larger" v1 timing.

**G6 — Text or bracket entering a slot before the card opens (screenshot 11).**
- **Job (registered, scheduled, not done):** build `U3-TEXT-OVERLAP-CHECK`. Extend the G11 covers to label/bracket/card text-against-text pairs for Unit 3 (`[6, 2]`, `[8, −5]`, pills). Known-bad: the Unit 4 `Indicator | FOURTH` frames.

**G7 — Labels framed out, or facing a stale camera (screenshot 13).**
- **Job (registered, scheduled, not done):** build `U3-LABEL-INFRAME`. Per frame, every visible label/card rect is inside the frame minus a margin while it is the subject. Text facing via a constraint to the live camera, rotation only (`text-face-constraint` as an intended difference). Known-bad: the Unit 4 handoff frames.

**G8 — Two Unit 3 events off their word (screenshot 22).**
- Declare `emphasis-on-word` in `spec/intended-differences.json` (with AUDIT-U3-METHOD-2, which already plans the rows), so the compare judges the new timing instead of copying v6.
- Check: event start within ~0.5 s of its word.

**G9 — Head readability and line width on screen (screenshots 29, 30).**
- **Job (registered, scheduled, not done):** build `U3-SCREEN-FLOORS`, a QA report over the GEN eval dump:
  - each head's projected base against MIN_HEAD_PX (14×11) for every frame it's visible;
  - each rod, shaft, leader and thread's projected width ≥ 1.5 px at final size.
- A miss means a world-size class change, never a per-frame fix (P5c).
- Known-bads: Unit 6 f1915–1944 (0.06 px lines), Unit 6 end-on heads.

**G10 — Desk-word font assertion not written for Unit 3 (screenshots 1–3).**
- Fill `assets.json desk_words` from the dump.
- If the words are visible, the U3 builder census must assert every Fraunces datablock resolves to `kit/fonts/Fraunces_700Bold-merged.ttf` (Unit 1's `fonts-repath.json` pattern).
- Known-bad: the v6 packed `Fraunces_700Bold.ttf`.
- This goes into U3-GATE-SPEC (G3), no separate job needed.

**G11 — Camera rig not registered, no origin-hold check (screenshot 25).**
- Unit 3 has two camera moves and may need a reframe for `map-true-xy`. The plan (fit a rig to the v6 camera, Unit 2 precedent) is now registered as `U3-CAM-RIG` (scheduled, not done); no check exists yet.
- **Job (registered, scheduled, not done):** build `U3-CAM-RIG`: rails + Damped Track fitted to the v6 eval-dump camera (Unit 2 pattern), reproduction check vs the dump (Unit 2 check_cam_rig tolerance), plus per-frame on-screen position of the hub while it is the subject; any reframe declared as an intended difference and judged frame by frame. Known-bad: a camera keyed directly with the v6 keys fails the rig-method check; the Unit 5 camera_lookback path, if dumped, shows the drift the check must catch.

Ordering: G1, G2 and G11 change what the film shows, so they come before the GEN build. G3, G8 and G10 must exist before the gate runs. G4, G5, G6, G7 and G9 run on the GEN eval dump before the first draft goes to Hadi.

### Jobs (registered by Ravi after round 2; all scheduled, none done)

| Gap | Job (scheduled) | Type | Screenshots | Depends on | Before |
|---|---|---|---|---|---|
| G1 | `U3-HUB-HEIGHT` | build (spec) | 17, 24, 26, 27 | U3-DUMP | GEN build |
| G2 | `U3-PHOTO-REEXPOSE` | build | 15 | GEN build (draft exposure); final queue for full size | first draft of C5 |
| G3 | `U3-GATE-SPEC` (includes G10) | build | 8, 9, 12, 14, 16, 18, 20, 21, 28 (+1–3) | U3-DUMP | gate |
| G4 | `U3-CARD-CLEARANCE` | research | 10, 26 | GEN eval dump | first draft |
| G5 | `U3-EXIT-PHRASE-CHECK` | build | 4 | U3-DUMP | first draft |
| G6 | `U3-TEXT-OVERLAP-CHECK` | build | 11 | GEN eval dump | first draft |
| G7 | `U3-LABEL-INFRAME` | build | 13 | GEN eval dump | first draft |
| G8 | in `AUDIT-U3-METHOD-2` (declare `emphasis-on-word`) | research | 22 | U3-DUMP | spec fill |
| G9 | `U3-SCREEN-FLOORS` | build | 29, 30 | GEN eval dump | first draft |
| G10 | in `U3-GATE-SPEC` | build | 1, 2, 3 | U3-DUMP | gate |
| G11 | `U3-CAM-RIG` | build | 25 | U3-DUMP | GEN build |

Register state at ~17:58 EST: U3-HUB-HEIGHT, U3-PHOTO-REEXPOSE, U3-GATE-SPEC, U3-CARD-CLEARANCE,
U3-EXIT-PHRASE-CHECK, U3-TEXT-OVERLAP-CHECK, U3-LABEL-INFRAME, U3-SCREEN-FLOORS, U3-CAM-RIG all
`scheduled`; G8 is in AUDIT-U3-METHOD-2 (`scheduled`, task names emphasis-on-word); G10 is in U3-GATE-SPEC.
Each build gets its own review (right way / shortcut) before it counts.

---

## Self-review (H150)

- **30 rows reconcile.** One row each for #1–#30, no number missing or repeated. #7 keeps parts a/b inside one row; #20/21 and #26/27 are separate rows as Hadi numbered them. Tally re-summed after #25 moved to GAP: 3 + 9 + 13 + 2 + 3 = 30.
- **Every class decided for Unit 3**, with a reason. None marked not applicable.
- **Redo fixes (review 17:48), each checked against its source:**
  - G1: no longer proposes tails off the grid plane or a relaxed G9. One common hub height (tray + max base_r at that hub), grid at it, G9 unchanged; U4 B037 lift precedent quoted from CHECKS-BASELINE line 32; standards line 121 and lesson line 144.
  - G4: counts from G11-FRAME-CHECK Unit 3 table, rows #0–#9 B and #10–#16 C (10 + 7 = 17); the 12A/14B/8C/2D line is film-wide and is not used for Unit 3; the settled +6.9 px pair is C, "No settled defect" quoted; ≥8 px layout fix dropped.
  - #25: register searched for any Unit 3 camera-rig/gate job at 17:55, none; now GAP G11 with its own proposed job.
  - MIN_HEAD_PX: uses listed from `kit/arrows.py` (`:112` definition, `:655` camera sizing, `:994`/`:1040`/`:1101`/`:1287`/`:1377` overlap shrink floors); `kit/world_sizing.py:6` docstring claim recorded as supporting G9.
- **Kept from round 1 (reviewer re-derived as correct):** G2, G3, G8, G10, the 30-row reconciliation.
- **Uncertain / to settle from U3-DUMP:**
  - All v6 numbers are pre-retime and are re-measured from the fresh dump.
  - Whether the EARLIER/RECENT rods start at the boat hub (decides whether they ride at the common height).
  - Exact tray z under the boats (P2 notes the 0.024 dip implies a local tray z differing from 0.086), which sets the exact hub height.
  - #19 "no mid-sentence gap above 0.95 s" comes from the v6 inventory and is re-derived in the gate from the fresh dump.
  - Whether the desk words are visible in any v6 frame.
- **Round 3 (U3-SCREENSHOT-TRACE-3, after REV-U3-SCREENSHOT-TRACE-2), each summary sentence against its source:**
  - Unit 3 screenshots: #5 RECENT "umbrella" and #6 EARLIER teardrop (FRAME-AUDIT line 88), #7 tether + carrack thread (table row 7, R4/P4); boat-head dip stated separately as found beyond the 30 (FRAME-AUDIT X2, line 108).
  - "Planned, not built": no `unit3-build/dump/` exists and no GEN build job has run; tests named are `kit/test_staging.py` V6_AXIS (:65), V6_BOAT (:71), V6_TETHER (:359), V6_THREAD (:364), recorded values, not the v6 file; kit merge is KIT-MERGE-STAGING-2 (running; round 1 shortcut).
  - Gap 8 direction: METHOD-AUDIT rows U3-45 (SIZE pulse ~40 f / 1.3 s before "bigger") and U3-48 (size drop 13–19 f before "in size"; EARLIER pulse ends 26 f before "history") are EARLY; summary says they come from the rejected audit and are re-measured.
  - Gap 10: FRAME-AUDIT R7 (line 124) and `kit/fonts/README.md` lines 4–12: overlapping contours under even-odd fill render as holes; fix `Fraunces_700Bold-merged.ttf`, overlaps removed. "Heavy font" wording removed.
  - Jobs: register at ~17:58 shows the nine named jobs `scheduled`, AUDIT-U3-METHOD-2 `scheduled` with emphasis-on-word in its task; summary, gaps heading, G11, row 25 and jobs table now say registered, not done.
  - No shorthand in the summary: object names RECENT/EARLIER are the on-screen labels; no file names, IDs or numbers in code form.
