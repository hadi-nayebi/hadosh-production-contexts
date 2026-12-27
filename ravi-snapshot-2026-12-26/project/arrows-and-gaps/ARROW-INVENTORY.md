# Arrow inventory: Section Zero Units 1–6

This inventory supports Hadi's arrow standard (see HADI-BRIEF.md). It is a research worker report, read-only: nothing was changed or rendered. Measurements were taken on Dec 23, 2026, roughly 14:30–14:45 EST by the VM clock.

## How the numbers were measured

- **Sources.** Units 1–2 use the FINAL scenes and mp4s (Cut 16). Unit 3 is Ravi v2 RETIMED, Unit 4 is Ravi v1 RETIMED, Unit 5 is Ravi v1 RETIMED and Unit 6 is Ravi v1 RETIMED. Each has its delivered mp4.
- **Pixel sizes.**
  - Each arrow's real vertices were projected through the scene camera at 1280×720, sampled every 2–6 frames in background Blender (`-t 1`, no render).
  - `head L×W` is the on-screen length × base width of the head. `shaft` is the on-screen thickness. The value comes from the clearest fully on-screen frame.
  - Pixel checks against real frames:
    - Unit 1: shaft read from mp4 pixels at F400 (8 px), against the projection's head of 30×21.
    - Visual match on all six contact sheets.
- **Frames.** Frames are local to the unit at 30 fps. The mp4 frame index is the local frame minus 1.
  - Words come from the unit inventories. The Unit 5 inventory uses Cut 16 timing (3,075 frames) and the Unit 6 inventory uses pre-retime timing (2,340 frames), so their words can be ±10 frames off the RETIMED frames.
- **Data and tools.**
  - `measure-data/u1.json` … `u6.json`, `u1b.json`, `u5b.json`
  - scripts in `tools/`: `measure2.py` (projection), `sheets.py` (contact sheets), `grab.py`, `show.py`, `kids.py`, `names.py`
- **Contact sheets.** `arrow-sheets/Unit-01-arrows.png` … `Unit-06-arrows.png` show every arrow group at its clearest frame, taken from the delivered mp4.

## Headline findings

1. **Count.** There are **78 headed arrows** across the six units (excluding baked photos). Breakdown:
   - Unit 1: 1
   - Unit 2: 1, with three stacked heads
   - Unit 3: 14
   - Unit 4: 20
   - Unit 5: 14
   - Unit 6: 28

   There are also 3 baked photo textures with arrows in them, the Unit 5 bend system (429 arc chords + 1 common run), and headless "arrow-like" lines. Those lines are listed but are not arrows.
2. **Heads are small against Hadi's ask.** Most heads are **13–20 px wide on 2–4 px shafts**. Unit 2's B016 is the exception: it is already large (55 px wide).
3. **Units 5–6 (computer space) are 3D meshes but read flat. There are two causes:**
   - **(a) Thickness is screen-constant by design.** Shaft radius and head size are multiplied by `pix = depth/F`. The code comments say "keep diameter invariant to parallax" and "keep arrowheads readable as the shaft points into the camera". This is the exact opposite of Hadi's "gets thicker toward / thinner away".
   - **(b) The `light` CPU renderer is emission-only.** It gives flat colour with no shading, so a cone looks like a flat triangle.

   Meeting the standard needs both: world-constant radius, and some shading or rim on rod and cone.
4. **Units 3–4 already use a real round rod and a 16-sided cone** (`plane.arrow`). The fast renderer shades the faces flat, and the heads are small (about 18×14 px). In Unit 3 the arrows lie flat on the tray, which is a 2D map seen in perspective. In Unit 4 they rise into 3D, so they get some perspective already. The fix there is mostly head size, plus confirming the shading reads as round.
5. **Several heads are flat triangles in 3D scenes.** They should become cones:
   - Unit 1 curly-arrow head: a 6-vertex bevelled prism, in the 3D workshop.
   - Unit 4 B045 Shared corner: three 3-vertex triangles.
   - Unit 4 B047 Trial direction: one 3-vertex triangle.
