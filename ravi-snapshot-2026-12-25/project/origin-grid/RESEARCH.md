# Local origin grid: research (Dec 23, 2026, 19:21–19:29 EST)

Research only. No scene, kit file or deliverable was changed. No Blender was run. Frames came from one ffmpeg pass per film, niced. One other worker's ffmpeg was running at the same time.

**Hadi, 19:20 EST, while watching the Unit 5 bend clip:** whenever a local origin is shown, show a grid at that origin: its own XY grid plus a Z axis, fading out from the origin, with the pulsing used in the workshop scene. It is reused visual vocabulary. It is already recorded in `custom-skills/section_zero_standards/SKILL.md` ("Local origin grid").

## 1. The workshop grid he means: Unit 4, "B037 | The speed reference"

**Where it is.** Unit 4 (workshop, LANGUAGE MODELS sign behind it), frames 57–533. The narration is "We need a third number, pointing straight up from the tray. Let this grid mark a reference speed. The speedboat points above it. The slower houseboat points below. … Speed changes without touching size or history." Unit 4 v3 has a +10 pause at frame 318, so the second pulse sits 10 frames later than in Cut 16.

| What | Unit 4 v3 frames | Unit-local time | Words |
|---|---|---|---|
| Z axis (brass spindle `B036 | Speed axis` and SPEED heading) grows | 57–87 | 0:01.9–0:02.9 | "pointing straight up from the tray" |
| Grid lines build from the centre outward (staggered) | 74–~130 | 0:02.5–0:04.3 | (pause before "Let this grid") |
| Grid lifts to the reference height | 128–190 | 0:04.3–0:06.3 | "Let this grid mark…" |
| **Pulse 1** (`B037 | Radial light`): ring expands from the origin | **153–207**, peak brightness f161 | 0:05.1–0:06.9 | "grid" at f157 (peak 4 frames after the word) |
| Right-angle marker (`B047`), XZ plane at the origin | 171–222 | | |
| **Pulse 2** | **462–515** (Cut 16: 452–505), peak f470 | 0:15.4–0:17.2 | "without touching size or history" |
| Grid thins and its colour dims (exit begins) | 495–543 (Cut 16: 485–533) | | "What would our map look like…" |

**Proofs** (`origin-grid/proofs/`):
- `u4v3-grid-sheet.png`: 10 frames: f100, 130 (build), 161, 176, 191, 201 (pulse 1), 301, 471, 491, 506 (pulse 2).
- `u4v3-f176-crop-2x.png`: **2× zoom** of the grid, ring and spindle. Divide any pixel size read off it by 2.
- `u4v3-f176-phone400.png`, `u4v3-f491-crop-2x.png` (2× zoom), `u4v3-f491-phone400.png`.

**How it is built** (source `work/cut16/opening/lattice.py`, `build()`, `thread()`, `wave()`, `axes()`, `accents()`):
- **Lines.** 7 lines each side of the size axis (pitch 0.293) and 11 each side of the history axis (pitch 0.279), giving 36 lines plus 2 principal axes. Each line is a 65-segment ribbon. Its width is `w0 · fall^1.48`, where `fall = 1 − (x/3.36)² − (y/2.35)²` and `w0` is 0.00395 or 0.0041. So every line tapers to zero at an ellipse with semi-axes 3.36 × 2.35, which is the fade-out from the origin. Brightness also falls off by line index: glow strength = `0.85 − 0.66·(k/n)^1.25`.
- **Scale relative to the arrows.** The median arrow length in that star is about 1.29 units. Line spacing is about 0.22 × the median arrow. The fade ellipse reaches about 2.6× (X) by 1.8× (Y) the median arrow.
- **Colour** (emission, keyed): #296763 while building, rising to #91CBC4–#93D3CC (cool aqua) at rest, dimming to #607875 on exit. The principal axes are brighter: #064949 → #BCF9EA → #6F8984 on exit. Neither carries the shadow pass.
- **Build-in.** Each line grows from scale 0 to full over 30 frames. Its start is delayed by `round(|offset|·8)` frames, so the centre lines come first and the outer lines up to about 25 frames later. The grid opens outward from the origin in about 55 frames (1.8 s).
- **Pulse** (`wave(start, stop)`, about 54 frames, 1.8 s). A thin ring (ribbon 0.018 high plus a 0.002 rim curve), each pulse with its own emission material:
  - Colour: #8EC9C2 → **#FFF0C2 warm cream at start+8** → #A0E1D4 at stop−14 → #627F7A at stop.
  - Radius (scale keys, Bezier): 0 → 0.089 (+5 f) → 1.75 (stop−10) → 2.05 (stop) → hidden. Ring height 0.98 → 0.41 → 0, so the edge thins as it widens instead of swelling.
  - The ring's maximum radius is about 1.6× the median arrow (about 1× the longest).
  - The peak lands about 4 frames after the word that names the grid.
