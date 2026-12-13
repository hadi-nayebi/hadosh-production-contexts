# Claude cut: r3 director's plan

Written 2026-11-28 with the skills **motion-graphics-explainer**, **explainer-audio-mix** and **video-review-gate**, against `STANDARDS.md` (rule IDs in brackets) and Hadi's r2 review (`reviews/r2-hadi-verbatim.md`, worked into points P1–P22 in `reviews/r2-hadi.md`). The r2 plan is in git history.

**Timing source.** Every time below comes from `plan/beats.json`, measured from the voice WAVs by `tools/beats.py` (speech spans, phrases and syllable-aligned word onsets), and from `plan/timeline.json`, which places each clip using the gaps designed here. Film times are seconds. "L03+2.53" means 2.53 s after the start of L03's clip. Build scripts read both files, so a new take re-times every shot tied to it.

**Frame units.** 1000 × 562.5 u. At 1080p, 1 u = 1.92 px.

| Tier | Rule | Default size |
|---|---|---|
| T1, must-read text | ≥ 33 u | 36 u |
| T2, secondary text | ≥ 25 u and ≥ 0.6 × its T1 | 26–28 u |
| T3, titles | 42–63 u | per row |
| Primary strokes | ≥ 3 u | 4–5 u |

Text stays inside title-safe, x 50–950 and y 28–534 (T5).

---

## 1. Film-wide decisions

### Scenes (I6)

The film runs from dusk to the next morning. The token carries each place into the next one.

| Unit | Place | Why | Handover |
|---|---|---|---|
| 1 Scale | A dark room at dusk. An old radio sits on the windowsill, with a city skyline beyond the glass. | The agent voices are stations on the radio. Their words lift off as birds, leave through the window, and join a real murmuration over the city, which is where starlings gather at dusk. | The flock dives into the city, and every bird lights a window. |
| 2 Work | The same city at night: street level, building faces, overhead power and data lines, an old industrial waterfront and modern towers. | The examples happen in real lit windows. The two "streams" are real lines overhead. The zoom to Earth leaves from here. | The camera finds one tall lit window, a library, and pushes through it. |
| 3 Origin | A library reading room at night: a desk under a green banker's lamp, with shelves receding. | The 2017 paper, dictionaries, and language built from vast collections of text all belong here. | The hero rises to the reading-room window, and dawn light floods in. |
| 4 Board | A classroom in the morning. Window light falls across rows of desks, onto a blackboard with a wooden frame and a chalk rail. | The series' first lesson. | Ends on the chalk title. |

### Motion identity (skill §1.4)

The personality is **Premium**, from the LottieFiles archetypes: calm, controlled and no bounce, because the subject is scale and consequence.

- **Signature easing:** `cubic-bezier(0.4, 0, 0.2, 1)` for moves on screen and for the camera.
- **Entrance:** `(0.05, 0.7, 0.1, 1)`, decelerating.
- **Exit:** `(0.3, 0, 1, 1)`, accelerating.
- **Durations:** quick 0.4 s (12 frames), standard 0.8 s (24 frames), slow 2.0 s (60 frames, camera moves).
- **Entrance pattern:** rise 24 u with a fade over 0.6 s. Text reveals run 18 frames, and exits are 30–50% shorter than entrances.

### Character: the hero token

- **Look:** a warm amber ember, `#FFB547`, with a 4 u core radius and a glow whose amber field (≥ 10% opaque) is 33 u across, at effective size in every unit (I13; video.json `character.hero`: glow radius 25 u at 0.55 alpha, normal blending, for the hero dots and the swarm hero alike, so it looks the same on both sides of every handoff; world-space hero dots hold their screen size under camera pushes, `screenSize`). Scale range 1–1.5×; the one declared exception is the Unit 3 ending, where it rises toward the camera and grows 4× into the dawn (`heroMoment`, PLAN 3.6). It's the only amber point of light in every scene. `tools/audit.mjs` measures it on every drawn frame.
- **Path:**
  - **Unit 1:** it leaves the radio dial at the final channel change, flies with the flock, and lands as the decimal point of "3.2".
  - **Unit 2:** it's the first window to light, then travels the token line overhead.
  - **Unit 3:** it flies into the reading room and leaves the trail to the paper. It's the last light on the desk.
  - **Unit 4:** it becomes the chalk's touch point and ends as the decimal point of the chalk title.
- **Continuity:** its screen position is matched across every unit boundary.

### Depth and motion layers (skill §2, STANDARDS I8)

The film is 2D, so depth comes from the assets and the animation. There is no 3D rendering. Each layer gets a depth value `d` (1.0 is the focus plane), and the compiler derives these from it:

- **Parallax:** camera translation is multiplied by 1/d.
- **Scale under dolly:** zoom is applied as 1 + (z − 1)/d.
- **Haze:** a tint toward the scene's sky or ambient colour, 1 − e^(−β(d − 1)), capped at 35% (I10).
- **Contrast:** lowered by the haze tint itself, by (1 − haze) (I10).
- **Blur:** depth-of-field blur σ = 3.0 u × |1/d − 1/focus|, capped at 3.0 u; `focus` is a camera track, so rack focus is one track (I10).

Objects that rest on a surface get contact shadows. Moving objects get cast shadows from the scene's light. Light falls off from its source (the lamp in Unit 3, the window in Units 1 and 4).

Every flat glow or shadow (an ellipse much wider than it is tall) uses `radial.fit: "ellipse"`, so its gradient reaches zero on the whole rim. Without it the compiler draws a circle of radius max(rx, ry) cut off along the short axis, which shows as a hard-edged slab. A shadow on a shallow surface (a counter top or sill about 5 u deep on screen) stays that shallow and gets its weight from a plateau profile (dark to half its radius, then falling off), with a wider, lighter ambient-occlusion pool behind the tight contact core. On the ground plane the shadow's height-to-width ratio grows with the perspective factor, because nearer ground is seen more steeply (I6, I8; hourly run 2026-12-06 15:32Z, `plan/proposals/r4-shadow-fit.patch`: the Unit 1 radio's occlusion and feet, Unit 2's loads, machines, their glows, the report glow and the wire pulse).

Every shot has a background plate, a midground set and a foreground layer. Camera moves give them parallax, with parallax factors 0.4, 1.0 and 1.6 (depth values d = 2.5, 1.0 and 0.625). The constants (haze, blur, focus) are STANDARDS I10; E1 implements them, and `tests/depth/` shows the Unit 1 room at dusk with sky d 8, clouds d 6, far skyline d 4, mid skyline d 2.5 and the room set d 1, then a rack focus to the skyline. Anything that rests on a surface (the radio on the sill, objects on the desk, chalk on the rail) shares that surface's layer, so it never slides against it. Every shot also has three motion layers. The ambient layer per unit:

| Unit | Ambient motion |
|---|---|
| 1 | Cloud drift, city windows coming on |
| 2 | Car light streaks at street level, flickering window silhouettes |
| 3 | Dust in the lamp cone, a faint lamp flicker |
| 4 | Dust in the sun shafts |

---

## 2. Timeline

All film times come from `plan/timeline.json`, which `tools/timeline.py` generates from the measured takes (`plan/beats.json`) and the designed gaps (`plan/gaps.json`). Build scripts read it, so the table below is a snapshot, regenerated 2026-11-29 13:50Z (hourly run) with the beat headers in §3: the locked radio gaps (S4, S5) and the Unit 4 tail moved everything after A1 by up to 3.2 s. The timeline ends at 154.42 s. The current film runs 2.62 s longer, all in Unit 2, which still mounts the r2 unit (WORKLOG item 14).