6. **Three baked textures contain arrows.** Doubling the heads there means re-making the image, not editing an object:
   - Unit 3 B033 photograph
   - Unit 4 B040 photo inset
   - Unit 5 photos 1 and 2 (`B033-exposure.png`, `B040-exposure.png`). Photo 2 is the Q5 "speed-arrows photo".

   These photos also carry the old CAPITAL boat labels, so the 14:35 label standard forces the same texture redo. It makes sense to do both in one pass.

## Arrow table

Key:
- **Scene type:** 2D = 2D flat; 2D-P = flat map on the tray seen in perspective; 3D = 3D perspective; CS = computer space; PHOTO = inside a texture.
- **Class:** what Hadi's standard asks for. **2D-flat** keeps line arrows with heads doubled. **3D** gets a cone head, a round shaft and perspective thickness.

### Unit 1 (LOCKED) — "The workshop"

| ID / object | Frames (time) | Words | Scene | Construction | Head L×W / shaft (px) | Colour | 3D depth now? | Shares construction | Class | Re-render if changed |
|---|---|---|---|---|---|---|---|---|---|---|
| B003 Curl: shaft curve "From words to numbers" + mesh "Direction \| head" | draws ~355–375, visible to 445 (0:11.8–0:14.8) | "each word into numbers" | 3D workshop desk | Bezier curve, bevel 0.05 (round tube) + 6-vertex flat prism head (Bevel + WeightedNormal modifiers) | 30×21 / 8 (head width 2.7× shaft) | Arrow \| malachite (green) | Shaft yes (tube); head flat prism | 1 | 3D: cone head | Stretch ~355–450 only (static camera at desk). Breaks the Unit 1 lock, so it is Hadi's call |

### Unit 2 (LOCKED) — "One number"

| ID / object | Frames (time) | Words | Scene | Construction | Head L×W / shaft (px) | Colour | 3D now? | Shares | Class | Re-render |
|---|---|---|---|---|---|---|---|---|---|---|
| B016 "Right means larger": `B016 \| arrowhead` ×3 stacked + `B016 \| shaft` ×2 + porcelain pin | 1615–1693 (≈0:53.8–0:56.4) | "Now farther right means larger." | 2D card on tray | 4-vertex flat triangles stacked (outline / fill / highlight), 8-vertex box shafts | 67×55, 53×44, 35×29 / 7.1 + 4.0 | #7F381C, #EAA749, #FFE497 | No (correct for 2D) | 1 | 2D-flat. Already large (head 7.7× shaft), so it probably meets "double" as is | 1615–1693 only. Breaks the lock; recommend no change |

Not an arrow: "Iron shaft" (B015, 1111–1195) is the needle of the "anything" gauge. It was checked on the contact sheet.

### Unit 3 — "Plane and direction" (Ravi v2)

| ID / object | Frames | Words | Scene | Construction | Head L×W / shaft (px) | Colour | 3D now? | Shares | Class | Re-render |
|---|---|---|---|---|---|---|---|---|---|---|
| B023 Read history (up): `History cue` + `Arrowhead` | 451–553 | "…earlier…" (history axis read, B023) | 2D-P | `plane.arrow`: 16-sided rod (32 vertices) + 16-sided cone (17 vertices) | 23×26 / 6.2 | Inlay #132B39 | Yes, round, but flat-shaded | 2 | 2D-flat (lies on tray). Double the head | 451–553 |
| B023 Read history (down): `History cue.001` + `Arrowhead.001` | 577–641 | "…recent" | 2D-P | same | 33×31 / 7.2 | #132B39 | same | (above) | 2D-flat | 577–641 |
| 12 boat vectors `Vector \| <boat>`: Shaft + Arrowhead.0xx (galleon, yacht, runabout, canoe, kayak, coracle, longship, trireme, carrack, hovercraft, houseboat, speedboat) | galleon 1381, yacht 1399, runabout 1417, canoe 1891, kayak 1903, coracle 2503 … speedboat 2563; all held to 4081 | "Each boat gets an arrow…" through end of unit | 2D-P | `plane.arrow` rod radius 0.016, cone radius = weight×2.93, length 0.103 (0.082 short) | ~18–20×13.5–15 / 4.0–4.4 | per-boat "Map \| <boat> \| line"; galleon glow W3, canoe/hovercraft "head honey W4b", speedboat sheen shaft | Round, flat-shaded | 12 (+2 above = 14 objects on `plane.arrow`) | 2D-flat (on the map). Double heads | 1381–4084 (the arrows are on screen for most of the unit) |
| B033 photograph (`Photo \| Full frame`, material B033 \| Photograph) | 2977–3043 | (photo snap) | PHOTO (shown 256×144 px) | baked image texture of the tray with all 12 arrows | arrows ~3 px heads at that print size | – | n/a | 1 texture | Texture redo (also has CAPITAL labels) | 2977–3043 + new texture |

