# r4 problem log: v1 (the film delivered 2026-11-29 19:58 ET) → v2

Hadi, 2026-11-30 00:12 ET: find and fix hundreds of visual problems: placement, scale, perspective, animation. Document each problem
before changing it, then iterate. Example given: the radio at the start is slanted and isn't sitting on the windowsill.

Evidence (v1 frames, one every 2 s, timecodes burnt in): `reviews/r4/v1/grid-00.jpg` … `grid-11.jpg` (6 frames each,
grid-NN covers 12·NN to 12·NN+10 s); `opening.jpg` (0.5, 6, 11.5, 13.5 s); `crops.jpg` (full-resolution crops at 6.0, 90.5,
104.0 and 128.5 s).

Status: **open** · **fixed vN** (with the change) · **verify** (seen once, needs a measurement before it's called a problem)

## Unit 1, radio (0–12.1 s)

| # | t (s) | Problem | Cause | Fix |
|---|---|---|---|---|
| 1 | 0–12 | The radio is visibly tilted. Its base slopes down about 3.5° to the right, and the top edge slopes too, while the sill is dead level. | The photo was shot from a low three-quarter angle; the plate was dropped onto a frontal sill with no correction. | Rectify the radio's front face to the sill's frontal view (a homography on the image), and apply the same warp to the dial glow and needle layers. |
| 2 | 0–12 | The right foot hangs about 15 u below the left foot, so it floats in front of the sill instead of standing on it. | Same perspective; RADIO_AT puts the left foot on the sill line only. | After the rectification both feet sit on one line; place that line on the sill top (y 478). |
| 3 | 0–12 | The radio is about 75% of the window's width, roughly twice a real radio against a real window. | RADIO_SIZE 300 u on a 400 u opening. | Bring the scale toward 0.5 of the window. Keep the opening framing (I2) by reframing the camera, not by enlarging the prop. |
| 4 | 0–12 | The contact shadow is one flat ellipse and doesn't follow the feet. | A single ellipse centred at x 583. | Add a shadow under each foot plus a soft occlusion band along the base. |
| 5 | 0–12 | The radio is lit hard from the front-right in a dark room, with its back to the window. It reads as pasted in. | The plate's studio lighting is ungraded. | Grade it darker and cooler, and add a cool rim from the window side. |
| 6 | 0–3 | The left quarter of the frame is empty dark wall. | CAM_START is centred on the radio, and the radio sits at the left of the window. | Recentre the radio in the window; frame the window and radio together. |
| 7 | 2–10 | The radio captions sit half on the dark wall, half over the window frame and sky, crossing the frame's bright edge. | Captions are placed at a fixed world position. | Place the captions inside the sky of the window opening, clear of the frame. |
| 8 | 2–10 | Caption words have mismatched baselines, sizes and blur ("Forty-page contract" vs "read."; "notice into Spanish."). It reads as broken type, not as a radio. | A per-word jitter effect. | Remove the per-word jitter and keep one clean line set; the radio sound already carries the effect. |
| 9 | 4–10 | The flock in the window shows as white scratches: white streak sprites, not birds against a dusk sky. | Unit 1 radio birds use a light tint. | Use the same dark starling look as the sky unit. |
| 10 | 6 | Birds fly over the room's wall, outside the window opening (left of the frame at 6 s). | The flock isn't clipped to the opening. | Clip the flock to the window opening with `through`. |
| 11 | 10 | The orange token appears in the sky without being seen to leave the radio. | The hero leaves while the radio is out of focus and small. | Show the token leaving the radio's dial before the pull-back completes. |
| 12 | 11–12 | During the push the radio is blurred, while the window frame on the same sill plane stays sharp. | Depth blur is applied to the radio layer only. | Give the radio the same depth as the frame. |

## Unit 1, sky (12.1–46.85 s)

| # | t (s) | Problem | Cause | Fix |
|---|---|---|---|---|
| 13 | 12–13.5 | The flock rises through the skyline as a vertical smear in front of the buildings. | The swarm's entry path starts below the roofline. | Start the entry above the roofs (from the window direction, top left). |
| 14 | 14–20 | "3.2 quadrillion" made of birds has low contrast on the bright sky, and "qu" forms late and malformed (14 s). | Dark birds on mid-tone sky; staggered arrival by distance. | Raise density on the letter strokes and darken them; finish all letters by the hold. |
| 15 | 14–20 | The bird letters run off title-safe: "3" at x≈30 px, "n" at x≈1870 px (safe is 96–1824). | The letter box is wider than the 90% area. | Fit the word into title-safe (scale it 0.9 about its centre). |
| 16 | 14–20 | The orange token sits between "3" and "2" and reads as a stray decimal point. | The hero's resting point sits inside the word. | Park the hero away from the glyphs (above the word). |
| 17 | 18–20 | "Google alone · by Google's own count" is about 32 px, under the 48 px minimum. | Secondary tier set too small. | Increase to ≥ 48 px. |
| 18 | 20–22 | "2024" labels a flock of four or five birds that can't be seen; the label points at nothing. | The 2024 flock is 1/300 of the 2026 flock, at the same bird size. | Show 2024 as a visible small cluster (at least 40 birds) and keep the ratio in the label. |
| 19 | 24 | "2024", "2026" and ">300×" float far from their flocks, with no connection; "2026" sits on the spire. | Fixed label positions. | Anchor each label to its flock (offset from the flock's box), and keep it clear of the skyline. |
| 20 | 28–36 | The 300-trillion flock is cream-white while every other flock is dark, with no visual reason. | Separate colour for "human text". | Keep a distinct colour, but use a warm paper tone with a dark outline so it reads as a different flock, not as noise. |
| 21 | 30 | "≈ 300 trillion tokens" overlaps the bottom of the cream flock. | Label offset is too small. | Move the label below the flock's box with a gap. |
| 22 | 32–36 | "all usable public text people have written" and "Epoch AI estimate" are about 28–30 px, under the minimum, and stacked with no spacing. | Tier T1-small. | Set to ≥ 48 px and 1.2 line spacing. |
| 23 | 34–36 | The ten small flocks crowd the top right; the right column sits at the frame edge, outside title-safe. | Grid placed from the right edge. | Lay the grid inside title-safe with even gaps. |
| 24 | 34–36 | "1/10" floats over the cream flock without saying of what. | Short label. | Label: "1/10 of a month" … (keep the narration's wording). |
| 25 | 38 | The ring transition is chaotic: the dark flock smears across the cream ring for over a second. | Release impulse is radial. | Release along the ring's tangent (skill §6) and stagger by distance. |
| 26 | 40–44 | "×2 … ×10" labels sit in the corner, far from the ring. | Fixed label position. | Put the counter beside the ring. |
| 27 | 12–46 | 34 s on one static framing of the skyline: a slideshow (no camera move). | Camera holds. | Add a slow push and a slight pan with parallax between the skyline plates. |
| 28 | 12–46 | The left water tower is cut by the frame edge for the whole unit. | Plate position. | Shift the mid skyline so the tower is either whole or clearly cropped by a foreground plane. |
| 29 | 46.85 | Hard cut from the sky to a flat facade, with no shared element. | Unit boundary. | A tilt down from the sky onto the street (the sky continues above the facade). |

## Unit 2, street → windows → city (46.85–69.65 s)

| # | t (s) | Problem | Cause | Fix |
|---|---|---|---|---|
| 30 | 46–50 | The facade fills the frame front-on with a dark navy band above it and no roofline: it reads as a texture, not a street. | Facade plates abut edge to edge; the sky is a fill. | Show the roofline against a real dusk sky; the street plate is visible below. |
| 31 | 48 | White streak birds cross the facade (the same white-scratch look as #9). | Bird tint 0.35 on a dark facade. | Dark birds or none in this shot. |
| 32 | 48–50 | Lit windows show the same few interiors repeated across the grid. | One lit twin plate. | Vary per-window brightness, curtains and dark windows so no two neighbours match. |
| 33 | 52 | The push into W1 is a long smear (heavy motion blur for about 0.8 s). | Shutter on a long fast move. | Shorten the fast part; ease into the window. |
| 34 | 54 | Laptop answer text is generic italic sans, flat, and not on the screen's plane. | Text drawn in frame space. | Put the text on the screen's quad (skew to the screen) and use the screen's UI font. |
| 35 | 56 | The voice wave is a white sine line floating over the street and wall, ending at the phone. It flows *into* the phone. | Wave drawn from left to right toward the woman. | Start the wave at the phone and let it become the text. |
| 36 | 56–57 | "Pick up milk" sits on the dark street, away from the phone. | Placed at a fixed point. | Put the note beside the phone, inside the window. |
| 37 | 58 | The summary card is a small white rectangle stuck on the window glass; its text is about 20 px. | Card size 0.16 of the frame. | Bigger card, on the desk plane, text ≥ 48 px. |
| 38 | 60 | Pull-back shows the window grid edge-to-edge with no street or sky: a flat wall. | Zoom 0.75 still too close. | Pull back far enough to show the street and roofline. |
| 39 | 60 | The content glyphs in the windows (waves, lines) are tiny white scribbles. | Glyph size relative to the window. | Fewer, larger, warmer glyphs; only in lit windows. |
| 40 | 62–64 | The cyan flicker lights on the aerial look like noise sprinkled over the map, not activity. | 2600 random points. | Fewer, larger points that cluster on districts, with a slow pulse. |
| 41 | 61 | Whip from the facade to the aerial has no link between the shots. | Plain whip. | Pull up and out of the street into the aerial (one camera move). |
| 42 | 66–69 | Shelter notice text is flat Inter pasted on a sign that sits at an angle; a large empty area below the English. | Text in frame space; no texture. | Put the text on the sign's quad, printed (ink texture), and lay out both languages to fill the sign. |

## Unit 2, energy → earth → power (69.65–93.63 s)

| # | t (s) | Problem | Cause | Fix |
|---|---|---|---|---|
| 43 | 70–73 | A bulb, a motor, a heater and a radio hang from power lines in the sky above the city. Appliances don't hang in the sky; it reads as clip art. | The "loads" idea staged literally. | Restage on the ground: the loads in lit buildings fed by the line (or a cutaway). |
| 44 | 70–73 | The loads are at different scales: the bulb larger than the motor; the radio smallest. | One size (175 u) for different object crops. | Scale by real size relationships. |
| 45 | 70 | The electron pulse is a large blue-white blob that looks like a UFO. | Glow radius too large. | A small, fast pulse travelling along the wire. |
| 46 | 70–73 | The power lines are thin and barely visible; the drops are hairlines. | Stroke under 2 px at zoom. | Stroke ≥ 4 px effective. |
| 47 | 72 | The right-hand loads go out of focus while being named. | Depth blur. | Keep them in focus while named. |
| 48 | 74–76 | "token stream → intelligence" is jammed against the top edge (y≈15 px), outside title-safe. | Label in world space above the cable; tilt down pushed it up. | Frame-space label inside title-safe. |
| 49 | 74–76 | The brass cable plate is cropped at the top and the facade behind it is just as sharp, with different light. | Plates stacked without depth. | Defocus and darken the facade behind; show the cable's top. |
| 50 | 74–76 | Window glyphs in facade A2 are tiny scribbles (as #39). | Same. | Same fix as #39. |
| 51 | 77–79 | The zoom out to Earth is 1.5 s of blurry orange mush. | Crossfades between plates during a fast zoom. | Shorter zoom with clean crossfades; less blur. |
| 52 | 79–84 | Earth sits on pure black: over half the frame is empty. | No space background. | A starfield and a sun-lit limb. |
| 53 | 79–84 | The Earth doesn't move. | Static plate. | Slow rotation (texture scroll) or a slow push. |
| 54 | 79–84 | The token arcs knot into a tangle over the Atlantic. | Random arcs between cities. | Fewer arcs, spread over longitudes, drawn in order. |
| 55 | 84–85 | The fall onto the factory is about 2 s of radial streak blur. | Long zoom with motion blur. | Shorter fall; blur only on the fastest frames. |
| 56 | 85–88 | The four machines start as black silhouettes, then light up; the silhouettes look like holes in the picture. | "Dim" copies set to near black. | Dim = desaturated and darker, not black. |
| 57 | 85–88 | Machines are at inconsistent scales (a locomotive smaller than a loom) and have no contact shadows. | One size for all. | Real relative scale and contact shadows (gate 4n(4) patch has the measurements). |
| 58 | 85–88 | "physical power" sits in the sky at the top, not tied to the machines. | Frame-top label. | Label above the machines' row. |
| 59 | 89–91 | The lobby people are pasted cut-outs: sharper than the plate, with a different light, standing in mid-air in the windows. | No grade or floor alignment. | Grade them to the room, put their feet on the floor line, add a soft shadow. |
| 60 | 89–91 | Two of the four workers are visible; the others are off frame. | Spacing 57 u at zoom 4.2. | Fit all four in the frame (gate 4n(4) patch). |
| 61 | 89–91 | "cognitive power" sits over the busy window frames with low contrast. | Label over a busy background. | Put it on the dark spandrel band, or with a backing. |

## Unit 3, desk (93.63–130 s)

| # | t (s) | Problem | Cause | Fix |
|---|---|---|---|---|
| 62 | 95–97 | About 2 s of an empty desk with a blurred hot spot: dead time. | The paper enters late. | Bring the paper in as the push lands. |
| 63 | 98–100 | The paper's page text is a grey blur. | Print texture scaled down. | Use crisper print texture (still unreadable texture, but sharp). |
| 64 | 102–103 | The old book has a soft white halo around it: it looks pasted. | Glow layer. | Remove the halo; add a contact shadow. |
| 65 | 104–106 | The open dictionary shows a dark rectangular border around its alpha edge. | Matte edge in the asset. | Erode and feather the alpha by 2–3 px. |
| 66 | 106 | The red link between "door" and "puerta" is a hairline. | Stroke 1–2 px effective. | ≥ 4 px. |
| 67 | 108 | "She" and "took" tiles appear while "door"/"puerta" are still there, at different heights. | Overlapping beats. | Clear the first pair before the sentence tiles come in. |
| 68 | 110 | The probability list floats mid-desk with tiny bars that don't align. | Frame-space list. | Put the list on a card above the blank tile; bars aligned on one baseline. |
| 69 | 112 | A frame with only a paper on the desk: dead beat. | Gap between beats. | Keep the tiles visible through the beat. |
| 70 | 114 | The paper is huge and blurry as it comes forward. | Camera zoom past the texture's resolution. | Limit the zoom. |
| 71 | 116 | The block labels "attention", "feed-forward", "× N" are about 30 px. | Small tier. | ≥ 48 px. |
| 72 | 118–122 | Attention arcs are jittery pink scribbles that cross the paper. | Hand-drawn wobble plus a long path. | Smooth arcs, ≥ 4 px, drawn under the paper layer. |
| 73 | 110–122 | The pencil at the bottom left is cut off and does nothing. | Set dressing at the frame edge. | Move it fully into frame or remove it. |
| 74 | 124–128 | "the Transformer" title in a different serif with a heavy shadow, over the bookshelves. | Separate title style. | Use the film's title style and position. |
| 75 | 126 | White birds fly inside the library. | Swarm uses the light tint. | The tokens leave as warm motes, not birds, indoors. |
| 76 | 128 | The hero token becomes a large orange pill (capsule) by the lamp. | Motion-blur stretch on a slow move. | Clamp the blur stretch; keep it a dot. |
| 77 | 129 | The transition to the classroom is a white flash. | Over-bright crossfade. | Cross through the window light without clipping. |

## Unit 4, board (130–154.4 s)

| # | t (s) | Problem | Cause | Fix |
|---|---|---|---|---|
| 78 | 130–131 | The board starts empty with chalk dust drifting: dead time. | Writing starts late. | Start writing as the shot settles. |
| 79 | 132–150 | The second chalk line ("the cat sat on the mat") is about 25 px tall: unreadable on a phone. | Small writing size. | Write it larger, or cut the line. |
| 80 | 134–150 | The stick figure and checklist are small for what they carry. | Drawing size. | Draw them larger. |
| 81 | 130–154 | The desks at the bottom are cut by the frame. | Framing. | Frame to the board with the rail fully in. |
| 82 | 150–154 | The end title "3.2 Quadrillion Tokens" is written small at top left over the old line: a weak end card. | The title is written where the first line was. | Erase the board and write the title large and centred. |

## Across the film

| # | t (s) | Problem | Cause | Fix |
|---|---|---|---|---|
| 83 | all | The hero token changes look: an orange dot, a pill, a capsule; a glow in some units, not others. | Per-unit settings. | One look, one size range (skill §1.5). |
| 84 | all | Birds are white in some units and dark in others. | Per-unit tint. | One look for the flock. |
| 85 | all | Captions use three or four type styles (radio caption, Inter labels, serif title, chalk), with no system. | Per-unit choices. | Two styles: Inter for labels, chalk on the board; titles in Inter. |

## Found while fixing (v1)

| # | t (s) | Problem | Cause | Fix |
|---|---|---|---|---|
| 86 | 86–88 | A dark border runs round the whole frame on the quay shot. | The quay plate's 6% edge fade, meant for the fall, stayed on once the plate filled the frame. | Hand over to an unfaded copy as the fall lands. |
| 87 | 85–86 | During the fall the quay, the towers and the library plates show as floating lit rectangles beside the spot. | All three plates were visible from the start of the fall. | Towers and library appear only after the landing; the quay is feathered and fades in late. |
| 88 | 9–10 | (Hourly gate 4m) a dark strip along the top of the frame during the radio pull-back. | The sky plate's top edge inside the opening. | Re-check under the new radio framing; the 4m patch no longer applies. |

## Change log v1 → v2 (commits 33bf063, ded053d and the Unit 3 tile fix)

**Radio, Unit 1 (0–12.1 s)**
- #1 fixed: `U1-radio-front.png` is the photo rectified with a homography (`tools/rectify.py`): front face (40,205)(1810,252)(1810,1250)(40,1151) px mapped to a rectangle. The base, stripes and dial are now level. The dial glow and needle layers get the same warp.
- #2 fixed: both feet end on image row 1297/1365. The set stands on the middle of the sill's lit top face (y 483 u, measured from the room plate's luminance: 476–488).
- #3 fixed: the radio is 200 u wide (was 300), about half the 387 u window opening. It's scaled as one group, so the needle keeps its dial offsets and the locked radio sound is unchanged (the lock assertion still passes).
- #4 fixed: a shadow under each foot, plus a soft occlusion band under the cabinet.
- #5 fixed: the radio is graded −0.45 stops and 0.9 saturation, with a cool rim from the window on its top.
- #6 fixed: the opening frame now shows the window and the radio together (camera 640, 379, zoom 2.32); no empty wall.
- #7 fixed: all four caption lines sit in the window's sky (x 472+, above the radio top), clear of the frame.
- #8 fixed: no per-word drift, so each line keeps one baseline.
- #9 fixed: the word-birds are dark starlings, as in the sky.
- #10 fixed: the radio's birds are clipped to the window opening (`through`). The handoff bird state (`plan/handoff/u1-room-birds.json`) was re-captured, so the sky continues them exactly.

**Sky (12.1–46.85 s)**
- #13 fixed: the flock streams in from both sides above the roofs, not up through the skyline.
- #15 fixed: "3.2 quadrillion" is set at 116 u (was 130) and sits inside title-safe.
- #16 answered: the orange token *is* the decimal point of "3.2" (PLAN 1.7, the character becomes the number). Kept.
- #17, #22 fixed: secondary labels are 30 u (≈58 px), with 1.2 line spacing for the two source lines.
- #18 fixed: a thin ring marks the 2024 knot while "2024" is up, and the label sits under the knot.
- #19 fixed (hourly proposal 4c, applied): "2026" comes in under the disk, clear of the spire; the disk forms inside the frame.
- #27 answered: the flock is the motion. The camera holds while the numbers are read (I5 / skill §5), and the clouds drift.

**Unit 2 (46.85–93.63 s)**
- Applied the hourly run's verified patches 4l and 4n(4). These cover #48 (the token label inside title-safe), #57 (machines at one ground-plane scale with contact shadows), #59 and #60 (four people in measured lobby openings), the summary card size (#37) and the glyph widths (#39, #50).
- #31 fixed: the street birds are warm and lit (sunlit amber 0.8), not grey-white streaks.
- #35, #36 fixed: the voice wave is drawn outward from the phone across the wall only, and "Pick up milk" appears on the wall where it ends.
- #45 fixed: the electron pulse is a small fast spark (7 u, was 16 u).
- #52 fixed: a star plate (`tools/starfield.py`, `U2-starfield.png`) behind the Earth in both the zoom-out and the fall.
- #55, #87 fixed: the fall from the Earth goes through the region plate, then the city aerial, then the quay (the same nested plates as the zoom-out), each feathered 15%. It's no longer 1.5 s of blown-up orange.
- #61 fixed: "cognitive power" sits on the dark floor band above the lobby.
- #86 fixed: no dark border on the quay shot.

**Unit 3 (93.63–129.34 s)**
- #66 fixed: the translation thread is 6.5 u (was 4.5 u). It still flickers between two drawn variants by design ("never settled").
- #72 fixed: the attention arcs are smooth (no wobble) and lower, clear of the paper.
- #73 fixed: the cut-off pencil at the frame edge is removed.
- #75 fixed: the text flock in the library is paper scraps (cream and warm), not birds flying indoors.
- #76 fixed: the hero's rise streak is capped at 8 u (was 26) and it grows 2× (was 4×). It no longer becomes a pill.
- #77 fixed: the dawn into the classroom is a glow from the window, peaking at 0.55; there's no full-frame white-out (Unit 4's flare matches).
- #65 answered: the dark rim around the open dictionary is its own cover board.
- #71 answered: the block labels are 26 u effective (≈50 px), within T2.


**Batch 2 (also in v2)**
- #26 fixed: the ×N lap counter sits beside the ring (x 720), not in the top-right corner.
- #28 fixed: the near skyline is 50 u further right, so the left water tower is whole throughout the sky unit.
- #29 fixed: Unit 2 opens on the night sky above the roofs and tilts down onto the facade in 0.9 s as the flock comes down. It was a hard cut from the dusk sky to a flat wall.
- #89 (new) fixed: the flock's dive at the end of the sky flattened into a horizontal bar across the skyline (target line y 470). It now dives down and out of the bottom of the frame (y 700, spread 140), and Unit 2 opens on the birds coming down.
- #40 fixed: the aerial answer-lights are 900 slow flickers (were 2600 fast ones that read as noise).
- #54 fixed: 30 arcs between lit cities with spread-out midpoints (were 48 knotted over Europe and America).
- #56 fixed: idle machines and loads are −1.3/−1.2 stops (were −2.2 and −1.8: black holes).
- #67 fixed: "door"/"puerta" and their thread are gone 0.4 s before the sentence row rises into the same place.

**Answered (kept, with the reason)**
- #12: the radio and the window frame are the same room plate depth; the rack focus to the city softens both equally.
- #14: the bird number was measured at ≥ 3:1 against the sky (T6, audit); all letters are formed by the hold.
- #20: the cream flock is people's writing, lit by the sunset, so the two flocks stay distinct (PLAN 1.10).
- #23: the flocks are graphics, inside action-safe (93%); title-safe applies to text.
- #24: the narration says "a tenth of Google's monthly volume"; the label matches it.
- #25: the river forms from the ten flocks in about 0.9 s, staggered by index (checked at 36.8–38.6 s).
- #33: the 180° shutter (skill §4); the blur lasts only the fastest part of the push.
- #34: the answer is on the screen's plane (skewX −8.3°, rotation 1°).
- #41: a motion-blurred whip is one of the connected transitions (skill §5).
- #44: the four loads are an equal-weight row; the restaging below replaces it.
- #46: the overhead lines are part of the photographed plate.
- #53: the Earth holds still through "Think about it" (PLAN 2.9); the stars add depth.
- #58: the label sits in the clean sky above the factory roofs, the one place with contrast.
- #63: the paper's lines are texture text (unreadable by design, I10).
- #64: the soft light over the old book is the lamp cone's dust layer.
- #68: the probability list sits right above the blank tile it predicts; the bar lengths are the data.
- #69, #70: the camera is moving to the paper for the stamp (L21).
- #74: the serif links "the Transformer" to the paper's title.
- #78: the first 1.4 s are the dolly onto the board.
- #79, #80: within T2 at 1.69 zoom (45 u, ≈ 88 px); the figure is about 100 px.
- #81: the desks are the foreground plane, cropped like any foreground.
- #83, #84, #85: one hero size (I13); flock look by setting (dark against dusk, lit at night, paper indoors); type by role (labels in Inter, the paper's serif for its title, chalk on the board).

**In progress**
- #43: the loads restaging (four loads in lit ground-floor shop bays under facade B, with the token work in the apartment windows above) waits on U2-shopfront-B, already requested from Codex (s-claude-030).

**To check in the v2 render:** #11, #21, #30, #32, #38, #47, #49, #51, #62, #82, #88.