| Clip | Speech (film s) | Gap before | Why that gap |
|---|---|---|---|
| A1 | 1.40–3.06 | 1.40 | The set switches on: a click, a valve warm-up, then static until the dial finds station 1 (S4, locked) |
| A2 | 3.91–6.24 | 0.85 | The dial moves: A1 sinks back muffled, a heterodyne whistle glides only while the dial moves, A2 rises out of the static (S4, A8). In r2 this gap was 0.04 s, which is why no change registered (P1). |
| A3 | 7.09–8.15 | 0.85 | Channel change, as A2 |
| A4 | 9.00–10.31 | 0.85 | Channel change, as A2 |
| L01 | 12.01–16.53 | 1.70 | The final change into the narrator: the dial sweeps further, the set cuts out, then 0.80 s of silence (S5, Hadi doubled it from 0.40; locked) |
| L02–L07 | 16.86–45.00 | 0.33–0.85 | Hadi's natural gaps from the master |
| L08 | 47.60–52.04 | 2.60 | Unit 1 → 2: the flock dives into the city |
| L09–L15 | 53.11–81.93 | 0.53–1.07 | Natural gaps |
| L16 | 83.02–83.75 | 1.09 | The kept "Think about it" silence |
| L17 | 84.62–91.88 | 0.87 | 55% of r2's 1.58 s (P6) |
| L18 | 94.38–101.08 | 2.50 | Unit 2 → 3: push through the library window |
| L19–L23 | 101.89–127.49 | 0.62–0.93 | Natural gaps |
| L24 | 130.09–138.61 | 2.60 | Unit 3 → 4: dawn light into the classroom |
| L25 | 139.30–148.82 | 0.69 | Natural gap |
| End | 148.82–154.42 | 5.60 (tail) | Eraser, then the chalk title with the hero as its decimal point, a 1.5 s hold and a 0.3 s fade (4.3) |

---

## 3. Shot plan

Each beat records:

- **Subject** (S)
- **Assets** (A), with IDs from `plan/asset-request.json`
- **Action** (M): entrance and motion
- **Becomes** (→): what it turns into next
- **Camera** (C)
- **Text** (T): the copy, its tier and its size
- **Sound** (♪)
- **Why** (W)

### Unit 1 · Scale (0.0–47.6)

_Times in 1.0–1.6 are clip boundaries from `plan/timeline.json`. Inside those beats, the radio's own times (dial, needle, lamp, push-through) are the r3a draft; the authority is the locked render `plan/locked/u1-radio.json` (S5), which this plan does not change._

**1.0 Radio on, 0.00–1.40**
- **S:** the radio, filling 62% of frame height (I2).
- **A:** U1-room, U1-window-frame (foreground), U1-radio, U1-radio-dial-glow, U1-radio-needle, U1-sky-dusk (soft, through the glass).
- **M:** fade from black over 0–0.4 s (entrance easing). The dial lamp warms from 0.30 to 0.60, with a 2-frame flicker. Dust motes drift in the window light (ambient).
- **C:** still, framed on the radio.
- **♪:** the radio is one continuous source (A8, S4), locked in `plan/locked/u1-radio.json` (Hadi approved r3b, S5): `tools/synth_audio.py`'s tuner model shares the needle's dial track. A switch click and a valve warm-up, then static between stations. Nothing in 1.0–1.6 is a separate clip butted against another.
- **W:** we're scanning the air. These are voices of agents at work.
- **Gate 4bk (Gate run 9, P20; hourly run 2026-12-07 08:33Z):** the room reads as a window frame on a flat dark wall; from about 7 s the left quarter is empty. Plan: two image layers on the left (I1, I8): `U1-room-shelf` (a bookshelf against the left wall, grazed by the window light, d 1.1; its plant's leaves sway, ambient) and `U1-room-armchair-fg` (the back and arm of an armchair and a side-table edge, cropped by the frame's left and bottom edges, d 0.6, so it slides faster than the room in the push). Requested from Codex in s-claude-075 (`plan/asset-request.json`). Until they land, 4bk stays open; no flat fill or vector stand-in (I1, I6). The sound of 1.0–1.6 stays locked. **Delivered and accepted 2026-12-13; built as proposal `r4-4bk-room-depth.patch` (step 81):** each placed by where it should appear at the widest frame (CAM_PULL) and unprojected to its depth. The shelf is d 0.97 (just in front of the wall; d 1.1 would put it behind the wall it occludes, so it would slide the wrong way, I8), body 522 u tall from the window's scale (290 u/m), its foot on the floor out of frame, 10 u left of the window frame, graded −0.35 EV, shadow falling left (away from the window). The armchair is d 0.6, −0.6 EV: off frame on the radio (A1–A4), in from the left in the pull-back (−60..307 × 290..620 u at the widest), out in the push before the handoff. Open: the plant's sway (needs the vine cut out of the shelf).

**1.1 A1 "Forty-page contract read.", 1.40–3.06**
- **M:**
  - The needle glides to station 1 over 0.30–0.58, ending in a lock click.
  - Each word appears at its measured onset, rising from the speaker grille: rise 24 u and fade over 0.4 s, then a slow drift toward the window at 18 u/s with turbulence.
- **T:** the spoken words, T1 36 u, InterDisplay SemiBold, warm white `#F4EFE6` with an amber edge glow. They sit at most 24 characters per line, above and beside the radio, and never cross the grille (I3). Contrast is measured against the wall (T6).
- **♪:** A1 rises out of the static as the dial reaches station 1, band-passed 300–3400 Hz, at the start of the radio's one steady fade, linear in dB from A1's first word to A4's last (−8 → −30 dB in the mix; measured A1 −11 → −14 dB re the narrator) (A8, S1, S2, S6: Hadi asked for the radio "at least 50–60% down", then "barely audible with the last sentence of the robotic voice"). The A1 take says "red" (P7), approved by Hadi.

**1.2 Channel change, 3.06–3.91**
- **M:**
  - The needle slides to station 2.
  - A1's floating words break apart: each glyph becomes 3–6 birds (text-pixel source, then bird agents) that flap toward the window. The words become the flock, the start of P16.
- **♪:** A1 sinks back, muffled, as the dial leaves; a heterodyne whistle glides only while the dial moves, over static (A8, S4). No delivered "sweep" files: they measured as pure tones and were heard as a horn (A7, S3).

**1.3 A2 "Translating the shelter notice into Spanish.", 3.91–6.24**
- **M / T:** as in 1.1, in two lines at 36 u. This line returns in 2.6.

**1.4 A3 "Both bids compared.", 7.09–8.15 (change at 6.24–7.09)**
- **C:** the pull-back begins. Zoom goes 1.00 → 0.80 over 5.2–8.6 (signature easing). The window and the city come into view. The radio, in the foreground, moves out fastest.
- **♪:** the voices recede with the pull-back (P2, S2, inverse-square law): the fade continues (S6): A2 −17 → −29, A3 −25 → −31 dB re the narrator, high frequencies rolling off.

**1.5 A4 "I read what comes before.", 9.00–10.31 (change at 8.15–9.00)**
- **M:** about 600 birds made from the four lines swirl in the room toward the window.
- **♪:** A4 at −30 → −40 dB re the narrator, barely audible, further low-passed, for the greater distance (P2, S2, S6).

**1.6 Final change, 10.31–12.01**
- **M:**
  - The needle sweeps the full dial over 8.65–9.30, and the dial lamp dims over 9.2–9.6.
  - The hero ember leaves the dial and joins the birds.
- **C:** a push-through. The camera dollies to the window (zoom 0.80 → 1.6 over 8.7–9.9). The window frame passes out of shot at the edges (foreground depth 1.6). Outside is the dusk sky, where about 3,000 birds are already flocking (topological model, 7 neighbours, denser at the edge). The room's birds pour into them.
- **♪:** the most obvious change in the film (P1): the dial sweeps further, the set cuts out, then 0.80 s of complete silence before the narrator, clean and full-band. Hadi doubled this pause from 0.40 s (S5); it is locked.