### Unit 4 — "A third number" (Ravi v1)

| ID / object | Frames | Words | Scene | Construction | Head L×W / shaft (px) | Colour | 3D now? | Shares | Class | Re-render |
|---|---|---|---|---|---|---|---|---|---|---|
| 13 boat vectors (the 12 above + cutter from 571) | 1 → ~1855–1873; rise into 3D 492–623 | "We need a third number…" / "All 13 arrows gain their speed component" | 3D (after 492; camera moves) | `plane.arrow` rod + cone | 17.7–35.8×13–26.8 (larger as they near camera) / 3.2–9.8 | per-boat line mats; houseboat + cutter glow C6 (~1060–1075, "close") | Round + real perspective size, flat-shaded | 13 | 3D: double heads, check rod/cone shading reads round | whole unit (1–1873) |
| B036 Speed axis: `Spindle \| inlay` + `Arrowhead` | 61–511 (head), spindle to 1315 | "pointing straight up from the tray" | 3D | rod (32 vertices) + 17-vertex cone | 23×18 / 3.7 | Speed grid \| Spindle (orange) | Yes | `plane.arrow`-like | 3D: double head | 61–1315 |
| B037 suspended XY cones: `Arrowhead.001` (size), `Arrowhead.014` (speed) on `B045 \| Highlight` rods | 1345–1381; 1447–1513 | "size…", "speed…" naming | 3D | 17-vertex cone + 32-vertex rod | 18.8×13 / 4.7; 17.8×13.3 / 4.8 | Speed grid \| size / speed | Yes | 2 | 3D: double | 1345–1513 |
| B045 Shared corner icon: `Size/History/Speed \| Arrow` + `\| Rail` | 1321 / 1387 / 1441 → 1777 | "[size, history, speed] … changes" | 3D (small icon next to houseboat) | 3-vertex FLAT triangle head + 32-vertex rail cylinder; depth notches | ~9.5×12.7, 13.3×4.2 (edge-on), 12.4×9.5 / ~3 | #2D5088, #006858, #A25110 | Shaft yes, head NO (flat; History head nearly edge-on) | 3 | 3D: cone heads, double | 1321–1777 |
| B047 Trial direction: 7 × `Trial \| Segment` + `Trial \| Point` | 1639–1741 | "Where could its arrow go?" | 3D | dashed: 7 cylinders + 3-vertex FLAT triangle | 19×20 / 5.7 | #B23E23 | Segments yes, head NO | 1 | 3D: cone head | 1639–1741 |
| B040 photo inset (`Photo \| Full frame`, B040 \| Photograph) | 709–781 | (photo snap) | PHOTO 256×144 | baked texture of the 3D arrows | tiny | – | n/a | 1 texture | Texture redo (also has CAPITAL labels) | 709–781 + new texture |

Checked and not arrows: "B036 | Brass keyline" is the SPEED tag's keyline; `Corner` curves are the right-angle witness; "Major axis" lines have no heads.

### Unit 5 — "Inside the computer" (Ravi v1)