- **Z axis.** A round brass rod (radius 0.009, length 2.38) with a cone head. Emission #AA5A21 → #E39A42 → #F5B865, dimming to #646156. It carries the SPEED pill.
- **Fulcrum.** An ink ball (r 0.062) with a brass stud at the origin. It also has the B047 right-angle marker as a perpendicular cue.
- **Exit** (Cut 16 numbers). The gauge thins to 0.48 over 48 frames and the colour dims. Later, in Cut 16 numbering, the lines collapse to zero over about 37 frames (1744–1781).

**Other grids, checked and not the source:**
- Unit 3's tray grid (`plane.grid`): the workshop tabletop itself, the main origin. No fade and no ring. The origin pin only taps (scale pulse) at f1368.
- Unit 4's `volume.matrix` plane: uniform lines with a rim, no pulse.
- Unit 5's "datum grid" (`unit-05/memory.py grille()`): 13 × 13 lines, spacing 0.238, extent ±1.55, colour #62B6B6, alpha 0.235 (centre 0.34) with a linear dim by line index. No taper along the lines and **no pulse**. See 2.A below.

## 2. Audit: every moment a local origin is shown or named (Units 3–6 rollout, Unit 7 plan)

**Rule reading used here.** The local origin hub sits on screen for most of Unit 5's second half and nearly all of Unit 6. Hadi said "always show a **disappearing** grid", so the grid cannot be permanent. I read it as a short event: the grid opens at the origin, pulses once, then fades. It fires when a local origin **first appears, or is named, or is returned to**, and also when a grid already exists at that origin. Ravi: confirm this reading with Hadi in the delivery question (recommended).

Frames are rollout numbering. Unit 5 v2/v3 = Cut 16 +6 after f821, +10 after f1439, +20 after f2832. Word frames come from `cut17-prep/dryrun-full/package/unit-05/stems/u5.json`, mapped. Unit 6 word frames come from `unit6-inventory/logs/words_u6.json` (Cut 16 numbering). Unit 6 v2 is 6 frames longer, so the builder re-reads word frames from the v2 mix before keying.

Proofs: `u5v2-origin-sheet.png` (f330, 400, 1040, 1300, 1400, 1684, 1750, 2900, 3095) and `u6v2-origin-sheet.png` (f1, 330, 560, 1300, 1828, 2200, 2346), plus the single frames.

