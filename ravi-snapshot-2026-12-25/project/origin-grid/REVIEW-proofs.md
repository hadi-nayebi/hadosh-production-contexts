# Review: grid fade proofs (sheet for Hadi)

Reviewer: review worker, started 20:22 EST Dec 23. Read-only on scenes; only wrote the sheet and this file.
Sheet: `~/workspace/goals/section-zero-blender-film/files/Grid-fade-proof.png` (+ `.pdf`), built by
`origin-grid/proof-sheet/make_sheet.py` from `proof-sheet/sheet.json`.

## Unit 4 (origin-grid/prep-u4/) — checked 20:25–20:35

Sources: `proof/before|after/f0176.png`, `f0491.png` (real frames, nothing drawn on them), 3× crop
`proof/crop3x-f176-right-end.png`, grid-only numbers `check-grid-before/after.txt`.

| Check | Result | Evidence |
|---|---|---|
| Measured on the grid alone (frame minus frame-without-grid) | PASS | `check_grid.py`, ±4 px flux, 7 px smoothing, occluded stretches excluded |
| End level ≤ 3/255 | **PASS** | worst end, last 5 px: f176 96.2 → **2.72**, f491 101.4 → **2.76**; ends above 3: 3 → 0 at both frames |
| No visible oval boundary | **PASS** | boundary ring max level 2.84 (f176) / 3.30 (f491), max step 1.01 / 1.65; seen in crops: no contour |
| Profile steps ≤ 2/255 | **FAIL as a blanket number (FLAG)** | per-line max step in fade zone 2.0–5.2/255 at f176 and f491 (e.g. history line 5.22, history.001 4.11); principal axis .001 10.83 both before and after. The large steps sit where lines cross the ellipse ring, axes and boats, and where perspective packs the far end into a few px. Steps the fade itself adds are not separated from those by this check. In the 3× crop no banding is visible. |
| 400 px phone frame: grid reads | PASS | `proof/400-after-f176.png`, `400-after-f491.png` — grid visible as a faint fan, ring clear |
| Arrows and labels stay on top | PASS | labels/cards/arrowheads unchanged in after frames; houseboat/speedboat cards draw over grid |
| Crop caption | note | in the 3× crop the after-lines reaching the right of the panel stop at x = 1280, the frame edge (crop x1040–1300), not a line end. Captioned on the sheet. |

Unit 4 decisions written with full context on the sheet:
- **A** width held through the fade zone (outer grid reads slightly heavier before disappearing). Recommend accept.
- **B** outer lines dim twice (grid reads a little smaller/dimmer than approved). Recommend accept.
- **C** adopting it needs the B040 photo re-taken (Unit 4 inset at 0:23 "keep"; Unit 5 photo 2, 0:17.9–0:23.5) and about 1,726 of 1,962 Unit 4 frames re-rendered (77–1802). Recommend do both — Unit 4 is the source grid.
Also from prep README (not a Hadi decision): Cut 17 package copy of `opening/fast` needs the same renderer patch, or a package rebuild brings the hard ends back.

## Units 5 and 6 (origin-grid/prep/) — checked 20:35–21:27 EST

Sheet finished with `proof-sheet/make_sheet.py` (1800×12579 PNG, 6-page PDF):
Unit 5 A1/A2/B/C and Unit 6 D2 before/after at pulse peak, large print, no markers,
one labelled 3× line-end crop per unit (U5 A1, U6 D2) plus a 2× C hub/left-edge
close-up, one short line under each. Decisions D–G added; delivery-checklist flags
not duplicated. Sources: `prep/proofs/*-{before,after}-*.png`, `*-400.png`,
`*-lineend-3x.png`, bake logs `prep/u5|u6/*-bake-log.json`, `prep/REPORT.md`
(final C rebake landed 02:22 UTC; A1/A2/B numbers unchanged by it).