| ID / object | Frames | Words | Scene | Construction | Head L×W / shaft (px) | Colour | 3D now? | Shares | Class | Re-render |
|---|---|---|---|---|---|---|---|---|---|---|
| 13 vectors `Shaft \| <boat>` + `Head \| <boat>` (+ pin, nucleus) | 193–205 → 3085 | "Together they gave each word a direction." onward | CS (`light` renderer, emission only) | lathe `rod` (12 sides) + lathe `tip` (24 sides, 72 vertices); px-constant: `headsize=max(.031, pix*(6.3-4.25*wide))`, L=headsize×2.91, r=`pix*(1.60-.87*wide)` | 26–44×13.6–21.6 / 1.7–2.0 | pastel per boat (HUES in memory.py) | Mesh is 3D, but no perspective thickness and no shading | 13 | 3D: world-constant radius + shading, double heads | whole unit |
| Mean arrow `Mean • shaft/head` + `shaft edge/tip edge` | 2245–3085 | "This middle arrow is their average." | CS | same lathe, with an edge (outline) copy | 56–63×16–18 / 5.5 (edge 7.9) | amber | same | 1 | 3D | 2245–3085 |
| Bend system: `Arc \| <boat>` ×33 per boat (429) + `Common run` | 1567–1987 (≈ bends 1551–1689, magnify 1772–1845, straighten 1846–1978) | "As straight…" / "Their fourth coordinate is identical." / "Here we magnify the differences…" | CS | 429 lathe-rod chords approximating curves; ends in the 13 lathe heads | chords 1.5–4.6; common run 4.6 | per boat / amber | same | 430 objects | 3D: chord radius must follow the new world-constant rule, or seams show | 1551–1990 |
| Photo 1 `Memory 01 • the tray` (Print / B033-exposure.png) | 19–295 | "Remember this photograph?" | PHOTO, near full frame (992×558) | baked texture: Unit 3 tray with 12 arrows; live arrows draw over it 184–223 and lift off 268–348 | baked heads ~15×11 at print scale | – | n/a | 1 texture | Texture redo (must match the new Unit 3 look + labels) | 19–348 + new texture |
| Photo 2 B040-exposure.png ("speed-arrows photo", Q5) | ~538–706 | "…speed…" second print | PHOTO, near full frame | baked texture: Unit 4 3D arrows (also lacks the LANGUAGE MODELS sign, the open Q5) | baked | – | n/a | 1 texture | Texture redo: replace with a new Unit 4 still (solves Q5 + heads + labels together) | ~538–706 + new texture |

Headless, not arrows (listed for completeness):
- axis tick dashes (speed 26, size 36, history 20) at 367–967
- `Lift | speedboat/houseboat` and `Projection |` guide lines (1.3–1.5 px) at 439–541, with `Foot` dots
- `Print example <boat>` underlines (4.1 px) at 619–691
- `Light on common/mean` sweep segments ×14 each

### Unit 6 — "A step toward house" (Ravi v1)

| ID / object | Frames | Words | Scene | Construction | Head L×W / shaft (px) | Colour | 3D now? | Shares | Class | Re-render |
|---|---|---|---|---|---|---|---|---|---|---|
| 13 fleet vectors `Shaft/Head \| <boat>` | 1 → 2113–2125 | "Our workshop map had a limit." … regroups (U6-02, U6-18) | CS | `ray()` (w, h in px): lathe rod w px + lathe tip, base radius h px, length h×2.65 + tip; px-constant | 27–37×17.8–23.6 / 2.0–5.4 | pastel per boat | 3D mesh, no perspective thickness, no shading | 13 | 3D | 1–2125 |
| Mean (boatness) `Mean • shaft/head` (+ edge copies to 1351) | 1–2125 | "boatness" (U6-29) | CS | `ray()` | 24.9×16.5 / 5.8 | amber | same | 1 | 3D | 1–2125 |
| Step • original `shaft/head` | 1477–2113 (draws 1459–1503) | "That little step … sets it apart." | CS | `ray()` | 26.9×18.8 / 4.6 | cream | same | 1 | 3D | 1459–2113 |
| House mean `shaft/head` | 1639–2269 | "Let's take a copy… still points the same way… the idea of a house." | CS | `ray()` | 25.7×20 / 6.2 | amber | same | 1 | 3D | 1629–2270 |
| House 01–12 `shaft/head` | 1765–2341 | "…resolves into a cluster." / "The direction we followed was its average." | CS | `ray()` | 16.5–17.9×11.6–11.7 / 1.5–2.5 | per home | same | 12 | 3D (smallest heads in the film) | 1765–2346 |
| Traveller ×3 (step copies) | 1639–1777 | "Let's take a copy" | CS | lathe rod segments | – / 5.6 | cream | same | 3 | 3D (follow the step) | 1629–1829 |

Headless, not arrows:
- dashed axes (F600)
- use arcs "Arc g i" at 1035–1311, 2.7 px
- `Voyage pointer` (1.5 px, 1213–1351)
- `To mean`
- trace lines

## Distinct arrow constructions the kit must cover (8)