**1.7 L01 "Did you know 3.2 quadrillion tokens are processed every month?", 12.01–16.53**
- **A:** U1-sky-dusk, U1-skyline-far, U1-skyline-mid, U1-clouds, U1-starling-sheet.
- **M:**
  - At "three point two", the murmuration sweeps into the shape "3.2 quadrillion": 130 u glyph height, about 820 u wide, filling the frame (I2), dark birds against the bright dusk band.
  - Arrival is staggered by distance with damped springs. After arrival the birds keep a 1.5 u living jitter.
  - The hero lands as the decimal point.
  - **Before the shape (gate 4y, hourly run 2026-12-06 12:33Z, `plan/proposals/r4-4y-sky-fill.patch`):** the sky is never empty between the window and the number. While the radio's word-birds lift away over the top, the murmuration pours in just outside the top and both side edges within the first 0.6 s, inside the flight envelope (max 190 u/s; skill §6). Measured on the candidate at 12.7–13.3 s: 1,153–2,593 birds in frame across 16–21 of 32 cells, up from 207–1,010 birds in 5–13 cells. Entering from x −60/1060 over 0.9 s, the flock couldn't reach the frame at its flight speed before the word-birds had gone (I2).
- **T:** at "tokens", the line "tokens processed every month" writes in below, T1 36 u with a soft shadow for contrast against the sky (T6), at y 400–440.
- **C:** a wide over the skyline, with a slow pan of 20 u on parallax layers.
  - **r4 #27 / gate 4c (hourly run 2026-12-06 13:33Z, `plan/proposals/r4-27-sky-track.patch`):** the pan as built had become a 12 u ease that ended at L01 and a locked frame for 34 s. The camera now tracks the flock 100 u right from sky t 0.9 s to the cut in one signature ease (skill §4–5: one single-axis move, focus on the flock). The birds and labels hold their screen places, so the camera stays still for reading (§5, I5) while the plates parallax by 100/d (I8): near roofs 40 u, far towers 25 u, clouds 17 u plus their drift, sky 12.5 u.
  - **r4 #27, the push half (hourly run 2026-12-06 14:33Z, `plan/proposals/r4-27b-sky-push.patch`):** Hadi asked for "a slow push **and** a slight pan"; the 13:33Z proposal built only the pan. In the same signature ease, the camera also dollies forward with the flock by 0.2 of the flock's distance: each plate grows d / (d − 0.2) (I8, scale under dolly; near layers most): skyline-mid 1.087, skyline-far 1.053, clouds 1.034, sky 1.026. It expands about the focus of expansion on the roofline (frame centre x, y 470 u), because the camera flies level: the roofs keep their place along the bottom fifth while the sky opens out above them. The flock, the number and the frame-space labels travel with the camera, so nothing that is read moves or changes size (§5, I5); a camera zoom would have grown the world-space number against its frame-space labels.
- **♪:** a clean, full-band narrator, the first time the voice isn't filtered. Music enters at −22 dB relative to the voice (A4).
- **W:** the spoken tokens literally become the number (P16).

**1.8 L02 "And that is Google alone, by Google's own count.", 16.86–20.09**
- **M:**
  - The number holds; the camera stays still while the text is read.
  - Ambient: clouds drift, birds jitter, city windows come on.
- **T:** at "Google", "Google alone · by Google's own count" in T2 27 u warm white (textWarm), under the T1 line. Amber measured 1.4:1 on the dusk band and could not reach 4.5:1 even with a halo, so the source line is warm white (T6, measured by R5). Every sky label carries a dark halo (`halo`, R5) and sits above the sky layers and birds (z 7).

**1.9 L03 "…grew by more than 300 times in two years.", 20.53–24.63**
- **M:**
  - At L03's start, the number releases back into flock along its tangent, and the text exits over 0.3 s.
  - The flock compresses into a small knot of 11 birds in the left sky.
  - At "three hundred" (L03+2.53), the knot streams along a rising arc and expands into the full murmuration at the right (area ×300).
- **T:**
  - "2024" at T1 42 u under the knot (P9, about 3× the r2 size).
  - "2026" at T1 42 u under the full flock.
  - ">300×" at T3 60 u amber, at "times" (L03+3.07). The narration says "more than 300 times", so the label carries the "more than" (Codex peer review s-codex-024, 026, 027).
  - All inside title-safe, with no birds over the labels (I3).
- **C:** still (I5).

**1.10 L04 "To grasp the scale: … about 300 trillion tokens.", 25.33–32.17**
- **M:** at "usable" (L04+1.85), warm sparks rise from the city's lit windows (people's writing) and gather into a compact warm-lit flock, one tenth of the Google flock's area.
- **T:** at "three hundred trillion" (L04+5.73), "≈ 300 trillion tokens" in T1 38 u, and "all usable public text people have written · Epoch AI estimate" in T2 25 u.

- **Gate 4bg (proposal `r4-4bg-murmuring-hold`, P16):** from L04's start to "tenth" the Google flock is a murmuration, not a held disc: birds fly free (topological 7 neighbours, 55–190 u/s, turn-rate limit) round one slowly wandering attractor inside the disk's footprint (soft wall, right edge 870 u inside action-safe), so its outline folds and rolls with dense bands; the hero holds its place in it.

**1.11 L05 "That's about a tenth of Google's monthly volume.", 32.54–35.42**
- **M:** at "tenth" (L05+0.96), the Google murmuration divides into 10 sub-flocks the size of the human flock, arranged on an arc. The human flock settles beside them.
- **T:** "1/10" at T3 48 u.

**1.12 L06 "Let me say that again.", 35.76–37.17 (designed stillness, 35.6–38.0)**
- **M:** the birds slow to 5% speed mid-air, and everything holds.
- **♪:** the music drops to silence.

**1.13 L07 "Every month, Google alone processes more than ten times that whole estimate. The same words, passing through again and again.", 38.02–45.00**
- **M:**
  - Time resumes at "Every".
  - The murmuration becomes a great river looping over the city, an ellipse seen in perspective. The human flock enters the loop.
  - The hero waits at the front of the loop as the gate.
  - Each pass of the human flock past the gate ticks a counter. There are 10 laps between "ten" (L07+2.89) and "again." (L07+6.95), accelerating.
- **T:** the counter "×1 … ×10" at T3 52 u, upper right, inside title-safe.
- **C:** still and wide. No push in before "ten" (P13, I5).

**1.14 Transition, 45.00–47.60**
- **M:**
  - The river breaks, and the flock dives toward the city in one sweep.
  - Dusk turns to night inside the move. The light changes colour as well as level: the sky's dusk-fall twins stop down 1.8 stops and take the night's white balance (R 0.45, G 0.2, B 1 in linear light), so the slate-teal dusk reaches the street's navy over the dive and the sky across the 46.85 s cut steps by ΔE*ab 1.1 (I14, gate 4q; proposal `r4-4q-sky-night-balance.patch`). The horizon glow stays warm.
  - Each bird lands in a window of a building face, which lights up. Birds become lit windows: a match transition.
- **C:** a crane down (tilt, 1.0 s, signature easing).
- **♪:** a recorded wind gust or whoosh in the gap. The music transitions.

### Unit 2 · Work (47.6–94.38)

**Example frames (P12).** Hadi named the borders of the r2 Unit 2 example cards as too thin. In r3 the examples (2.2–2.6) have no drawn card borders: each example is framed by a real window (its photographed frame is the border), and the screens, the phone and the notice board are image assets with their own physical edges. The one drawn element, the "Summary · 3 key points" card in 2.3, is a paper cut-out (paper edge, no outline); if any outline is ever drawn on an example, it is a primary stroke of at least 4 u (L2, emphasis weight) and is checked by `tools/audit.mjs`.