| # | Unit / frames | Words | On screen now | Grid now? | Camera | Verdict |
|---|---|---|---|---|---|---|
| 3 | Unit 3 v4, whole unit | — | Workshop tray grid, the main origin, not a local one | Tray grid | 3D tabletop | **No change.** Not a local origin. |
| 4 | Unit 4 v3, 57–533 | "Let this grid mark a reference speed…" | The source grid | Yes (source) | 3D | **No change** (source). The 3D bloom from the origin at f528+ is the workshop's main origin while the grid is already leaving. |
| 5.A1 | Unit 5, **303–543** | silent lift; "Then we gave speed its own axis" (365–386); "…lifted some arrows above the **plane** (482) and sent others below it" | The arrows lift off photo 01 into 3D over the datum grid; the dashed speed axis rises at 365–402; tags 400–540 | **Yes, old style:** no taper, no pulse | 3D, oblique from above (f330) | **Restyle to the kit grid and add one pulse peaking about f486 ("plane.").** A grid at this origin without the shared look breaks the vocabulary. Exit is still the crossfade into photo 02 at 530–543. Photo 02 (538–706) is untouched. **Overlaps the Unit 5 v3 tag range 409–539: merge into one render.** |
| 5.A2 | Unit 5, **694–880** | "Size, history, and speed show how one differs from the **next.** (713) But what makes them all boats?" (772) | After photo 02, the camera re-frames; the three axes and their words rebuild; the grid band returns | **Yes, old style** | 3D | **Restyle. One pulse peaking about f718**, after "next." and before the question. The pause after "boats?" (≈1.6 s) stays quiet. The grid leaves with the axes (820–859 + 6). |
| 5.— | Unit 5, 988–1074 | "In here, there is. Look closer." | The star faces the camera; glowing hub | No | 3D front | **No grid.** About the fourth direction; the origin is not named. |
| 5.— | Unit 5, 1176–1354 | "…follow the arrows back. They don't start **here**. Their origin is much, much farther away." | The camera swings to the distant origin | No | 3D side | **No grid.** The subject is the distant origin; a grid at the hub would point at the wrong place. |
| 5.B | Unit 5, **1647–1740** (Hadi's bend clip is 1640–1735) | "**Or** (1647) bend them at the **local origin.**" (1676 / **1684**) | The bundle bends at the local origin; the arcs fan out; the distant origin is off left | No | 3D, front-side, moving | **REQUIRED.** The grid opens at the bend point from about f1660 ("at the local"). Pulse peaks about f1688. It fades out by about f1722, before the light sweep "Their fourth coordinate is identical" (1725–1789), so they never compete. XY = the local size/history plane, Z = speed. |
| 5.— | Unit 5, 1782–1988 | "Here we magnify the differences in the other three… bring the **local** view back when we need it." | Magnify, then straighten | No | 3D | **No grid.** One grid per naming; this is the local view leaving. |
| 5.C | Unit 5, **2853–2995** | "Now look back down that arrow, toward the **local origin.**" (2913 / **2923**); "As the shafts line up, the pattern … comes back into view" (2952–3066) | The camera turns down the mean arrow onto the hub | No | 3D, ending straight down the mean arrow | **REQUIRED.** The grid opens as the hub comes into view (about 2895). Pulse peaks about f2927. It fades fully by about f2990, before the photo-02 star pattern is recognised. **The end hold 2995–3095 and the Unit 5→6 join stay pixel-unchanged.** |
| 6.D1 | Unit 6, f1 | "Our workshop map had a limit." | The star held from Unit 5's end | No | 3D | **No grid** (continuity; Unit 5 just showed it). |
| 6.D2 | Unit 6, **321–565** (Cut 16 numbers) | "Where could we put that difference on our three **axes?**" (357/368) … "picture three **dimensions** at once" (534/543) | Three dashed axis lines fade in through the local origin (321–364), glow on "dimensions" (item 16, accepted), fade out at 505–565. The drums sit above. The houseboat and cutter are at the bottom of the star. | Axes only | 3D, end-on to the star | **Recommended** (the local origin shown with its axes). The grid opens with the axes. **No pulse inside the question pause after "axes?"** (quiet pauses). One pulse rides the item-16 glow on "dimensions". The grid leaves with the axes. **It stacks on the flicker-fix scene (`unit6-ravi-v2/flicker/`, frames 395–455 overlap): start only after that worker delivers.** |
| 6.— | Unit 6, 1629–1889 | "…back to the **common origin**" (1698/1709) | The copy travels to the common origin; "common origin" label | No | 3D side | **No grid.** It is the shared, global origin, not a local one. Unit 7's plan already says "local origins never rival centres". Its glow stays. **Flag to Hadi** as part of the reading question. |
| 6.D4 | Unit 6, **2072–2346** | "the house arrow resolves into a **cluster**" (2162/2183); "…was its **average.**" (2286) | A new local origin at the house-arrow tip; homes at the tips | No | 3D, down the house mean | **Recommend deferring to Unit 7 B066** ("we have a local map again"). In Unit 6 the grid would compete with the average glint on "average." (2258–2296) and would be cut by the unit join. **Hadi decides:** A = in Unit 7 B066 (recommended); B = in Unit 6 on "cluster." (pulse about f2187, gone by 2250). |
| 7 | Unit 7 plan B066 | "At the tip of the house arrow, we have a local map again." | Planned: "13 arrows fan from a local origin (halo)… **No planes, no axis lines**" (`unit7-prep/PLAN.md` line 109) | Planned none | 3D void | **The plan conflicts with the new standard and must change:** the grid opens at the local origin and pulses on "local map again". **B068** (third direction rises from the local origin) = the grid's Z axis rising, the mirror of Unit 4's speed rise. **B071** pull-back: the grid fades as the camera leaves the local space. **B072** "one origin" = global, glow only. |
| 8–10 | Later units | Local maps on the concept sphere; English/Spanish local spaces | — | — | — | The standard applies there too. Plan it per unit. |

Count: 2 required (Unit 5 B and C); 2 restyles of existing grids (Unit 5 A1 and A2); 1 recommended (Unit 6 D2); 1 for Hadi to decide (Unit 6 D4 vs Unit 7); 1 plan rewrite (Unit 7 B066/B068/B071); no change in Units 3 and 4.

## 3. One reusable kit spec: `kit/origin_grid.py` (design only, not built)

**Shared core.** One pure function: `state(f, spec) -> {lines:[(a, b, width, rgb, alpha)], ring:(radius, width, rgb, alpha), zaxis:(length, rgb, alpha)}`. All numbers come from §1. Two thin adapters draw from it:
- `build_objects(parent, spec)` for object scenes (workshop / Unit 7). Builds tapered ribbons like `lattice.thread` and keys scale, colour and alpha.
- `stage_draw(t, spec, line, ring)` for the per-frame stage scenes (Units 5–6: `stage.line()`, `stage.ring()`, flat alpha). Both adapters render the same look from the same numbers.

**Spec fields:**
`origin` (point); `axes` (X, Y, Z unit vectors of the local frame: the current size/history plane and speed in Units 5–6); `L` (median arrow length of the star on screen); `appear` (frame); `pulse_word` (frame of the naming word); `leave` (frame); `z_style` (`'environment'`).

**Look (identical everywhere):**
- 36 lines + 2 principal axes. Spacing 0.22 L. Fade ellipse 2.6 L (X) × 1.8 L (Y), with width taper `fall^1.48` and brightness `0.85 − 0.66(k/n)^1.25`.
- Rest colour #93D3CC, principal axes #BCF9EA, dim-out #607875.
- In the dark computer space, grid alpha ≤ 0.35 of arrow brightness. Arrows, heads and labels are always brighter than any grid line.

**Pulse (identical everywhere):**
- One ring per appearance, 54 frames.
- Peak brightness (#FFF0C2) lands **4 frames after `pulse_word`**. Ring keys 0 → 0.089 (+5 f) → 1.75·(L/1.29) (−10 f) → 2.05·(L/1.29).
- Thickness falls as it grows. Colour ramp as in §1.
- Never inside a question pause or a deliberate still. Never on the same frames as another accent on a different object. Riding the same word as an axis glow, as in Unit 6 item 16, is allowed.

**Appear / disappear:**
- Opens from the centre outward: 30-frame grow, lag `round(|offset|/L·10)` frames, about 55 frames total. The Z axis grows with the first lines.
- Leaves by thinning to 0.48 and dimming, then the outer lines retract first, over about 30 frames.
- Whole event about 2.5–3 s, unless an existing grid already holds longer (Unit 5 A1/A2 keep their current windows).
- Exits follow the per-asset rule: this asset always leaves the same way.

**Z axis by environment** (environment rule, settled by the standard, not a new question for Hadi): the workshop uses the round brass spindle with a cone. Inside the computer (Units 5–7) the Z axis is the dashed ruler style Units 5–6 already use for their axes, so one environment keeps one axis look. The grid and pulse are the shared vocabulary.

**Draw order and calm:**
- The grid and ring draw behind arrows, heads, dots and labels: lowest layer in stage scenes; no shadow; emission only.
- Lines never pass over a label card. Inside label rectangles the line alpha goes to 0 (stage scenes already record label rects in `s.rects`).
- No grid line is brighter than the dimmest arrow shaft in the frame.

**Phone legibility:**
- At 1280 px, lines are 1–2 px. On a 400 px phone they read as a soft floor, like the workshop grid does.
- The pulse rim is ≥ 2 px at 1280 at its peak, so the ring reads on a phone.
- Selftest: render one proof frame per moment and check (a) the plane is not within about 15° of edge-on; if it is, keep it and report (the frame is the data frame and is never rotated for looks); (b) the ring is visible at 400 px; (c) no line crosses a label card; (d) every arrowhead's pixel size is unchanged against the no-grid frame.

**Interactions to respect:**
- **Unit 5 photo prints.** Nothing changes inside photo 01 (9–303) or photo 02 (538–706). A1 starts as photo 01 leaves (303). A2's first frames (694–706) overlap the photo-02 fade-out, which is the same window as today's datum grid, so the alpha envelope is unchanged.
- **Unit 5 v3 tags (409–539, render queued).** A1 overlaps it. Render the grid work and the tag fix in one pass, or from the v3 scene after its splice. Never two separate renders of the same frames.
- **Unit 5 end-on average arrow** (about 2982–3095, open flag). Grid C fades out before the end hold, so the flagged frame is unchanged. During 2895–2990 the grid tells the viewer the glowing hub *is* the local origin, which supports the "leave it end-on" recommendation.
- **Unit 6 flicker fix** (`unit6-ravi-v2/flicker/`, frames ~395–455, in progress). D2 shares frames, so it is built on that worker's v3 scene only after it delivers: one writer. The grid has no effect on head scale keys; check (d) proves the head pixels are unchanged.
- **Unit 5 → 6 join.** C is fully gone by about f2990, so Unit 5's last frame and Unit 6's first frame stay identical.

## 4. Estimates (renders one at a time under the absolute lock)

| Block | Work | Render | Estimate |
|---|---|---|---|
| Kit `origin_grid.py` + selftest (both adapters, pixel/phone checks) | build 45 min | 2–3 proof frames | **50 min**, then review 10 |
| Unit 5 (A1, A2, B, C) on the v3 scene | edits + 4 proof frames 35 min | Full unit `export.py` about 4 min (v2: 231.8 s for 3,095 frames) + encode about 3 min. Simpler than three range splices totalling about 780 frames, and no second-generation re-encode. | **45 min**, then review 20 |
| Unit 6 D2 (+ D4 only if Hadi picks B) on the flicker-v3 scene | edits + 2 proof frames 20 min | Range 315–570 about 1 min + splice, or full unit about 4.5 min + encode 3 | **30 min**, then review 15 |
| Unit 7 PLAN.md rows B066 / B068 / B071 | text edit | — | 10 min (Ravi or a build worker; research changes nothing) |

Total about 2.5–3 h wall including reviews. Units 5 and 6 can be built in parallel; their renders queue for the slot.

## Questions for Hadi (full context, for Ravi's delivery)

1. **When the grid fires.** The glowing local origin is on screen for most of Units 5–6. I recommend the grid opens, pulses once and fades whenever a local origin is first shown, named ("local origin", "local map") or returned to, and also wherever a grid already exists at that origin. It is not on screen the whole time. In Unit 5 that is: the lift into 3D (0:10–0:18), the axes rebuild (0:23–0:29), "Or bend them at the local origin" (0:55–0:58) and "Now look back down that arrow, toward the local origin" (1:35–1:40). The common origin in Unit 6 ("back to the common origin", 0:56–1:03) is the shared, global origin: it keeps its glow and gets **no** grid, so local and global origins never look alike.
2. **The house local map at the end of Unit 6** (1:09–1:18, "As we draw closer, the house arrow resolves into a cluster… The direction we followed was its average."). A: the grid first appears at the start of Unit 7 on "At the tip of the house arrow, we have a local map again" (recommended: the narration names the local map there, and in Unit 6 the grid would compete with the glint on "average"). B: the grid appears in Unit 6 on "cluster" and is gone before "average".
