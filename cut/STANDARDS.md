# Production standards: Claude cut

These rules are binding for every plan, JSON value and asset in `cut/`. Each rule has an ID. A size, stroke, level or margin in `PLAN.md` or a unit JSON must cite the rule it satisfies (for example `"_rule": "T1"`). If a value isn't covered by a rule, add the rule here first, with its source or Hadi's direction. Nothing is set by eye.

**Units.** The frame is 1000 × 562.5 units (u). At 1920 × 1080 output, 1 u = 1.92 px, and 1% of frame height = 5.625 u.

**Effective size.** Every on-screen measure means size as seen: value × camera zoom × node scale × any zoomstack scale, at every frame where the element is visible.

## Text

| ID | Rule | Value in this cut | Source |
|---|---|---|---|
| T1 | Text the viewer must read (numbers, labels that carry meaning, words the narration points at) has a line height of at least 7% of frame height. BBC sets 7–8% for 16:9, and says small phones get the authored size unmodified. Font size = line height ÷ 1.2. | ≥ 33 u font size (≥ 63 px). Default 36 u. | BBC Subtitle Guidelines §9.2.1 and §9.2.2: https://www.bbc.co.uk/accessibility/forproducts/guides/subtitles/ |
| T2 | Secondary text (a qualifier under a T1 line, a role under a name) is 60–80% of the T1 text it supports, and never below the 1080p lower-third floor of 48 px. | ≥ 25 u, and ≥ 0.6 × its T1. | cursa.app "Titles and Simple Graphics" (lower-third 48–64 px at 1080p; secondary 60–80% of primary) |
| T3 | Titles. | 42–63 u (80–120 px). | Same source (1080p primary title 80–120 px) |
| T4 | Texture text (paper body copy, dictionary print, background micro-lines) is allowed only when it carries no information and the narration never refers to it. It is marked `"role": "texture"` in JSON. Anything without that mark is checked against T1 or T2. | — | House rule, so texture can't hide unreadable information |
| T5 | All readable text stays inside the SMPTE title-safe area (90% of width and height) for the whole time it's on screen, including during camera moves. | x 50–950 u, y 28.1–534.4 u | SMPTE ST 2046-1 (action safe 93%, title safe 90%) |
| T6 | Contrast: readable text is at least 4.5:1 against its local background; text at T3 size is at least 3:1. | measured per text node | WCAG 2.2 SC 1.4.3 |
| T7 | Weight: readable text uses Regular or heavier. Variable fonts must be instanced explicitly. Measured: `Montserrat-VF.ttf` defaults to its Thin instance (stem 0.020 em) unless a weight ≥ 500 is set. | Inter Regular stem 0.088 em; InterDisplay SemiBold 0.123 em | Measured from the font files in `assets/fonts/`; cursa.app (avoid hairlines; thin fonts need more weight to survive compression) |
| T8 | A callout label stays on screen 2–6 s. A word or number appears no earlier than the narration needs it, and stays at least until the line that names it ends. | — | cursa.app (callout label 2–6 s) |

## Lines and strokes

| ID | Rule | Value in this cut | Source |
|---|---|---|---|
| L1 | Floor: no visible stroke is thinner than 2 px at 1080p. Thinner strokes shimmer in mobile playback. | ≥ 1.05 u | design-system-git.pages.dev/motion (stroke 2 at video resolution; 1.5 px shimmers on mobile) |
| L2 | Primary strokes (icon outlines, device and card borders, connectors, timelines, swarm trails drawn as lines) are at least the stem width of T1 text in the font beside them, so lines and words read at the same weight. | ≥ 3 u (Inter Regular 0.088 em × 33 u = 2.9 u). Emphasis strokes ≥ 4 u (SemiBold 0.123 em × 33 u). | Derived from T1 and the measured stems in T7 |
| L3 | Secondary strokes (ticks, inner detail, hatching) are at least 2 u and at most 0.7 × the primary stroke they sit with. | ≥ 2 u | Derived from L1/L2; cursa.app (avoid delicate hairlines) |
| L4 | Chalk lines meet L2 (≥ 4 u). They are drawn as hand-made strokes (pressure, grain, wobble), never as geometric lines. Chalk writing also obeys T1–T3. | ≥ 4 u | Hadi r2 review; L2 |