**2.1 L08 "And here is what it does: every token of it goes to work.", 47.60–52.04**
- **A:** U2-street-night, U2-facade-A (window cutouts), U2-skyline-night.
- **S:** the facade, filling 80% of the frame.
- **M:**
  - Windows light in a cascade from top-left across about 120 windows, over 2.0 s as a wave.
  - No window shows the same room as any of the eight around it (r4 #32): the lit twin holds 12 rooms for 82 windows, so `tools/window_variety.py` assigns each window a room (lights `sources`, some mirrored), keeping the search window's own; proposal `r4-32-window-variety.patch`.
  - At "work" every window is lit.
  - Silhouettes move inside (ambient), and car light streaks pass at street level.
- **T:** none; the picture carries the line.

**2.2 L09 "A search comes back as a written answer.", 53.11–56.08**
- **A:** U2-window-search (a person at a laptop, over the shoulder).
- **C:** a push-through into the window over 52.1–53.1. The window frame passes out of shot.
- **M / T:**
  - The laptop screen layer types "how do I fix a leaking tap?" at T1 34 u effective.
  - At "written" (L09+2.09), the answer streams in: "Turn off the water, then replace the washer." at T1 34 u, then two texture lines (T4).
  - Token motes flow from outside into the screen (secondary).

**2.3 L10 "A voice becomes text; a long document, a summary.", 56.61–59.77**
- **C:** pull back and pan right (single axis, 0.5 s) to the next window.
  - The whip travels along the street: left of the voice window the street runs on as the hero's lit facade (U2-facade-A-lit, d 1), so the blurred frames pass lit windows, never black (gate 4af, skill §5; proposal `r4-4af-whip-lead`).
- **M:**
  - **U2-window-voice:** a person speaks to their phone. At "text" (L10+0.96), the visible voice wave becomes "Pick up milk on the way home" in T1 34 u on the phone.
  - **At "long" (L10+1.86):** pan to U2-window-document. A person holds a thick printed report, which collapses into one card, "Summary · 3 key points", at T1 34 u.

**2.4 L11 "Millions of hours of speech become text.", 60.42–62.48**
- **C:** pull back; zoom 1 → 0.55 across the block.
- **M:** in hundreds of windows, small speech waves turn into lines of text (secondary).
  - **Gate 4bh (proposal `r4-4bh-window-words`):** the change starts in the window at the frame's centre while the camera is still close (zoom 1.5) and spreads outward to the frame's corners as it pulls back (`content.from`, `reach` 760 u), so the first ones are seen large and the rest multiply them. Each window has its own wave (2–4.5 cycles, its own height) and settles into 2 or 3 ragged lines broken into words, not three bars. Marks are 3.6 u wide in the world (L2 5.4 u at the start, L3 2.7 u at the widest zoom 0.75) on a dark under-stroke (contrast on lamp-lit rooms). The flat navy sky above the roofs is the `U2-sky-night` plate's upper band under d 6 haze; it is answered with 4p (the skyline plate's redo), not by moving the plate (tried: no texture comes into frame).