| Event | Peak | Fade step ≤2 | End ≤3 | Oval boundary | Heads/labels | 400 px |
|---|---|---|---|---|---|---|
| U5 A1 f486 "plane." | 127.3 | **5.34 FAIL** | **9.0 FAIL** | max 1.0, frac>3 0 PASS | heads 14 px changed, label diff 1.0 | changed>3 4,068, max 92; faint fan reads |
| U5 A2 f717 "next." | 26.6 | 1.41 PASS | **3.48 FAIL (marginal)** | 0.07 / 0 PASS | 0 / 0.0 | 2,417, max 151; faint |
| U5 B f1680 "local" | 27.9 | 0.17 PASS | 0.0 PASS | 0.0 / 0 (71 samples, oval off-frame top) | 5 / 0.0 | 5,232, max 158; reads clearly, grid fills frame |
| U5 C f2927 "origin." | 41.4 | 1.54 PASS | 2.62 PASS | max 85.0, frac>3 0.007 PASS by frac; oval extends off-frame left (see below) | 0 / 0.0 | 2,137, max 172; fan + ruler read, ring does not |
| U6 D2 f547 "dimensions" | 94.2 | 1.71 PASS | 0.0 PASS | 0.72 / 0 PASS | 0 / 1.0 | 4,675, max 150; reads clearly |

Method: isolated grid (line-only difference vs no-grid), flux integrated ±4 px,
9 px smoothing — same rule as Unit 4 check. A1/A2 fails are foreshortening, not
staircase steps: plane 8.0° from edge-on, failing ends 14–22 px on screen, last
pixel itself 0.0; boundary passes, and in the 3× A1 crop lines dissolve with no
visible cut. Still recorded as FAIL against the blanket numbers, not passed silently.
Arrows/labels stay on top everywhere (head silhouette change ≤14 px of ~4,800–6,800,
label-rect max diff ≤1/255). Key times unchanged (0 of 9,619 U5 / 5,528 U6 curves);
U5 end hold f2995/3045/3095 max diff 0.0; U6 stays 2,346 frames.

### Event C hard check (scaled ×4.5 rebake)
- Before scale-up: 633 px changed >3 at full size (parent measured 182 px at their
  threshold), max 19/255, 67 px >3 at 400 px, no ring at 640 px. After: 11,386 px
  >3, max 179; 2,137 px >3 at 400 px, max 172. Grid fan and dashed Z ruler now read
  at phone size.
- **Left edge: lines run off-frame lit.** Changed>3 bbox x=0–727. At x=0, 8 px differ
  >3, max diff 13/255 (after luminance 26 vs before 18); x=20 max 19, x=80 max 32.
  Ends do not dissolve inside the frame — cropped, not faded. Oval boundary sample
  max 85.0 is the off-frame oval crossing sampled points, frac>3 only 0.007.
- **Pulse ring: mostly hidden.** Hub at (373,365); ring is a cream ellipse peeking
  ~±25 px either side of the hub glow, right side under the arrow fan. Visible in
  the 2× close-up on the sheet; invisible in the 400 px frame. In film it will show
  as motion (ring 2919–2973), but the still does not prove it at phone size.
- Both go to Hadi as Decision F (keep / shrink ~85% to fit / drop; recommend shrink),
  with numbers, not a silent fix.

### Decisions on the sheet for Hadi (full context there)
- **D** build all five moments as shown. Recommend yes.
- **E** U5 A1/A2 edge-on faintness (8.0° plane): accept faint vs brighten only those
  two. Recommend accept, brighten if too faint on his phone.
- **F** U5 C size: left-edge crop (13/255 at edge) + hidden ring. Recommend shrink
  ~85% so ends dissolve inside frame.
- **G** dashed Z ruler blunt ticks, verbatim from `REVIEW-kit-fade2.md` §3.
  Recommend A (keep blunt).
Unit 4 decisions A–C unchanged. No other Hadi decision from U5/U6 proofs: B and D2
pass fade, boundary, heads/labels and phone checks as shown.