## Audio

| ID | Rule | Value in this cut | Source |
|---|---|---|---|
| A1 | Delivery loudness: −14 LUFS integrated (YouTube's playback reference), true peak ≤ −1 dBTP. | −14 LUFS / −1 dBTP (was −16 LUFS in r2) | YouTube reference −14 LUFS (Shotcut forum; Sweetwater on YouTube's −13 to −15 guidance); true-peak ceiling −1 dBTP (josephnilo.com, dialogue loudness for web video) |
| A2 | Speech (narration and agent voices) is the anchor. Every other sound is measured against the speech it overlaps. | per voice clip | Netflix dialogue-gated loudness (dialogue as the mix anchor); hackernoon "Mix in relationship: dialogue leads" |
| A3 | Anything that overlaps speech (music, effects, beds) is at least 20 dB below that speech, measured over the overlap. WCAG exempts occasional sounds of 1–2 s; this cut doesn't use that exemption while a word is being spoken. | ≥ 20 dB below speech | WCAG 2.2 SC 1.4.7 (background ≥ 20 dB below foreground speech) |
| A4 | Music sits 22 dB below speech while speech plays, ducked in with attack 30–80 ms and release 250–700 ms. Between lines it can rise by the duck depth (6–12 dB). | −22 dB re speech; duck 9 dB, attack 50 ms, release 400 ms | foximusic (20–25 dB under VO for explainers); OverseerOS (18–24 dB, 22–30 for educational); CapCut ducking (6–12 dB, attack 30–80 ms, release 250–700 ms); WCAG A3 |
| A5 | Effects punctuate; they don't compete. The hierarchy is voice, then important effects, then music. A transition effect goes in a gap of at least 0.3 s between spoken words, and its loudest short-term level stays at least 10 dB under the narration's (an effect at speech level competes with the voice even in a gap: Hadi, r3 sound review). Within 0.3 s of speech it follows A3. | gap effects ≤ narration − 10 dB | OverseerOS "YouTube sound design" (voiceover → important SFX → music); open-design.ai (a sharp effect can obscure a word even when overall levels pass); Hadi r2 and r3 reviews |
| A6 | No continuous noise beds: no room tone, hiss or static under narration. Room tone is a tool for editing recorded production dialogue; this film's narration is studio-clean. | none | WCAG 1.4.7 "No Background" option; room tone's purpose is dialogue editing (Syracuse NH Training, "The Art of Sound Mixing") |
| A7 | Effects must be identifiable as what they depict (chalk sounds like chalk, a radio tuning sounds like a radio tuning). At intake every effect file's content is measured, not just its size and level: `tools/intake.py` prints its spectral flatness and dominant-pitch track. A noise-type effect (static, wind, a tuning sweep through static) measuring as a near-pure tone (flatness < 0.05) is not that effect and is rejected before use. Effects that fail a listener's identification are replaced. | flatness ≥ 0.05 for noise-type effects | Hadi r2 review (Unit 4 chalk read as crumpling paper); r3 sound review (the delivered "tuning sweeps" were gliding pure tones, heard as a horn) |
| A8 | A sound source inside the scene (the radio) is designed as one continuous source, the way it behaves physically, never as a sequence of separate clips with silences between. The radio is a tuner model (`tools/synth_audio.py`): stations rise out of static and sink back as the dial moves, sharing the needle's dial track. It sits at least 10 dB under the narrator (Hadi: "at least 50–60% down"), recedes with the camera, and is silent before narration starts (A3 checks it). | radio voices ≤ narration − 10 dB, receding | Hadi r2 review (P1, P2) and r3 sound review; inverse-square level fall with distance |
| A9 | Music is fitted to the picture by editing whole bars, never by time-stretching (which shifts pitch or smears attacks) or by letting it run out. A bar is repeated or cut at downbeats measured from the score's own attacks (`lib.music_downbeat`), and the splice is a crossfade of at most 20 ms ending on the incoming downbeat's attack, inside the ear's premasking window, so the attack hides the join. The bar chosen is the one whose harmony is most continuous across the join (chroma similarity, measured). The final cadence lands on a picture event and rings at least 3 s before the film ends. | splice xfade ≤ 20 ms, on a measured downbeat | Zwicker & Fastl, *Psychoacoustics: Facts and Models* (premasking lasts about 20 ms before a masker); music-editing practice of cutting on the downbeat; Codex s-codex-029 (score silent under the Unit 4 title) |