**2.5 L12 "Billions of searches are answered in written words.", 63.02–65.41**
- **C:** continue up to roof level.
- **M:** windows across the whole skyline flicker with cyan answer-light.
- **Gate 4bi (proposal `r4-4bi-whip-cut`):** the whip up is a cut on the blur: the camera tilts up past the roofs into the sky (accelerating, the roofs still in the frame's lower part), cuts between two output frames at 62.75 s, and lands inside the map already moving at about the same screen speed, settling by 62.95 s. The map isn't drawn before the cut, so it never slides over the skyline as a curtain.

**2.6 L13 "Words written in one language are read in another.", 66.21–68.90**
- **A:** U2-window-shelter (a shelter entrance with a notice board).
- **C:** push in.
- **T:**
  - The notice reads "Shelter entrance: use the side door." at T1 34 u.
  - At "another" (L13+2.57), "Entrada del refugio: use la puerta lateral." writes in beneath at T1 34 u. This pays off the A2 agent line.
- **Gate 4bl (proposal `r4-4bl-printed-notice`):** the words are printed on the notice, so they are on it whenever it is in frame: through the whip in (the poster no longer lands blank) and through the whip out (no fade while the poster stays). The smeared spans are separate `texture` nodes (T4: unreadable while smeared); the T1 lines hold from 0.06 s after the landing to 0.06 s before the whip out. The Spanish still writes in on "another".
- **♪:** the L13 take is re-requested with "read" respelled "red" (P7).

**2.7 L14 "If the electron stream was a general form of energy, the token stream is a general form of intelligence.", 69.74–77.00**
- **A:** U2-power-lines (foreground, alpha), U2-data-cable, and four real loads in windows: U2-load-bulb, U2-load-motor, U2-load-heater, U2-load-radio.
- **C:** pull out of the window and tilt up to the overhead lines. Both lines are held in frame. Only a 1.00 → 1.06 push, so the labels are never cropped (P14).
- **M:**
  - At "electron" (L14+0.42), blue-white current pulses run along the power line (4 u stroke and glow) and light the four loads in a row of windows. Each load is at least 112 u tall on screen (I9), so the four sit in two large windows per side, not a row of small icons.
  - At "token" (L14+4.20), the lower data cable lights amber, and token motes flow into windows showing the earlier examples.
- **T:**
  - "electron stream → energy" at T1 36 u, centred at x 500, y 90.
  - "token stream → intelligence" at T1 36 u, centred at x 500, y 470.
- **Revision for gate 4n (2) (hourly run 2026-11-30 04:34Z; a plan change, for the Unit 2 owner and Codex).** The r3 build has the loads hanging from rods in open sky, tilts away from the power line at "token", and never shows the two labels in one frame. That loses the comparison the line makes (P14, s-codex-042, gate 4n). Building it "in windows" isn't possible with the delivered plates, measured as follows:
  - Apartment windows on U2-facade-A and -B are 0.073 of the plate's width and 0.093 of its height (panes measured from the lit twins). For the 128 u window that a load needs (load subject ≥ 112 u, I9, plus its sill), the facade has to be about 2,450 u wide. The frame then holds only 3.7 columns and 3.3 rows, and both lines, both labels and two window rows don't fit in 562.5 u.
  - The loads are things that stand (a motor, a heater, a radio). Hung from a wire, they read as props.
  - **New staging (one frame, held, 1.00 → 1.06 push):** street level, straight on to facade B's lower floors, with facade B at 2,550 u wide so four of its window columns fill the frame (column pitch 0.098 of the plate = 250 u). Frame layout, top to bottom (y in u):
    - 32–72: "token stream → intelligence", over the sills of the row above. There is no plain wall band tall enough for a 36 u line: the band between rows is about 29 u. T6 is measured by R5.
    - about 85: the data cable along the band.
    - 100–233: one row of four apartment windows (186 × 133 u).
    - about 255–280: the power line in front.
    - 262–540: the U2-shopfront-B strip (1000 × 278 u; its piers continue facade B's). It holds the fascia at 290–334 (44 u: a 36 u line's ink, cap to descender about 0.93 em = 33.5 u, fits inside it with I11's 5% inset), the four bays at 334–518 (184 u) and the plinth.
    - to 562.5: pavement.
    - Each bay holds one load on its counter. The bulb hangs from the bay's ceiling, then come the motor, the heater and the radio. Each load's subject is ≥ 112 u on its longer side (I9; the longer side is the one judged, as with Apple's 44 × 44 pt target).
    - The four apartment windows show the language work (`wave-to-lines`, the 2.1 building's examples), so there are four loads below and four thinking windows above.
    - The power line crosses in front at d 0.6, between the window row and the fascia. A service drop runs down to the bays. At "electron" the pulse runs the line and the bays light left to right from their lit twin (E5 `litAsset`), each load switching on as the pulse passes its drop.
    - The data cable (U2-data-cable, d 0.9) runs along the band above the window row. At "token" it lights amber, motes flow along it and up into the apartment windows, and the windows light in a wave.
    - Both labels stay on screen together from "token" to the end. "electron stream → energy" sits on the shops' fascia (inside the surface, I11). "token stream → intelligence" sits at the top, above the window row. Both are T1 36 u, inside title-safe (T5), with T6 measured by R5.
    - No tilt and no cut inside the beat (skill §5: hold while text is read).
  - **Layout check:** a still mock at 1920 × 1080 from the real U2-facade-B-lit at 2,550 u, with the shop strip drawn as blocks (`reviews/r3-gate-evidence/6-u2_2.7_layout_mock.jpg`). Four columns fill the frame, the window row sits at 100–233, both labels read, and each bay holds a 120 u load box. The builder must align the strip's piers to facade B's measured columns: the window centres sit at about x 55, 260, 490 and 740 u at this offset, so the strip is placed by those columns, not by the frame.
  - **Needs from Codex:** U2-shopfront-B and U2-shopfront-B-lit (asset-request.json, HQ s-claude-030). **Delivered take 01 and accepted (hourly run 2026-11-30 08:32Z, ASSETS-r3-audit).**
  - **Measured placement from the real plates (supersedes the 262–540 strip box above; `plan/build/u2_shopfront_fit.py`, stills `reviews/r3-gate-evidence/7-u2_2.7_shopfront_fit.jpg` and `-lit.jpg`):** the facade's columns aren't evenly spaced (pitch 214–248 u at 2,550 u) and the strip's bays are an exact 1440 px pitch, so the strip is fitted, not boxed.
    - Facade B: x −731.2, y −781.4, 2,550 × 1,434.4 u. Window row (lit panes) 100–209.3 u; four columns centred at x 155, 369, 614, 862.
    - Strip: x 25.2, y 241.7, 947.8 × 263.3 u (0.948 of the plan's 1000 u, least-squares fit of bays to columns; residual −12.2 to +9.3 u). Repeat it one period left and right (−947.8 and +947.8) to cover the frame edges: its end piers are half piers, so the repeat reads as one more pier.
    - Its opaque top (the fascia) is at 268 u, under the cornice below the window row. The plan's 262 u box put it 20 u lower and left a 30 u sliver of the next row's windows above the fascia (first composite).
    - Fascia 268–310.2 u (42.2 u). The "electron stream → energy" label at T1 36 u has 33.5 u of ink; with I11's 5% inset that needs 37.2 u, so it fits. Bays 310.2–483.9 u (173.7 u), so a load ≥ 112 u fits on each counter (I9). Bay centres x 146, 381, 618, 856.
    - Pavement from the strip's plinth bottom, 505 u, to the frame bottom: U2-street-ground cropped to its rows below 73.5% (kerb and wet stone), at build_u2.py's facade-to-street ratio, drawn over the facade and under the strip. Drawn whole, its parked car and lamp post stood over the facade at this framing (second composite).
    - The power line runs in the band between the window row and the fascia, at about 220–260 u (moved up from 255–280, which now crosses the fascia).
    - Lighting: mount U2-shopfront-B-lit with the same transform and reveal it per bay (four rect masks on the bays, E5 `lights` with `litAsset`), each on its own pulse. The twins share their alpha pixel for pixel, and every lit difference is inside a bay or its pavement spill.
  - **Built as a proposal for the Unit 2 owner (hourly run 2026-11-30 11:34Z):** `plan/proposals/r4-43-u2-2.7.patch` (r4 #43, gate 4n (2)). Measured on the build: counter top at plate row 1195; the power line is one photographed wire cropped from U2-power-lines and traced along its measured centre line (4 u core, 2 u warm underside, d 0.9), four 4 u service drops; the data cable is three 400 u copies along the lintel; the push is anchored at world y 50 so the top label stays in title-safe (T5). Both labels share the frame from "token" to the end. Audit with contrast 69.65–77.49 s @ 0.1 s PASS; stills `reviews/r3-gate-evidence/8-u2_2.7_restaged_*.jpg`. Still open: both joins are hard cuts (4n (3)).
  - **Load sizes (I9, gate 4u, 2026-12-06):** each load's image is sized from its measured subject (alpha box) so the subject is 120 u on its longer side at zoom 1.00 while "electron stream → energy" is spoken; the old whole-image sizes left the radio at 75 u. Proposal `plan/proposals/r4-4u-load-sizes.patch`.
  - **Joins (gate 4n (3)), as proposals:** in: `r4-43b-u2-shelter-whip.patch`, a whip left along the shelter wall lands on facade B at 69.65 s. Out: `r4-43c-u2-whip-up.patch`, the labels leave as L14 ends (fade 77.00–77.30 s, T8), then a whip up the facade (one frame height, 77.30–77.49 s), which the earth unit lands on the city aerial from below over 0.2 s before the zoom out (2.8). Skill §5.

**2.8 L15 "So humanity, with its machines, is now processing language at this scale.", 77.75–81.93**
- **A:** U2-city-aerial-night, U2-region-night, U2-earth-night (city lights). Gate 4r: two registered detail plates between them, `U2-region-metro-detail` (30 u) and `U2-earth-westmed-detail` (300 u), requested 2026-12-06 (s-claude-042/043), so no plate is shown far above its resolution as it hands over (I1; draft `r4-4r-detail-plates.draft.patch`, hand-over table in `reviews/r4-verify.md`). The ease for this one move is chosen with the real plates: the signature ease puts the hand-overs at its peak speed (4.5 nat/s), a sine in-out keeps the worst under 3×; a change is a stated exception to the motion identity (skill §1). **Delivered and accepted 2026-12-13** (registration shift 0 px); mounted as proposal `r4-4r-detail-plates.patch` (step 80): the move's ease is `scaleZoom` (sine in-out 0.37, 0, 0.63, 1; video.json `easings`), the one stated exception to the signature ease in Unit 2, because a three-decade scale change at the signature's peak speed shows every hand-over magnified (I1); hand-overs 1.13×, 1.09×, 2.45×, 2.18×. Open: gate 4bz (the city plate isn't a detail of the metro core; its 10-frame fade shows two cities).
- **C:** a log-space zoom out from the street to Earth over 3.2 s. At "scale" (L15+4.17), Earth fills 70% of frame height.
- **Registration across scales (r4-43d, s-codex-055/056; proposal `r4-43d-u2-landing.patch`):** one light carries the eye through the change of scale. The region plate's metro core (measured at 0.666, 0.388 of U2-region-night) sits on the Earth light at 0.6080, 0.2630, the coastal metro whose coast matches the region's (sea to the south-east, coast running south-west and, past a cape, north-east); the city plate sits on that core. The landing frame (1.8 u high, zoom 312.5 in frame units; 0.3 frame heights below for the whip, skill §5) stays inside the city's opaque core (edge feather 18%). Each plate's fade is derived from the camera path: it starts when the frame leaves the plate's opaque core and is complete one frame before the frame reaches the plate's edge, over at least 10 frames (skill §4). Measured at every frame 77.49–80.2 s: no plate is drawn with its boundary in frame (opacity 0 there); the soft edge is ≥ 254 px wide on screen (city) and ≥ 579 px (region), against 56 and 64 px before.
- **M:** token traffic between lit cities (gate 4ag, proposal r4-4ag-pulses): 20 routes that never cross, each a faint 2.05 u filament (L3), with tapered pulses of amber light (4.5 → 2.07 u, warm-white core) travelling them at constant speed while L15 speaks, flaring on the city they reach. At the hit (82.50 s) every pulse freezes where it is (2.9).

**2.9 L16 "Think about it.", 83.02–83.75 (designed stillness, 82.8–84.5)**
- **M:** the arcs freeze.
- **♪:** a hard cut to silence at 82.8, keeping r2's effect, which Hadi kept. The gap after it is shortened to 0.87 s (P6).
  - r2's effect was the cut **and** a low hit (a 55 → 40 Hz kick, 0.6 s). r3's score keeps the cut (silent 82.45–84.1 s); the hit is rendered from r2's measured parameters (`tools/synth_think_hit.py`, correlation 1.0000) and lands at 82.50 s in the gap, −14 dB on the fx bus (S7: −18.1 dB re narration; A5). Proposal `plan/proposals/r4-4t-think-hit.patch` (gate 4t, 2026-12-06).

**2.10 L17 "If industrialization multiplied humanity's physical power, this could be the start of an era that multiplies humanity's cognitive power.", 84.62–91.88**
- **C:** a fast descent (reverse zoom, 84.5–85.7) to the city's old industrial waterfront (U2-industrial). At "era" (L17+4.57), a pan across the river (single axis, 1.0 s) to U2-towers.
- **M, physical side:** at "physical" (L17+2.18), four distinct machines come to life in sequence, each at least 150 u tall as it's lit (I9):
  - a steam engine (piston moves)
  - a power loom (shuttle runs)
  - a locomotive (wheels turn, smoke)
  - a printing press (rollers turn)
- **M, cognitive side:** windows on the towers show distinct thinking work, fed by token motes. Each window is framed at least 150 u tall (I9):
  - a doctor reading a scan
  - a scientist at a whiteboard
  - a translator between two texts
  - an engineer at a drawing
- **T:** "physical power" and later "cognitive power", each T1 36 u, centred top.
- **W:** distinct, real images replace the repeated icons (P17, I4).

**2.11 Transition, 91.88–94.38**
- **C:** the camera finds one tall, warmly lit window in an old stone building (U2-library-window) and pushes through it.

### Unit 3 · Origin (94.38–130.09)

**3.1 L18 "What set this in motion? The trail leads back to a paper from 2017: Attention Is All You Need.", 94.38–101.08**
- **A:** U3-reading-room, U3-desk, U3-lamp (with a light-cone layer), U3-paper-folded, U3-paper-half, U3-paper-open-clean (U3-paper-open without its grey title-block bars, so the title layer sits on blank paper; gate 4f).
- **M:**
  - The reading room establishes: shelves recede, and the desk sits under the lamp.
  - At "trail" (L18+2.50), the hero flies in from the window, leaving a glowing trail that fades within 0.6 s (no inert dots, P18).
  - At "paper" (L18+3.69), the folded paper opens through its three image states.
- **C:** a dolly in with the hero, zoom 1.0 → 2.2 over 2.0 s, ending on the desk.
- **T:** at "Attention" (L18+5.12), "Attention Is All You Need" at T3 46 u (Crimson Text Bold) and "Vaswani et al. · 2017" at T2 26 u, as layers on the paper. The paper fills 55% of frame width (I2).

**3.2 L19 "…understand and translate language had long been a holy grail.", 101.89–108.26**
- **A:** U3-dictionary-closed, U3-dictionary-open.
- **M:**
  - The paper slides to the upper left of the desk.
  - At "understand" (L19+2.59), the dictionary opens.
  - At "translate" (L19+3.41), two tiles lift from its page, "door" and "puerta", joined by a wavering red thread (4 u) that won't settle.
  - At "holy grail" (L19+5.89), lamp light glints on the open book.
  - **Gate 4bq (proposal `r4-4bq-dictionary-push`):** no dead hold before "understand": the dictionary lands 18 u short and creeps the rest until its cover opens, while the camera pushes slowly towards it (zoom 1.0 → 1.035, inOutQuart) and is still again before "translate", so the tiles' words are read on a still frame.
- **T:** the tiles at T1 36 u.

**3.3 L20 "Predicting the next word offered a way into the patterns of language.", 109.19–112.48**
- **A:** U3-tile (blank wooden tiles) and U3-tile-glow.
- **M:**
  - Tiles slide in to form "She took the bread out of the" plus a glowing blank tile, about 820 u wide, at y ≈ 400.
  - At "next" (L20+0.89), candidates rise above the blank: oven 62%, bag 17%, fridge 12%, box 9%, each with a bar. The labels sit above the lamp cone (z 21; under it, its screen blend washed them to 1.8:1) with a tight dark halo (`halo` with `spread` 0.08 em, R5): every label ≥ 4.5:1 (T6).
- **T:** tile words at T1 33 u; candidates at T1 33 u; percentages at T2 26 u. Nothing overlaps (I3).

**3.4 L21 "So, a team at Google built a new architecture around attention.", 113.10–116.99**
- **A:** U3-stamp, U3-blocks.
- **M:**
  - The camera pans back to the paper and frames it alone for the stamp (camera P: centred on the small paper at zoom 2.2, the paper 75% of frame width, I2); at "architecture" it eases out to D, where the blocks land (a move to the thing being named, skill §5). Gate 4f: at D the right half of the frame had been empty desk for the ~1.9 s before the blocks.
  - The stamp comes down in the phrase gap before "Google" (L21+1.3), leaving "GOOGLE · 2017" in deep red stamp ink (`stampInk` #7A141C; the mark image graded −0.6 stops to match), T2 28 u. inkRed under the lamp measured 3.5:1 on the paper (T6). The impression lies wholly on the small paper, tilted with it (−8°), at least 14 u inside its edge (I11; it ran onto the desk before, s-codex-027).
  - At "architecture" (L21+2.17), wooden blocks stack beside the paper: "attention", "feed-forward" and "× N", all T1 34 u (gate 4ad, P9: at T2 26 u the unspoken two squinted at 390 px; proposal `r4-4ad-u3-blocks` moves the stack 10 u left so "feed-forward" stays inside title-safe, T5). Labels above the lamp cone with the same halo (T6).
  - At "attention" (L21+3.62), the top block glows.
  - **Gate 4bp (proposal `r4-4bp-block-contact`):** the three blocks rest in true contact, each bottom-face centre on the top-face centre of the block below (faces measured from the PNGs: the photographs look down steeply, so the stack is compact), labels at each block's front-face middle (pitch ≥ 24 u, T1), contact shadows inside the face they fall on (I8), each block set down with the signature ease and opaque before it reaches its support.
  - **Contact (hourly run 2026-12-06 14:33Z, `plan/proposals/r4-u3-contact-shadows.patch`; I6, I8):** each block rests on a soft contact shadow: the bottom one on the desk, the others on the block below. The footprint comes from the block PNGs' alpha (base diamond centred at 0.67–0.69 of the box); the lamp is up and to the right, so each shadow leans down-left, and it starts wide and faint and tightens as its block lands. The glows and shadows in Unit 3 (lamp pool, paper, dictionary, block glow) use `radial.fit: "ellipse"`, so none shows a hard rim (gate note at 95 s).

**3.5 L22 "It could weigh which earlier words mattered…", 117.78–122.25**
- **M:**
  - The camera pans to the tiles.
  - From the blank tile, red threads arc **above** the tiles to earlier words, never crossing text (I3). Thickness follows weight: "bread" 8 u, "took" 5 u, the others 3 u (L2).
  - At "mattered" (L22+1.6), the weighted tiles lift 8 u, catching lamp light, and their shadows grow (secondary).
  - At "next" (L22+4.32), the blank flips to "oven".
- **Gate 4bq (proposal `r4-4bq-attention-pulses`):** once the threads are drawn, warm pulses (the token look of 2.8's pulses) run down each thread from its word into the blank while it waits, heavier threads more often (every 1.1 s against 1.6 s), stopping before the threads leave.

**3.6 L23 "The Transformer was born: a model of language built from vast collections of text.", 123.15–127.49**
- **A:** U3-reading-room (the establishing plate of 3.1) and U3-desk. One place: the pull-out returns to the room the unit opened in (gate 4b, 2026-11-29: the r3 pull ran through U3-room-mezzanine and U3-room-ceiling, three unrelated libraries with a double exposure; both plates are retired, ASSETS-r3-audit.md).
- **M:** at "Transformer" (L23+0.48), the title "the Transformer" appears at T3 54 u in the upper third. The tiles, paper and props leave as the line starts (L23+0.1 → +0.4, 9 frames, skill §4 exit).
- **C:** the opening push run backwards, in one move: the camera pulls from the tiles (L23+0.1) back to the opening's matched framing (desk camera 0.82, the lamp in shot), where the reading room dissolves in over 0.35 s with the desk's lamp corner leaving last (the 3.1 lamp lead reversed, shared element: the lamp, skill §5), and on out to the establishing frame by "collections" − 0.25 s. The desk sits rigidly in the room's world as 3.1 placed it, so one room-camera path drives both plates; log-space zoom, signature ease; the centre eases in on the second leg so the desk plate's edge never enters the frame (asserted at build time). At "vast" the shelves fill the left two thirds of the frame.
- **M (P18):** at "collections", 520 text-birds (U1-starling-sheet, tinted cream) lift off the room's own bookcases (five shelf rects measured on U3-reading-room, kept below the title where they share its columns) and wheel over the open floor as one flock (topological 7 neighbours, orbit about (520, 360)); the title's box repels them (I3). They stay above the lamp dim, so the text is still lit as the room darkens.
- **Gate 4br (proposal `r4-4br-row-into-book`):** the words fade in that exit, but the wooden tiles ride the pull and settle, closing up to 0.7 (I3), into the line where the reading room's open book lies (pages centre (722, 307) on U3-reading-room), landing as the room finishes dissolving in: the book appears where the sentence lies (skill §5, match on position), and the desk is never empty.
- **Character:** the hero stays in shot through the pull (it rides the blank tile into the book's line, gate 4br), glides onto the lit open book by the lamp, and is the last light.
- **Ending:** the lamp dims over the last 1.35 s. The hero dips (anticipation, skill §4) and rises to the arched reading-room window, growing 4× (heroMoment); dawn floods in from that window over the last 0.75 s, the transition into Unit 4.

### Unit 4 · Board (130.09–154.42)

**4.1 L24 "In this series, we will learn how one ability grew into another: how predicting the next word became agentic systems doing jobs.", 130.09–138.61**
- **A:** U4-classroom, U4-desks-foreground, U4-board (slate with frame and chalk rail), U4-chalk, U4-dust, plus the handwriting font for stroke paths.
- **C:**
  - The classroom resolves out of the flare. The camera is at the back of the room, with desks in the foreground and sun shafts with dust.
  - It dollies forward over 2.0 s until the board fills 85% of the frame, rail visible (P19).
- **M:**
  - The hero becomes the chalk's touch point.
  - At "series" (L24+0.71), "In this series" is handwritten in strokes, top left, at T3 48 u. The strokes are ≥ 4 u wide, with grain and a wobbling baseline (L4).
  - At "one" (L24+2.53), a left sketch box: "predict the next word" at T1 34 u, with "the cat sat on the → mat" at T1 34 u on the example row (world baseline 172), below the eraser's pass (gate 4ad, P9; proposal `r4-4ad-u4-example`; was T2 27 u).
  - At "another" (L24+4.82), an arrow is drawn (5 u).
  - At "agentic" (L24+6.98), the right box (revised 2026-11-29 hourly run): "agents doing jobs" at T1 34 u, written at 12 cps on the example row opposite "the cat sat on the mat", then, as "jobs" lands and through the breath before L25, a chalk sketch of an agent at work in the top-right of the slate: a figure raising a wrench beside a ticked checklist, figure and checklist each ≥ 112 u on screen (I9: placed beside the label on the boxes row it could only be ~90 u). Strokes 4.4 u, ticks and list lines 4.2 u (L4); 15 strokes in 1.1 s, drawn as a hand draws (skill §7). The timeline in 4.2 starts once the sketch is done, 0.16 s after the onset of "trace" (one hand).
  - Ambient: dust in the window light. Motes fill the air of the left half and are lit only inside the sun shafts measured on the plate (bands 28° below horizontal), come up as the push settles, and are hidden around every handwritten line (I3).
- **♪:** recorded chalk-on-slate (Codex's phrases, taps and eraser) on every written line and the sketch, through a 120 Hz high-pass (the files carry sub-100 Hz rumble and DC); under speech 24 dB under the line (A3), in gaps 14 dB under the narration (A5). Measured with `tools/audioqa.py` on review-u4: PASS, gap effects 14.4 dB under L25.

**4.2 L25 "We will trace how it matured, from 2017 to today, and build an intuitive understanding of it: how to use it, and how to live through it." (timeline 139.30–148.82)**

Revised 2026-11-29 (hourly run) against the handwriting time budget. Everything on the board is handwritten (L4), and `chalk_text` now keeps the rate it is given, so each line's writing time is its length ÷ rate. The r3 first draft put five years and five descriptions (86 characters) between "twenty seventeen" and "today", 1.05 s apart: that is 80 characters a second, which no hand can write, and none of the middle milestones are spoken (T8). The beat now writes only what the narration says, at 9–12 characters a second (a sped-up but legible hand).
- **C:** holds. The push in 4.1 already frames the whole board with its rail (zoom 1.69), so the lower board is in shot; a tilt would be an arbitrary move (skill §5). (The first draft's "tilt down" is dropped for this reason.)
- **M:**
  - At "trace" (139.75), a hand-drawn timeline line across the lower board, world y 240, x 290–730 (5 u on screen, L4), drawn left to right over 0.6 s, with five short ticks (4 u) dropped along it as it passes: the milestones, unlabeled.
  - At "twenty seventeen" (141.58), "2017" under the left end (T1 34 u, 12 cps: 0.33 s). At "today" (142.63), "today" under the right end (T1 34 u, 0.42 s).
  - The hero (the amber chalk touch point) runs the line from 2017 to today between the two words: the film's character carries the history.
  - The series' three promises, one row under the timeline, T1 34 u, each at its word: "understand it" at "understanding" (144.85, 9 cps: 1.44 s, done 146.3), "use it" at "use" (147.10, 0.67 s), "live through it" at "live" (148.18, 10 cps: 1.5 s, done 149.7).
- **♪:** chalk phrases under each line, ≥ 20 dB under the voice (A3), the loudest only in gaps (A5, P5).

**4.3 End (after L25, 149.7–154.0)**
- **M:** the eraser sweeps the upper left of the board (0.6 s), leaving ghost smears where it passed (skill §7); it flies to and from the rail round the writing that stays, never over it: out over the board's right edge and along above the slate, back along the band between the new title and the example row, then down the right edge (gate 4ah, I3/T6; proposal `r4-4ah-eraser-flight`); and the chalk title "3.2 Quadrillion Tokens" is written there at T3 60 u (12 cps: 1.8 s), with the hero landing as its decimal point. Hold 1.5 s, then fade 0.3 s.
- **Timing:** measured in the build: the title is finished 4.4 s after L25 ends, so `plan/gaps.json` "tail" is 5.6 s (was 3.0; film end 151.82 → 154.42), leaving the 1.5 s hold and the 0.3 s fade. The score's last section must cover it (mix item).
- **♪:** an eraser swipe in the gap. The music resolves.

---

## 4. Sound plan (explainer-audio-mix)

- **Anchor:** Hadi's narration.
- **Effects (S7, Hadi 14:31 ET):** the whole effects bus sits 10 dB down (half as loud), after each effect's own placement under A3/A5; no effect competes with speech.
- **Radio (locked, S5):** one continuous tuner (A8, S4), one steady fade from −8 to −30 dB, barely audible by A4's last word (S1, S2, S6; r3e locked 11:42 ET), no tonal sweep files (S3), 0.80 s silence before L01. Measured values and Hadi's approval are in `plan/locked/u1-radio.json`; nothing here changes without his request.
- **Music:** one instrumental of about 150 s, requested from Codex, with section cues: L01 swell, Unit 2 pulse, silence at "Think about it", warm Unit 3, light Unit 4.
  - Under speech it sits at −22 dB relative to the voice (A4).
  - Ducking: 9 dB, 50 ms attack, 400 ms release.
  - In gaps of 2 s or more it rises to −10 dB relative to the voice.
  - Fitting the score to the picture (A9): the score is 150.0 s and the film runs longer, so it's edited by whole bars at measured downbeats, never stretched. Unit 4: the Bm bar (source 130.92–134.46) plays twice, so the order is D · Bm · Bm · G · A · F♯m → D and the final D lands at unit 21.45 s, on the title's first stroke after the eraser, ringing under the title to the end (fade 1.5 s). Splice at unit 7.35 s under L24, 20 ms crossfade ending on the attack: no high-frequency step (−67 dB, as at the score's own bar lines). Fixes Codex s-codex-029 (score silent from board time 22.60 s while the title was still being written).
- **Effects:** all recorded or generated (A7), placed in speech gaps where possible (A5), and otherwise ≥ 20 dB under the voice (A3):
  - radio click and valve warm-up (inside the tuner render; the delivered tuning-sweep files are not used, S3)
  - wind whoosh at 45.1
  - push-through whooshes at 52.1 and 91.9: **none for now.** The delivered `sfx-push-whoosh-1/2` measure as tonal glides (spectral flatness 0.000 at the peak, 420 → 516 Hz), the S3 horn failure, so they are rejected (`plan/rejected.json`, A7); r3's Unit 2 pushes and whips play under the score alone. Recorded air whooshes asked of Codex (s-claude-045), optional; mounted in gaps at A5/S7 if delivered. **Delivered and accepted 2026-12-13; mounted as proposal `r4-push-air.patch` (step 82):** air-1 at 52.34 s (L08 end + 0.3), air-2 at 93.43 s (peak 0.1 s before the Unit 3 cut), each 17 dB under the quieter neighbouring line by measured level (A5, S7); audioqa PASS; listen pending
  - the "Think about it" hit at 82.50 (2.9, P6; r4-4t)
  - paper unfold, stamp thud, page turn
  - chalk on slate, eraser swipe
- **Never over black (S9, A10):** no effect sounds while the picture is black; `tools/fx_black.mjs` measures every sounding moment.
- **No beds:** there are no continuous noise beds (A6). The Unit 3 room tone is gone (P4).
- **Delivery:** −14 LUFS, true peak ≤ −1 dBTP (A1). Bus ceilings: voice −1.5, agents −3, fx −3 dBFS (recorded chalk's transients clipped the master before the fx ceiling). The master step (`render.mjs master`, used by `mux`) applies the gain to −14 LUFS, then a limiter at 4× oversampling 0.8 dB under −1 dBTP, iterated to within 0.2 LU; one-pass loudnorm missed A1 (−15.3 LUFS on Unit 4). Unit 4 measured after AAC: −14.2 LUFS, −1.3 dBTP.
- **Measurement:** separation is measured per voice clip against music and effects separately, with `tools/qa.py`.

---

## 5. Engineering (all generic compiler features; the JSON and assets carry the film)

| ID | Feature | For |
|---|---|---|
| E1 | Per-group `depth` under the world camera: parallax, scale under dolly, haze tint, contrast and depth-of-field blur (cached per layer) | Every scene layer (I6, I8) |
| E2 | Bird agents: sprite-sheet wing poses chosen by flap phase, oriented to heading. Topological 7-nearest flocking via a grid kNN, with a turn-rate limit. **Done:** swarm `flock.topo`, forces `minSpeed`/`turnRate`, population `shape: "sprite"` (flap and glide), smoothed heading, `impulse.mode: "tangent"`; tested in `tests/flock/` (words → birds → murmuration → "3.2 quadrillion" → tangent release). | P16 |
| E3 | Image state sequences (a `frames` list with a stepped `frame` track) | Radio needle, paper, dictionary, tile flips |
| E4 | `blend` modes (screen, add) for light layers | Dial glow, lamp cone, window lights, sun shafts |
| E5 | A `lights` node: per-window rectangles from facade JSON, with ignition times and flicker | 1.14, 2.1, 2.5 |
| E6 | `tools/strokes.py`: skeletonizes handwriting-font glyphs into stroke paths (an asset), drawn with the existing chalk brush | L4, P19 |
| E7 | Build scripts read `plan/beats.json` and `plan/timeline.json` | Takes re-time automatically |
| E8 | `validate.mjs` samples every 0.1 s and checks effective text size per tier, title-safe, stroke ≥ floor, and text overlap or crossing | R2 |
| E9 | `mix.py` writes separate stems. `qa.py` checks separation from music and from effects separately per voice clip, effect onsets within 0.3 s of speech, a noise-bed detector, and −14 LUFS / −1 dBTP. | R2 |

The retired r2 node types (drawn SVG props, the flat sphere, the synthesized audio recipes) stay in the compiler only as generic capabilities. No r3 shot uses them for objects (I1).

---

## 6. Hadi's r2 review, point by point

| Point | Resolved in |
|---|---|
| P1 Channel change | 1.0–1.6 and the timeline: the tuner's static and heterodyne glides between stations (the tonal sweep files are retired, S3), then the set cuts out and 0.80 s of silence before the narrator (S5, locked) |
| P2 Voices recede | 1.4–1.5 |
| P3 Effects compete | §4 (A3–A5, measured) |
| P4 Noise bed | §4 (removed) |
| P5 Chalk sound | 4.1 |
| P6 "Think about it" pause | 2.9 and the timeline |
| P7 "read" pronunciation | L13 and A1 retakes |
| P8 "Did you know" | L01 retake |
| P9 2024/2026 size | 1.9 |
| P10 Unit 3 words | 3.1–3.6 (T1/T3) |
| P11 Unit 4 size | 4.1–4.2 |
| P12 Strokes | Tier table, L2, "Example frames" at the top of Unit 2 (the example borders Hadi named), 2.7, 3.5, 4.x |
| P13 ×10 framing | 1.13 |
| P14 Stream labels | 2.7 |
| P15 Frame use | I2 is stated in every beat |
| P16 Swarm | 1.2–1.7, E2 |
| P17 Repeated symbols | 2.7, 2.10 |
| P18 Dotted lines | 3.1 |
| P19 Slide look | I1 and I6 throughout, 4.1 |
| P20 No scenes | §1 Scenes |
| P21 Symbol size | I9; 2.7 (loads ≥ 112 u), 2.10 (machines and windows ≥ 150 u), 1.0 (radio at 62% of height), 3.x (desk objects fill the frame) |
| P22 Board colour | 4.1: the photographed board plate U4-board; no fill colour anywhere |
| S1 Opening effects too loud, come and go | 1.0–1.6 and §4: the radio is one tuner render; gap effects ≥ 10 dB under the narration (A5) |
| S2 Radio must fall 50–60% and recede | 1.1–1.5: superseded by S6, one steady fade (A1 −11 → −14 … A4 −30 → −40 dB re the narrator, measured in the mix; A8) |
| S3 Horn-like "sweeps" | 1.2 and §4: the tonal sweep files are dropped; intake measures every effect's content (A7) |
| S4 A list of clips, not a radio | 1.0–1.6: one continuous tuner sharing the needle's dial track (A8, `tools/synth_audio.py`) |
| S5 Approved; double the pause, then seal | 1.6: 0.80 s; locked in `plan/locked/u1-radio.json`, guarded in the builder and renderer |
| S6 Fade to barely audible before the narrator; listening copies must keep the mix | 1.1–1.5: linear-in-dB fade −8 → −30 dB; copies mastered with static gain and checked by `render.mjs listen`; r3e approved and locked (11:42 ET) |
| S7 Every effect at half volume, never over speech (14:31 ET) | §4: effects bus −10 dB (video.json `audioBus.fx`, f126471) on top of each effect's own A3/A5 placement; the radio lock is not touched |
| S8 One final film with every request; the "red" retake; Unit 2 at the film's pace (14:40 ET) | Unit 2 (six units on the narration timeline, L13 retake); `plan/retired.json` and `tools/preflight.py` keep the r2 unit and old clips out |
| S9 No effect over a black screen (14:48 ET) | §4 and STANDARDS A10, `tools/fx_black.mjs` (in `preflight.py --stems`) |
| S10 Nothing delivered unless every file is final (14:52 ET) | §5 and the delivery step: `tools/preflight.py` must pass before the delivery render and again on its stems |