| # | Construction | Where | Objects | What the standard needs |
|---|---|---|---|---|
| K1 | `plane.arrow`: 16-sided rod + 16-sided cone (opening/plane.py; fast CPU tray renderer, flat-shaded) | Unit 3 (14), Unit 4 (13 vectors + speed axis + 2 suspended cones = 16) | 30 | Head ×2 (radius and length). On the tray (Unit 3) keep it as a 2D map arrow. Risen (Unit 4) is already 3D: check that the shading reads round |
| K2 | Flat triangle head (3- or 4-vertex) + box/cylinder shaft | Unit 2 B016 (2D, keep), Unit 4 B045 ×3, Unit 4 B047 ×1 | 5 | 2D: line arrow, heads ×2 (B016 already large). 3D (Unit 4): swap for a cone |
| K3 | Bezier curve tube (bevel) + bevelled flat prism head | Unit 1 B003 curl | 1 | Cone head at ×2, keeping the round tube. Locked unit |
| K4 | Lathe rod + lathe tip, px-constant (`pix=depth/F`), emission-only `light` renderer | Unit 5 vectors + mean | 14 | World-constant radius (perspective thickness), shading or rim light, heads ×2 |
| K5 | `ray(w,h)` in px (Unit 6 build.py), same lathe and renderer | Unit 6 | 28 (+3 travellers) | Same as K4: make w/h world units |
| K6 | Chorded bend arcs: 33 lathe-rod chords per boat + common run | Unit 5 | 430 | The chord radius must follow K4's new world-constant rule, or the arcs won't match their heads and shafts |
| K7 | Baked photo texture with arrows | Unit 3 B033 photo, Unit 4 B040 inset, Unit 5 photo 1 (B033) and photo 2 (B040, Q5) | 2 distinct images, used in 4 places | Re-shoot the stills from the updated Unit 3 / Unit 4 scenes after K1 + label changes, then reuse them in Units 3, 4 and 5 |
| K8 | Dashed arrow: cylinder segments + head | Unit 4 B047 | 1 | Cone head; segments stay round |

## Re-render cost per unit (estimates only; the render slot is not mine)

| Unit | Status | What forces a re-render | Range | Estimate |
|---|---|---|---|---|
| 1 | LOCKED | B003 cone head | stretch ~355–450 (static camera) | short stretch. Hadi must agree to reopen the lock |
| 2 | LOCKED | none recommended (B016 is already large and 2D) | 1615–1693 if touched | short stretch. Recommend no change |
| 3 | open | 14 `plane.arrow` heads + B033 photo | 451–641 and 1381–4084, so effectively the whole unit | whole unit (~16 min, from earlier label costing) + a new B033 still |
| 4 | open | 13 vectors, speed axis, 2 cones, B045 ×3, B047, B040 inset | 1–1873, camera moving, so the whole unit | whole unit, slow (~45–60 min est.) + a new B040 still |
| 5 | open | px-constant → world radius, shading, 430 bend objects, 2 photos | 193–3085, so the whole unit | whole unit ~674 s at `-t 1` (per brief) + 2 textures. Renderer code change (shading) |
| 6 | open | `ray()` change touches all 28 arrows | 1–2346, so the whole unit | whole unit (~2–3 min from Cut 13 check). Same renderer change as Unit 5 |

**Order dependency.** Do Units 3 and 4 first, then re-shoot the B033 and B040 stills from them, then Unit 5. Units 5 and 6 share the renderer and lathe code, so the K4/K5 change should be made once in the shared `stage.py`/`light` code.

## Open points for Ravi or Hadi

- **Units 3 and 4 shading.** The fast CPU renderer shades faces flat. Whether a 16-sided rod already "reads round" at 4 px is a judgement call. At doubled size it will show facets unless smooth shading is added.
- **Unit 2 B016** is already well above "double" relative to the others. I recommend leaving it, which also keeps the lock.
- **Unit 1** is locked. The only change would be the curl's prism head becoming a cone, and it needs Hadi's yes.
- **Unit 5 px-constant sizing was deliberate** (readability when arrows point into the camera, e.g. F1400 bundle). Removing it makes far heads small. The kit likely needs a floor, for example world-constant with a minimum px, so that "thoughtful, not exaggerated" holds.