## Images and composition

| ID | Rule | Source |
|---|---|---|
| I1 | Objects are image assets (photographic or rendered PNG/WebP with an alpha channel), from Codex's existing library or generated on request. Vector line art is used only where no image can carry the idea (axes, data lines), and then obeys L1–L3. A flat colour fill never stands in for a surface (a desk is a photographed desk with objects on it). | Hadi's direction, r1 and r2 reviews |
| I2 | The narration's subject fills the frame: its bounding box is at least 50% of frame width or 60% of frame height while it's being discussed. Supporting elements are placed around it, not stacked into one corner. | House rule from Hadi's r2 review (Unit 3 used about 10% of the frame) |
| I3 | No line, connector or particle crosses readable text. Readable elements never overlap each other. | Hadi r2 review |
| I4 | Repeated identical symbols aren't used to mean "many of a kind" when the narration names variety. Each instance is a distinct, recognisable object. | Hadi r2 review (repeated engines and dot webs) |
| I6 | Every unit happens inside a chosen scene: a real place (a room, a street, a library, a classroom) built from image plates with depth (background plate, midground set pieces, foreground elements), with light that has a direction and a time of day. All motion graphics play out inside that place. A solid colour or gradient background with assets floating on it is a slide, not a scene, and fails review. The plan names each unit's scene, why it fits the idea, and how one scene hands over to the next. | Hadi's direction (r1, r2, 2026-11-28) |
| I7 | Assets don't carry over between rounds by default. Each round, every existing asset is re-judged against the new plan's scenes and these rules, and is kept only with a written reason in that round's asset audit. Anything that doesn't fit is replaced with a new asset made for the new plan. | Hadi's direction (2026-11-28) |
| I8 | The film is 2D, and depth is built from 2D cues, never left flat. Every shot uses at least four of these:<br>• occlusion: layers overlap in a consistent order<br>• parallax: the foreground moves faster than the background under camera moves<br>• relative scale: farther things are smaller, and they grow and shrink as the camera dollies<br>• atmospheric perspective: distant layers are hazier, lower in contrast and shifted toward the sky colour<br>• depth of field: a blur on layers away from the focus plane<br>• cast and contact shadows<br>• light falloff from the scene's light source<br>• perspective-consistent motion: things moving away slow down and shrink.<br>The plan states a depth value per layer, and the review checks it. | Hadi's direction (2026-11-28); standard pictorial depth cues |
| I9 | A symbol or object that carries meaning on its own (an icon, a machine, a load, a person at work) is at least 20% of frame height (≥ 112 u, 216 px) while its line is spoken. Derivation: in the YouTube player on a phone held upright, the video is about 220 pt tall, and 20% of that is 44 pt, Apple's minimum size for a recognisable control. Smaller objects are only allowed as texture (a crowd, a skyline) that carries no meaning on its own. | Hadi r2 review (P21); Apple Human Interface Guidelines, 44 × 44 pt minimum |
| I10 | Depth constants for I8, set once in `video.json` `depth` and derived per layer from its depth value d (1 = focus plane). **Haze** follows Koschmieder's law, haze = 1 − e^(−β(d − 1)) toward the scene's sky colour, capped at 35% (`hazeMax`), reached at d = 6 (`hazeFar`). 35% is what a 2 km skyline gets in 20 km dusk visibility: 1 − e^(−3.912 × 2/20) = 0.32. The tint itself lowers contrast by (1 − haze), so no extra contrast cut is applied (`contrastMin` 1.0). **Depth-of-field blur** is σ = 3.0 u × \|1/d − 1/focus\|, capped at 3.0 u: a 50 mm f/2.8 lens on full frame focused at 3 m gives a circle of confusion of f²/(N(s − f)) = 0.30 mm at infinity, 0.84% of the 36 mm frame width = 8.4 u, and a disc of diameter c matches a Gaussian of σ ≈ c/2.83 = 3.0 u. Parallax (1/d) and dolly scale (1 + (zoom − 1)/d) follow from a pinhole camera. Objects resting on a surface share that surface's layer. | Koschmieder (1924), visibility V = 3.912/β (WMO meteorological optical range); thin-lens circle of confusion; Hadi's I8 direction |
| I11 | A mark, label or drawing that sits on a surface in the scene (ink on paper, chalk on the board, a notice on a wall) lies wholly inside that surface's visible outline at every frame, inset by at least 5% of the surface's shorter visible side, and follows the surface's tilt within a few degrees. The inset applies SMPTE's title-safe proportion (5% per side) to the surface instead of the frame. Builders check it on the surface's alpha (`plan/build/lib.py surface_margin`). | SMPTE ST 2046-1 (title safe 90%, i.e. 5% per side); Codex peer review s-codex-027 (the GOOGLE · 2017 impression ran off the page onto the desk) |
| I5 | Anything the camera is about to name stays inside action-safe (93%) until it has been named. The camera doesn't push in past an element before the narration reaches it. | SMPTE ST 2046-1; Hadi r2 review (×10 numbers left frame before "ten" was said) |

## Review method

| ID | Rule | Source |
|---|---|---|
| R1 | Every shot is checked at 25% scale (480 × 270): if text has to be squinted at, it's too small. Contact sheets are made at that scale, not smaller. | cursa.app ("if you have to squint at 25% zoom, it's too small") |
| R2 | `tools/validate.mjs` enforces T1–T3, T5, L1–L3 and I3 on effective sizes over each node's visible window. `tools/qa.py` enforces A1, A3, A4 and A6 per voice clip, separately against the music and effects stems. A render that fails either check isn't delivered. | This contract |
| R4 | Builds may use labelled placeholders (`tools/placeholders.py`) while assets are being made, so work never waits on assets. A render isn't deliverable while `tools/placeholders.py --status` reports any placeholder remaining. | Hadi's direction (2026-11-28): build with placeholders, swap in real assets as they arrive |
| R3 | A rule here can be changed only with a new source, or by Hadi. Changes are logged at the bottom of this file. | — |

## Change log

- 2026-11-28: First version, written after Hadi's r2 review.
- 2026-11-28: I6 added (every unit plays inside a real scene).
- 2026-11-28: I7 added (assets re-judged every round; no carry-over by default).
- 2026-11-28: I8 added (2D film, depth built from 2D cues).
- 2026-11-28: I9 added (meaning-carrying symbols ≥ 20% of frame height).
- 2026-11-28: R4 added (placeholders allowed while building; none at delivery).
- 2026-11-28: I10 added (depth constants for I8: Koschmieder haze, thin-lens depth of field).
- 2026-11-29: A5 tightened (gap effects ≥ 10 dB under narration), A7 adds the content check at intake, A8 added (a scene's sound source is one continuous source). Cause: the r3 Unit 1 opening (Hadi's r3 sound review).
- 2026-11-29: I11 added (marks stay on the surface they're printed on). Cause: the Unit 3 stamp impression ran past the page edge (s-codex-027).
- 2026-11-29: A9 added (music fitted to picture by whole-bar edits at measured downbeats). Cause: the score ran out 2.5 s before the Unit 4 title finished (s-codex-029).
